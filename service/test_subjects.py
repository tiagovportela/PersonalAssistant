"""Checks subjects and replacements (docs/sota_plan.md, step 2.4): a decision or fact can say what it's about; a new
claim on the same pair is offered as a replacement; only my answer retires the old one; both then show the other.

Run: python3 -I service/test_subjects.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-subjects-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import admin  # noqa: E402
import handlers  # noqa: E402
import paths  # noqa: E402
import review  # noqa: E402
import store  # noqa: E402
import subjects  # noqa: E402
import web  # noqa: E402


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
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('billing', 'Billing', ?), ('maps', 'Maps', ?)", (now, now))
    for n in range(8):
        db.execute(store.UPSERT_EVENT, {
            "id": f"git:commit:c{n}", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "billing" if n < 6 else "maps",
            "occurred_at": now, "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": f"Change {n}",
            "payload": json.dumps({"body": "", "files": []}), "payload_ref": None, "content_hash": f"c{n}"})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    def call(name, args):
        text = layer.call_tool(name, args)["content"][0]["text"]
        return json.loads(text[text.index("\n") + 1:text.rindex("\n")]) if text.startswith("<data") else {"error": text}

    def propose(text, n, kind="decision", project="billing", **extra):
        return call("propose_claim", {"type": kind, "text": text, "project": project, "evidence": [{"event_id": f"git:commit:c{n}"}], **extra})

    check("names match without case, accents or punctuation, and not on word overlap",
          subjects.key(" Retry-Policy ") == subjects.key("retry policy") == "retry policy"
          and subjects.key("Política de Repetição") == "politica de repeticao" and subjects.key("retry") != subjects.key("retry policy"))

    old = propose("Failed charges are retried 3 times.", 0, subject="billing-service", relation="retry policy", true_from="2026-10-01")
    check("a decision can say what it's about; alone, it replaces nothing", old.get("created") and "same_subject" not in old)
    listed = next(c for c in call("list_unconfirmed", {})["claims"] if c["claim_id"] == old["claim_id"])
    check("results show a claim's subject, relation and since when",
          (listed["subject"], listed["relation"], listed["true_from"]) == ("billing-service", "retry policy", "2026-10-01"))

    for bad, why in (({"subject": "billing-service"}, "go together"), ({"subject": "x" * 81, "relation": "y"}, "at most 80"),
                     ({"subject": "a", "relation": "b", "true_from": "next week"}, "true_from"), ({"subject": "!!", "relation": "b"}, "go together")):
        refused = propose("Something else entirely.", 1, **bad)
        check(f"a bad pair is refused ({why})", why in refused.get("error", ""))
    check("a commitment or a blocker takes no subject",
          "for decisions and facts" in propose("Waiting for the bank.", 1, kind="blocker", subject="bank", relation="answer").get("error", ""))

    # Look-alikes that aren't the same thing
    other_relation = propose("Failed charges are logged for 90 days.", 1, subject="billing-service", relation="log retention")
    other_project = propose("Tile requests are retried 3 times.", 6, project="maps", subject="Billing-Service", relation="Retry policy")
    no_pair = propose("Failed charges are retried a few times before giving up.", 2)
    check("the same subject with another relation, the same pair on another project, and a similar sentence with no pair replace nothing",
          all(c.get("created") and "same_subject" not in c for c in (other_relation, other_project, no_pair)))

    # The same pair: offered, never applied by the layer
    new = propose("Failed charges are retried 5 times, with backoff.", 3, subject="Billing service", relation="Retry Policy")
    check("a new claim on the same pair comes back with the claim it may replace, and what to do",
          [s["claim_id"] for s in new["same_subject"]] == [old["claim_id"]] and new["same_subject"][0]["label"] == "unconfirmed"
          and "Don't link or change them yourself" in new["hint_same_subject"])
    status = lambda claim_id: db.execute("SELECT status FROM current_claims WHERE id = ?", (claim_id,)).fetchone()[0]  # noqa: E731
    check("nothing is retired until I answer", status(old["claim_id"]) == "proposed"
          and db.execute("SELECT answer FROM replacements").fetchall()[0][0] is None)
    waiting = next(c for c in call("list_unconfirmed", {})["claims"] if c["claim_id"] == new["claim_id"])
    check("results say which claims it may replace", waiting["may_replace"] == [old["claim_id"]])

    # The review card
    db.execute("INSERT INTO review_batches (id, day, space, posted_at, status) VALUES ('rvb_1', '2026-11-27', 'spaces/x', ?, 'open')", (now,))
    db.execute("INSERT INTO review_items (id, batch_id, claim_id, version, position) VALUES ('rvi_new', 'rvb_1', ?, 1, 1),"
               " ('rvi_plain', 'rvb_1', ?, 1, 2)", (new["claim_id"], no_pair["claim_id"]))
    item = lambda item_id: db.execute("SELECT * FROM review_items WHERE id = ?", (item_id,)).fetchone()  # noqa: E731
    card = json.dumps(review.section(db, item("rvi_new"), "2026-11-27"))
    check("the card shows the old value beside the new one, and asks: replaces it, or both hold",
          "Same subject: Billing service" in card and "retried 3 times" in card
          and '"function": "confirm_replace"' in card and "both hold" in card)
    check("a claim that replaces nothing keeps its plain Confirm",
          "confirm_replace" not in json.dumps(review.section(db, item("rvi_plain"), "2026-11-27")))
    check("my click retires the old claim and confirms the new one", review.apply(db, item("rvi_new"), "confirm_replace") == "confirmed"
          and status(new["claim_id"]) == "supported" and status(old["claim_id"]) == "superseded"
          and db.execute("SELECT reason, changed_by FROM current_claims WHERE id = ?", (old["claim_id"],)).fetchone()[:] == (f"replaced by {new['claim_id']}", "me"))
    check("each shows the other", subjects.pointers(db, new["claim_id"]) == {"replaces": [old["claim_id"]]}
          and subjects.pointers(db, old["claim_id"]) == {"replaced_by": [new["claim_id"]]})
    project = json.dumps(call("get_project", {"project": "billing"}))
    found = json.dumps(call("search", {"query": "failed charges retried"}).get("results"))
    check("Claude now gets the current value only, with a pointer to what it replaced",
          "retried 5 times" in project and "retried 3 times" not in project and f'"replaces": ["{old["claim_id"]}"]' in project
          and "Failed charges are retried 3 times" not in found and "retried 5 times" in found)
    check("the old claim keeps its history", db.execute("SELECT COUNT(*) FROM claim_versions WHERE claim_id = ?", (old["claim_id"],)).fetchone()[0] == 2)

    # Both hold, and the frontend's answer
    third = propose("Failed charges are retried 7 times for enterprise accounts.", 4, subject="billing-service", relation="retry policy")
    check("the next claim on the pair is offered against the current value only",
          [s["claim_id"] for s in third["same_subject"]] == [new["claim_id"]])
    listed = {c["claim_id"]: c for c in admin.claims(db)}
    check("the frontend's list shows what each claim replaced, was replaced by, or may replace",
          listed[new["claim_id"]]["replaces"][0]["text"].startswith("Failed charges are retried 3")
          and listed[old["claim_id"]]["replaced_by"][0]["claim_id"] == new["claim_id"]
          and listed[third["claim_id"]]["may_replace"][0]["claim_id"] == new["claim_id"] and listed[third["claim_id"]]["subject"] == "billing-service")
    check("saying both hold retires nothing, and the question isn't asked again",
          admin.answer_replacement(db, third["claim_id"], False) == {"retired": []} and status(new["claim_id"]) == "supported"
          and not subjects.waiting(db, third["claim_id"]))
    try:
        admin.answer_replacement(db, third["claim_id"], True)
        check("a second answer is refused", False)
    except admin.Invalid as e:
        check("a second answer is refused", "Nothing is waiting" in str(e))
    fourth = propose("Failed charges are retried 9 times.", 5, subject="billing-service", relation="retry policy")
    check("answering yes in the frontend retires every current claim on the pair",
          sorted(admin.answer_replacement(db, fourth["claim_id"], True)["retired"]) == sorted([new["claim_id"], third["claim_id"]])
          and status(third["claim_id"]) == "superseded")
    check("the frontend has the route", ("POST", r"/api/claims/([^/]+)/replace") in {(v, p) for v, p, _ in web.routes()})

    # Deleting
    admin.delete(db, [{"type": "claim", "id": fourth["claim_id"]}], {})
    check("deleting a claim removes its subject and its waiting replacements with it",
          not db.execute("SELECT 1 FROM claim_subjects WHERE claim_id = ?", (fourth["claim_id"],)).fetchone()
          and not db.execute("SELECT 1 FROM replacements WHERE new_claim_id = ?", (fourth["claim_id"],)).fetchone()
          and db.execute("PRAGMA foreign_key_check").fetchall() == [])
    print("\nAll subject checks passed.")


if __name__ == "__main__":
    main()
