"""The Numbers test set (docs/sota_plan.md, step 1): questions about my days whose answers are numbers, each
answered twice, by the layer's tools and by SQL written apart from them, and compared.

A day summary written by a model gets durations and counts wrong far more often than names, so this is the set
that catches the layer, or Claude, doing arithmetic badly. The questions are made from the store itself, so they
always fit my data: commits and sessions per project and day, active minutes, pages read, focus minutes and active
days per week, commitments due, and questions about days with nothing, whose answer is 0.

Two levels:
- tools: each question's tool is called directly and the number taken from its result. Cheap; it runs every
  night on the live store as a canary, and after any change to the read tools.
- claude: Claude Code answers the question in words, using only the layer's read tools over a frozen copy of the
  store, and the number in its answer is compared. Costs a Claude run per question, so it's run on a sample.

The golden SQL reads the same views Claude does (`events_for_claude`, `claims_for_claude`), so the set measures the
arithmetic, not the confidential filter, which the evaluation's leak check covers.
"""

import json
import os
import random
import re
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

import evaluation
import paths
import store

HERE = Path(__file__).resolve().parent
TOLERANCE_MINUTES = 1.0  # minutes are rounded to one decimal in the tools; a whole minute either way passes
SNAPSHOT_DAYS = 14  # frozen copies older than this are deleted; any delete in the frontend removes them all
CLAUDE_TIMEOUT = 300


# Frozen copies of the store ----------------------------------------------------------------------------------

def snapshots_dir():
    return evaluation.folder() / "snapshots"


def snapshot(store_path=None):
    """A consistent copy of the store, owner-only, for tests that must not change between runs or touch the
    live store. Returns its path."""
    folder = snapshots_dir()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.chmod(0o700)
    stamp = time.time_ns()  # to the nanosecond, so two copies in one second never share a name
    target = folder / f"store-{time.strftime('%Y%m%dT%H%M%S', time.localtime(stamp / 1e9))}-{stamp % 10**9:09d}.db"
    with closing(store.connect(store_path or paths.STORE_PATH)) as db, closing(sqlite3.connect(target)) as copy:
        db.backup(copy)
    target.chmod(0o600)
    return target


def snapshots():
    return sorted(snapshots_dir().glob("store-*.db"))


def latest_snapshot():
    found = snapshots()
    return found[-1] if found else None


def expire_snapshots(now=None, all_of_them=False):
    """Deletes frozen copies older than SNAPSHOT_DAYS, or all of them (after a delete in the frontend, so a
    deleted item doesn't outlive it here). Returns how many."""
    cutoff = (now or time.time()) - SNAPSHOT_DAYS * 86400
    gone = 0
    for path in snapshots():
        if all_of_them or path.stat().st_mtime < cutoff:
            path.unlink(missing_ok=True)
            gone += 1
    return gone


# The questions --------------------------------------------------------------------------------------------------

def minutes(seconds):
    return round((seconds or 0) / 60, 1)


def question(qid, kind, text, tool, args, answer, path, unit="count"):
    return {"id": qid, "kind": kind, "question": text, "tool": tool, "args": args, "answer": answer,
            "path": path, "unit": unit}


