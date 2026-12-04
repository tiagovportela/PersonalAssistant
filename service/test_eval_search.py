"""Checks the search set (docs/sota_plan.md, steps 1 and 4): real queries from the log, my judgement of their
results, and search scored against it.

Run: python3 -I service/test_eval_search.py
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-eval-search-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import admin  # noqa: E402
import eval_search  # noqa: E402
import handlers  # noqa: E402
import paths  # noqa: E402
import store  # noqa: E402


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
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('lab', 'Lab', ?)", (now,))
    titles = {"k1": "STT-3588 fix the QC water step", "k2": "STT-3588 follow-up: rename the step", "k3": "Add the backup server job",
              "k4": "Tidy the admin config", "k5": "Admin config: read the ADR settings", "k6": "Unrelated cleanup of water tests"}
    for sha, title in titles.items():
        db.execute(store.UPSERT_EVENT, {
            "id": f"git:commit:{sha}", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "lab",
            "occurred_at": now, "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": title,
            "payload": json.dumps({"body": "", "files": []}), "payload_ref": None, "content_hash": sha})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False
    for args in ({"query": "STT-3588", "project": "lab"}, {"query": "Mozilla Firefox", "kinds": ["app_usage"]}, {"query": "idle"},
                 {"query": "backup server"}, {"query": "STT-3588", "project": "lab"}, {"query": "Admin config ADR configuration"},
                 {"query": "token=abcdefghijklmnop123456 export"}, {"query": "nothing like this anywhere"}):
        layer.call_tool("search", args)

    waiting = eval_search.to_judge(db, 10)
    check("the queries to judge are the real ones, each once, the most recent first",
          [(q["query"], q["project"]) for q in waiting] == [("nothing like this anywhere", None), ("Admin config ADR configuration", None),
                                                           ("STT-3588", "lab"), ("backup server", None)])
    check("searches for an app's name or idle time, and ones whose words were redacted, aren't asked about",
          not any(q["query"] in ("Mozilla Firefox", "idle") or "REDACTED" in q["query"] for q in waiting))
    stt = next(q for q in waiting if q["query"] == "STT-3588")
    shown = eval_search.run(db, stt)
    check("a query is run as it was logged, project included, and each result is described on one line",
          [r["id"] for r in shown[:2]] == ["git:commit:k1", "git:commit:k2"]
          and "STT-3588 fix the QC water step" in eval_search.describe(shown[0]) and "\n" not in eval_search.describe(shown[0]))

    # My judgements
    keys = lambda results: [list(eval_search.result_key(r)) for r in results]  # noqa: E731
    eval_search.save({"query": "STT-3588", "project": "lab", "kinds": [], "relevant": keys(shown)[:2], "judged": keys(shown)})
    admin_results = eval_search.run(db, {"query": "Admin config ADR configuration"})
    wanted = [k for k in keys(admin_results) if k[1] == "git:commit:k5"]
    eval_search.save({"query": "Admin config ADR configuration", "project": None, "kinds": [], "relevant": wanted,
                      "judged": keys(admin_results)})
    eval_search.save({"query": "nothing like this anywhere", "project": None, "kinds": [], "relevant": [], "judged": []})
    path = eval_search.labels_path()
    check("judgements are kept owner-only, as queries and result ids, never a result's text",
          oct(path.stat().st_mode & 0o777) == "0o600" and "fix the QC water step" not in path.read_text()
          and "git:commit:k1" in path.read_text())
    check("a judged query isn't asked again", [q["query"] for q in eval_search.to_judge(db, 10)] == ["backup server"])

    r = eval_search.report(db)
    by_query = {row["query"]: row for row in r["rows"]}
    check("the report scores each judged query: both marked results at the top is a perfect score",
          by_query["STT-3588"]["recall"] == 1.0 and by_query["STT-3588"]["mrr"] == 1.0 and abs(by_query["STT-3588"]["ndcg"] - 1.0) < 1e-9)
    rank = keys(admin_results).index(wanted[0]) + 1
    check("a marked result lower down scores by its position",
          by_query["Admin config ADR configuration"]["mrr"] == 1 / rank and by_query["Admin config ADR configuration"]["recall"] == 1.0)
    check("a query where I marked nothing is counted apart, not scored",
          r["queries"] == 2 and r["nothing_relevant"] == 1 and r["unjudged"] == 0 and 0 < r["ndcg"] <= 1)

    db.execute(store.UPSERT_EVENT, {
        "id": "git:commit:k9", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "lab", "occurred_at": now,
        "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": "STT-3588 STT-3588 STT-3588 changelog",
        "payload": json.dumps({"body": "", "files": []}), "payload_ref": None, "content_hash": "k9"})
    after = {row["query"]: row for row in eval_search.report(db)["rows"]}["STT-3588"]
    check("a result that appeared since I judged is counted as unjudged, and pushes the score down if it ranks above mine",
          after["unjudged"] == 1 and after["ndcg"] < 1.0 and after["recall"] == 1.0)
    admin.delete(db, [{"type": "event", "id": "git:commit:k1"}, {"type": "event", "id": "git:commit:k2"}], {})
    gone = eval_search.report(db)
    check("a query whose marked results were all deleted is left out, and said so",
          gone["gone"] == 1 and [row["query"] for row in gone["rows"]] == ["Admin config ADR configuration"])
    db.close()

    # The command, as I'd use it
    cli = [sys.executable, "-I", str(HERE / "cli.py")]
    asked = subprocess.run([*cli, "eval", "search", "5"], input="x\n1\n", capture_output=True, text=True)
    check("pwi eval search shows a real query with its numbered results, refuses nonsense, and saves my answer",
          "backup server" in asked.stdout and "Add the backup server job" in asked.stdout and "Saved 1." in asked.stdout
          and any(e["query"] == "backup server" and e["relevant"] == [["event", "git:commit:k3"]] for e in eval_search.load().values()))
    totals = subprocess.run([*cli, "eval", "search", "0"], capture_output=True, text=True).stdout
    check("pwi eval search 0 says how many are judged", "4 queries judged, 3 with at least one result marked" in totals)
    shown_report = subprocess.run([*cli, "eval", "search", "--report", "--show"], capture_output=True, text=True).stdout
    check("pwi eval search --report prints recall, MRR and nDCG, and each query",
          "recall" in shown_report and "nDCG@10" in shown_report and "backup server" in shown_report)
    cleared = subprocess.run([*cli, "searches", "clear"], capture_output=True, text=True).stdout
    check("pwi searches clear removes the judgements with the log, since they hold the queries' words",
          "4 judged queries" in cleared and not eval_search.labels_path().exists())
    print("\nAll search set checks passed.")


if __name__ == "__main__":
    main()
