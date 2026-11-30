"""What the frontend can do to the store: the only place where data is deleted,
confidential labels are removed, and retention or project settings change.

Unlike the read tools, these see everything, including confidential items and
disabled sources, because they are for me, not for Claude. Every change goes
into the audit log as mine.
"""

import os
import platform
import re
import sqlite3

import app_usage
import collect
import collect_firefox
import gnome_extension
import google_signin as google
import paths
import retention
import sources
import store
import subjects
import writes
from batch import CollectorError
from reads import brief_event, fts_query

ITEM_TABLES = {"source": "sources", "project": "projects", "event": "events", "artifact": "artifacts", "claim": "claims"}
DECISIONS = ("keep", "retract", "delete")


class Invalid(Exception):
    """A request the frontend shouldn't have sent. The message is shown to me."""


def audit(db, action, item_type, item_id=None, count=1):
    db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id, count) VALUES (?, 'me', ?, ?, ?, ?)",
               (store.now(), action, item_type, item_id, count))


def transaction(db, work):
    db.execute("BEGIN IMMEDIATE")
    try:
        result = work()
        db.execute("COMMIT")
        return result
    except BaseException:
        db.execute("ROLLBACK")
        raise


def label_set(db):
    return {(r["item_type"], r["item_id"]) for r in db.execute("SELECT item_type, item_id FROM labels")}


# Overview --------------------------------------------------------------------

def status(db, version):
    claims = dict(db.execute("SELECT status, COUNT(*) FROM current_claims WHERE type <> 'session_note' GROUP BY status").fetchall())
    size = sum(os.path.getsize(p) for p in (paths.STORE_PATH, f"{paths.STORE_PATH}-wal") if os.path.exists(p))
    return {
        "version": version,
        "python": platform.python_version(),
        "store": {"path": str(paths.STORE_PATH), "bytes": size,
                  "schema_version": db.execute("SELECT version FROM schema_version").fetchone()[0]},
        "sources": sources.list_sources(db),
        "events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
        "claims": {k: claims.get(k, 0) for k in ("proposed", "supported", "disputed", "retracted", "superseded")},
        "session_notes": db.execute("SELECT COUNT(*) FROM claims WHERE type = 'session_note'").fetchone()[0],
        "confidential_labels": db.execute("SELECT COUNT(*) FROM labels").fetchone()[0],
        "last_retention_at": retention.last_run(db),
    }


def collect_now(store_path):
    return collect.run(store_path, "manual")


def cleanup_now(store_path):
    return retention.run(store_path)


def audit_entries(db, limit=200):
    return [dict(r) for r in db.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (min(int(limit), 1000),))]


# Sources and projects --------------------------------------------------------

def add_sources(db, path):
    if not path or not str(path).strip():
        raise Invalid("Give the path of a repository, or of a folder such as ~/Projects.")
    try:
        return sources.add_path(db, str(path).strip())
    except CollectorError as e:
        raise Invalid(str(e)) from None


def set_source_enabled(db, source_id, enabled):
    try:
        sources.set_enabled(db, source_id, bool(enabled))
    except CollectorError as e:
        raise Invalid(str(e)) from None
    return {"source_id": source_id, "enabled": bool(enabled)}


def activity_sources(db):
    """Firefox history and app usage: what's on, and what the laptop has (a Firefox profile, the extension)."""
    detected = collect_firefox.default_profile()
    usage = app_usage.status(db)
    return {
        "firefox": {"sources": [dict(r) for r in db.execute("SELECT id, locator, enabled FROM sources WHERE kind = 'firefox'"
                                                            " ORDER BY id")],
                    "detected_profile": str(detected[0]) if detected else None},
        "app_usage": {**usage, "modes": list(app_usage.MODES), "gnome": gnome_extension.status()},
    }


def add_firefox(db):
    try:
        added = sources.add_firefox(db)
    except CollectorError as e:
        raise Invalid(str(e)) from None
    return {**activity_sources(db), "added": added}


def set_app_usage(db, enabled, mode=None):
    """Turns app usage on (installing the reviewed extension unless the mode is time) or off (removing it)."""
    if mode is not None and mode not in app_usage.MODES:
        raise Invalid(f"The mode is one of: {', '.join(app_usage.MODES)}.")
    todo, problem = [], None
    if enabled:
        app_usage.turn_on(db, mode)
        if app_usage.mode(db) != "time":
            try:
                todo = gnome_extension.install()["todo"]
            except gnome_extension.ExtensionError as e:
                problem = f"{e} Until then, only active and idle time is recorded."
    else:
        app_usage.turn_off(db)
        gnome_extension.uninstall()
    return {**activity_sources(db), "todo": todo, "problem": problem}


