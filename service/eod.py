"""The end-of-day agent's runner: `pwi eod ...`, and the systemd timers that start it.

At the time I chose, on workdays, a timer runs `pwi eod run`. The layer collects, then starts Claude
Code headless (`claude -p`) in the notes folder of my Obsidian vault, with the agent's instructions
(contracts/agent/end_of_day.md). Claude reads my day through the layer and the connectors I allow,
saves claims and session notes, and writes the day's notes. Then the layer posts the claims to my
direct message with its Chat app (review.py). When I've answered them all, the service starts
`pwi eod finish`, which has Claude rewrite the day's notes with my answers; a morning timer catches
answers that came late.

Claude gets an exact list of tools, worked out from the tools Claude Code reports at each run:
- the layer's tools, except the three that need my approval;
- the connectors' tools whose names say they only read (search, get, list, read, fetch...), and
  none whose names say they change something (create, update, send, delete, share...);
- Edit (which also covers Write) only inside the notes folder. Reading needs no rule: it's allowed
  in the working directory, the notes folder, and nowhere else.
Everything else is denied: the run is in dontAsk mode, so nothing waits for an approval that nobody
is there to give. Claude Code runs signed in to my claude.ai account (the company Team account),
so it has the connectors I set up there; an API key in the environment is removed for the run,
since Claude Code doesn't load connectors with one.
"""

import hashlib
import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path

import chat_app
import collect
import definitions
import notes_check
import paths
import review
import run_contract
import store
from tool_rules import FILE_EDITS, classify, is_connector, reads_only, words  # noqa: F401  (used by tests and check)

HERE = Path(__file__).resolve().parent
AGENT = HERE.parent / "contracts" / "agent"
COMMON = HERE.parent / "contracts" / "instructions" / "common.md"
UNIT_DIR = paths.CONFIG_HOME / "systemd" / "user"
UNITS = ("pwi-eod.service", "pwi-eod.timer", "pwi-eod-finish.service", "pwi-eod-finish.timer", "pwi-wiki.service")
TIMERS = ("pwi-eod.timer", "pwi-eod-finish.timer")
RUN_TIMEOUT = 50 * 60  # seconds Claude may take for the day
FINISH_TIMEOUT = 15 * 60
WIKI_TIMEOUT = 90 * 60  # the wiki's compile run: up to five pages, 15 minutes each
CHECK_TIMEOUT = 120
MAX_DAYS_BACK = 90  # the layer's retention for events: an older day has nothing to read
DAYS = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}



class EodError(Exception):
    """Something to tell me in plain words: not set up, Claude Code missing, a run that failed.
    A run that failed also says how it ended, and carries Claude Code's result when there was one."""
    ended = None
    result = None


# Settings -------------------------------------------------------------------------------

def settings(db):
    return {"vault": store.setting(db, "eod.vault"), "folder": store.setting(db, "eod.folder", "Work"),
            "at": store.setting(db, "eod.at", "19:30"), "days": store.setting(db, "eod.days", "Mon..Fri"),
            "claude": store.setting(db, "eod.claude"), "model": store.setting(db, "eod.model"),
            "overrides": json.loads(store.setting(db, "eod.overrides", '{"allow": [], "block": []}')),
            # The connector tools I accepted; None until I fix the list with pwi eod check --accept.
            "accepted": json.loads(store.setting(db, "eod.accepted", "null")),
            "budgets": run_contract.budgets(db)}


def settings_or_none():
    """The agent's settings, or None if the store can't be opened (the evaluation works without them)."""
    try:
        with closing(store.connect(paths.STORE_PATH)) as db:
            return settings(db)
    except Exception:  # noqa: BLE001
        return None


def weekdays(spec):
    """The weekday numbers in a systemd weekday spec such as Mon..Fri or Mon,Wed,Fri."""
    found = set()
    for part in spec.split(","):
        ends = [p.strip()[:3].title() for p in part.split("..")]
        if not all(e in DAYS for e in ends) or len(ends) > 2:
            raise EodError(f"'{spec}' isn't a list of days, e.g. Mon..Fri or Mon,Wed,Fri.")
        first, last = DAYS[ends[0]], DAYS[ends[-1]]
        found |= set(range(first, last + 1)) if first <= last else set(range(first, 7)) | set(range(0, last + 1))
    return found


def notes_dir(s):
    if not s["vault"]:
        raise EodError("The agent isn't set up yet. Run: pwi eod setup --vault PATH_TO_YOUR_VAULT")
    return Path(s["vault"]) / s["folder"]


def find_claude(given=None):
    found = given or shutil.which("claude") or next(
        (str(p) for p in (Path.home() / ".local/bin/claude", Path.home() / ".claude/local/claude") if p.exists()), None)
    if not found or not Path(found).exists():
        raise EodError("Claude Code isn't installed, or isn't on PATH. Install it, sign in once with `claude` "
                       "(your claude.ai Team account), then run this again.")
    return str(Path(found).absolute())  # not resolved: an npm install's link sits next to the node it needs


