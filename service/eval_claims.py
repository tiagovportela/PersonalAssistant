"""Blind labels for claims (docs/sota_plan.md, step 1): I say whether each claim's evidence supports it,
without seeing Claude's label or my earlier answer, so a checker or grader can be measured against me.

`pwi eval claims` shows one claim at a time: its type, project, text, and its evidence as the layer holds it
(commit messages, session titles, the online item's title and link). I answer supported, partly, not supported or
can't tell. Claims are picked across types and statuses, oldest first within each, so a session of twenty covers
decisions, commitments, blockers and facts, confirmed and not.

The labels file holds claim ids, versions and my answers only, never a claim's text, in the evaluation folder,
owner-only. A label whose claim is deleted, or changed since, no longer counts.
"""

import json
import random
import time

import evaluation
import store

ANSWERS = {"s": "supported", "p": "partly", "n": "not_supported", "u": "cant_tell"}
TYPES = ("decision", "commitment", "blocker", "fact")


def labels_path():
    return evaluation.folder() / "claim_labels.jsonl"


def load():
    """{(claim_id, version): answer}, the latest answer for each."""
    found = {}
    try:
        for line in labels_path().read_text().splitlines():
            entry = json.loads(line)
            found[(entry["claim_id"], entry["version"])] = entry["answer"]
    except (OSError, ValueError, KeyError):
        pass
    return found


def save(claim_id, version, answer):
    path = labels_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps({"claim_id": claim_id, "version": version, "answer": answer, "at": store.now()}) + "\n")
    path.chmod(0o600)


def counted(db):
    """My labels whose claim still exists at the version I labelled, by answer."""
    current = {(r[0], r[1]) for r in db.execute("SELECT id, version FROM current_claims")}
    totals = {}
    for key, answer in load().items():
        if key in current:
            totals[answer] = totals.get(answer, 0) + 1
    return totals


def to_label(db, limit, seed=None):
    """Claims I haven't labelled at their current version, spread across type and status, older first."""
    done = set(load())
    groups = {}
    for c in db.execute("SELECT * FROM claims_for_claude WHERE type IN ('decision', 'commitment', 'blocker', 'fact')"
                        " AND status IN ('proposed', 'supported', 'disputed') ORDER BY first_proposed_at"):
        if (c["id"], c["version"]) not in done:
            groups.setdefault((c["type"], c["status"] == "supported"), []).append(c)
    rng = random.Random(seed if seed is not None else time.time())
    order = list(groups)
    rng.shuffle(order)
    picked = []
    while len(picked) < limit and any(groups.values()):
        for key in order:
            if groups[key] and len(picked) < limit:
                picked.append(groups[key].pop(0))
    return picked


def evidence_lines(db, claim):
    """The evidence as I'd read it: what each item says, never the claim's label or status."""
    lines = []
    for e in db.execute("SELECT ev.event_id, ev.artifact_id, ev.expired_at, ev.quote, a.title AS a_title, a.url, a.kind AS a_kind,"
                        " e.type, e.title, e.payload, e.local_day FROM claim_evidence ce JOIN evidence ev ON ev.id = ce.evidence_id"
                        " LEFT JOIN artifacts a ON a.id = ev.artifact_id LEFT JOIN events_for_claude e ON e.id = ev.event_id"
                        " WHERE ce.claim_id = ? AND ce.version = ?", (claim["id"], claim["version"])):
        if e["type"]:
            body = ""
            if e["type"].startswith("git."):
                body = (json.loads(e["payload"] or "{}").get("body") or "").strip()
            lines.append(f"{e['local_day']}  {e['type']}: {e['title'] or ''}" + (f"\n      {body[:400]}" if body else ""))
        elif e["artifact_id"]:
            lines.append(f"{e['a_kind'] or 'online'}: {e['a_title'] or e['artifact_id']}" + (f"  {e['url']}" if e["url"] else "")
                         + (f"\n      “{e['quote']}”" if e["quote"] else ""))
        elif e["expired_at"]:
            lines.append(f"(evidence expired on {e['expired_at'][:10]})")
    return lines or ["(no evidence the layer can show)"]


def show(db, claim):
    head = f"{claim['type']} · {claim['project_id'] or 'no project'}" + (f" · about {claim['about_day']}" if claim["about_day"] else "")
    extra = ", ".join(f"{k} {claim[k]}" for k in ("owner", "counterparty", "due_at") if claim[k])
    return "\n".join([head, "", f"  {claim['text']}", *([f"  ({extra})"] if extra else []), "", "Evidence:",
                      *(f"  - {line}" for line in evidence_lines(db, claim))])
