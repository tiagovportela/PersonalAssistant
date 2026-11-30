"""How unattended runs are held to account (docs/sota_plan.md, step 5.1, 5.2 and 5.9).

- **A cap on turns and cost** for each kind of run, which I can change (`pwi eod budget`). A run that reaches one is
  stopped by Claude Code and recorded as such; what it saved before that is kept.
- **Nobody to ask.** Where the installed Claude Code has the option, anything that would prompt is denied at once.
- **A report code reads.** Each run ends its reply with one line, RUN REPORT: {...}. Code then counts for itself what
  the run left in the store and the vault, and records where the two disagree. The run's own account is never the
  record: the counts are.
- **The transcript of a failed run is kept,** so a failure can be read and turned into a test case. It's Claude
  Code's own session file, copied into the layer's folder with secrets redacted, owner-only. At most KEEP of them,
  for as long as the audit trail is kept, and all of them go when I delete anything, since a transcript may hold
  what was deleted. A transcript holds what Claude read during the run, mail and documents included: it's the one
  place the layer keeps such content, and only for runs that failed.
"""

import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import paths
import store
from redact import redact

MARK = "RUN REPORT:"
# Generous on purpose: a cap is there to stop a run that lost its way, not to squeeze a normal one.
DEFAULTS = {"eod": {"turns": 250, "cost": 15.0}, "eod_finish": {"turns": 80, "cost": 5.0}, "wiki": {"turns": 80, "cost": 5.0}}
KINDS = tuple(DEFAULTS)
KEEP = 10
FAILED_RUNS = paths.DATA_DIR / "failed_runs"
ENDED = {"error_max_turns": "turns", "error_max_budget_usd": "cost"}
_flags = {}


# Budgets --------------------------------------------------------------------------------

def budgets(db):
    """{kind: {turns, cost}}: my caps where I set them, the defaults elsewhere."""
    try:
        mine = json.loads(store.setting(db, "eod.budgets", "{}"))
    except ValueError:
        mine = {}
    return {kind: {**DEFAULTS[kind], **{k: v for k, v in (mine.get(kind) or {}).items() if k in ("turns", "cost")}}
            for kind in KINDS}


def set_budget(db, kind, turns=None, cost=None):
    if kind not in KINDS:
        raise ValueError(f"The kinds of run are: {', '.join(KINDS)}.")
    if turns is not None and not 5 <= turns <= 2000:
        raise ValueError("A cap on turns is between 5 and 2000.")
    if cost is not None and not 0.1 <= cost <= 500:
        raise ValueError("A cap on cost is between 0.10 and 500 dollars.")
    try:
        mine = json.loads(store.setting(db, "eod.budgets", "{}"))
    except ValueError:
        mine = {}
    mine[kind] = {**(mine.get(kind) or {}), **({"turns": int(turns)} if turns is not None else {}),
                  **({"cost": float(cost)} if cost is not None else {})}
    store.set_setting(db, "eod.budgets", json.dumps(mine))
    return budgets(db)[kind]


def used(db, last=20):
    """What the last runs of each kind really took: {kind: {runs, most_turns, most_cost, capped}}."""
    found = {}
    for kind in KINDS:
        rows = db.execute("SELECT turns, cost_usd, ended FROM run_records WHERE kind = ? ORDER BY id DESC LIMIT ?",
                          (kind, last)).fetchall()
        found[kind] = {"runs": len(rows), "most_turns": max((r["turns"] or 0 for r in rows), default=None),
                       "most_cost": max((r["cost_usd"] or 0 for r in rows), default=None),
                       "capped": sum(1 for r in rows if r["ended"] in ENDED)}
    return found


def flags(claude):
    """The options this Claude Code has, read from its own help once: an option it doesn't know would stop every run."""
    if claude not in _flags:
        try:
            text = subprocess.run([claude, "--help"], capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.TimeoutExpired):
            text = ""
        _flags[claude] = {flag for flag in ("--max-budget-usd", "--permission-prompts") if flag in text}
    return _flags[claude]


def limits(claude, budget):
    """The arguments that cap a run."""
    have = flags(claude)
    return ["--max-turns", str(int(budget["turns"])),
            *(["--max-budget-usd", f"{budget['cost']:.2f}"] if "--max-budget-usd" in have else []),
            *(["--permission-prompts", "none"] if "--permission-prompts" in have else [])]


def capped(result, budget):
    """A sentence for a run stopped at a cap, or None."""
    which = ENDED.get(str((result or {}).get("subtype") or ""))
    if which == "turns":
        return (f"Claude reached its cap of {budget['turns']} turns and was stopped. What it saved before that is kept. "
                "If a normal run needs more: pwi eod budget")
    if which == "cost":
        return (f"Claude reached its cap of ${budget['cost']:.2f} and was stopped. What it saved before that is kept. "
                "If a normal run needs more: pwi eod budget")
    return None


# The report, and what code finds --------------------------------------------------------

def report(result):
    """The run's own report: the JSON after the last RUN REPORT: in its reply, or None."""
    text = str((result or {}).get("result") or "")
    at = text.rfind(MARK)
    if at < 0:
        return None
    rest = text[at + len(MARK):].strip()
    try:
        found, _ = json.JSONDecoder().raw_decode(rest[rest.index("{"):])
    except ValueError:
        return None
    return found if isinstance(found, dict) else None