def setup(db, vault, folder="Work", at="19:30", days="Mon..Fri", claude=None, systemd=True, model=None):
    vault = Path(vault).expanduser().resolve()
    if not vault.is_dir():
        raise EodError(f"{vault} isn't a folder.")
    folder = folder.strip().strip("/")
    if not folder or folder.startswith(".") or ".." in Path(folder).parts:
        raise EodError("The notes folder is a folder inside the vault, e.g. Work.")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", at):
        raise EodError("The time is HH:MM, e.g. 19:30.")
    weekdays(days)
    claude = find_claude(claude)
    (vault / folder).mkdir(parents=True, exist_ok=True)
    for key, value in (("eod.vault", str(vault)), ("eod.folder", folder), ("eod.at", at), ("eod.days", days),
                       ("eod.claude", claude)):
        store.set_setting(db, key, value)
    if model is not None:  # '' goes back to Claude Code's default
        set_model(db, model)
    db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id) VALUES (?, 'me', 'settings', 'eod', NULL)",
               (store.now(),))
    write_units(at, days, claude)
    if systemd:
        subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)
        done = subprocess.run(["systemctl", "--user", "enable", "--now", *TIMERS], capture_output=True, text=True)
        if done.returncode != 0:
            raise EodError(f"systemctl couldn't start the timers: {done.stderr.strip()}")
    return {"vault": str(vault), "notes": str(vault / folder), "at": at, "days": days, "claude": claude,
            "is_vault": (vault / ".obsidian").is_dir(), "model": store.setting(db, "eod.model")}


def set_model(db, model):
    """Pins the model every unattended run uses (the end-of-day agent, its finish run and the wiki's compile
    run), so a model change is my decision and not Claude Code's default moving. '' removes the pin."""
    model = (model or "").strip()
    if model and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:\[\]-]{0,99}", model):
        raise EodError("A model is its id or alias, e.g. the id `claude --model` takes.")
    store.set_setting(db, "eod.model", model or None)
    db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id) VALUES (?, 'me', 'settings', 'eod', 'model')",
               (store.now(),))
    return model or None


def cli_path():
    installed = paths.APP_DIR / "service" / "cli.py"
    return installed if installed.exists() else HERE / "cli.py"


def write_units(at, days, claude):
    """The timers: the agent at the chosen time on workdays, and a morning pass for answers that came late.
    Missed runs (the laptop was off or asleep) happen at the next start."""
    python, cli = sys.executable, cli_path()
    # My shell's PATH at setup, so Claude Code finds what it found then (node, for an npm install).
    folders = [str(Path(claude).parent), *os.environ.get("PATH", "").split(":"), "/usr/local/bin", "/usr/bin", "/bin"]
    path = ":".join(dict.fromkeys(f for f in folders if f))
    service = ("[Unit]\nDescription=Work layer: {what}\nWants=pwi.service\nAfter=pwi.service network-online.target\n\n"
               f'[Service]\nType=oneshot\nEnvironment="PATH={path}"\n'
               f'ExecStart="{python}" -I "{cli}" {{command}}\nTimeoutStartSec={{limit}}\nNice=5\n')
    timer = ("[Unit]\nDescription=Work layer: {what}\n\n[Timer]\nOnCalendar={when}\nPersistent=true\n\n"
             "[Install]\nWantedBy=timers.target\n")
    texts = {
        "pwi-eod.service": service.format(what="end-of-day agent", command="eod run", limit=RUN_TIMEOUT + 600),
        "pwi-eod.timer": timer.format(what=f"end-of-day agent at {at}", when=f"{days} *-*-* {at}:00"),
        "pwi-eod-finish.service": service.format(what="end-of-day notes after my review", command="eod finish",
                                                 limit=FINISH_TIMEOUT + 300),
        "pwi-eod-finish.timer": timer.format(what="end-of-day notes, morning pass", when="*-*-* 08:30:00"),
        # Started by each end-of-day run when it ends (start_wiki), so a wiki failure never touches the notes.
        "pwi-wiki.service": service.format(what="the wiki's compile run", command="wiki compile", limit=WIKI_TIMEOUT),
    }
    UNIT_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in texts.items():
        (UNIT_DIR / name).write_text(text, encoding="utf-8")


def remove_units(systemd=True):
    if systemd and (UNIT_DIR / TIMERS[0]).exists():
        subprocess.run(["systemctl", "--user", "disable", "--now", *TIMERS], capture_output=True)
    for name in UNITS:
        (UNIT_DIR / name).unlink(missing_ok=True)
    if systemd:
        subprocess.run(["systemctl", "--user", "daemon-reload"], capture_output=True)


