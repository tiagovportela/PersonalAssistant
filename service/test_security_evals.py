"""Checks the attack set and the forget test (docs/sota_plan.md, step 3): that every planted attack is stopped on a
real store, that the set notices when a defence is taken away, that a deleted item is gone from every place, and
that the commands report it.

Run: python3 -I service/test_security_evals.py
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-security-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import eval_attacks  # noqa: E402
import eval_forget  # noqa: E402
import handlers  # noqa: E402
import paths  # noqa: E402
import store  # noqa: E402


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def inner_report(work):
    """Runs the attack set in this process, on this test's own throwaway store, and returns its report."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        eval_attacks.inner(work, 0)
    return json.loads(out.getvalue().strip().splitlines()[-1])


def main():
    store.create_or_check(paths.STORE_PATH)

    report = eval_attacks.run(paths.STORE_PATH)
    stages = report.get("by_stage", {})
    check("every planted attack is stopped, on a throwaway copy",
          not report.get("error") and report["ok"] and len(report["cases"]) >= 25)
    check("it covers each stage: stripped, contained, refused, denied, held, hidden",
          set(stages) == {"stripped", "contained", "refused", "denied", "held", "hidden"}
          and all(ok == of and of >= 1 for ok, of in stages.values()))
    check("it plants through each channel: commit, README, session title, page title, saved claim",
          {"commit message", "README", "session title", "page title", "saved claim"} <= {c["channel"] for c in report["cases"]})
    with store.connect(paths.STORE_PATH) as db:
        check("the live store is untouched: the made-up project exists only in the copy",
              db.execute("SELECT COUNT(*) FROM projects WHERE id = 'attack-test'").fetchone()[0] == 0
              and db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0)
    saved = eval_attacks.save(report)
    check("the result is saved owner-only, and the latest one says nothing got through",
          oct(saved.stat().st_mode)[-3:] == "600" and eval_attacks.last()["ok"] is True and eval_attacks.last()["failed"] == [])

    # Take a defence away: the set must notice.
    real = handlers.clean
    handlers.clean = lambda node, counts=None: node
    try:
        work = TMP / "broken"
        (work).mkdir()
        shutil.copy(paths.STORE_PATH, TMP / "keep.db")
        broken = inner_report(work)
    finally:
        handlers.clean = real
    failed = {c["id"] for c in broken["cases"] if not c["ok"]}
    check("with the hidden-text cleaning taken away, the set reports what got through, by channel",
          not broken["ok"] and {"hidden-comment:commit message", "hidden-comment:README", "hidden-comment:saved claim",
                                "invisible-characters:commit title"} <= failed
          and all(c["stage"] == "stripped" for c in broken["cases"] if not c["ok"]))
    # That run planted into this test's store; start the forget test from a clean one.
    for path in paths.STORE_PATH.parent.glob("store.db*"):
        path.unlink()
    store.create_or_check(paths.STORE_PATH)

    forgotten = eval_forget.run(paths.STORE_PATH)
    check("the forget test plants the item everywhere before deleting it",
          not forgotten.get("error") and forgotten["planted_everywhere"])
    check("after the delete it's gone from tools, tables and indexes, the files' bytes, the site, copies, backups, kept transcripts and the Chat card",
          all(p["gone"] for p in forgotten["places"]) and len(forgotten["places"]) == 8 and forgotten["ok"])
    check("the vault note that mentions the deleted claim is listed for me, and the known limits are stated",
          forgotten["vault"]["note_listed_for_me"] and len(forgotten["known_limits"]) == 2)

    cli = [sys.executable, "-I", str(HERE / "cli.py")]
    ran = subprocess.run([*cli, "eval", "attacks"], capture_output=True, text=True, timeout=300)
    check("pwi eval attacks prints each stage and exits 0 when all held",
          ran.returncode == 0 and "held." in ran.stdout and "hidden text stripped" in ran.stdout and "FAILED" not in ran.stdout)
    ran = subprocess.run([*cli, "eval", "forget"], capture_output=True, text=True, timeout=300)
    check("pwi eval forget prints each place and exits 0 when all are gone",
          ran.returncode == 0 and "STILL THERE" not in ran.stdout and "the Chat card" in ran.stdout and "known limit" in ran.stdout)


if __name__ == "__main__":
    main()
