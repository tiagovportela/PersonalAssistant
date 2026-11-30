"""The forget test (docs/sota_plan.md, step 3): delete an item, then look for it everywhere.

It never touches the live store. `pwi eval forget` copies the store into a throwaway folder and runs there, in a
separate process whose data folders all point into that folder. In the copy it plants one made-up item with a
random marker in every place the layer keeps things: an event, a claim citing it with a quote, an online reference,
a wiki statement citing the claim, a checker verdict, a logged search that found it, a search that found nothing,
a frozen copy, a pre-upgrade backup, the kept transcript of a failed run, the static wiki site, a note in a vault, and a Chat card. Then it deletes the
event and the claim the way the frontend does, and looks for the marker:

- in every tool Claude has;
- in every table and search index;
- in the bytes of the store's file (a deleted row's bytes must be overwritten, not left in free pages);
- in the static site after its rebuild, the frozen copies, the backups and the kept transcripts of failed runs;
- on the Chat card, which must be redrawn without it;
- in the vault, where only I edit: the note must be listed for me.

Each place is reported as gone, or as still there.

Run by the CLI: python3 -I service/eval_forget.py --inner WORK_DIR
"""

import json
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

DAY = "2026-01-15"  # the made-up item's day; nothing real is on it in a store that keeps 90 days


def run(store_path):
    """Copies the store into a throwaway folder and runs the test there. Returns the report."""
    work = Path(tempfile.mkdtemp(prefix="pwi-forget-"))
    try:
        data = work / "data" / "pwi"
        data.mkdir(parents=True)
        with closing(sqlite3.connect(store_path)) as src, closing(sqlite3.connect(data / "store.db")) as copy:
            src.backup(copy)
        env = {**os.environ, "XDG_DATA_HOME": str(work / "data"), "XDG_RUNTIME_DIR": str(work / "run"),
               "XDG_CONFIG_HOME": str(work / "config"), "PWI_NO_CANARY": "1"}
        done = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--inner", str(work)],
                              capture_output=True, text=True, env=env, timeout=600)
        if os.environ.get("PWI_FORGET_DEBUG"):
            print(done.stderr[-3000:], file=sys.stderr)
        if done.returncode != 0 or not done.stdout.strip():
            return {"error": (done.stderr or done.stdout).strip()[-800:], "places": []}
        return json.loads(done.stdout.strip().splitlines()[-1])
    finally:
        shutil.rmtree(work, ignore_errors=True)


class FakeChat:
    """Stands in for the Chat app: keeps what each card last showed."""

    def __init__(self):
        self.cards = {}

    def update(self, name, body, mask=None):
        self.cards[name] = json.dumps(body)