def projects(db):
    labelled = label_set(db)
    rows = db.execute(
        "SELECT p.*, (SELECT COUNT(*) FROM events e WHERE e.project_id = p.id) AS events,"
        " (SELECT MAX(local_day) FROM events e WHERE e.project_id = p.id AND e.type NOT IN ('git.snapshot', 'firefox.visit')"
        " AND e.type NOT LIKE 'app.%') AS last_activity_day,"
        " (SELECT COUNT(*) FROM current_claims c WHERE c.project_id = p.id AND c.status <> 'retracted') AS claims"
        " FROM projects p ORDER BY last_activity_day IS NULL, last_activity_day DESC, p.id").fetchall()
    aliases = db.execute("SELECT project_id, kind, value, method FROM project_aliases ORDER BY kind, value").fetchall()
    return [{**dict(p), "confidential": ("project", p["id"]) in labelled,
             "aliases": [{"kind": a["kind"], "value": a["value"], "added_by": a["method"]}
                         for a in aliases if a["project_id"] == p["id"]]}
            for p in rows]


def update_project(db, project_id, changes):
    if db.execute("SELECT 1 FROM projects WHERE id = ?", (project_id,)).fetchone() is None:
        raise Invalid(f"There's no project {project_id}.")
    if "name" in changes and not str(changes["name"]).strip():
        raise Invalid("A project needs a name.")
    if "status" in changes and changes["status"] not in ("active", "paused", "done"):
        raise Invalid("A project's status is active, paused or done.")
    for field in ("name", "status"):
        if field in changes:
            db.execute(f"UPDATE projects SET {field} = ? WHERE id = ?", (str(changes[field]).strip(), project_id))
    audit(db, "settings", "project", project_id)
    return {"project_id": project_id, **{k: changes[k] for k in ("name", "status") if k in changes}}


ONLINE_ALIASES = ("github_repo", "notion", "drive_folder", "gmail_query", "chat_space", "calendar_match")


def add_alias(db, project_id, kind, value):
    if kind not in ONLINE_ALIASES:
        raise Invalid("Add a GitHub repository, Notion page, Drive folder, Gmail search, Chat space or calendar keyword.")
    value = str(value or "").strip()
    if not value:
        raise Invalid("Give the repository, link, search, space or keyword.")
    if db.execute("SELECT 1 FROM projects WHERE id = ?", (project_id,)).fetchone() is None:
        raise Invalid(f"There's no project {project_id}.")
    row = db.execute("SELECT project_id FROM project_aliases WHERE kind = ? AND value = ?", (kind, value)).fetchone()
    if row:
        raise Invalid(f"That already belongs to project {row['project_id']}. Remove it there first.")
    db.execute("INSERT INTO project_aliases VALUES (?, ?, ?, 'me', ?)", (kind, value, project_id, store.now()))
    audit(db, "link", "project", project_id)
    return {"project": project_id, "kind": kind, "value": value}


def remove_alias(db, kind, value):
    if kind not in ONLINE_ALIASES:
        raise Invalid("A repository's folder is managed in Sources; remove the source there.")
    row = db.execute("SELECT project_id FROM project_aliases WHERE kind = ? AND value = ?", (kind, value)).fetchone()
    if row is None:
        raise Invalid("That alias doesn't exist.")
    db.execute("DELETE FROM project_aliases WHERE kind = ? AND value = ?", (kind, value))
    audit(db, "settings", "project", row["project_id"])
    return {"kind": kind, "value": value, "removed": True}


# Online sources --------------------------------------------------------------

def connectors(db):
    rows = [dict(r) for r in db.execute("SELECT provider, enabled, scope, changed_at FROM connectors ORDER BY rowid")]
    try:
        signed_in = google.status()
    except (OSError, ValueError):
        signed_in = {"connected": False, "email": None, "keyring": False}
    for r in rows:
        if r["provider"] == "google_chat":  # read through the layer's own sign-in, not a Claude connector
            r["through_layer"] = True
            r["signed_in_as"] = signed_in["email"] if signed_in["connected"] else None
            r["token_in_keyring"] = signed_in["keyring"]
    return rows