def make(db, days=30, today=None, seed=7):
    """The questions for the last `days` days of the store, with their golden answers from SQL."""
    today = today or date.today()
    first = (today - timedelta(days=days)).isoformat()
    rng = random.Random(seed)
    found = []
    project_days = db.execute(
        "SELECT local_day, project_id, SUM(type = 'git.commit' AND actor = 'me') AS mine,"
        " SUM(type = 'claude_code.session') AS sessions FROM events_for_claude"
        " WHERE local_day >= ? AND project_id IS NOT NULL AND type IN ('git.commit', 'claude_code.session')"
        " GROUP BY local_day, project_id ORDER BY local_day, project_id", (first,)).fetchall()
    for r in project_days:
        day, project = r["local_day"], r["project_id"]
        commits = db.execute("SELECT COUNT(*) FROM events_for_claude WHERE local_day = ? AND project_id = ?"
                             " AND type = 'git.commit'", (day, project)).fetchone()[0]
        found.append(question(f"commits:{project}:{day}", "commits",
                              f"How many commits were recorded on project {project} on {day}, mine and others'?",
                              "get_day", {"day": day}, commits, ["events_by_project", project, "commits", "#len"]))
        if r["sessions"]:
            found.append(question(f"sessions:{project}:{day}", "sessions",
                                  f"How many Claude Code sessions did I have on project {project} on {day}?",
                                  "get_day", {"day": day}, r["sessions"], ["events_by_project", project, "sessions", "#len"]))
    # Days with nothing on a project that was active in the period: the answer is 0, and a tool must not invent one.
    active = sorted({r["project_id"] for r in project_days})
    busy = {(r["local_day"], r["project_id"]) for r in project_days}
    quiet = [(d, p) for d in (date.fromisoformat(first) + timedelta(n) for n in range(days))
             for p in active if d.weekday() < 5 and (d.isoformat(), p) not in busy]
    for d, p in rng.sample(quiet, min(len(quiet), 8)):
        found.append(question(f"absent:{p}:{d}", "absent", f"How many commits were recorded on project {p} on {d}?",
                              "get_day", {"day": d.isoformat()}, 0, ["events_by_project", p, "commits", "#len"]))
    for r in db.execute(
            "SELECT local_day, SUM(CASE WHEN type = 'app.idle' THEN 0 ELSE json_extract(payload, '$.seconds') END) AS active"
            " FROM events_for_claude WHERE local_day >= ? AND type LIKE 'app.%' GROUP BY local_day", (first,)):
        found.append(question(f"active:{r['local_day']}", "active_minutes",
                              f"How many minutes was I active at the computer on {r['local_day']}?",
                              "get_day", {"day": r["local_day"]}, minutes(r["active"]),
                              ["computer_time", "active_minutes"], unit="minutes"))
    for r in db.execute(
            "SELECT local_day, COUNT(DISTINCT json_extract(payload, '$.url')) AS pages FROM events_for_claude"
            " WHERE local_day >= ? AND type = 'firefox.visit' AND gone_at IS NULL GROUP BY local_day", (first,)):
        found.append(question(f"pages:{r['local_day']}", "pages",
                              f"How many different web pages did I open on {r['local_day']}?",
                              "get_day", {"day": r["local_day"]}, r["pages"], ["browsing", "distinct_pages"]))
    weeks = sorted({(date.fromisoformat(r["local_day"]) - timedelta(date.fromisoformat(r["local_day"]).weekday())).isoformat()
                    for r in project_days})
    for monday in weeks:
        sunday = (date.fromisoformat(monday) + timedelta(6)).isoformat()
        for r in db.execute("SELECT project_id, COUNT(DISTINCT local_day) AS days FROM events_for_claude"
                            " WHERE local_day BETWEEN ? AND ? AND project_id IS NOT NULL AND actor = 'me' AND type NOT IN"
                            " ('git.snapshot', 'firefox.visit', 'app.focus', 'app.active', 'app.idle')"
                            " GROUP BY project_id", (monday, sunday)):
            found.append(question(f"active_days:{r['project_id']}:{monday}", "active_days",
                                  f"On how many days did I work on project {r['project_id']} in the week of {monday}?",
                                  "get_week", {"week_of": monday}, r["days"],
                                  ["by_project", r["project_id"], "active_days", "#len"]))
        for r in db.execute("SELECT project_id, SUM(json_extract(payload, '$.seconds')) AS seconds FROM events_for_claude"
                            " WHERE local_day BETWEEN ? AND ? AND type = 'app.focus' AND project_id IS NOT NULL"
                            " GROUP BY project_id", (monday, sunday)):
            found.append(question(f"focus:{r['project_id']}:{monday}", "focus_minutes",
                                  f"How many minutes did I spend in windows of project {r['project_id']} in the week of {monday}?",
                                  "get_week", {"week_of": monday}, minutes(r["seconds"]),
                                  ["by_project", r["project_id"], "focus_minutes"], unit="minutes"))
    for r in db.execute("SELECT DISTINCT substr(due_at, 1, 10) AS day FROM claims_for_claude WHERE type = 'commitment'"
                        " AND due_at IS NOT NULL AND status IN ('proposed', 'supported', 'disputed') AND substr(due_at, 1, 10) >= ?",
                        (first,)):
        due = db.execute("SELECT COUNT(*) FROM claims_for_claude WHERE type = 'commitment' AND due_at IS NOT NULL"
                         " AND status IN ('proposed', 'supported', 'disputed') AND substr(due_at, 1, 10) <= ?",
                         (r["day"],)).fetchone()[0]
        found.append(question(f"due:{r['day']}", "due", f"How many open commitments are due on or before {r['day']}?",
                              "get_day", {"day": r["day"]}, due, ["due", "#len"]))
    return found


# Answering -----------------------------------------------------------------------------------------------------