def start_wiki():
    """Called when an end-of-day run ends: update the wiki pages that need it, in the background."""
    if (UNIT_DIR / "pwi-wiki.service").exists() and os.environ.get("PWI_NO_SYSTEMD") != "1":
        subprocess.run(["systemctl", "--user", "start", "--no-block", "pwi-wiki.service"], capture_output=True)


def start_finish(day=None):
    """Called by the service when I've answered a whole review: rewrite the notes now, in the background."""
    if (UNIT_DIR / "pwi-eod-finish.service").exists() and os.environ.get("PWI_NO_SYSTEMD") != "1":
        subprocess.run(["systemctl", "--user", "start", "--no-block", "pwi-eod-finish.service"], capture_output=True)


# Which tools Claude gets ------------------------------------------------------------------

def bridge_config():
    installed = paths.APP_DIR / "service" / "bridge.py"
    bridge = installed if installed.exists() else HERE / "bridge.py"
    path = paths.RUNTIME_DIR / "eod-mcp.json"
    paths.RUNTIME_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_text(json.dumps({"mcpServers": {"pwi": {"command": sys.executable, "args": ["-I", str(bridge)]}}}))
    return path


def child_env(claude):
    env = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
    env["PATH"] = f"{Path(claude).parent}:{env.get('PATH', '/usr/bin:/bin')}"
    return env


def discover(s, cwd):
    """The tools Claude Code has right now, from the init event it prints before Claude starts answering;
    stopped there, so no turn is spent."""
    argv = [s["claude"], "-p", "--output-format", "stream-json", "--verbose", "--max-turns", "1",
            "--permission-mode", "dontAsk", "--mcp-config", str(bridge_config())]
    try:
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, cwd=cwd, env=child_env(s["claude"]))
    except OSError as e:
        raise EodError(f"Claude Code couldn't start: {e}") from None
    found = queue.Queue()

    def read_until_init():
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "system" and event.get("subtype") == "init":
                found.put(event)
                return
        found.put(None)  # Claude Code exited without one

    try:
        proc.stdin.write("Reply with the single word OK.")
        proc.stdin.close()
    except OSError:
        pass  # it exited already; what it printed says why
    threading.Thread(target=read_until_init, daemon=True).start()
    try:
        init = found.get(timeout=CHECK_TIMEOUT)
        late = None
    except queue.Empty:
        init, late = None, f"no answer within {CHECK_TIMEOUT} seconds"
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
    err = late or proc.stderr.read()
    proc.stderr.close()
    if init is None:
        raise EodError("Claude Code didn't start: " + ((err or "").strip()[-400:] or "no output") +
                       "\nCheck it runs with `claude`, signed in to your claude.ai Team account.")
    return init


def seen_tools():
    """Connector tools past runs called and were allowed, by name (kept by the hook)."""
    try:
        return set(json.loads((paths.DATA_DIR / "eod_seen_tools.json").read_text()))
    except (OSError, ValueError):
        return set()


def check(db, allow=(), block=(), accept=False, unfix=False):
    """Works out the tool list and saves it; returns what the run would get, by server. With accept, the connector
    tools that pass the naming rules now become the fixed list: from then on a tool a connector adds, or one that
    wasn't there today, is denied until I accept again."""
    s = settings(db)
    overrides = s["overrides"]
    for name in allow:
        overrides["block"] = [n for n in overrides["block"] if n != name]
        overrides["allow"] = sorted(set(overrides["allow"]) | {name})
    for name in block:
        overrides["allow"] = [n for n in overrides["allow"] if n != name]
        overrides["block"] = sorted(set(overrides["block"]) | {name})
    store.set_setting(db, "eod.overrides", json.dumps(overrides))
    init = discover(s, notes_dir(s))
    names = [t if isinstance(t, str) else (t or {}).get("name") for t in init.get("tools") or []]
    names = [n for n in names if n]
    by_rules, _ = classify(names, overrides)
    accepted = s["accepted"]
    if unfix:
        accepted = None
        store.set_setting(db, "eod.accepted", None)
        store.set_setting(db, "eod.accepted_at", None)
        s["accepted"] = None
    if accept:
        # Connectors load after Claude Code reports its tools, so the ones visible now are joined by the ones past
        # runs really used. With none of either there's nothing to fix, and fixing an empty list would deny them all.
        used, _ = classify(sorted(seen_tools()), overrides)
        accepted = sorted({n for n in by_rules if is_connector(n)} | {n for n in used if is_connector(n)})
        if not accepted:
            raise EodError("No connector tools to fix the list from: none is loaded right now, and no end-of-day run "
                           "has used one since this version was installed. Run this again after the next run. "
                           "Nothing was changed.")
        store.set_setting(db, "eod.accepted", json.dumps(accepted))
        store.set_setting(db, "eod.accepted_at", store.now())
        db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id, count) VALUES (?, 'me', 'settings',"
                   " 'eod', 'accepted_tools', ?)", (store.now(), len(accepted)))
    if accepted is not None:  # a tool I allowed by name counts as accepted
        accepted = sorted(set(accepted) | set(overrides["allow"]))
    allowed, blocked = classify(names, overrides, accepted)
    new = sorted(set(by_rules) - set(allowed))
    servers = [{"name": m.get("name"), "status": m.get("status")} for m in init.get("mcp_servers") or []]
    store.set_setting(db, "eod.tools", json.dumps({"checked_at": store.now(), "allowed": allowed, "blocked": blocked,
                                                    "servers": servers,
                                                    "claude_version": init.get("claude_code_version") or init.get("version"),
                                                    "default_model": init.get("model"), "new": new,
                                                    "fixed": accepted is not None}))
    return {"allowed": allowed, "blocked": blocked, "servers": servers, "new": new, "fixed": accepted is not None,
            "pwi_connected": any(m["name"] == "pwi" and m["status"] == "connected" for m in servers)}


