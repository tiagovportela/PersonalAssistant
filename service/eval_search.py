"""The search set (docs/sota_plan.md, steps 1 and 4): my own judgement of what search should find for the queries
Claude really ran, so a change to search can be shown to help or hurt.

`pwi eval search` takes real queries from the log of searches (their words, project and kinds, as logged), runs
each now, and shows me the top results one query at a time. I say which results are what the search was for.
What Claude opened next isn't used: it rarely opens anything, since the end-of-day run searches mostly to see
whether a claim is already saved.

`pwi eval search --report` runs every judged query again and scores the ranking against my judgement: how many of
the results I marked come back in the top ten (recall), how high the first one is (MRR), and nDCG@10. Results in
the top ten that I never judged are counted, so I know when a changed ranking needs more labels before its score
means anything. A judged result that was deleted since no longer counts.

The labels file holds the queries' words (already redacted in the log) and result ids, never a result's text. It
sits in the evaluation folder, owner-only, and goes with `pwi searches clear`.
"""

import json
import math

import evaluation
import reads
import store
from search_log import result_key

TOP = 10
# Searches for an app's name or for idle time ask search for what get_day and get_week answer: not worth judging.
NOT_QUERIES = {"idle", "app idle", "active idle", "active", "mozilla firefox", "firefox", "chromium", "claude", "chat",
               "ferdium", "code", "terminal"}


def labels_path():
    return evaluation.folder() / "search_labels.jsonl"


def key(query, project, kinds):
    return json.dumps([query, project, sorted(kinds or [])], ensure_ascii=False)


def load():
    """{key: {query, project, kinds, relevant: [[type, id]], judged: [[type, id]]}}: my latest judgement of each."""
    found = {}
    try:
        for line in labels_path().read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            found[key(entry["query"], entry.get("project"), entry.get("kinds"))] = entry
    except (OSError, ValueError, KeyError):
        pass
    return found


def save(entry):
    path = labels_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({**entry, "at": store.now()}, ensure_ascii=False) + "\n")
    path.chmod(0o600)


def clear():
    """Removes my judgements: they hold the queries' words. Returns how many there were."""
    count = len(load())
    labels_path().unlink(missing_ok=True)
    return count


def to_judge(db, limit):
    """Real queries I haven't judged, the most recent first, each once: [{query, project, kinds}]."""
    done, seen, picked = load(), set(), []
    for r in db.execute("SELECT query, project_id, kinds FROM search_log ORDER BY id DESC"):
        kinds = json.loads(r["kinds"] or "[]")
        k = key(r["query"], r["project_id"], kinds)
        plain = " ".join(r["query"].lower().replace(".", " ").split())
        if k in seen or k in done or plain in NOT_QUERIES or "[REDACTED]" in r["query"]:
            continue
        seen.add(k)
        picked.append({"query": r["query"], "project": r["project_id"], "kinds": kinds})
        if len(picked) == limit:
            break
    return picked


def run(db, entry, limit=TOP):
    """The query as search answers it now: its results, in order."""
    args = {"query": entry["query"], "limit": limit, **({"project": entry["project"]} if entry.get("project") else {}),
            **({"kinds": entry["kinds"]} if entry.get("kinds") else {})}
    return reads.search(db, args).get("results") or []


def describe(item):
    """One result on one line, as I need it to judge: what it is, when, and its words."""
    what = {"event": item.get("type", "event"), "claim": f"claim ({item.get('label', '')}, {item.get('type', '')})",
            "wiki": "wiki", "artifact": item.get("kind") or "online item"}[item["item_type"]]
    words = item.get("text") or item.get("title") or item.get("summary") or ""
    if item["item_type"] == "wiki":
        words = f"{item.get('title', '')}" + (f" · {item.get('heading') or item.get('section')}" if item.get("section") else "")
    snippet = (item.get("snippet") or "").replace("«", "").replace("»", "")
    tail = f"  [{snippet[:110]}]" if snippet and snippet.strip("… ") not in words else ""
    day = item.get("local_day") or ""
    return f"{what:<28.28} {day:<10} {(item.get('project') or ''):<14.14} {' '.join(str(words).split())[:120]}{tail}"


def exists(db, kind, item_id):
    if kind == "event":
        return db.execute("SELECT 1 FROM events_for_claude WHERE id = ?", (item_id,)).fetchone() is not None
    if kind == "claim":
        return db.execute("SELECT 1 FROM claims_for_claude WHERE id = ?", (item_id,)).fetchone() is not None
    if kind == "artifact":
        return db.execute("SELECT 1 FROM artifacts WHERE id = ?", (item_id,)).fetchone() is not None
    return db.execute("SELECT 1 FROM wiki_pages WHERE id = ?", (item_id.split("#")[0],)).fetchone() is not None


def score(db, entry):
    """One judged query against search as it is now: {relevant, found, recall, mrr, ndcg, unjudged}; None when
    none of the results I marked still exists."""
    relevant = {tuple(r) for r in entry["relevant"] if exists(db, *r)}
    judged = {tuple(r) for r in entry["judged"]}
    if not relevant:
        return None
    results = [result_key(item) for item in run(db, entry)]
    hits = [n for n, r in enumerate(results, 1) if r in relevant]
    ideal = sum(1 / math.log2(n + 1) for n in range(1, min(len(relevant), TOP) + 1))
    return {"relevant": len(relevant), "found": len(hits), "recall": len(hits) / len(relevant),
            "mrr": 1 / hits[0] if hits else 0.0, "ndcg": sum(1 / math.log2(n + 1) for n in hits) / ideal,
            "unjudged": sum(1 for r in results if r not in judged)}


def report(db):
    """Every judged query scored, and the means: {queries, nothing_relevant, gone, rows, recall, mrr, ndcg, unjudged}."""
    rows, nothing, gone = [], 0, 0
    for entry in load().values():
        if not entry["relevant"]:
            nothing += 1  # I said nothing shown was what the search was for: it tells me search missed, not how to score it
            continue
        scored = score(db, entry)
        if scored is None:
            gone += 1
            continue
        rows.append({"query": entry["query"], "project": entry.get("project"), **scored})
    mean = lambda field: round(sum(r[field] for r in rows) / len(rows), 3) if rows else None  # noqa: E731
    return {"queries": len(rows), "nothing_relevant": nothing, "gone": gone, "rows": rows, "recall": mean("recall"),
            "mrr": mean("mrr"), "ndcg": mean("ndcg"), "unjudged": sum(r["unjudged"] for r in rows)}
