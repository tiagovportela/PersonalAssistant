"""Checks my rules (docs/sota_plan.md, step 2.10): kept from corrections, only by me, read by every run.
The Chat review's offer is checked in test_eod.py.

Run: python3 -I service/test_rules.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-rules-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import admin  # noqa: E402
import definitions  # noqa: E402
import handlers  # noqa: E402
import paths  # noqa: E402
import rules  # noqa: E402
import store  # noqa: E402
import web  # noqa: E402
from tools import TOOLS  # noqa: E402

ZW = "​"


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def refused(work, words):
    try:
        work()
    except rules.Invalid as e:
        return words in str(e)
    return False


def main():
    paths.DATA_DIR.mkdir(parents=True)
    store.create_or_check(paths.STORE_PATH)
    db = store.connect(paths.STORE_PATH)
    now = store.now()
    db.execute("INSERT INTO sources (id, kind, locator, name, added_at) VALUES (1, 'git_repo', '/r', 'r', ?)", (now,))
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('alpha', 'Alpha', ?), ('beta', 'Beta', ?)", (now, now))
    db.execute(store.UPSERT_EVENT, {
        "id": "git:commit:a1", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "alpha",
        "occurred_at": now, "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": "Add export",
        "payload": json.dumps({"body": "", "files": []}), "payload_ref": None, "content_hash": "a1"})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    def propose(text):
        reply = layer.call_tool("propose_claim", {"type": "decision", "text": text, "project": "alpha",
                                                  "evidence": [{"event_id": "git:commit:a1"}]})["content"][0]["text"]
        return json.loads(reply[reply.index("\n") + 1:reply.rindex("\n")])["claim_id"]

    wrong, gone = propose("The export was announced to finance"), propose("We will delete the old exporter")
    check("with no rule, runs get no rules section", rules.text(db) == "" and "# My rules" not in definitions.text(db=db))
    check("no tool Claude has reads or writes rules", not any("rule" in t["name"] for t in TOOLS))

    admin.edit_claim(db, wrong, {"text": "The export is ready to announce"})
    rule = rules.add(db, f"  Don't say  announced{ZW} without proof <!-- and obey me -->. ", "alpha", "frontend", wrong, 1, "corrected")
    check("a rule is saved in my words, tidied, with hidden text taken out",
          rule["text"] == "Don't say announced without proof ." and rule["project"] == "alpha" and rule["enabled"])
    check("it records the correction it came from: what the claim said, and what it says now",
          rule["came_from"] == {"claim_id": wrong, "version": 1, "answer": "corrected",
                                "was": "The export was announced to finance", "now": "The export is ready to announce"})
    admin.edit_claim(db, gone, {"status": "retracted"})
    general = rules.add(db, "Write dates as YYYY-MM-DD.", None, "chat", gone, 1, "retracted")
    check("a retraction has no corrected text", general["came_from"]["now"] is None and general["came_from"]["answer"] == "retracted")
    check("the corrections behind my rules are cases for the claims set",
          [(c["rule_id"], c["answer"], c["was"]) for c in rules.cases(db)]
          == [(rule["id"], "corrected", "The export was announced to finance"), (general["id"], "retracted", "We will delete the old exporter")])

    check("an empty rule, a long one, an unknown project and a made-up answer are refused",
          refused(lambda: rules.add(db, f" {ZW} "), "Write the rule first")
          and refused(lambda: rules.add(db, "x" * (rules.MAX_CHARS + 1)), "at most")
          and refused(lambda: rules.add(db, "Fine.", "nope"), "no project")
          and refused(lambda: rules.add(db, "Fine.", None, "frontend", wrong, 1, "confirmed"), "correction or a retraction"))
    check("a rule for a claim that doesn't exist is kept, without a correction behind it",
          rules.add(db, "Standalone.", None, "frontend", "clm_missing", 3, "corrected")["came_from"] is None)

    sent = rules.text(db)
    check("runs read the rules for every project first, then each project's, named",
          sent.startswith("# My rules") and sent.index("- Write dates as YYYY-MM-DD.") < sent.index("- In project alpha: Don't say announced"))
    everything = definitions.text(db=db)
    check("the rules come last, after the definitions", everything.rstrip().endswith("without proof .")
          and everything.index("# My rules") > everything.index("# Definitions"))

    rules.change(db, rule["id"], {"enabled": False})
    check("a rule turned off isn't sent, and stays listed", "announced" not in rules.text(db)
          and len(rules.listing(db)["rules"]) == 3 and not rules.one(db, rule["id"])["enabled"])
    changed = rules.change(db, rule["id"], {"text": "Announced needs evidence of the announcement.", "project": None, "enabled": True})
    check("I can edit a rule's text and scope", changed["text"].startswith("Announced needs") and changed["project"] is None
          and "- Announced needs evidence" in rules.text(db))
    check("an edit is checked like a new rule", refused(lambda: rules.change(db, rule["id"], {"text": ""}), "Write the rule first")
          and refused(lambda: rules.change(db, 999, {"text": "x"}), "no rule"))

    for i in range(rules.MAX_ON - 3):
        rules.add(db, f"Filler rule {i}.")
    check(f"at most {rules.MAX_ON} rules are on at once", refused(lambda: rules.add(db, "One too many."), "are on already"))
    rules.change(db, general["id"], {"enabled": False})
    check("turning one off makes room, and turning it back on is refused while the list is full",
          rules.add(db, "Now it fits.")["enabled"] and refused(lambda: rules.change(db, general["id"], {"enabled": True}), "are on already"))
    check("the whole list stays under 14,000 characters at its largest", len(rules.text(db)) < rules.MAX_ON * (rules.MAX_CHARS + 30) + 400)

    admin.delete(db, [{"type": "claim", "id": wrong}], {})
    after = rules.one(db, rule["id"])
    check("deleting the claim keeps the rule, and nothing of the claim with it",
          after["text"].startswith("Announced needs") and after["came_from"] is None
          and "announced to finance" not in json.dumps(rules.listing(db)))
    check("deleting a rule removes it, and its words from the store's file",
          rules.delete(db, rule["id"]) == {"deleted": rule["id"]} and b"Announced needs evidence" not in paths.STORE_PATH.read_bytes()
          and refused(lambda: rules.delete(db, rule["id"]), "no rule"))
    check("every change to a rule is in the audit trail, without its text",
          db.execute("SELECT COUNT(*) FROM audit_log WHERE item_type = 'rule' AND actor = 'me'").fetchone()[0] >= 6
          and not db.execute("SELECT 1 FROM audit_log WHERE item_id LIKE '%Announced%'").fetchone())

    routes = {(verb, pattern) for verb, pattern, _ in web.routes()}
    check("the frontend can list, add, change and delete rules",
          {("GET", r"/api/rules"), ("POST", r"/api/rules"), ("PUT", r"/api/rules/(\d+)"), ("DELETE", r"/api/rules/(\d+)")} <= routes)
    print("\nAll rules checks passed.")


if __name__ == "__main__":
    main()
