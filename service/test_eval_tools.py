"""Checks the evaluation's tools (docs/sota_plan.md, step 1): frozen copies of the store and when they go,
the Numbers set (its questions, the tools against the golden SQL, a tool that gets a number wrong, the Claude
level against a fake Claude Code over a frozen copy), and blind claim labels.

Run: python3 -I service/test_eval_tools.py
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-evaltools-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import admin  # noqa: E402
import eval_claims  # noqa: E402
import eval_numbers  # noqa: E402
import paths  # noqa: E402
import reads  # noqa: E402
import retention  # noqa: E402
import store  # noqa: E402

TODAY = date.today()
DAYS = [(TODAY - timedelta(days=n)) for n in (9, 8, 7, 3)]
NOW = store.now()


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def event(db, eid, kind, day, project, title="", payload=None, actor="me", seconds=None):
    at = f"{day}T10:00:00Z"
    p = payload or ({"seconds": seconds, "app": "code"} if seconds else {})
    db.execute(store.UPSERT_EVENT, {"id": eid, "source_id": 1, "type": kind, "actor": actor, "project_id": project,
                                    "occurred_at": at, "utc_offset_min": 0,
                                    "ended_at": f"{day}T10:30:00Z" if kind.startswith(("app.", "claude_code")) else None,
                                    "observed_at": NOW, "title": title, "payload": json.dumps(p),
                                    "payload_ref": None, "content_hash": eid})


FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys
args = sys.argv[1:]
prompt = sys.stdin.read()
config = json.load(open(args[args.index("--mcp-config") + 1]))["mcpServers"]["pwi"]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"argv": args, "prompt": prompt}) + "\n")
# Ask the frozen server like Claude would: tools/list, then the day's get_day.
server = subprocess.Popen([config["command"], *config["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def rpc(i, method, params):
    server.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params}) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline())
tools = [t["name"] for t in rpc(1, "tools/list", {})["result"]["tools"]]
write = rpc(2, "tools/call", {"name": "propose_claim", "arguments": {"type": "fact", "text": "x", "evidence": []}})
day = re.search(r"\d{4}-\d{2}-\d{2}", prompt).group()
project = re.search(r"project (\w+)", prompt).group(1)
text = rpc(3, "tools/call", {"name": "get_day", "arguments": {"day": day}})["result"]["content"][0]["text"]
data = json.loads(text[text.index("\n") + 1:text.rindex("\n")])
commits = len(data.get("events_by_project", {}).get(project, {}).get("commits", []))
server.stdin.close()
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"tools": tools, "write_refused": write["result"]["isError"]}) + "\n")
wrong = os.environ.get("FAKE_WRONG")
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "total_cost_usd": 0.01,
                  "result": f"I counted the commits.\n\nANSWER: {commits + (1 if wrong else 0)}"}))
'''


def main():
    store.create_or_check(paths.STORE_PATH)
    db = store.connect(paths.STORE_PATH)
    db.execute("INSERT INTO sources (id, kind, locator, name, added_at) VALUES (1, 'git_repo', '/r', 'r', ?)", (NOW,))
    for p in ("alpha", "beta"):
        db.execute("INSERT INTO projects (id, name, created_at) VALUES (?, ?, ?)", (p, p.title(), NOW))
    d1, d2, d3, d4 = (d.isoformat() for d in DAYS)
    for n in range(3):
        event(db, f"git:commit:a{n}", "git.commit", d1, "alpha", f"Alpha commit {n}")
    event(db, "git:commit:o1", "git.commit", d1, "alpha", "A colleague's commit", actor="ana@acme.com")
    event(db, "git:commit:b1", "git.commit", d2, "beta", "Beta commit")
    event(db, "git:commit:o2", "git.commit", d3, "beta", "A colleague's beta commit", actor="ana@acme.com")
    event(db, "claude_code:session:s1", "claude_code.session", d1, "alpha", "Planning")
    event(db, "claude_code:session:s2", "claude_code.session", d4, "alpha", "Fixing")
    event(db, "app:focus:1", "app.focus", d1, "alpha", "editor", seconds=1530)
    event(db, "app:focus:2", "app.focus", d1, None, "mail", seconds=600)
    event(db, "app:idle:1", "app.idle", d1, None, seconds=900)
    for n, url in enumerate(("https://a.example/1", "https://a.example/1", "https://b.example/2")):
        event(db, f"firefox:visit:{n}", "firefox.visit", d1, None, "Page", payload={"url": url, "site": url[8:17]})
    db.execute("INSERT INTO claims VALUES ('clm_c1', 'commitment', ?)", (NOW,))
    db.execute("INSERT INTO claim_versions (claim_id, version, status, text, project_id, due_at, owner, method, changed_by,"
               " created_at) VALUES ('clm_c1', 1, 'proposed', 'Send Ana the notes', 'alpha', ?, 'me', 'claude', 'claude', ?)",
               (d3, NOW))
    ev = db.execute("INSERT INTO evidence (event_id, created_at) VALUES ('git:commit:a0', ?)", (NOW,)).lastrowid
    db.execute("INSERT INTO claim_evidence VALUES ('clm_c1', 1, ?)", (ev,))
    for cid, kind, text, status in (("clm_d1", "decision", "Use SQLite for the store", "supported"),
                                    ("clm_f1", "fact", "The cache holds sessions", "proposed")):
        db.execute("INSERT INTO claims VALUES (?, ?, ?)", (cid, kind, NOW))
        db.execute("INSERT INTO claim_versions (claim_id, version, status, text, project_id, method, changed_by, created_at)"
                   " VALUES (?, 1, ?, ?, 'alpha', 'claude', ?, ?)", (cid, status, text, "me" if status == "supported" else "claude", NOW))
        ev = db.execute("INSERT INTO evidence (event_id, created_at) VALUES ('git:commit:a1', ?)", (NOW,)).lastrowid
        db.execute("INSERT INTO claim_evidence VALUES (?, 1, ?)", (cid, ev))

    # questions and golden answers
    questions = {q["id"]: q for q in eval_numbers.make(db, days=30)}
    check("commits per project and day count mine and others', from SQL",
          questions[f"commits:alpha:{d1}"]["answer"] == 4 and questions[f"commits:beta:{d2}"]["answer"] == 1)
    check("sessions, active minutes (idle left out), pages (each address once) and commitments due are asked",
          questions[f"sessions:alpha:{d1}"]["answer"] == 1 and questions[f"active:{d1}"]["answer"] == 35.5
          and questions[f"pages:{d1}"]["answer"] == 2 and questions[f"due:{d3}"]["answer"] == 1)
    monday = (DAYS[0] - timedelta(DAYS[0].weekday())).isoformat()
    check("weeks ask active days and focus minutes per project",
          questions[f"active_days:alpha:{monday}"]["answer"] >= 1 and questions[f"focus:alpha:{monday}"]["answer"] == 25.5)
    week_of_d3 = (DAYS[2] - timedelta(DAYS[2].weekday())).isoformat()
    beta_days = questions.get(f"active_days:beta:{week_of_d3}", {"answer": 0})["answer"]
    check("active days count only days with my own activity: a colleague's commit alone doesn't make one",
          beta_days == (1 if (DAYS[1] - timedelta(DAYS[1].weekday())).isoformat() == week_of_d3 else 0))
    absent = [q for q in questions.values() if q["kind"] == "absent"]
    check("days with nothing on an active project are asked too, and their answer is 0",
          absent and all(q["answer"] == 0 for q in absent))

    # the tools against the SQL
    results = eval_numbers.run_tools(paths.STORE_PATH, list(questions.values()))
    check("today's tools give every number the SQL gives", all(r["ok"] for r in results) or print(
        [r for r in results if not r["ok"]]))
    check("checking doesn't log searches or collect into the store",
          db.execute("SELECT COUNT(*) FROM search_log").fetchone()[0] == 0
          and db.execute("SELECT COUNT(*) FROM collector_runs").fetchone()[0] == 0)
    real = reads.computer_time
    reads.computer_time = lambda *a: {**(real(*a) or {}), "active_minutes": 99.0}
    try:
        broken = eval_numbers.run_tools(paths.STORE_PATH, list(questions.values()))
    finally:
        reads.computer_time = real
    check("a tool that gets a number wrong is caught, and only that kind fails",
          {r["kind"] for r in broken if not r["ok"]} == {"active_minutes"})
    trimmed = {"events_by_project": {"alpha": {"commits": [1] * 17}}, "full_counts": {"events_by_project.alpha.commits": 42}}
    check("a count read from a list the layer cut to fit comes from its full count",
          eval_numbers.read_path(trimmed, ["events_by_project", "alpha", "commits", "#len"]) == 42
          and eval_numbers.read_path({"due": [1, 2]}, ["due", "#len"]) == 2)
    summary, wrong = eval_numbers.canary(paths.STORE_PATH)
    last = eval_numbers.last_canary()
    check("the nightly canary saves its result, and says when it's due again",
          summary["right"] == summary["questions"] and wrong == [] and last["summary"] == summary
          and not eval_numbers.canary_due() and eval_numbers.canary_due(time.time() + 24 * 3600))
    picked = eval_numbers.sample(list(questions.values()), 5)
    check("a small sample for Claude still covers several kinds", len(picked) == 5 and len({q["kind"] for q in picked}) >= 4)

    # frozen copies
    copy = eval_numbers.snapshot()
    check("a frozen copy is owner-only, inside an owner-only folder, and holds the store",
          oct(copy.stat().st_mode)[-3:] == "600" and oct(copy.parent.stat().st_mode)[-3:] == "700"
          and store.connect(copy).execute("SELECT COUNT(*) FROM events").fetchone()[0]
          == db.execute("SELECT COUNT(*) FROM events").fetchone()[0])

    # the Claude level, against a fake Claude Code over the frozen copy
    claude = TMP / "claude"
    claude.write_text(FAKE_CLAUDE)
    claude.chmod(0o755)
    os.environ["FAKE_LOG"] = str(TMP / "fake.jsonl")
    ask = [questions[f"commits:alpha:{d1}"], questions[f"commits:beta:{d2}"]]
    answered = eval_numbers.run_claude(copy, ask, str(claude), model="claude-test")
    log = [json.loads(line) for line in (TMP / "fake.jsonl").read_text().splitlines()]
    argv = log[0]["argv"]
    check("Claude answers over the frozen copy, and its number is compared with the SQL",
          [r["ok"] for r in answered] == [True, True] and answered[0]["got"] == 4.0 and answered[0]["cost_usd"] == 0.01)
    check("it gets the read tools only, a pinned model, and no files, shell or web",
          "propose_claim" not in log[1]["tools"] and "get_day" in log[1]["tools"] and "read_confidential" not in log[1]["tools"]
          and log[1]["write_refused"] is True and argv[argv.index("--model") + 1] == "claude-test"
          and "--strict-mcp-config" in argv and "Bash" in argv[argv.index("--disallowedTools"):])
    check("each answer keeps Claude's reply and the tools it called, to trace a wrong one",
          answered[0]["calls"][-1] == {"tool": "get_day", "args": {"day": d1}} and "ANSWER: 4" in answered[0]["reply"])
    check("only an ANSWER line counts: prose numbers, separators and hours are never guessed from",
          eval_numbers.number_in("It was 17 h 45 min.\nANSWER: 1065") == 1065.0
          and eval_numbers.number_in("About 1,065 minutes, 17 h 45 min") is None
          and eval_numbers.number_in("ANSWER: 0\nwait, more\nANSWER: 4.3") == 4.3
          and eval_numbers.number_in("**ANSWER: 12**") == 12.0)
    check("couldn't tell is counted apart from a wrong number",
          eval_numbers.summarise([{"kind": "k", "ok": True}, {"kind": "k", "ok": False, "error": "couldn't tell"},
                                  {"kind": "k", "ok": False}]) | {"by_kind": None}
          == {"questions": 3, "right": 1, "couldnt_tell": 1, "wrong": 1, "share": 0.333, "by_kind": None})
    os.environ["FAKE_WRONG"] = "1"
    check("a wrong answer from Claude is counted wrong",
          [r["ok"] for r in eval_numbers.run_claude(copy, ask[:1], str(claude))] == [False])
    del os.environ["FAKE_WRONG"]
    check("the frozen copy is unchanged by the Claude runs",
          store.connect(copy).execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 3
          and store.connect(copy).execute("SELECT COUNT(*) FROM search_log").fetchone()[0] == 0)

    # blind labels
    picked = eval_claims.to_label(db, 10, seed=1)
    shown = eval_claims.show(db, picked[0])
    check("blind labelling shows each claim with its evidence, and never its label or status",
          len(picked) == 3 and "Evidence:" in shown and "Alpha commit" in shown
          and not any(w in shown.lower() for w in ("verified", "unconfirmed", "supported", "proposed")))
    eval_claims.save("clm_d1", 1, "supported")
    eval_claims.save("clm_f1", 1, "not_supported")
    check("a labelled claim isn't shown again, and the labels file holds ids and answers only",
          {c["id"] for c in eval_claims.to_label(db, 10)} == {"clm_c1"}
          and "SQLite" not in eval_claims.labels_path().read_text()
          and oct(eval_claims.labels_path().stat().st_mode)[-3:] == "600")
    db.execute("INSERT INTO claim_versions (claim_id, version, status, text, project_id, method, changed_by, created_at)"
               " VALUES ('clm_f1', 2, 'proposed', 'The cache holds sessions and tokens', 'alpha', 'claude', 'claude', ?)", (NOW,))
    check("a claim changed since I labelled it is asked again, and my old label no longer counts",
          "clm_f1" in {c["id"] for c in eval_claims.to_label(db, 10)} and eval_claims.counted(db) == {"supported": 1})

    # the CLI
    cli = [sys.executable, "-I", str(HERE / "cli.py")]
    ran = subprocess.run([*cli, "eval", "numbers"], capture_output=True, text=True, timeout=120)
    check("pwi eval numbers prints the tools' score by kind, and exits 0 when all match",
          ran.returncode == 0 and "numbers match the SQL" in ran.stdout and "active_minutes" in ran.stdout)
    labels = subprocess.run([*cli, "eval", "claims", "--count", "2"], input="s\nq\n", capture_output=True, text=True, timeout=60)
    check("pwi eval claims asks, saves my answer and stops on q",
          labels.returncode == 0 and "Saved 1" in labels.stdout and "Evidence:" in labels.stdout)

    # when copies go
    old = eval_numbers.snapshot()
    os.utime(old, (time.time() - 20 * 86400, time.time() - 20 * 86400))
    old_run = eval_numbers.save("claude", "test", answered)
    os.utime(old_run, (time.time() - 100 * 86400, time.time() - 100 * 86400))
    counts = retention.run(paths.STORE_PATH)
    check("retention deletes frozen copies older than 14 days, and keeps newer ones",
          counts["eval_snapshots"] == 1 and not old.exists() and copy.exists())
    check("saved runs, which keep Claude's replies, go after 90 days, and the newer ones stay",
          counts["eval_runs"] == 1 and not old_run.exists()
          and any((paths.DATA_DIR / "evaluation" / "numbers").glob("*-tools.json")))
    admin.delete(db, [{"type": "event", "id": "git:commit:b1"}], {})
    check("a delete in the frontend removes every frozen copy, so nothing deleted outlives it there",
          eval_numbers.snapshots() == [])


if __name__ == "__main__":
    main()