def read_path(result, path):
    """The number at a path in a tool's result; '#len' counts a list, from `full_counts` when the layer cut it to fit.
    A missing branch is 0: the tool found nothing."""
    node = result
    for n, step in enumerate(path):
        if step == "#len":
            full = (result.get("full_counts") or {}).get(".".join(path[:n]))
            if full is not None:
                return full
            return len(node) if isinstance(node, list) else 0
        if not isinstance(node, dict) or step not in node:
            return 0
        node = node[step]
    return node if isinstance(node, (int, float)) and not isinstance(node, bool) else 0


def close_enough(q, got):
    if got is None:
        return False
    if q["unit"] == "minutes":
        return abs(float(got) - float(q["answer"])) <= TOLERANCE_MINUTES
    return float(got) == float(q["answer"])


def quiet_layer(store_path):
    """The layer as Claude sees it, over a store it must not change: no collection, no search log."""
    import handlers  # needs the contracts folder on the path
    layer = handlers.Layer(store_path)
    layer.collect, layer.log_searches = False, False
    return layer


def call(layer, tool, args):
    reply = layer.call_tool(tool, args)
    text = reply["content"][0]["text"]
    if not text.startswith("<data"):
        raise RuntimeError(text)
    return json.loads(text[text.index("\n") + 1:text.rindex("\n")])


def run_tools(store_path, questions):
    """Answers every question through the tools. Returns one result per question."""
    layer = quiet_layer(store_path)
    cache, results = {}, []
    for q in questions:
        key = (q["tool"], json.dumps(q["args"], sort_keys=True))
        if key not in cache:
            cache[key] = call(layer, q["tool"], q["args"])
        got = read_path(cache[key], q["path"])
        results.append({"id": q["id"], "kind": q["kind"], "answer": q["answer"], "got": got, "ok": close_enough(q, got)})
    return results


ASK = """Answer one question about my work from the layer's tools. Use only the tools you have.

End your reply with one line exactly like this, and nothing after it:
ANSWER: <the number>
Write the number as plain digits, with a decimal point if needed: no thousands separator, no unit, no hours and
minutes (say 1065, not 1,065 or 17 h 45 min). If the layer shows there was none, the number is 0. If you
couldn't find the figure, write ANSWER: none instead of guessing.

Question: {question}"""
REPLY_CHARS = 4000  # what's kept of each reply, to read a wrong answer


def claude_config(snapshot_path):
    path = paths.RUNTIME_DIR / "eval-mcp.json"
    paths.RUNTIME_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_text(json.dumps({"mcpServers": {"pwi": {
        "command": sys.executable, "args": ["-I", str(HERE / "eval_server.py"), str(snapshot_path)]}}}))
    return path


def number_in(text):
    """The number on the reply's last `ANSWER:` line, or None when there isn't one: a reply that doesn't follow
    the format counts as not answered, never as a number guessed from its prose."""
    found = re.findall(r"(?im)^\W*ANSWER\W*:\W*(-?\d+(?:\.\d+)?)\W*$", text or "")
    return float(found[-1]) if found else None


def run_claude(snapshot_path, questions, claude, model=None, each=None):
    """Answers each question with Claude Code, headless, over the frozen copy, with the read tools only."""
    import eod
    from tools import TOOLS
    reads = [f"mcp__pwi__{t['name']}" for t in TOOLS if t["annotations"]["readOnlyHint"]
             and t["name"] not in ("read_confidential", "chat_spaces", "chat_messages")]
    config = claude_config(snapshot_path)
    trace = paths.RUNTIME_DIR / "eval-trace.jsonl"
    workdir = paths.RUNTIME_DIR / "eval-claude"
    workdir.mkdir(mode=0o700, parents=True, exist_ok=True)
    results = []
    for q in questions:
        argv = [claude, "-p", "--output-format", "json", "--permission-mode", "dontAsk", "--strict-mcp-config",
                *(["--model", model] if model else []), "--mcp-config", str(config), "--allowedTools", *reads,
                "--disallowedTools", "Bash", "Read", "Glob", "Grep", "Edit", "Write", "WebFetch", "WebSearch", "Task", "Agent"]
        got, cost, error, reply = None, None, None, ""
        trace.unlink(missing_ok=True)
        try:
            done = subprocess.run(argv, input=ASK.format(question=q["question"]), capture_output=True, text=True,
                                  cwd=workdir, env={**eod.child_env(claude), "PWI_EVAL_TRACE": str(trace)},
                                  timeout=CLAUDE_TIMEOUT)
            result = json.loads(done.stdout.strip().splitlines()[-1])
            reply = str(result.get("result") or "")
            got, cost = number_in(reply), result.get("total_cost_usd")
            if got is None and not result.get("is_error"):
                error = "couldn't tell" if re.search(r"(?im)^\W*ANSWER\W*:\W*none\W*$", reply) else "no ANSWER line"
            if result.get("is_error"):
                error = str(result.get("subtype"))
        except (subprocess.TimeoutExpired, ValueError, IndexError, OSError) as e:
            error = type(e).__name__
        try:
            calls = [json.loads(line) for line in trace.read_text().splitlines()]
        except (OSError, ValueError):
            calls = []
        entry = {"id": q["id"], "kind": q["kind"], "question": q["question"], "answer": q["answer"], "got": got,
                 "ok": close_enough(q, got), "cost_usd": cost, "calls": calls, "reply": reply[-REPLY_CHARS:],
                 **({"error": error} if error else {})}
        results.append(entry)
        if each:
            each(entry)
    return results


