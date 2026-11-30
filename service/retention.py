"""Retention: deletes what the retention table says is too old, once a day.

- Events of each source kind (Git metadata, the Claude Code index, ...) after
  `retention.days` for that kind. Evidence pointing at them stays, marked
  expired, so Claude can say a confirmed claim's evidence has expired.
- Unconfirmed claims (proposed or disputed) not changed for `unconfirmed_claim` days, once they've been listed
  as expiring for a week (in the Chat review, list_unconfirmed and pwi eod status): nothing goes silently.
- Session notes I haven't confirmed, about days older than `session_note` days.
- Audit entries, collector runs and the unattended runs' records older than `audit` days.
- Wiki versions older than `wiki_version` days, except each page's current one, and the log of my
  searches (every search, and the ones that found nothing), older than `search_miss` days.
- Then evidence and online references nothing uses any more.

Confirmed claims are kept until I delete them (confirmed_claim is NULL), and
retracted claims are kept for history. Everything deleted is counted in the
audit log, never its content. Search indexes, links and labels follow through
the schema's triggers.
"""

import calendar
import json
import logging
import time
from contextlib import closing

import store

DAY = 86400
RUN_AFTER_IDLE = 300  # seconds without input that count as "the laptop is idle"
RUN_ANYWAY_AFTER = 26 * 3600  # if it's never idle (or idle can't be read), don't skip more than a day
log = logging.getLogger("pwi")


def cutoff(db, item_type, now):
    row = db.execute("SELECT days FROM retention WHERE item_type = ?", (item_type,)).fetchone()
    return None if row is None or row["days"] is None else store.utc(now - row["days"] * DAY)


WARN_DAYS = 7  # how long an unconfirmed claim is listed as expiring before retention deletes it


def expiring_rows(db, now):
    """Unconfirmed claims within WARN_DAYS of their retention, or past it."""
    row = db.execute("SELECT days FROM retention WHERE item_type = 'unconfirmed_claim'").fetchone()
    if row is None or row["days"] is None:
        return [], None
    soon = store.utc(now - max(row["days"] - WARN_DAYS, 0) * DAY)
    return db.execute("SELECT id, version_at FROM current_claims WHERE status IN ('proposed', 'disputed')"
                      " AND type <> 'session_note' AND version_at < ?", (soon,)).fetchall(), row["days"]


def warn(db, now):
    """Marks the claims now within WARN_DAYS of deletion, and forgets the ones answered or gone since.
    Returns {claim id: when it was first listed}."""
    rows, _ = expiring_rows(db, now)
    warned = json.loads(store.setting(db, "retention.expiry_warned", "{}"))
    current = {r["id"] for r in rows}
    warned = {c: at for c, at in warned.items() if c in current}
    for claim_id in current - set(warned):
        warned[claim_id] = store.utc(now)
    store.set_setting(db, "retention.expiry_warned", json.dumps(warned) if warned else None)
    return warned


def expiring(db, now=None):
    """The claims to tell me about: [{id, expires_on}], soonest first. A claim goes WARN_DAYS after it was first
    listed, and never before its retention; one not listed yet shows the earliest day it could go."""
    now = now or time.time()
    rows, days = expiring_rows(db, now)
    warned = json.loads(store.setting(db, "retention.expiry_warned", "{}"))
    if days is None:
        return []
    # A claim already listed stays listed until it's answered or deleted, whatever the clock says now.
    marks = ", ".join("?" * len(warned))
    rows = list(rows) + [r for r in db.execute(
        f"SELECT id, version_at FROM current_claims WHERE id IN ({marks}) AND status IN ('proposed', 'disputed')"
        " AND type <> 'session_note'", tuple(warned)) if r["id"] not in {x["id"] for x in rows}]
    found = []
    for r in rows:
        by_age = store.utc(calendar.timegm(time.strptime(r["version_at"], "%Y-%m-%dT%H:%M:%SZ")) + days * DAY)
        listed = warned.get(r["id"], store.utc(now))
        by_warning = store.utc(calendar.timegm(time.strptime(listed, "%Y-%m-%dT%H:%M:%SZ")) + WARN_DAYS * DAY)
        found.append({"id": r["id"], "expires_on": max(by_age, by_warning)[:10]})
    return sorted(found, key=lambda c: c["expires_on"])


def last_run(db):
    return db.execute("SELECT MAX(at) FROM audit_log WHERE actor = 'retention'").fetchone()[0]


def due(db, idle_seconds, now=None):
    """Once a day, at the first moment the laptop is idle; or after RUN_ANYWAY_AFTER regardless.
    `idle_seconds` is a function, called only when a run is otherwise due; it returns None if unknown."""
    now = now or time.time()
    last = last_run(db)
    if last is None:
        return True
    if last >= store.utc(now - DAY + 3600):  # ran in the last 23 hours
        return False
    idle = idle_seconds()
    if idle is None or idle >= RUN_AFTER_IDLE:
        return True
    return last < store.utc(now - RUN_ANYWAY_AFTER)


