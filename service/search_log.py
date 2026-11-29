"""The log of every search Claude runs through the layer (docs/sota_plan.md, step 1).

The evaluation's test queries have to be real ones: made-up queries are longer and pick different
winners. So each `search` call is kept: the words (redacted), the filters, the results in order, and
which of them Claude then opened with get_evidence or get_wiki_page. It's never shown to Claude. It
follows the 'search_miss' retention, and a result's row goes when the item it names is deleted.
"""

import json
import time

import store
from redact import redact

OPENED_WITHIN = 3600  # seconds after a search in which opening one of its results counts as following it


def result_key(item):
    """(item_type, item_id) for one search result."""
    if item["item_type"] == "wiki":
        return "wiki", item["page"] + (f"#{item['section']}" if item.get("section") else "")
    return item["item_type"], item["id"]


def record(db, args, result):
    """Keeps one search and what it returned. Returns the log's id."""
    log_id = db.execute(
        "INSERT INTO search_log (at, query, kinds, project_id, since, until, found) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (store.now(), redact(args["query"]), json.dumps(sorted(args.get("kinds") or [])), args.get("project"),
         args.get("since"), args.get("until"), len(result.get("results") or []))).lastrowid
    db.executemany("INSERT INTO search_log_results (log_id, position, item_type, item_id) VALUES (?, ?, ?, ?)",
                   [(log_id, n, *result_key(item)) for n, item in enumerate(result.get("results") or [], 1)])
    return log_id


def opened(db, name, args, now=None):
    """Marks the results of recent searches that this read opens in full."""
    keys = []
    if name == "get_evidence":
        event_id = args.get("event_id")
        if args.get("evidence_id"):
            row = db.execute("SELECT event_id, artifact_id FROM evidence WHERE id = ?", (args["evidence_id"],)).fetchone()
            if row:
                event_id = row["event_id"]
                if row["artifact_id"]:
                    keys.append(("artifact", row["artifact_id"], False))
            keys += [("claim", r[0], False) for r in db.execute(
                "SELECT DISTINCT claim_id FROM claim_evidence WHERE evidence_id = ?", (args["evidence_id"],))]
        if event_id:
            keys.append(("event", event_id, False))
    elif name == "get_wiki_page" and args.get("page"):
        sections = args.get("sections") or []
        keys = [("wiki", f"{args['page']}#{s}", False) for s in sections] or [("wiki", args["page"], True)]
        if sections:
            keys.append(("wiki", args["page"], False))
    if not keys:
        return 0
    at = store.now()
    since = store.utc((now or time.time()) - OPENED_WITHIN)
    marked = 0
    for item_type, item_id, whole_page in keys:
        match = "(item_id = ? OR item_id LIKE ? || '#%')" if whole_page else "item_id = ?"
        marked += db.execute(
            f"UPDATE search_log_results SET opened_at = ? WHERE opened_at IS NULL AND item_type = ? AND {match}"
            " AND log_id IN (SELECT id FROM search_log WHERE at >= ?)",
            (at, item_type, *([item_id, item_id] if whole_page else [item_id]), since)).rowcount
    return marked


def recent(db, limit=30):
    """The latest searches, for `pwi searches`: when, the words, how many results, and how many were opened."""
    return [dict(r) for r in db.execute(
        "SELECT l.id, l.at, l.query, l.project_id, l.found,"
        " (SELECT COUNT(*) FROM search_log_results r WHERE r.log_id = l.id AND r.opened_at IS NOT NULL) AS opened"
        " FROM search_log l ORDER BY l.id DESC LIMIT ?", (limit,))]


def summary(db):
    row = db.execute("SELECT COUNT(*) AS searches, COALESCE(SUM(found = 0), 0) AS found_nothing, MIN(at) AS since"
                     " FROM search_log").fetchone()
    followed = db.execute("SELECT COUNT(DISTINCT log_id) FROM search_log_results WHERE opened_at IS NOT NULL").fetchone()[0]
    return {**dict(row), "with_a_result_opened": followed}


def clear(db):
    """Removes every logged search, and the list of searches that found nothing. Returns how many."""
    count = db.execute("DELETE FROM search_log").rowcount + db.execute("DELETE FROM search_misses").rowcount
    if count:
        db.execute("INSERT INTO audit_log (at, actor, action, item_type, count) VALUES (?, 'me', 'delete', 'search_log', ?)",
                   (store.now(), count))
    return count