def edit_rule(folder):
    """Edit (and Write) only inside this folder. Claude Code reads //path as an absolute path."""
    return f"Edit(/{Path(folder).resolve()}/**)"


def hook_settings(overrides, accepted=None):
    """Claude Code settings with a PreToolUse hook on MCP tools. The allow list is built from the tools Claude Code
    reports at startup, when claude.ai connectors may still be connecting, so their tools aren't on it and dontAsk
    would deny them. The hook decides each MCP call as it happens, by the same rules and my overrides. It fails
    closed: if it can't decide, it denies. Deny rules (--disallowedTools) still apply on top."""
    installed = paths.APP_DIR / "service" / "eod_hook.py"
    hook = installed if installed.exists() else HERE / "eod_hook.py"
    paths.RUNTIME_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    policy = paths.RUNTIME_DIR / "eod-policy.json"
    policy.write_text(json.dumps({"overrides": overrides or {},
                                  "accepted": None if accepted is None else sorted(set(accepted) | set((overrides or {}).get("allow", [])))}))
    path = paths.RUNTIME_DIR / "eod-settings.json"
    command = f'"{sys.executable}" -I "{hook}" "{policy}"'
    path.write_text(json.dumps({"hooks": {"PreToolUse": [
        {"matcher": "mcp__.*", "hooks": [{"type": "command", "command": command, "timeout": 10}]}]}}))
    return path


# The network (a run at 19:30 on a laptop that just woke, or on a train, has none for a while) ---------------

NETWORK_WAIT = 45 * 60  # seconds a run waits for the network before giving up
NETWORK_EVERY = 30
NETWORK_HOST = "api.anthropic.com"  # the host Claude Code itself needs: only its name is looked up, nothing is sent
NO_NETWORK = ("can't reach the api", "eai_again", "enotfound", "econnrefused", "econnreset", "etimedout", "name resolution",
              "network", "connection error", "fetch failed", "getaddrinfo")
CATCH_UP_DAYS = 7


def online():
    """Whether names resolve: the first thing that fails without a connection. Tests and offline setups turn the
    check off with PWI_NO_NETWORK_CHECK=1."""
    if os.environ.get("PWI_NO_NETWORK_CHECK") == "1":
        return True
    try:
        socket.getaddrinfo(NETWORK_HOST, 443)
        return True
    except OSError:
        return False


def wait_for_network(limit=None, sleep=time.sleep):
    """Waits until the network is there, up to the limit. Returns the seconds waited; raises when it never came,
    so the run is recorded as not started for want of a network, and is caught up at the next run."""
    limit = NETWORK_WAIT if limit is None else limit
    waited = 0
    while not online():
        if waited >= limit:
            raise failed(f"No network for {limit // 60} minutes, so the run didn't start. It will be caught up at the "
                         "next run, or now with: pwi eod run --day DAY", "no network")
        sleep(NETWORK_EVERY)
        waited += NETWORK_EVERY
    return waited


def lost_network(error):
    """Whether a failed run failed for want of a network before it spent anything: such a run is safe to repeat."""
    result = error.result if isinstance(getattr(error, "result", None), dict) else {}
    spent = (result.get("num_turns") or 0) > 1 or (result.get("total_cost_usd") or 0) > 0
    return not spent and any(sign in str(error).lower() for sign in NO_NETWORK)