def set_connector(db, provider, changes):
    if db.execute("SELECT 1 FROM connectors WHERE provider = ?", (provider,)).fetchone() is None:
        raise Invalid(f"There's no connector {provider}.")
    if "enabled" in changes:
        db.execute("UPDATE connectors SET enabled = ?, changed_at = ? WHERE provider = ?",
                   (1 if changes["enabled"] else 0, store.now(), provider))
    if "scope" in changes:
        scope = str(changes["scope"] or "").strip() or None
        if scope and len(scope) > 500:
            raise Invalid("Keep the scope under 500 characters.")
        db.execute("UPDATE connectors SET scope = ?, changed_at = ? WHERE provider = ?", (scope, store.now(), provider))
    audit(db, "settings", "connector", provider)
    return dict(db.execute("SELECT provider, enabled, scope FROM connectors WHERE provider = ?", (provider,)).fetchone())


# Browsing --------------------------------------------------------------------

EVENT_KINDS = {"work": "e.type NOT IN ('git.snapshot', 'firefox.visit') AND e.type NOT LIKE 'app.%'",
               "firefox": "e.type = 'firefox.visit'", "app_usage": "e.type LIKE 'app.%'",
               "all": "e.type <> 'git.snapshot'"}


def events(db, project=None, day=None, query=None, source=None, limit=200, kind="work"):
    labelled = label_set(db)
    confidential = {r[0] for r in db.execute("SELECT id FROM confidential_events")}
    sql, params = "SELECT e.*, s.name AS source_name, s.enabled FROM events e JOIN sources s ON s.id = e.source_id", []
    if kind not in EVENT_KINDS:
        raise Invalid(f"The kind is one of: {', '.join(EVENT_KINDS)}.")
    where = [EVENT_KINDS[kind]]
    if query:
        match = fts_query(query)
        if not match:
            return []
        sql += " JOIN events_fts f ON f.rowid = e.seq"
        where.append("events_fts MATCH ?")
        params.append(match)
    for clause, value in (("e.project_id = ?", project), ("e.local_day = ?", day), ("e.source_id = ?", source)):
        if value:
            where.append(clause)
            params.append(value)
    rows = db.execute(f"{sql} WHERE {' AND '.join(where)} ORDER BY e.occurred_at DESC LIMIT ?",
                      (*params, min(int(limit), 1000))).fetchall()
    return [{**brief_event(e), "project": e["project_id"], "local_day": e["local_day"], "source": e["source_name"],
             "source_enabled": bool(e["enabled"]), "confidential": e["id"] in confidential,
             "labelled": ("event", e["id"]) in labelled} for e in rows]


def claims(db, status=None, project=None, query=None, limit=200):
    labelled = label_set(db)
    sql, params, where = "SELECT c.* FROM current_claims c", [], []
    if query:
        match = fts_query(query)
        if not match:
            return []
        sql += " JOIN claims_fts f ON f.rowid = c.seq"
        where.append("claims_fts MATCH ?")
        params.append(match)
    for clause, value in (("c.status = ?", status), ("c.project_id = ?", project)):
        if value:
            where.append(clause)
            params.append(value)
    visible = {r[0] for r in db.execute("SELECT id FROM claims_for_claude")}
    rows = db.execute(f"{sql} {'WHERE ' + ' AND '.join(where) if where else ''} ORDER BY c.version_at DESC LIMIT ?",
                      (*params, min(int(limit), 1000))).fetchall()
    return [{"claim_id": c["id"], "type": c["type"], "text": c["text"], "status": c["status"], "project": c["project_id"],
             "about_day": c["about_day"], "due_at": c["due_at"], "owner": c["owner"],
             "counterparty": c["counterparty"], "version": c["version"],
             "changed_at": c["version_at"],
             "changed_by": c["changed_by"],
             "evidence": db.execute("SELECT COUNT(*) FROM claim_evidence WHERE claim_id = ? AND version = ?",
                                    (c["id"], c["version"])).fetchone()[0],
             "labelled": ("claim", c["id"]) in labelled,
             "hidden_from_claude": c["id"] not in visible and c["status"] != "retracted",
             **subjects.of(db, c["id"]), **claim_pointers(db, c["id"])} for c in rows]


