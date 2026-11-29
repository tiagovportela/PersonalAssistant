"""My rules, kept from corrections (docs/sota_plan.md, step 2.10, gap G19).

When I correct or retract a claim, the review offers to keep the reason as a short rule, for the claim's project or
for every project. A rule:

- exists only after my click, in the Chat review or the frontend, and says what I typed. No tool Claude has can
  add, change or read the table; Claude only gets the rules as part of its instructions;
- records the correction it came from: the claim, the version that was wrong, and whether I corrected or retracted
  it. That pair (wrong version, what I did) is a case for the claims set: `cases` lists them;
- can be edited, turned off and deleted in the frontend. Deleting the claim it came from keeps the rule.

Every run reads the rules that are on, after the definitions. Hidden text is taken out when a rule is saved, a rule
is at most MAX_CHARS long, and at most MAX_ON are on at once, so the list can't crowd out everything else.
"""

import clean
import store

MAX_CHARS = 300
MAX_ON = 40
ANSWERS = ("corrected", "retracted")


class Invalid(Exception):
    """A rule that can't be saved as asked. The message is shown to me."""


def tidy(text):
    text = " ".join((clean.clean_text(text) if isinstance(text, str) else "").split())
    if not text:
        raise Invalid("Write the rule first: one sentence saying what to do, or not to do.")
    if len(text) > MAX_CHARS:
        raise Invalid(f"A rule is at most {MAX_CHARS} characters; this one has {len(text)}. Say it shorter.")
    return text


def check_project(db, project):
    if project and db.execute("SELECT 1 FROM projects WHERE id = ?", (project,)).fetchone() is None:
        raise Invalid(f"There's no project {project}.")
    return project or None


def room(db, besides=None):
    on = db.execute("SELECT COUNT(*) FROM rules WHERE enabled = 1 AND id IS NOT ?", (besides,)).fetchone()[0]
    if on >= MAX_ON:
        raise Invalid(f"{MAX_ON} rules are on already. Turn one off or delete it first: a longer list gets followed less.")


def audit(db, rule_id):
    db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id) VALUES (?, 'me', 'settings', 'rule', ?)",
               (store.now(), str(rule_id)))


def add(db, text, project=None, made_in="frontend", claim_id=None, version=None, answer=None):
    """Saves a rule I wrote. With a claim, it records the correction it came from. Returns the rule."""
    text, project = tidy(text), check_project(db, project)
    if answer is not None and answer not in ANSWERS:
        raise Invalid("A rule comes from a correction or a retraction.")
    room(db)
    if claim_id and db.execute("SELECT 1 FROM claims WHERE id = ?", (claim_id,)).fetchone() is None:
        claim_id = version = answer = None
    now = store.now()
    rule_id = db.execute("INSERT INTO rules (text, project_id, claim_id, version, answer, made_in, created_at, changed_at)"
                         " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (text, project, claim_id, version if claim_id else None, answer if claim_id else None,
                          made_in, now, now)).lastrowid
    audit(db, rule_id)
    return one(db, rule_id)


def change(db, rule_id, changes):
    """My edit of a rule: its text, its project (None for all) or whether it's on."""
    rule = db.execute("SELECT * FROM rules WHERE id = ?", (rule_id,)).fetchone()
    if rule is None:
        raise Invalid(f"There's no rule {rule_id}.")
    if not isinstance(changes, dict):
        raise Invalid("Send the fields to change.")
    text = tidy(changes["text"]) if "text" in changes else rule["text"]
    project = check_project(db, changes["project"]) if "project" in changes else rule["project_id"]
    enabled = int(bool(changes["enabled"])) if "enabled" in changes else rule["enabled"]
    if enabled and not rule["enabled"]:
        room(db, besides=rule_id)
    db.execute("UPDATE rules SET text = ?, project_id = ?, enabled = ?, changed_at = ? WHERE id = ?",
               (text, project, enabled, store.now(), rule_id))
    audit(db, rule_id)
    return one(db, rule_id)


def delete(db, rule_id):
    if db.execute("DELETE FROM rules WHERE id = ?", (rule_id,)).rowcount == 0:
        raise Invalid(f"There's no rule {rule_id}.")
    audit(db, rule_id)
    store.scrub(db)  # a deleted rule's words don't stay in the file
    return {"deleted": rule_id}


def came_from(db, rule):
    """The correction behind a rule, while its claim exists: what the wrong version said, and what it says now."""
    if not rule["claim_id"]:
        return None
    wrong = db.execute("SELECT text FROM claim_versions WHERE claim_id = ? AND version = ?",
                       (rule["claim_id"], rule["version"])).fetchone()
    now = db.execute("SELECT text, status FROM current_claims WHERE id = ?", (rule["claim_id"],)).fetchone()
    if wrong is None or now is None:
        return None
    return {"claim_id": rule["claim_id"], "version": rule["version"], "answer": rule["answer"], "was": wrong["text"],
            "now": None if rule["answer"] == "retracted" or now["text"] == wrong["text"] else now["text"]}


def as_item(db, rule):
    return {"id": rule["id"], "text": rule["text"], "project": rule["project_id"], "enabled": bool(rule["enabled"]),
            "made_in": rule["made_in"], "created_at": rule["created_at"], "changed_at": rule["changed_at"],
            "came_from": came_from(db, rule)}


def one(db, rule_id):
    return as_item(db, db.execute("SELECT * FROM rules WHERE id = ?", (rule_id,)).fetchone())


def listing(db):
    """What the frontend shows: every rule, newest first, with the limits."""
    return {"rules": [as_item(db, r) for r in db.execute("SELECT * FROM rules ORDER BY id DESC")],
            "max_chars": MAX_CHARS, "max_on": MAX_ON,
            "projects": [{"id": p["id"], "name": p["name"]} for p in db.execute("SELECT id, name FROM projects ORDER BY name")]}


def for_claim(db, claim_id, version):
    """The rule kept from this correction, if any."""
    return db.execute("SELECT * FROM rules WHERE claim_id = ? AND version = ? ORDER BY id LIMIT 1", (claim_id, version)).fetchone()


def cases(db):
    """The corrections behind my rules, for the claims set: a version I said was wrong, and what I did about it."""
    found = []
    for rule in db.execute("SELECT * FROM rules WHERE claim_id IS NOT NULL ORDER BY id"):
        case = came_from(db, rule)
        if case:
            found.append({"rule_id": rule["id"], "rule_on": bool(rule["enabled"]), "project": rule["project_id"], **case})
    return found


def text(db):
    """The rules that are on, as a run reads them. '' when there's none."""
    rows = db.execute("SELECT r.text, r.project_id, p.name FROM rules r LEFT JOIN projects p ON p.id = r.project_id"
                      " WHERE r.enabled = 1 ORDER BY r.project_id IS NOT NULL, r.project_id, r.id").fetchall()
    if not rows:
        return ""
    lines = ["# My rules", "",
             "I kept each of these after correcting or retracting a claim. Follow them when you save a claim, write a "
             "note or answer me. A rule for one project applies only to that project."]
    for r in rows:
        lines.append(f"- {'In project ' + r['project_id'] + ': ' if r['project_id'] else ''}{r['text']}")
    return "\n".join(lines)