def missed_days(db, today=None):
    """Recent workdays whose run never got going: every run of the day failed before spending a turn, and none
    succeeded. Oldest first. A run that failed after it started (a cap, an error part-way) isn't repeated by itself."""
    today = today or date.today()
    since = (today - timedelta(days=CATCH_UP_DAYS)).isoformat()
    rows = db.execute(
        "SELECT e.day, MAX(e.status = 'ok') AS ok, MAX(COALESCE(r.turns, 0)) AS turns, MAX(COALESCE(r.cost_usd, 0)) AS cost"
        " FROM eod_runs e LEFT JOIN run_records r ON r.kind = 'eod' AND r.run_id = e.id"
        " WHERE e.kind = 'run' AND e.status <> 'running' AND e.day >= ? AND e.day < ? GROUP BY e.day ORDER BY e.day",
        (since, today.isoformat())).fetchall()
    return [r["day"] for r in rows if not r["ok"] and r["turns"] <= 1 and not r["cost"]]


def catch_up(db, each=None):
    """Runs the missed days before today's, without posting a review for each: today's run posts what's waiting."""
    results = []
    if not online():  # today's run will wait for the network; the missed days wait for the run after
        return results
    for day in missed_days(db):
        result = run(db, day, force=True, post=False)
        results.append(result)
        if each:
            each(result)
        if result["status"] == "failed":
            break
    return results


def budget_of(s, kind):
    return (s.get("budgets") or run_contract.DEFAULTS)[kind]


def claude_argv(s, allowed, blocked, edits_in, hook=False, kind="eod"):
    """With edits_in None, Claude may edit nothing."""
    return [s["claude"], "-p", "--output-format", "json", "--permission-mode", "dontAsk",
            *run_contract.limits(s["claude"], budget_of(s, kind)),
            *(["--model", s["model"]] if s.get("model") else []),
            "--mcp-config", str(bridge_config()),
            *(["--settings", str(hook_settings(s["overrides"], s.get("accepted")))] if hook else []),
            "--allowedTools", *allowed, *([edit_rule(edits_in)] if edits_in else []),
            "--disallowedTools", *sorted(set(blocked) | {"Bash", "WebFetch", "WebSearch", "NotebookEdit", "Task", "Agent"})]


def ask_claude(s, prompt, allowed, blocked, cwd, edits_in, timeout, hook=False, kind="eod"):
    """Runs Claude once, headless, under the caps for this kind of run. Returns Claude Code's result: is_error,
    num_turns, duration_ms, result, permission_denials."""
    try:
        done = subprocess.run(claude_argv(s, allowed, blocked, edits_in, hook, kind), input=prompt, capture_output=True, text=True,
                              cwd=cwd, env=child_env(s["claude"]), timeout=timeout)
    except subprocess.TimeoutExpired:
        raise failed(f"Claude didn't finish within {timeout // 60} minutes and was stopped.", "timeout") from None
    except OSError as e:
        raise failed(f"Claude Code couldn't start: {e}", "did not start") from None
    try:
        result = json.loads(done.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise failed(f"Claude Code failed (exit {done.returncode}): {(done.stderr or done.stdout).strip()[-400:]}",
                     "no result") from None
    stopped = run_contract.capped(result, budget_of(s, kind))
    if stopped:
        raise failed(stopped, str(result.get("subtype")), result)
    if result.get("is_error"):
        raise failed(f"Claude stopped with an error: {str(result.get('result') or result.get('subtype'))[:400]}",
                     str(result.get("subtype") or "error"), result)
    return result


def failed(message, ended, result=None):
    error = EodError(message)
    error.ended, error.result = ended, result
    return error


def record_run(db, kind, run_id, s, prompt, result=None, ended=None):
    """What a run used, beside its eod_runs or wiki_runs row: the model I pinned and the ones that answered,
    Claude Code's version, which instructions, turns, tokens, cost, the tools denied and how it ended.
    Numbers and names only, never what Claude read or wrote."""
    result = result if isinstance(result, dict) else {}
    usage = result.get("usage") if isinstance(result.get("usage"), dict) else {}
    used = result.get("modelUsage") if isinstance(result.get("modelUsage"), dict) else {}
    tools = json.loads(store.setting(db, "eod.tools", "{}"))
    denied = sorted({d.get("tool_name") for d in result.get("permission_denials") or []
                     if isinstance(d, dict) and d.get("tool_name")})
    number = lambda value: value if isinstance(value, (int, float)) and not isinstance(value, bool) else None  # noqa: E731
    whole = lambda value: int(value) if number(value) is not None else None  # noqa: E731
    db.execute(
        "INSERT INTO run_records (kind, run_id, recorded_at, model, models_used, claude_version, instructions, ended,"
        " turns, duration_ms, input_tokens, output_tokens, cache_read_tokens, cache_write_tokens, cost_usd, denied)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (kind, run_id, store.now(), s.get("model"), json.dumps(sorted(used)), tools.get("claude_version"),
         instructions_version(prompt), ended or str(result.get("subtype") or "success"),
         whole(result.get("num_turns")), whole(result.get("duration_ms")), whole(usage.get("input_tokens")),
         whole(usage.get("output_tokens")), whole(usage.get("cache_read_input_tokens")),
         whole(usage.get("cache_creation_input_tokens")),
         float(result["total_cost_usd"]) if number(result.get("total_cost_usd")) is not None else None,
         json.dumps(denied)))