def claim_pointers(db, claim_id):
    """Beside a claim: the claims it replaced, the one that replaced it, and the ones it may replace, with their text."""
    def texts(ids):
        return [{"claim_id": i, "text": (db.execute("SELECT text FROM current_claims WHERE id = ?", (i,)).fetchone() or [""])[0]}
                for i in ids]
    found = subjects.pointers(db, claim_id)
    waiting = [{"claim_id": r["id"], "text": r["text"]} for r in subjects.waiting(db, claim_id)]
    return {**{k: texts(v) for k, v in found.items()}, **({"may_replace": waiting} if waiting else {})}


def answer_replacement(db, claim_id, replaced):
    """My answer in the frontend: the claim replaces the older ones on its subject, or both hold."""
    if db.execute("SELECT 1 FROM current_claims WHERE id = ?", (claim_id,)).fetchone() is None:
        raise Invalid(f"There's no claim {claim_id}.")
    if not subjects.waiting(db, claim_id):
        raise Invalid("Nothing is waiting to be replaced by this claim.")
    return {"retired": transaction(db, lambda: subjects.answer(db, claim_id, bool(replaced)))}


CLAIM_TYPES = ("decision", "commitment", "blocker", "fact")
CLAIM_STATUSES = ("proposed", "supported", "disputed", "retracted", "superseded")
EDITABLE = ("type", "text", "project", "about_day", "due_at", "owner", "counterparty")