def run(store_path, now=None):
    """Applies retention once. Returns the counts deleted, by kind."""
    now = now or time.time()
    counts = {}
    with closing(store.connect(store_path)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            for kind in [r["kind"] for r in db.execute("SELECT DISTINCT kind FROM sources")]:
                before = cutoff(db, kind, now)
                if before:
                    counts[f"events:{kind}"] = db.execute(
                        "DELETE FROM events WHERE source_id IN (SELECT id FROM sources WHERE kind = ?)"
                        " AND COALESCE(ended_at, occurred_at) < ?", (kind, before)).rowcount
            before = cutoff(db, "unconfirmed_claim", now)
            if before:
                # No silent expiry: a claim is deleted only once it has been listed as expiring for WARN_DAYS.
                warned = warn(db, now)
                ready = [c for c, at in warned.items() if at <= store.utc(now - (WARN_DAYS - 1) * DAY)]
                counts["unconfirmed_claims"] = 0
                for claim_id in ready:
                    counts["unconfirmed_claims"] += db.execute(
                        "DELETE FROM claims WHERE id = ? AND id IN (SELECT id FROM current_claims WHERE status IN"
                        " ('proposed', 'disputed') AND type <> 'session_note' AND version_at < ?)", (claim_id, before)).rowcount
            before = cutoff(db, "session_note", now)
            if before:
                counts["session_notes"] = db.execute(
                    "DELETE FROM claims WHERE id IN (SELECT id FROM current_claims WHERE type = 'session_note'"
                    " AND status NOT IN ('supported', 'retracted') AND about_day < ?)", (before[:10],)).rowcount
            before = cutoff(db, "audit", now)
            if before:
                counts["audit_entries"] = db.execute("DELETE FROM audit_log WHERE at < ?", (before,)).rowcount
                counts["collector_runs"] = db.execute("DELETE FROM collector_runs WHERE started_at < ?", (before,)).rowcount
                # The end-of-day agent's records: its runs, and reviews whose claims are long answered or gone.
                counts["agent_runs"] = db.execute("DELETE FROM eod_runs WHERE started_at < ?", (before,)).rowcount
                counts["wiki_runs"] = db.execute("DELETE FROM wiki_runs WHERE started_at < ?", (before,)).rowcount
                counts["run_records"] = db.execute("DELETE FROM run_records WHERE recorded_at < ?", (before,)).rowcount
                import run_contract  # here: a failed run's kept transcript follows the audit trail
                from datetime import datetime
                counts["failed_run_transcripts"] = run_contract.expire_transcripts(
                    datetime.fromisoformat(before.replace("Z", "+00:00")).timestamp())
                counts["reviews"] = db.execute("DELETE FROM review_batches WHERE posted_at < ? AND status <> 'open'",
                                               (before,)).rowcount
            before = cutoff(db, "wiki_version", now)
            if before:
                counts["wiki_versions"] = db.execute(
                    "DELETE FROM wiki_versions WHERE written_at < ? AND version <"
                    " (SELECT MAX(version) FROM wiki_versions w WHERE w.page_id = wiki_versions.page_id)", (before,)).rowcount
            before = cutoff(db, "search_miss", now)
            if before:
                counts["search_misses"] = db.execute("DELETE FROM search_misses WHERE at < ?", (before,)).rowcount
                counts["searches"] = db.execute("DELETE FROM search_log WHERE at < ?", (before,)).rowcount
            import eval_numbers  # here: the evaluation's frozen copies follow the same rule
            counts["eval_snapshots"] = eval_numbers.expire_snapshots(now)
            counts["eval_runs"] = eval_numbers.expire_runs(now)
            counts["upgrade_backups"] = store.expire_backups(store_path, now)
            counts["unused_evidence"] = db.execute(
                "DELETE FROM evidence WHERE id NOT IN (SELECT evidence_id FROM claim_evidence)").rowcount
            counts["unused_references"] = db.execute(
                "DELETE FROM artifacts WHERE id NOT IN (SELECT artifact_id FROM evidence WHERE artifact_id IS NOT NULL)"
                " AND id NOT IN (SELECT from_id FROM links WHERE from_type = 'artifact')"
                " AND id NOT IN (SELECT to_id FROM links WHERE to_type = 'artifact')").rowcount
            at = store.now()
            for kind, count in counts.items():
                if count:
                    db.execute("INSERT INTO audit_log (at, actor, action, item_type, count)"
                               " VALUES (?, 'retention', 'expire', ?, ?)", (at, kind, count))
            # Always one entry, even when nothing expired: it's how `due` knows today's run happened.
            db.execute("INSERT INTO audit_log (at, actor, action, item_type, count) VALUES (?, 'retention', 'expire',"
                       " 'run', ?)", (at, sum(counts.values())))
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
        if any(counts.values()):
            store.scrub(db)  # what expired mustn't linger in the indexes' segments or the write-ahead log
    deleted = {k: v for k, v in counts.items() if v}
    log.info("retention: %s", ", ".join(f"{v} {k}" for k, v in deleted.items()) or "nothing to delete")
    return counts