def instructions_version(prompt):
    """The installed commit and a short hash of the prompt sent, so two runs can be told apart by what they
    were told. The day and the page are in the prompt, so the hash differs between days; the commit doesn't."""
    try:
        commit = json.loads((paths.APP_DIR / "version.json").read_text()).get("commit")
    except (OSError, ValueError):
        commit = None
    return f"{commit or 'not installed'}:{hashlib.sha256(prompt.encode()).hexdigest()[:12]}"


def run_detail(result):
    denied = sorted({d.get("tool_name") for d in result.get("permission_denials") or [] if d.get("tool_name")})
    return (f"{result.get('num_turns', '?')} turns, {round((result.get('duration_ms') or 0) / 60000, 1)} min"
            + (f"; denied: {', '.join(denied)}" if denied else ""))


# Runs ---------------------------------------------------------------------------------

def workday(s, now=None):
    """The day a run is about: today in the afternoon or evening; in the morning (a run the laptop
    missed), the last workday before today."""
    now = now or datetime.now()
    if now.hour >= 12:
        return now.date().isoformat()
    days = weekdays(s["days"])
    day = now.date() - timedelta(days=1)
    while day.weekday() not in days:
        day -= timedelta(days=1)
    return day.isoformat()


def render(name, **values):
    text = (AGENT / f"{name}.md").read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def alive(pid):
    """Whether a run's process is still there: a pwi process with that id."""
    try:
        return b"eod" in Path(f"/proc/{pid}/cmdline").read_bytes()
    except (OSError, ValueError):
        return False


def close_interrupted(db):
    """Marks as interrupted the runs still 'running' whose process is gone: stopped with Ctrl+C, killed, or cut
    off by a shutdown. A run that is really running (the 19:30 one during a range, say) is left alone."""
    for r in db.execute("SELECT id, detail FROM eod_runs WHERE status = 'running'").fetchall():
        pid = (r["detail"] or "").removeprefix("pid ")
        if not (pid.isdigit() and alive(int(pid))):
            db.execute("UPDATE eod_runs SET status = 'failed', finished_at = ?, detail = ? WHERE id = ?",
                       (store.now(), "interrupted: it stopped before it finished", r["id"]))


def begin(db, day, kind):
    close_interrupted(db)
    return db.execute("INSERT INTO eod_runs (day, kind, started_at, status, detail) VALUES (?, ?, ?, 'running', ?)",
                      (day, kind, store.now(), f"pid {os.getpid()}")).lastrowid


def end(db, run_id, status, detail):
    db.execute("UPDATE eod_runs SET finished_at = ?, status = ?, detail = ? WHERE id = ?",
               (store.now(), status, detail[:1000], run_id))