def number(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def check_eod(db, folder, day, started, result, held=""):
    """The end-of-day run against the store and the vault. Returns {ok, problems, found, reported}."""
    import notes_check
    since = store.utc(started)
    new = db.execute("SELECT c.id, c.type, (SELECT COUNT(*) FROM claim_evidence ce WHERE ce.claim_id = c.id) AS evidence"
                     " FROM claims c WHERE c.created_at >= ?", (since,)).fetchall()
    claims = [c for c in new if c["type"] != "session_note"]
    notes = notes_check.written_since(folder, started)
    summary = Path(folder) / "Daily" / day / f"{day} Executive summary.md"
    found = {"claims_saved": len(claims), "session_notes_saved": len(new) - len(claims), "notes_written": len(notes),
             "summary_written": summary in notes}
    said = report(result)
    problems = []
    if said is None:
        problems.append("the run ended without its report line")
    else:
        for key, what in (("claims_saved", "claims"), ("session_notes_saved", "session notes")):
            if number(said.get(key)) is not None and said[key] != found[key]:
                problems.append(f"it reported {said[key]} {what} saved; the store has {found[key]} new")
        if (number(said.get("notes_written")) or 0) > 0 and not notes:
            problems.append(f"it reported {said['notes_written']} notes written; none changed in the vault")
    bare = [c["id"] for c in new if not c["evidence"]]
    if bare:
        problems.append(f"{len(bare)} new claims have no evidence")
    if not found["summary_written"]:
        problems.append("the day's executive summary wasn't written")
    if held:
        problems.append("notes failed their check and were held")
    return {"ok": not problems, "problems": problems, "found": found, "reported": said}


def check_wiki(before, after, result):
    """A wiki compile run against the page's versions."""
    said = report(result)
    problems = []
    if said is None:
        problems.append("the run ended without its report line")
    elif isinstance(said.get("changed"), bool) and said["changed"] != (after != before):
        problems.append(f"it reported the page {'changed' if said['changed'] else 'unchanged'}; "
                        f"the store has version {before} before and {after} after")
    return {"ok": not problems, "problems": problems, "found": {"version_before": before, "version_after": after}, "reported": said}


def line(contract):
    """For a run's detail: nothing when all matched."""
    return "" if not contract or contract["ok"] else "contract: " + "; ".join(contract["problems"])


def save(db, kind, run_id, contract=None, transcript=None):
    db.execute("UPDATE run_records SET contract = COALESCE(?, contract), transcript = COALESCE(?, transcript)"
               " WHERE id = (SELECT MAX(id) FROM run_records WHERE kind = ? AND run_id = ?)",
               (json.dumps(contract) if contract else None, transcript, kind, run_id))


# Transcripts of failed runs -------------------------------------------------------------

def session_file(cwd, started, result=None):
    """Claude Code's file for the run: by the session id in its result, else the newest one written for that
    folder since the run began."""
    session = str((result or {}).get("session_id") or "")
    if re.fullmatch(r"[A-Za-z0-9-]{8,}", session):
        for path in paths.CLAUDE_PROJECTS.glob(f"*/{session}.jsonl"):
            return path
    folder = paths.CLAUDE_PROJECTS / re.sub(r"[^A-Za-z0-9]", "-", str(Path(cwd).resolve()))
    try:
        recent = [p for p in folder.glob("*.jsonl") if p.stat().st_mtime >= started - 1]
        return max(recent, key=lambda p: p.stat().st_mtime) if recent else None
    except OSError:
        return None


def keep_transcript(kind, run_id, cwd, started, result=None):
    """Copies a failed run's transcript into the layer's folder, redacted. Returns its name, or None when Claude
    Code left none. Never raises: a run is recorded whether or not this works."""
    try:
        source = session_file(cwd, started, result)
        if source is None:
            return None
        FAILED_RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
        name = f"{kind}-{run_id}-{time.strftime('%Y%m%dT%H%M%S', time.gmtime(started))}.jsonl"
        target = FAILED_RUNS / name
        with open(source, encoding="utf-8", errors="replace") as src, open(target, "w", encoding="utf-8") as out:
            for row in src:
                out.write(redact(row))
        target.chmod(0o600)
        for old in transcripts()[KEEP:]:
            old.unlink(missing_ok=True)
        return name
    except Exception:  # noqa: BLE001
        return None


def transcripts():
    """Kept transcripts, newest first."""
    try:
        return sorted(FAILED_RUNS.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return []


def expire_transcripts(before=None, all_of_them=False):
    """Removes transcripts older than a Unix time, or all of them. Returns how many."""
    gone = 0
    for path in transcripts():
        try:
            if all_of_them or (before is not None and path.stat().st_mtime < before):
                path.unlink()
                gone += 1
        except OSError:
            continue
    if all_of_them and FAILED_RUNS.is_dir() and not any(FAILED_RUNS.iterdir()):
        shutil.rmtree(FAILED_RUNS, ignore_errors=True)
    return gone