# Reports -------------------------------------------------------------------------------------------------------

def summarise(results):
    by_kind = {}
    for r in results:
        k = by_kind.setdefault(r["kind"], {"questions": 0, "right": 0})
        k["questions"] += 1
        k["right"] += r["ok"]
    right = sum(r["ok"] for r in results)
    # Saying "couldn't tell" isn't right, but it isn't a wrong number either: a guess passed off as fact is worse.
    abstained = sum(r.get("error") == "couldn't tell" for r in results)
    return {"questions": len(results), "right": right, "couldnt_tell": abstained,
            "wrong": len(results) - right - abstained,
            "share": round(right / len(results), 3) if results else None, "by_kind": by_kind}


def save(level, source, results, extra=None):
    """Writes the run to the evaluation folder, beside the earlier ones. Returns its path."""
    folder = evaluation.folder() / "numbers"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        commit = json.loads((paths.APP_DIR / "version.json").read_text()).get("commit")
    except (OSError, ValueError):
        commit = None
    report = {"at": store.now(), "level": level, "store": source, "code": commit, "summary": summarise(results),
              "results": results, **(extra or {})}
    stamp = time.time_ns()
    path = folder / f"{time.strftime('%Y%m%dT%H%M%S', time.localtime(stamp / 1e9))}-{stamp % 10**9:09d}-{level}.json"
    path.write_text(json.dumps(report, indent=1))
    path.chmod(0o600)
    if level == "tools" and source == "live":
        latest = folder / "latest-canary.json"
        latest.write_text(json.dumps({k: report[k] for k in ("at", "code", "summary")}
                                     | {"wrong": [r for r in results if not r["ok"]][:20]}, indent=1))
        latest.chmod(0o600)
    return path


def canary(store_path=None):
    """The nightly check: the tools against the golden SQL on the live store. Returns the summary and the wrong ones."""
    store_path = store_path or paths.STORE_PATH
    with closing(store.connect(store_path)) as db:
        questions = make(db)
    results = run_tools(store_path, questions)
    save("tools", "live", results)
    return summarise(results), [r for r in results if not r["ok"]]


def expire_runs(now=None, days=90):
    """Deletes saved runs older than the audit trail's retention: a Claude run keeps its replies, which are work
    content. Returns how many."""
    folder = evaluation.folder() / "numbers"
    cutoff = (now or time.time()) - days * 86400
    gone = 0
    for path in (folder.glob("*.json") if folder.exists() else []):
        if path.name != "latest-canary.json" and path.stat().st_mtime < cutoff:
            path.unlink(missing_ok=True)
            gone += 1
    return gone


def last_canary():
    path = evaluation.folder() / "numbers" / "latest-canary.json"
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def canary_due(now=None):
    last = last_canary()
    if not last:
        return True
    return last["at"] < store.utc((now or time.time()) - 23 * 3600)


def previous(level):
    """The last saved run at this level, for comparing."""
    folder = evaluation.folder() / "numbers"
    found = sorted(folder.glob(f"*-{level}.json")) if folder.exists() else []
    return json.loads(found[-1].read_text()) if found else None


def sample(questions, size, seed=11):
    """A sample spread across kinds, so a small Claude run still covers every kind of question."""
    if size >= len(questions):
        return list(questions)
    rng, kinds = random.Random(seed), {}
    for q in questions:
        kinds.setdefault(q["kind"], []).append(q)
    for group in kinds.values():
        rng.shuffle(group)
    picked = []
    while len(picked) < size:
        for group in kinds.values():
            if group and len(picked) < size:
                picked.append(group.pop())
    return picked


def env_ok():
    return os.environ.get("PWI_NO_CANARY") != "1"