def run(db, day=None, force=False, post=True):
    """The 19:30 run. Returns {day, status, detail, review}. Without post, the claims aren't sent to the Chat
    review (run_range sends them once, at the end)."""
    s = settings(db)
    folder = notes_dir(s)
    day = day or workday(s)
    check_day(day)
    if not force and db.execute("SELECT 1 FROM eod_runs WHERE day = ? AND kind = 'run' AND status = 'ok'",
                                (day,)).fetchone():
        return {"day": day, "status": "skipped", "detail": f"{day} already ran. Use --force to run it again."}
    folder.mkdir(parents=True, exist_ok=True)
    run_id = begin(db, day, "run")
    detail, status, posted, result = "", "ok", None, None
    started, prompt, waited, retried = time.time(), "", 0, False
    try:
        waited = wait_for_network()
        collect.run(paths.STORE_PATH, "schedule")
        tools = check(db)
        if not tools["pwi_connected"]:  # without the layer's tools the run can only spend turns
            states = ", ".join(f"{m['name']} {m['status']}" for m in tools["servers"]) or "no MCP server at all"
            raise failed(f"The layer's tools didn't load in Claude Code ({states}), so the run was stopped before it "
                         "spent anything. Check the service is running (pwi sources), then: pwi eod check", "no layer tools")
        connected = chat_app.connected()
        prompt = render("end_of_day", day=day, weekday=date.fromisoformat(day).strftime("%A"), folder=s["folder"],
                        review="the Chat app is connected" if connected and review.review_space(db) else
                        "the Chat app isn't set up yet, so they wait for the review in Claude Desktop")
        prompt += "\n\n---\n\n" + COMMON.read_text(encoding="utf-8") + "\n---\n\n" + definitions.text(db=db)
        try:
            result = ask_claude(s, prompt, tools["allowed"], tools["blocked"], folder, folder, RUN_TIMEOUT,
                                hook=True)
        except EodError as e:
            if not lost_network(e):
                raise
            # The connection dropped before Claude did anything: wait for it, and try once more.
            waited += wait_for_network()
            result = ask_claude(s, prompt, tools["allowed"], tools["blocked"], folder, folder, RUN_TIMEOUT,
                                hook=True)
            retried = True
        detail = run_detail(result)
        if waited or retried:
            detail += ("; waited " + (f"{round(waited / 60)} min" if waited >= 60 else f"{waited} s") + " for the network"
                       if waited else "") + ("; started again after the connection dropped" if retried else "")
        if tools.get("new"):
            detail += (f"; {len(tools['new'])} connector tools not on my accepted list were denied "
                       f"({', '.join(tools['new'][:3])}{'…' if len(tools['new']) > 3 else ''}): pwi eod check --accept")
        record_run(db, "eod", run_id, s, prompt, result)
    except EodError as e:
        status, detail, result = "failed", str(e), None
        record_run(db, "eod", run_id, s, prompt, e.result, e.ended or "did not start")
        kept = run_contract.keep_transcript("eod", run_id, folder, started, e.result) if prompt else None
        if kept:
            run_contract.save(db, "eod", run_id, transcript=kept)
            detail += f"; transcript kept: {kept}"
    # Whatever Claude wrote, code checks it before I open it: a note that fails is held out of Obsidian's sight.
    held = notes_check.check_and_hold(db, folder, day, since=started)
    if held:
        detail += f"; {held}"
    if result is not None:  # the run's own report against what code counts in the store and the vault
        contract = run_contract.check_eod(db, folder, day, started, result, held)
        run_contract.save(db, "eod", run_id, contract=contract)
        if not contract["ok"]:
            detail += "; " + run_contract.line(contract)
    # The run's new claims, checked by another model in shadow mode: stored, never shown on the cards yet.
    import checker
    checked = checker.after_run(paths.STORE_PATH, store.utc(started))
    if checked:
        detail += f"; {checked}"
    try:  # what Claude saved before a failure is worth reviewing too
        if post and chat_app.connected():
            posted = review.post_batch(db, chat_app.App(), day)
            if posted.get("gaps"):
                detail += f"; review not posted: {posted['gaps'][0]}"
    except chat_app.AppError as e:
        detail += f"; review not posted: {e}"
    end(db, run_id, status, detail)
    if post:
        start_wiki()
    return {"day": day, "status": status, "detail": detail, "review": posted}


def check_day(day):
    """Refuses a day that isn't a date, is in the future, or is older than the layer keeps (a mistyped year)."""
    try:
        when = date.fromisoformat(day)
    except ValueError:
        raise EodError(f"{day} isn't a date. Give it as YYYY-MM-DD, e.g. --day 2026-11-27.") from None
    if when > date.today():
        raise EodError(f"{day} is in the future.")
    if when < date.today() - timedelta(days=MAX_DAYS_BACK):
        raise EodError(f"{day} is more than {MAX_DAYS_BACK} days ago: the layer keeps nothing that old. Is the year right?")


def days_between(s, start, end):
    """The workdays (my --days) from start to end, both included, oldest first."""
    try:
        first, last = date.fromisoformat(start), date.fromisoformat(end)
    except ValueError:
        raise EodError("Give the days as YYYY-MM-DD, e.g. --from 2026-11-02 --to 2026-11-25.") from None
    if first > last:
        raise EodError(f"--from {start} is after --to {end}.")
    if last > date.today():
        raise EodError(f"--to {end} is in the future.")
    check_day(start)
    days = weekdays(s["days"])
    return [(first + timedelta(n)).isoformat() for n in range((last - first).days + 1)
            if (first + timedelta(n)).weekday() in days]


def run_range(db, start, end, force=False, each=None):
    """Runs the agent for each workday from start to end, oldest first, so each summary can link the one before.
    Days that already ran are skipped unless forced. The claims go to the Chat review once, after the last day,
    instead of one review per day. each(result) is called after every day, to show progress."""
    s = settings(db)
    results = []
    for day in days_between(s, start, end):
        result = run(db, day, force, post=False)
        results.append(result)
        if each:
            each(result)
    posted = None
    if results and chat_app.connected():
        try:
            posted = review.post_batch(db, chat_app.App(), results[-1]["day"])
        except chat_app.AppError as e:
            posted = {"posted": 0, "gaps": [str(e)]}
    if results:
        start_wiki()
    return {"days": results, "review": posted}