def edit_claim(db, claim_id, changes):
    """My change to a claim: a new version recorded as mine, with the evidence carried over; old versions stay.
    When I change what it says (type, text, project, day, due date, owner, counterparty), the new version is verified
    unless I pick another status, since I wrote it. A session note keeps its type."""
    claim = db.execute("SELECT * FROM current_claims WHERE id = ?", (claim_id,)).fetchone()
    if claim is None:
        raise Invalid(f"There's no claim {claim_id}.")
    if not isinstance(changes, dict):
        raise Invalid("Send the fields to change.")
    old = {"type": claim["type"], "text": claim["text"], "project": claim["project_id"], "about_day": claim["about_day"],
           "due_at": claim["due_at"], "owner": claim["owner"], "counterparty": claim["counterparty"]}
    new = dict(old)
    for key in EDITABLE:
        if key in changes:
            value = changes[key]
            new[key] = value.strip() or None if isinstance(value, str) else value
    if new["type"] != old["type"] and (claim["type"] == "session_note" or new["type"] not in CLAIM_TYPES):
        raise Invalid("A session note stays a session note, and a claim is a decision, commitment, blocker or fact.")
    if not new["text"]:
        raise Invalid("A claim needs its text.")
    if new["project"] and db.execute("SELECT 1 FROM projects WHERE id = ?", (new["project"],)).fetchone() is None:
        raise Invalid(f"There's no project {new['project']}.")
    if new["due_at"] and not writes.DATE_OR_TIME.fullmatch(new["due_at"]):
        raise Invalid("The due date is a date (2026-11-06) or a UTC time (2026-11-06T17:00:00Z).")
    if new["about_day"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", new["about_day"]):
        raise Invalid("The day it's about is a date, e.g. 2026-11-06.")
    edited = {k: v for k, v in new.items() if v != old[k]}
    status = changes.get("status") or ("supported" if edited else claim["status"])
    if status not in CLAIM_STATUSES:
        raise Invalid(f"The status is one of: {', '.join(CLAIM_STATUSES)}.")
    if not edited and status == claim["status"]:
        raise Invalid("Nothing would change.")
    reason = (changes.get("reason") or "").strip() or (
        f"edited by me: {', '.join(k.replace('_', ' ') for k in edited)}" if edited
        else {"supported": "confirmed", "disputed": "questioned", "retracted": "retracted",
              "superseded": "replaced", "proposed": "back to unconfirmed"}[status])

    def work():
        version = writes.add_version(db, claim_id, claim, {**edited, **({"method": "me"} if edited else {})},
                                     status, "me", reason)
        writes.carry_evidence(db, claim_id, claim["version"], version)
        audit(db, "revise" if edited else "set_status", "claim", claim_id)
        return {"claim_id": claim_id, "version": version, "status": status, "changed": sorted(edited)}

    return transaction(db, work)


def claim_history(db, claim_id):
    versions = db.execute("SELECT v.*, COALESCE(v.type, c.type) AS current_type FROM claim_versions v"
                          " JOIN claims c ON c.id = v.claim_id WHERE v.claim_id = ? ORDER BY v.version",
                          (claim_id,)).fetchall()
    if not versions:
        raise Invalid(f"There's no claim {claim_id}.")
    out = []
    for v in versions:
        evidence = db.execute(
            "SELECT ev.id, ev.event_id, ev.artifact_id, ev.read_at, ev.expired_at, e.title AS event_title,"
            " a.title AS artifact_title, a.url FROM claim_evidence ce JOIN evidence ev ON ev.id = ce.evidence_id"
            " LEFT JOIN events e ON e.id = ev.event_id LEFT JOIN artifacts a ON a.id = ev.artifact_id"
            " WHERE ce.claim_id = ? AND ce.version = ? ORDER BY ev.id", (claim_id, v["version"])).fetchall()
        out.append({k: v[k] for k in ("version", "status", "text", "project_id", "about_day", "due_at", "owner",
                                      "counterparty", "changed_by", "reason", "created_at")}
                   | {"type": v["current_type"], "evidence": [dict(e) for e in evidence]})
    return {"claim_id": claim_id, "versions": out}


# Deletion --------------------------------------------------------------------

def events_of(db, items):
    """The event ids that deleting these items removes."""
    ids = set()
    for item in items:
        if item["type"] == "event":
            ids.add(item["id"])
        elif item["type"] == "source":
            ids |= {r[0] for r in db.execute("SELECT id FROM events WHERE source_id = ?", (item["id"],))}
    return ids


def check_items(db, items):
    if not isinstance(items, list) or not items:
        raise Invalid("Choose what to delete.")
    for item in items:
        if not isinstance(item, dict) or item.get("type") not in ("event", "claim", "source"):
            raise Invalid("Only events, claims and sources can be deleted here.")
        key = int(item["id"]) if item["type"] == "source" else item["id"]
        if db.execute(f"SELECT 1 FROM {ITEM_TABLES[item['type']]} WHERE id = ?", (key,)).fetchone() is None:
            raise Invalid(f"There's no {item['type']} {item['id']}.")


def impact(db, items):
    """Claims whose current version relies on evidence these items remove, for me to decide on each."""
    check_items(db, items)
    removed = events_of(db, items)
    deleted_claims = {i["id"] for i in items if i["type"] == "claim"}
    affected = []
    for c in db.execute("SELECT * FROM current_claims ORDER BY version_at DESC"):
        if c["id"] in deleted_claims:
            continue
        evidence = db.execute("SELECT ev.event_id FROM claim_evidence ce JOIN evidence ev ON ev.id = ce.evidence_id"
                              " WHERE ce.claim_id = ? AND ce.version = ?", (c["id"], c["version"])).fetchall()
        hit = [e["event_id"] for e in evidence if e["event_id"] in removed]
        if hit:
            affected.append({"claim_id": c["id"], "type": c["type"], "text": c["text"], "status": c["status"],
                             "evidence_total": len(evidence), "evidence_removed": len(hit)})
    return {"events": len(removed), "claims_deleted": len(deleted_claims), "affected_claims": affected}


def forget_elsewhere(db, claim_ids, event_ids):
    """Before items are deleted, what holds them outside their own rows: the Chat cards showing a claim are marked
    for a redraw without it, searches that returned an item are removed from the log with their words, and the
    vault's notes that mention a claim are listed for me, since only I edit the vault."""
    import json
    from pathlib import Path
    for claim_id in claim_ids:
        db.execute("UPDATE review_messages SET stale = 1 WHERE name IN (SELECT message FROM review_items"
                   " WHERE claim_id = ? AND message IS NOT NULL)", (claim_id,))
    keys = [("claim", c) for c in claim_ids] + [("event", e) for e in event_ids]
    for item_type, item_id in keys:
        db.execute("DELETE FROM search_log WHERE id IN (SELECT log_id FROM search_log_results WHERE item_type = ?"
                   " AND item_id = ?)", (item_type, item_id))
        # Wiki statements citing it are hidden when read; after a delete their text goes too, in every version.
        column = "claim_id" if item_type == "claim" else "event_id"
        db.execute(f"DELETE FROM wiki_statements WHERE seq IN (SELECT statement_seq FROM wiki_citations WHERE {column} = ?)",
                   (item_id,))
    vault, folder = store.setting(db, "eod.vault"), store.setting(db, "eod.folder", "Work")
    if vault and claim_ids:
        marks = {"^clm-" + c.removeprefix("clm_"): c for c in claim_ids}
        pending = json.loads(store.setting(db, "forget.notes", "[]"))
        root = Path(vault) / folder
        for note in (sorted(root.rglob("*.md")) if root.is_dir() else []):
            try:
                text = note.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(mark in text for mark in marks):
                name = str(note.relative_to(root))
                if name not in pending:
                    pending.append(name)
        store.set_setting(db, "forget.notes", json.dumps(pending) if pending else None)


def notes_to_clean(db):
    """Notes that mentioned a claim I deleted and still exist with its line: for me to edit, then they drop off."""
    import json
    from pathlib import Path
    vault, folder = store.setting(db, "eod.vault"), store.setting(db, "eod.folder", "Work")
    pending = json.loads(store.setting(db, "forget.notes", "[]"))
    if not vault or not pending:
        return []
    root = Path(vault) / folder
    live = {"^clm-" + r[0].removeprefix("clm_") for r in db.execute("SELECT id FROM claims")}
    still = []
    for name in pending:
        try:
            text = (root / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        import re
        if set(re.findall(r"\^clm-[A-Za-z0-9]+", text)) - live:
            still.append(name)
    if still != pending:
        store.set_setting(db, "forget.notes", json.dumps(still) if still else None)
    return still


def delete(db, items, decisions):
    """Deletes events, claims or whole sources. Every affected claim needs my decision:
    keep it (its evidence shows as expired), retract it, or delete it too."""
    def work():
        affected = {c["claim_id"] for c in impact(db, items)["affected_claims"]}
        missing = affected - set(decisions or {})
        if missing:
            raise Invalid(f"Decide what happens to {len(missing)} claim(s) that rely on this evidence.")
        if any(d not in DECISIONS for d in (decisions or {}).values()):
            raise Invalid("For each claim, choose keep, retract or delete.")
        counts = {"events": 0, "claims": 0, "sources": 0, "retracted": 0}
        to_delete = {i["id"] for i in items if i["type"] == "claim"}
        gone_events = {i["id"] for i in items if i["type"] == "event"} | {
            r[0] for i in items if i["type"] == "source"
            for r in db.execute("SELECT id FROM events WHERE source_id = ?", (int(i["id"]),))}
        for claim_id, decision in (decisions or {}).items():
            if claim_id not in affected:
                continue
            if decision == "delete":
                to_delete.add(claim_id)
            elif decision == "retract":
                c = db.execute("SELECT * FROM current_claims WHERE id = ?", (claim_id,)).fetchone()
                if c["status"] != "retracted":
                    db.execute("INSERT INTO claim_versions (claim_id, version, status, type, text, project_id, about_day,"
                               " due_at, owner, counterparty, confidence, method, changed_by, reason, created_at) SELECT"
                               " claim_id, version + 1, 'retracted', type, text, project_id, about_day, due_at, owner,"
                               " counterparty, confidence, method, 'me', 'evidence deleted', ? FROM claim_versions"
                               " WHERE claim_id = ? AND version = ?",
                               (store.now(), claim_id, c["version"]))
                    db.execute("INSERT INTO claim_evidence SELECT claim_id, version + 1, evidence_id FROM claim_evidence"
                               " WHERE claim_id = ? AND version = ?", (claim_id, c["version"]))
                    counts["retracted"] += 1
        forget_elsewhere(db, to_delete, gone_events)
        for claim_id in to_delete:
            counts["claims"] += db.execute("DELETE FROM claims WHERE id = ?", (claim_id,)).rowcount
        for item in items:
            if item["type"] == "event":
                counts["events"] += db.execute("DELETE FROM events WHERE id = ?", (item["id"],)).rowcount
            elif item["type"] == "source":
                counts["events"] += db.execute("SELECT COUNT(*) FROM events WHERE source_id = ?", (int(item["id"]),)).fetchone()[0]
                counts["sources"] += db.execute("DELETE FROM sources WHERE id = ?", (int(item["id"]),)).rowcount
        db.execute("DELETE FROM evidence WHERE id NOT IN (SELECT evidence_id FROM claim_evidence)")
        # Online references nothing uses any more go now, not at the next retention pass.
        db.execute("DELETE FROM artifacts WHERE id NOT IN (SELECT artifact_id FROM evidence WHERE artifact_id IS NOT NULL)"
                   " AND id NOT IN (SELECT from_id FROM links WHERE from_type = 'artifact')"
                   " AND id NOT IN (SELECT to_id FROM links WHERE to_type = 'artifact')")
        # A logged search that lost a result to this delete (a reference that went with its claim) goes with its words.
        db.execute("DELETE FROM search_log WHERE found > (SELECT COUNT(*) FROM search_log_results r WHERE r.log_id = search_log.id)")
        # Copies would keep what I just deleted: the evaluation's frozen copies and the pre-upgrade backups go too.
        import eval_numbers
        import paths
        import run_contract
        snapshots = (eval_numbers.expire_snapshots(all_of_them=True) + store.expire_backups(paths.STORE_PATH, all_of_them=True)
                     + run_contract.expire_transcripts(all_of_them=True))  # a failed run's transcript may hold it too
        for kind, count in counts.items():
            if count and kind != "retracted":
                audit(db, "delete", kind.rstrip("s"), count=count)
        if counts["retracted"]:
            audit(db, "set_status", "claim", count=counts["retracted"])
        if snapshots:
            audit(db, "delete", "eval_snapshot", count=snapshots)
        return counts

    counts = transaction(db, work)
    store.scrub(db)  # after the transaction: the indexes and the write-ahead log must not keep what was deleted
    return counts


# Confidential labels ---------------------------------------------------------

def labels(db):
    out = []
    for l in db.execute("SELECT * FROM labels ORDER BY set_at DESC"):
        kind, item_id = l["item_type"], l["item_id"]
        if kind == "event":
            row = db.execute("SELECT title, local_day FROM events WHERE id = ?", (item_id,)).fetchone()
            name = row and f"{row['title'] or item_id} ({row['local_day']})"
        elif kind == "claim":
            row = db.execute("SELECT text FROM current_claims WHERE id = ?", (item_id,)).fetchone()
            name = row and row["text"]
        elif kind == "source":
            row = db.execute("SELECT name, kind FROM sources WHERE CAST(id AS TEXT) = ?", (item_id,)).fetchone()
            name = row and f"{row['name']} ({row['kind']})"
        elif kind == "project":
            row = db.execute("SELECT name FROM projects WHERE id = ?", (item_id,)).fetchone()
            name = row and row["name"]
        else:
            row = db.execute("SELECT title FROM artifacts WHERE id = ?", (item_id,)).fetchone()
            name = row and (row["title"] or item_id)
        out.append({"type": kind, "id": item_id, "name": name or item_id, "set_by": l["set_by"], "set_at": l["set_at"]})
    return out


def add_label(db, kind, item_id):
    if kind not in ITEM_TABLES:
        raise Invalid("Label a source, project, event, artifact or claim.")
    key = int(item_id) if kind == "source" and str(item_id).isdigit() else item_id
    if db.execute(f"SELECT 1 FROM {ITEM_TABLES[kind]} WHERE id = ?", (key,)).fetchone() is None:
        raise Invalid(f"There's no {kind} {item_id}.")
    added = db.execute("INSERT OR IGNORE INTO labels VALUES (?, ?, 'confidential', 'me', ?)",
                       (kind, str(item_id), store.now())).rowcount
    if added:
        audit(db, "label", kind, str(item_id))
    return {"type": kind, "id": str(item_id), "labelled": True}


def remove_label(db, kind, item_id):
    removed = db.execute("DELETE FROM labels WHERE item_type = ? AND item_id = ?", (kind, str(item_id))).rowcount
    if not removed:
        raise Invalid(f"{kind} {item_id} isn't labelled confidential.")
    audit(db, "unlabel", kind, str(item_id))
    return {"type": kind, "id": str(item_id), "labelled": False}


# Retention -------------------------------------------------------------------

def retention_settings(db):
    return [dict(r) for r in db.execute("SELECT item_type, days FROM retention ORDER BY item_type")]


def set_retention(db, item_type, days):
    if db.execute("SELECT 1 FROM retention WHERE item_type = ?", (item_type,)).fetchone() is None:
        raise Invalid(f"There's no retention setting for {item_type}.")
    if days is not None and (isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 3650):
        raise Invalid("Keep it for 1 to 3650 days, or until you delete it.")
    try:
        db.execute("UPDATE retention SET days = ? WHERE item_type = ?", (days, item_type))
    except sqlite3.IntegrityError:
        raise Invalid("That retention isn't allowed.") from None
    audit(db, "settings", "retention", item_type)
    return {"item_type": item_type, "days": days}