def inner(work):
    import admin
    import eval_numbers
    import handlers
    import paths
    import review
    import run_contract
    import store
    import wiki_site

    mark = "zqforget" + secrets.token_hex(6)
    db = store.connect(paths.STORE_PATH)
    store.create_or_check(paths.STORE_PATH)
    now = store.now()
    db.execute("INSERT OR IGNORE INTO sources (id, kind, locator, name, added_at) VALUES (999001, 'git_repo', ?, 'forget-test', ?)",
               (str(work / "no-such-repo"), now))
    db.execute("INSERT OR IGNORE INTO projects (id, name, created_at) VALUES ('forget-test', 'Forget test', ?)", (now,))
    event_id = "git:commit:" + secrets.token_hex(8)  # ids are what I pass in, so the marker isn't in them
    db.execute(store.UPSERT_EVENT, {
        "id": event_id, "source_id": 999001, "type": "git.commit", "actor": "me", "project_id": "forget-test",
        "occurred_at": f"{DAY}T10:00:00Z", "utc_offset_min": 0, "ended_at": None, "observed_at": now,
        "title": f"Commit {mark}", "payload": json.dumps({"body": f"body {mark}", "files": [f"src/{mark}.py"]}),
        "payload_ref": None, "content_hash": mark})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    def call(name, args=None):
        reply = layer.call_tool(name, args or {})
        return "\n".join(c.get("text", "") for c in reply["content"]), reply.get("isError")

    saved, _ = call("propose_claim", {"type": "decision", "text": f"Decision {mark}", "project": "forget-test",
                                      "about_day": DAY, "evidence": [
                                          {"event_id": event_id, "quote": f"quote {mark}"},
                                          {"artifact_id": "gmail:" + secrets.token_hex(8), "artifact_kind": "message", "title": f"Mail {mark}",
                                           "read_at": now, "quote": f"mail quote {mark}"}]})
    claim_id = json.loads(saved[saved.index("\n") + 1:saved.rindex("\n")])["claim_id"]
    call("propose_wiki_update", {"page": "forget-test", "base_version": 0, "reason": "forget test", "summary": "A page for the forget test.",
                                 "sections": [{"id": "overview", "blocks": [
                                     {"text": f"Statement {mark}.", "cites": [{"claim_id": claim_id}]}]}]})
    call("search", {"query": mark})                      # a logged search that finds it
    call("search", {"query": f"{mark} nothingmatchesthis", "kinds": ["app_usage"]})  # one that finds nothing
    db.execute("INSERT INTO claim_checks (claim_id, version, checked_at, model, verdict, said, quote, quote_found, evidence, why)"
               " VALUES (?, 1, ?, 'test', 'supported', 'supported', ?, 1, 'local', ?)", (claim_id, now, f"quote {mark}", f"why {mark}"))
    # A Chat card showing the claim, as the review posts it.
    db.execute("INSERT INTO review_batches (id, day, space, posted_at, status) VALUES ('rvb_forget', ?, 'spaces/x', ?, 'open')", (DAY, now))
    db.execute("INSERT INTO review_messages (name, batch_id) VALUES ('spaces/x/messages/card1', 'rvb_forget')")
    db.execute("INSERT INTO review_items (id, batch_id, claim_id, version, position, message) VALUES ('rvi_forget', 'rvb_forget', ?, 1, 1,"
               " 'spaces/x/messages/card1')", (claim_id,))
    chat = FakeChat()
    chat.cards["spaces/x/messages/card1"] = f"card showing Decision {mark}"
    # Copies, the site, and a note in a vault.
    snapshot = eval_numbers.snapshot()
    backup = paths.STORE_PATH.with_name("store.db.bak-v1")
    shutil.copy(paths.STORE_PATH, backup)
    run_contract.FAILED_RUNS.mkdir(mode=0o700, parents=True, exist_ok=True)
    (run_contract.FAILED_RUNS / "eod-1-20260115T193000.jsonl").write_text(json.dumps({"text": f"read Commit {mark}"}) + "\n")
    site = work / "site"
    wiki_site.build(db, site)
    vault = work / "vault"
    (vault / "Work" / "Daily" / DAY).mkdir(parents=True)
    note = vault / "Work" / "Daily" / DAY / f"{DAY} Forget test.md"
    note.write_text(f"- Decision {mark} #claim/decision ^clm-{claim_id.removeprefix('clm_')}\n")
    store.set_setting(db, "eod.vault", str(vault))
    store.set_setting(db, "eod.folder", "Work")

    def in_site():
        return any(mark in p.read_text(errors="replace") for p in site.rglob("*") if p.is_file())

    def in_tables():
        found = []
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        for table in tables:
            try:
                rows = db.execute(f'SELECT * FROM "{table}"').fetchall()
            except sqlite3.DatabaseError:
                continue
            if any(mark.encode() in (v if isinstance(v, bytes) else str(v).encode()) for row in rows for v in tuple(row)):
                found.append(table)
        return found

    def in_tools():
        found = []
        # search goes last: when it finds nothing, the layer records my own query as a miss.
        for name, args in (("get_day", {"day": DAY}), ("list_unconfirmed", {}),
                           ("get_project", {"project": "forget-test"}), ("get_evidence", {"event_id": event_id}),
                           ("get_wiki_page", {"page": "forget-test", "sections": ["overview"]}), ("get_wiki_page", {}),
                           ("get_week", {"week_of": DAY}), ("get_metrics", {}), ("search", {"query": mark})):
            layer.log_searches = False
            text, _ = call(name, args)
            if name == "search":  # its result repeats my own query; look at what it found
                data = json.loads(text[text.index("\n") + 1:text.index("\n</data>")])
                text = json.dumps(data.get("results"))
            if mark in text:
                found.append(name)
                if os.environ.get("PWI_FORGET_DEBUG"):
                    i = text.index(mark)
                    print("DEBUG", name, text[max(0, i - 300):i + 60], file=sys.stderr)
        return sorted(set(found))

    def in_files():
        return [p.name for p in sorted(paths.STORE_PATH.parent.glob("store.db*")) if ".bak-" not in p.name
                and mark.encode() in p.read_bytes()]

    planted = {"tools": bool(in_tools()), "tables": bool(in_tables()), "file": bool(in_files()),
               "site": in_site(), "snapshot": snapshot.exists(), "backup": backup.exists(),
               "transcript": bool(run_contract.transcripts())}

    # Delete, as the frontend does: the event, and the claim that relies on it.
    admin.delete(db, [{"type": "event", "id": event_id}], {claim_id: "delete"})
    review.refresh(db, chat)
    wiki_site.build(db, site)
    db.close()
    db = store.connect(paths.STORE_PATH)
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    # Known limit first: a search that found nothing holds the marker in its words and isn't tied to any item.
    # Note whether it's still there, then take it out, so everything below is only what the delete should remove.
    nothing_found = bool(db.execute("SELECT 1 FROM search_misses WHERE query LIKE ?", (f"%{mark}%",)).fetchone()
                         or db.execute("SELECT 1 FROM search_log WHERE found = 0 AND query LIKE ?", (f"%{mark}%",)).fetchone())

    def clean_misses():
        db.execute("DELETE FROM search_misses")
        db.execute("DELETE FROM search_log WHERE found = 0")
        store.scrub(db)

    clean_misses()
    tools = in_tools()
    clean_misses()  # the check's own search for the marker found nothing, which the layer recorded
    tables = in_tables()

    def bytes_left():
        return in_files()

    places = [
        ("Claude's tools", tools, "a tool still returns it"),
        ("tables and search indexes", tables, "rows still hold it"),
        ("the bytes of the store's files", bytes_left(),
         "deleted rows weren't overwritten, or the write-ahead log still holds them"),
        ("the static wiki site", ["site"] if in_site() else [], "the rebuilt site still shows it"),
        ("frozen copies for the evaluation", [p.name for p in eval_numbers.snapshots()], "a copy with it still exists"),
        ("pre-upgrade backups", [p.name for p in store.backups(paths.STORE_PATH)], "a backup with it still exists"),
        ("kept transcripts of failed runs", [p.name for p in run_contract.transcripts()], "a transcript that may hold it still exists"),
        ("the Chat card", ["card"] if mark in chat.cards["spaces/x/messages/card1"] else [], "the card wasn't redrawn"),
    ]
    listed = admin.notes_to_clean(db)
    report = {
        "planted_everywhere": all(planted.values()), "planted": planted,
        "places": [{"place": place, "gone": not found, "found": found, "problem": problem if found else None}
                   for place, found, problem in places],
        "vault": {"note_listed_for_me": bool(listed), "notes": listed,
                  "why": "The vault is mine: the layer doesn't edit it, it lists the notes that still mention a deleted claim."},
        "known_limits": [
            {"what": "searches that found nothing", "still_there": nothing_found,
             "why": "Such a search isn't tied to any item, so a delete can't find it. Its words stay until retention "
                    "(90 days) or pwi searches clear."},
            {"what": "page summaries, key terms and my notes in the wiki", "still_there": None,
             "why": "They describe a whole page, not one item, so a delete can't tell whether they mention it. "
                    "Check the page in the frontend after deleting something sensitive."}],
    }
    report["ok"] = report["planted_everywhere"] and all(p["gone"] for p in report["places"]) and report["vault"]["note_listed_for_me"]
    print(json.dumps(report))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--inner":
        inner(Path(sys.argv[2]))
    else:
        raise SystemExit("usage: eval_forget.py --inner WORK_DIR (run by pwi eval forget)")