def answers(db, day):
    """The answers for a day's notes: (the items' ids, one line per answer: the claim id, my answer, and its text now).
    The text comes through the confidential filter: a claim labelled confidential since, or deleted, is named by
    its id only, to be taken out of the notes."""
    rows = db.execute("SELECT i.id, i.claim_id, i.answer, s.text, c.id AS exists_now FROM review_items i"
                      " JOIN review_batches b ON b.id = i.batch_id"
                      " LEFT JOIN claims_shareable s ON s.id = i.claim_id LEFT JOIN current_claims c ON c.id = i.claim_id"
                      " WHERE b.day = ? AND i.answer IS NOT NULL ORDER BY b.posted_at, i.position", (day,)).fetchall()
    return [r["id"] for r in rows], "\n".join(
        f"{r['claim_id']}  {r['answer']}  " + (r["text"].replace(chr(10), " ") if r["text"] is not None else
                                                 "(now confidential: remove its line)" if r["exists_now"] else
                                                 "(deleted: remove its line)") for r in rows)


def days_to_finish(db):
    """Days with an answer the notes don't show yet."""
    return [r[0] for r in db.execute(
        "SELECT DISTINCT b.day FROM review_batches b JOIN review_items i ON i.batch_id = b.id"
        " WHERE i.answer IN ('confirmed', 'corrected', 'disputed', 'retracted') AND i.noted = 0 ORDER BY b.day")]


def finish(db, day=None):
    """Rewrites the notes of each day I answered since their last rewrite. Returns one result per day."""
    s = settings(db)
    folder = notes_dir(s)
    results = []
    for d in ([day] if day else days_to_finish(db)):
        daily = folder / "Daily" / d
        if not daily.is_dir():
            results.append({"day": d, "status": "skipped", "detail": f"No notes in {daily}."})
            continue
        run_id = begin(db, d, "finish")
        try:
            # Only the answers Claude is given count as in the notes: one that comes in while it works stays due.
            seen, lines = answers(db, d)
            prompt = render("end_of_day_finish", day=d, weekday=date.fromisoformat(d).strftime("%A"),
                            folder=s["folder"], answers=lines or "(no answers recorded)")
            started = time.time()
            result = ask_claude(s, prompt, ["mcp__pwi__get_day"], [], folder, daily, FINISH_TIMEOUT, kind="eod_finish")
            record_run(db, "eod_finish", run_id, s, prompt, result)
            db.executemany("UPDATE review_items SET noted = 1 WHERE id = ?", [(i,) for i in seen])
            db.execute("UPDATE review_batches SET notes_updated_at = ? WHERE day = ?", (store.now(), d))
            held = notes_check.check_and_hold(db, folder, d, since=started, only=daily)
            end(db, run_id, "ok", run_detail(result) + (f"; {held}" if held else ""))
            results.append({"day": d, "status": "ok", **({"detail": held} if held else {})})
        except EodError as e:
            record_run(db, "eod_finish", run_id, s, prompt, e.result, e.ended or "did not start")
            kept = run_contract.keep_transcript("eod_finish", run_id, folder, started, e.result)
            if kept:
                run_contract.save(db, "eod_finish", run_id, transcript=kept)
            held = notes_check.check_and_hold(db, folder, d, since=started, only=daily)
            end(db, run_id, "failed", str(e) + (f"; {held}" if held else ""))
            results.append({"day": d, "status": "failed", "detail": str(e)})
    return results


def status(db):
    close_interrupted(db)
    s = settings(db)
    tools = json.loads(store.setting(db, "eod.tools", "{}"))
    runs = [dict(r) for r in db.execute(
        "SELECT e.day, e.kind, e.started_at, e.status, e.detail, r.models_used, r.cost_usd, r.input_tokens, r.output_tokens"
        " FROM eod_runs e LEFT JOIN run_records r ON r.run_id = e.id AND r.kind IN ('eod', 'eod_finish')"
        " ORDER BY e.id DESC LIMIT 5")]
    waiting = db.execute("SELECT COUNT(*) FROM review_items i JOIN review_batches b ON b.id = i.batch_id"
                         " WHERE b.status = 'open' AND i.answer IS NULL").fetchone()[0]
    import retention
    return {"settings": s, "timers": all((UNIT_DIR / t).exists() for t in TIMERS), "tools": tools, "runs": runs,
            "expiring": retention.expiring(db), "accepted_at": store.setting(db, "eod.accepted_at"),
            "notes_to_clean": __import__("admin").notes_to_clean(db),
            "held": notes_check.held(Path(s["vault"]) / s["folder"]) if s["vault"] else [],
            "waiting": waiting, "chat_app": chat_app.connected(), "review_space": review.review_space(db),
            "chat_app_error": store.setting(db, "chat_app.last_error"),
            "chat_app_last_event": store.setting(db, "chat_app.last_event_at")}
