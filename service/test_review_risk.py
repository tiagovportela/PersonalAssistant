"""Checks that the review asks fewer, better questions (docs/sota_plan.md, step 5.3): the claims with most to settle
one by one and first, each project's low-risk claims together, and a number of questions that follows how many I
really answer.

Run: python3 -I service/test_review_risk.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-review-risk-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import handlers  # noqa: E402
import paths  # noqa: E402
import review  # noqa: E402
import review_risk  # noqa: E402
import store  # noqa: E402

DAY = "2026-11-27"
SPACE = "spaces/dm"
ME = {"name": "users/42", "email": "me@acme.com", "type": "HUMAN"}
MINE = {"name": "users/42", "email": "me@acme.com"}


class FakeChat:
    def __init__(self):
        self.messages = {}

    def post(self, space, body, mid=None):
        name = f"{space}/messages/{mid}"
        self.messages[name] = body
        return {"name": name}

    def update(self, name, body, mask=None):
        self.messages[name] = body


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
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('billing', 'Billing', ?), ('maps', 'Maps', ?), ('ops', 'Ops', ?)", (now, now, now))
    for n in range(30):
        mine = n != 20
        db.execute(store.UPSERT_EVENT, {
            "id": f"git:commit:c{n}", "source_id": 1, "type": "git.commit", "actor": "me" if mine else "rui@acme.com",
            "project_id": "maps" if 10 <= n < 12 else "ops" if n == 12 else "billing", "occurred_at": now, "utc_offset_min": 0, "ended_at": None,
            "observed_at": now, "title": f"Change number {n}", "payload": json.dumps({"body": "", "files": []}),
            "payload_ref": None, "content_hash": f"c{n}"})
    store.set_setting(db, "chat_app.space", SPACE)
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    def propose(text, n, kind="fact", project="billing", evidence=None, **extra):
        reply = layer.call_tool("propose_claim", {"type": kind, "text": text, "project": project,
                                                  "evidence": [evidence or {"event_id": f"git:commit:c{n}"}], **extra})
        body = reply["content"][0]["text"]
        return json.loads(body[body.index("\n") + 1:body.rindex("\n")])["claim_id"]

    subjects = ["invoice export", "tax rounding", "refund window", "dunning schedule", "currency list"]
    facts = [propose(f"The {subject} was reworked in the billing module.", n) for n, subject in enumerate(subjects)]
    maps = [propose(f"Map layer {name} loads from the tile cache.", 10 + n, project="maps") for n, name in enumerate(("roads", "terrain"))]
    lone = propose("An unrelated note about fonts.", 12, project="ops", kind="decision")
    promise = propose("Send the invoice numbers to Ana.", 6, kind="commitment",
                      evidence={"event_id": "git:commit:c6", "quote": "Change number 6"}, owner="me")
    online = propose("Finance wants monthly statements.", 7, evidence={
        "artifact_id": "gmail:m1", "artifact_kind": "message", "title": "Re: statements", "read_at": now, "quote": "monthly please"})
    colleague = propose("Rui moved the scheduler to cron.", 20)
    old_value = propose("Retries happen 3 times.", 8, kind="decision", subject="billing", relation="retries")
    new_value = propose("Retries happen 5 times.", 9, kind="decision", subject="billing", relation="retries")

    waiting = review.pending(db)
    by_id = {c["claim_id"]: c for c in waiting}
    why = lambda claim_id: review_risk.reasons(by_id[claim_id])  # noqa: E731
    check("a claim resting only on my own work has nothing to settle; a commitment, others' evidence and a replacement do",
          why(facts[0]) == [] and why(promise) == ["commitment"] and why(online) == ["others"] and why(colleague) == ["others"]
          and why(new_value) == ["replaces"] and why(old_value) == [])

    questions = review_risk.plan(db, waiting)
    alone = [q for q in questions if not q["grouped"]]
    together = [q for q in questions if q["grouped"]]
    check("the claims with something to settle come first, one by one, the most pressing at the top",
          [q["claims"][0]["claim_id"] for q in alone[:5]] == [new_value, old_value, promise, online, colleague]
          and alone[1]["why"] == ["contradiction"])
    check("each project's low-risk claims are one question, the largest group first; a single one keeps its own buttons",
          [(q["project"], len(q["claims"])) for q in together] == [("billing", 5), ("maps", 2)]
          and [q["claims"][0]["claim_id"] for q in alone[5:]] == [lone])
    check("thirteen claims take eight questions", len(waiting) == 13 and len(questions) == 8)
    review_risk.GROUP_MAX = 4
    check("a long list is split, so no card asks me to wave through too many at once",
          [len(q["claims"]) for q in review_risk.plan(db, waiting) if q["project"] == "billing" and not q["why"]] == [4, 1])
    review_risk.GROUP_MAX = 8

    # The cards
    app = FakeChat()
    posted = review.post_batch(db, app, DAY)
    check("the review posts every claim, and says how many are listed together",
          posted["posted"] == 13 and posted["questions"] == 8 and posted["together"] == 7
          and "7 from your own work are listed by project" in app.messages[f"{SPACE}/messages/{review.message_id(posted['batch'], 0)}"]["text"])
    item = lambda claim_id: db.execute("SELECT * FROM review_items WHERE claim_id = ?", (claim_id,)).fetchone()  # noqa: E731
    text = lambda claim_id: json.dumps(app.messages[item(claim_id)["message"]])  # noqa: E731
    check("single claims share a card, a group has a card to itself, named after its project",
          item(new_value)["card"] == item(promise)["card"] == item(colleague)["card"] != item(facts[0])["card"]
          and len({item(f)["card"] for f in facts}) == 1 and item(maps[0])["card"] not in (item(facts[0])["card"], item(lone)["card"])
          and '"title": "Billing: claims' in text(facts[0]) and '"title": "Maps: claims' in text(maps[0]))
    group_card = text(facts[0])
    check("a group's card lists each claim with its evidence and an Open button, and one button confirms them",
          all(f"The {s} was reworked" in group_card for s in subjects) and "Change number 0" in group_card
          and group_card.count('"function": "open"') == 5 and "Confirm these 5" in group_card
          and '"function": "retract"' not in group_card)
    check("a claim asked one by one keeps its evidence and all four buttons",
          all(f'"function": "{f}"' in text(promise) for f in ("confirm", "correct", "dispute", "retract")))

    def click(claim_id, function, user=ME):
        it = item(claim_id)
        return review.handle(db, app, {"type": "CARD_CLICKED", "user": user, "space": {"name": SPACE, "spaceType": "DIRECT_MESSAGE",
                                                                                      "singleUserBotDm": True},
                                       "message": {"name": it["message"]},
                                       "common": {"invokedFunction": function, "parameters": {"item": it["id"]}}}, MINE)

    status = lambda claim_id: db.execute("SELECT status, changed_by FROM current_claims WHERE id = ?", (claim_id,)).fetchone()[:]  # noqa: E731
    check("someone else's click on a group confirms nothing",
          "dropped" in click(facts[0], "confirm_group", user={**ME, "name": "users/7"}) and status(facts[0])[0] == "proposed")
    check("opening one claim takes it out of the group and gives it its own buttons",
          click(facts[1], "open").endswith("opened") and item(facts[1])["grouped"] == 0
          and "Confirm these 4" in text(facts[0]) and '"function": "retract"' in text(facts[1]))
    check("which I can then answer on its own", click(facts[1], "retract").endswith("retracted") and status(facts[1])[0] == "retracted")
    check("one click confirms the claims still listed, each as my own answer",
          click(facts[0], "confirm_group") == "4 of 4 claims confirmed together"
          and all(status(f) == ("supported", "me") for f in [*facts[:1], *facts[2:]]) and status(old_value)[0] == "proposed"
          and status(facts[1])[0] == "retracted" and status(maps[0])[0] == "proposed")
    check("and the card then shows each as confirmed, with no group left",
          text(facts[0]).count("Confirmed") == 4 and "confirm_group" not in text(facts[0]))
    check("a second click on the same group does nothing", click(facts[0], "confirm_group") == "0 of 0 claims confirmed together")
    writes_before = db.execute("SELECT COUNT(*) FROM claim_versions").fetchone()[0]
    layer.call_tool("update_claim", {"claim_id": maps[0], "text": "Map layer roads loads from the tile cache, reworded.", "reason": "clearer"})
    check("a claim that changed since the card was posted isn't confirmed by the group's button",
          click(maps[0], "confirm_group") == "1 of 2 claims confirmed together" and status(maps[0])[0] == "proposed"
          and status(maps[1]) == ("supported", "me") and db.execute("SELECT COUNT(*) FROM claim_versions").fetchone()[0] == writes_before + 2)

    # The day's number of questions
    db.execute("DELETE FROM review_items")
    db.execute("INSERT INTO review_batches (id, day, space, posted_at, status) VALUES ('rvb_h', ?, ?, ?, 'answered')", (DAY, SPACE, now))
    check("before I've answered anything, it asks the starting number", review_risk.cap(db) == review_risk.START)

    def answered(day, singles, group=0):
        for n in range(singles + group):
            db.execute("INSERT INTO review_items (id, batch_id, position, claim_id, version, card, grouped, answer, answered_at)"
                       " VALUES (?, 'rvb_h', ?, ?, 1, ?, ?, 'confirmed', ?)",
                       (f"rvi_{day}_{n}", int(day[-2:]) * 100 + n, promise, 9 if n >= singles else n, int(n >= singles),
                        f"{day}T19:40:00Z"))

    today = store.now()[:10]
    answered(today, 4)
    check("after a day of few answers, it asks no fewer than the floor", review_risk.cap(db) == review_risk.LEAST)
    db.execute("DELETE FROM review_items")
    answered(today, 16, group=6)
    check("a group answered with one click counts as one question: 17 answered asks about 22",
          review_risk.cap(db) == 22)
    db.execute("DELETE FROM review_items")
    answered(today, 60)
    check("and it never asks more than the ceiling", review_risk.cap(db) == review_risk.MOST)
    print("\nAll review question checks passed.")


if __name__ == "__main__":
    main()
