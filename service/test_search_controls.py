"""Checks the controls search gives Claude (docs/sota_plan.md, steps 4.2 and 4.3): exact terms kept whole, ids to
leave out, more text around a hit, replaced claims only on request, and the same thing shown once.

Run: python3 -I service/test_search_controls.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-search-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import handlers  # noqa: E402
import paths  # noqa: E402
import reads  # noqa: E402
import store  # noqa: E402

LONG = ("We looked at three ways to queue the retries. The first kept them in memory and lost them on a restart. The "
        "second wrote each retry to the store before sending, which survived a crash but doubled the writes. The third "
        "batched them every minute, and that is the one we kept because the finance export only runs hourly anyway.")


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def main():
    paths.DATA_DIR.mkdir(parents=True)
    store.create_or_check(paths.STORE_PATH)
    db = store.connect(paths.STORE_PATH)
    now = store.now()
    db.execute("INSERT INTO sources (id, kind, locator, name, added_at) VALUES (1, 'git_repo', '/r', 'r', ?)", (now,))
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('billing', 'Billing', ?)", (now,))
    commits = [("a1", "Fix collect_git.py for shallow clones", "", ["service/collect_git.py"]),
               ("a2", "Collect usage numbers in the git hook", "", ["hooks/usage.py"]),
               ("a3", "Handle connection refused from the bank API", "The sandbox answers connection refused on Sundays.", []),
               ("a4", "The bank refused our connection limits", "", []),
               ("a5", "Add retry queue", LONG, []),
               ("a6", "Merge feature/retry-queue", "", []),
               ("a7", "Tidy the retry helpers", "", []),
               ("b1", "Bump the tax table", "", []), ("b2", "Bump the tax table", "", []), ("b3", "Bump the tax table", "", [])]
    for sha, title, body, files in commits:
        payload = json.dumps({"body": body, "files": files})
        db.execute(store.UPSERT_EVENT, {
            "id": f"git:commit:{sha}", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "billing",
            "occurred_at": now, "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": title,
            "payload": payload, "payload_ref": None, "content_hash": sha})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False
    layer.log_searches = False

    def call(name, args):
        text = layer.call_tool(name, args)["content"][0]["text"]
        return json.loads(text[text.index("\n") + 1:text.rindex("\n")]) if text.startswith("<data") else {"error": text}

    def ids(args):
        return [r["id"] for r in call("search", {"kinds": ["git"], **args})["results"]]

    # Exact terms
    q = reads.fts_query
    check("a file name is searched whole, and its two-letter ending isn't searched alone",
          '"collect git py"' in q("collect_git.py") and '"py"' not in q("collect_git.py").split(" OR ")
          and '"collect"*' in q("collect_git.py"))
    check("so is a branch or a path, and words in double quotes are an exact phrase",
          '"feature retry queue"' in q("feature/retry-queue") and q('"connection refused" bank').startswith('"connection refused"')
          and '"bank"*' in q('"connection refused" bank'))
    check("plain words still match loosely, by prefix and stem, accents ignored",
          q("Decisões") == '"decisoes"* OR "decis"*' and reads.fts_query("...") is None)
    check("the commit that names the file comes before one that only shares its words",
          ids({"query": "collect_git.py"})[:2] == ["git:commit:a1", "git:commit:a2"])
    check("a quoted error message finds the commit that has that phrase first, not one with the words apart",
          ids({"query": '"connection refused"'}) == ["git:commit:a3"]
          and set(ids({"query": "connection refused"})) >= {"git:commit:a3", "git:commit:a4"})
    check("a branch name finds its merge first", ids({"query": "feature/retry-queue"})[0] == "git:commit:a6")

    # Leaving out what Claude already has
    first = ids({"query": "retry", "limit": 2})
    rest = call("search", {"query": "retry", "kinds": ["git"], "limit": 2, "exclude": first})
    check("ids passed in exclude are left out, and the next matches come up in their place",
          len(first) == 2 and len(rest["results"]) == 1 and not {r["id"] for r in rest["results"]} & set(first)
          and rest["left_out"] == 2 and set(first) | {rest["results"][0]["id"]} == {"git:commit:a5", "git:commit:a6", "git:commit:a7"})
    check("leaving everything out says nothing matched, not that nothing exists",
          call("search", {"query": "retry", "kinds": ["git"], "exclude": ["git:commit:a5", "git:commit:a6", "git:commit:a7"]})["left_out"] == 3)

    # The text around a hit
    short = next(r for r in call("search", {"query": "batched", "kinds": ["git"]})["results"])["snippet"]
    wide = next(r for r in call("search", {"query": "batched", "kinds": ["git"], "context_words": 60})["results"])["snippet"]
    check("context_words shows more of the text around a match",
          len(wide) > 2 * len(short) and "finance export only runs hourly" in wide and "finance export" not in short)
    check("it's bounded", "context_words" in call("search", {"query": "batched", "context_words": 500}).get("error", ""))

    # The same thing once
    bumps = call("search", {"query": "bump tax table", "kinds": ["git"]})
    check("three commits with the same subject are one result, which names the others",
          len(bumps["results"]) == 1 and sorted([bumps["results"][0]["id"], *bumps["results"][0]["duplicates"]])
          == ["git:commit:b1", "git:commit:b2", "git:commit:b3"] and bumps["duplicates_folded"] == 2)

    # Replaced claims only on request
    def propose(text, sha, **extra):
        return call("propose_claim", {"type": "decision", "text": text, "project": "billing",
                                      "evidence": [{"event_id": f"git:commit:{sha}"}], **extra})["claim_id"]

    old = propose("Retries are kept in memory.", "a5", subject="billing", relation="retry storage")
    new = propose("Retries are batched every minute.", "a7", subject="billing", relation="retry storage")
    with db:
        import subjects
        subjects.answer(db, new, True)
    found = call("search", {"query": "retries", "kinds": ["claims"]})["results"]
    check("by default search returns the current value only, with a pointer to what it replaced",
          [r["id"] for r in found] == [new] and found[0]["replaces"] == [old])
    history = {r["id"]: r for r in call("search", {"query": "retries", "kinds": ["claims"], "include_replaced": True})["results"]}
    check("on request it also returns the replaced claim, labelled so, pointing at what replaced it",
          set(history) == {old, new} and history[old]["label"] == "replaced" and history[old]["replaced_by"] == [new]
          and history[new]["label"] == "unconfirmed")
    layer.call_tool("set_claim_status", {"claim_id": new, "status": "retracted"})
    check("a retracted claim is never returned, even with replaced ones asked for",
          new not in [r["id"] for r in call("search", {"query": "retries", "kinds": ["claims"], "include_replaced": True})["results"]])
    check("every result has an id to pass back",
          all("id" in r for r in call("search", {"query": "retry tax bank collect"})["results"]))
    print("\nAll search control checks passed.")


if __name__ == "__main__":
    main()
