"""What a decision or a fact is about, and retiring an old value when a new one replaces it
(docs/sota_plan.md, step 2.4, gap G5).

A decision or a fact that sets a value which can change (a policy, a setting, an owner, a version, a date) can carry
a subject and a relation, such as "billing-service" and "retry policy", and `true_from` when the source says from
when it holds. Claude proposes the pair. When a new claim has the same pair as a current claim of the same project,
they're the old and the new value of one thing:

- the layer never retires one by itself: a wrong merge would silently remove a value that still holds. It records
  the pair as waiting, and the review asks me: the new one replaces the old one, or both hold;
- on my yes, the old claim becomes superseded, kept for its history, and a supersedes link ties the two, so each
  shows the other. Superseded claims are in no result Claude gets, so search and the wiki show the current value;
- only the exact pair counts, compared without case, accents or punctuation. Word overlap between two claims'
  texts stays a hint (contradictions.py), since look-alike sentences often don't conflict.
"""

import re
import unicodedata

import store

TYPES = ("decision", "fact")
MAX_CHARS = 80
OPEN = "('proposed', 'supported', 'disputed')"


class Invalid(Exception):
    """A subject that can't be saved as given. The message goes back to Claude."""


def key(text):
    """The words of a name, lowercased, without accents or punctuation: 'Retry-Policy ' and 'retry policy' match."""
    plain = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def check(args):
    """The pair as given, or None. Raises Invalid with what to fix."""
    subject, relation, true_from = (args.get(k) for k in ("subject", "relation", "true_from"))
    if subject is None and relation is None and true_from is None:
        return None
    if args.get("type") not in TYPES:
        raise Invalid("subject, relation and true_from are for decisions and facts: what a commitment or a blocker is "
                      "about is in its text.")
    if not (isinstance(subject, str) and isinstance(relation, str) and key(subject) and key(relation)):
        raise Invalid("subject and relation go together: what the claim is about (e.g. billing-service) and which "
                      "property of it (e.g. retry policy). Give both, or neither.")
    if len(subject) > MAX_CHARS or len(relation) > MAX_CHARS:
        raise Invalid(f"subject and relation are short names, at most {MAX_CHARS} characters each.")
    if true_from is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(true_from)):
        raise Invalid("true_from is the date from which it holds, e.g. 2026-11-06. Leave it out if the source doesn't say.")
    return {"subject": " ".join(subject.split()), "relation": " ".join(relation.split()), "true_from": true_from}


def record(db, claim_id, project, pair):
    """Saves a claim's pair, and notes every current claim of the project with the same pair as one it may
    replace. Returns those, for Claude to tell me about: [{claim_id, text, label}]."""
    if not pair:
        return []
    db.execute("INSERT OR REPLACE INTO claim_subjects (claim_id, subject, relation, subject_key, relation_key, true_from)"
               " VALUES (?, ?, ?, ?, ?, ?)", (claim_id, pair["subject"], pair["relation"], key(pair["subject"]),
                                              key(pair["relation"]), pair["true_from"]))
    same = db.execute(
        f"SELECT c.id, c.text, c.status FROM claim_subjects s JOIN claims_for_claude c ON c.id = s.claim_id"
        f" WHERE s.subject_key = ? AND s.relation_key = ? AND c.project_id IS ? AND c.id <> ? AND c.status IN {OPEN}"
        " AND c.type IN ('decision', 'fact') ORDER BY c.version_at", (key(pair["subject"]), key(pair["relation"]), project, claim_id)).fetchall()
    now = store.now()
    for old in same:
        db.execute("INSERT OR IGNORE INTO replacements (new_claim_id, old_claim_id, proposed_at) VALUES (?, ?, ?)",
                   (claim_id, old["id"], now))
    labels = {"proposed": "unconfirmed", "supported": "verified", "disputed": "disputed"}
    return [{"claim_id": o["id"], "text": o["text"], "label": labels[o["status"]]} for o in same]


def of(db, claim_id):
    """A claim's pair as fields for a result, or {}."""
    row = db.execute("SELECT subject, relation, true_from FROM claim_subjects WHERE claim_id = ?", (claim_id,)).fetchone()
    return {k: row[k] for k in ("subject", "relation", "true_from") if row[k]} if row else {}


def waiting(db, claim_id):
    """The current claims this one may replace, still waiting for my answer. One that was retracted, retired or
    hidden since isn't waiting any more."""
    return db.execute(
        f"SELECT c.id, c.text, c.status, c.version_at FROM replacements r JOIN claims_shareable c ON c.id = r.old_claim_id"
        f" WHERE r.new_claim_id = ? AND r.answer IS NULL AND c.status IN {OPEN} ORDER BY c.version_at", (claim_id,)).fetchall()


def pointers(db, claim_id):
    """{replaces: [ids], replaced_by: [ids]} from the supersedes links, for showing each beside the other."""
    replaces = [r[0] for r in db.execute("SELECT to_id FROM links WHERE from_type = 'claim' AND from_id = ? AND rel = 'supersedes'"
                                         " AND to_type = 'claim' ORDER BY created_at", (claim_id,))]
    replaced_by = [r[0] for r in db.execute("SELECT from_id FROM links WHERE to_type = 'claim' AND to_id = ? AND rel = 'supersedes'"
                                            " AND from_type = 'claim' ORDER BY created_at", (claim_id,))]
    return {**({"replaces": replaces} if replaces else {}), **({"replaced_by": replaced_by} if replaced_by else {})}


def answer(db, claim_id, replaced):
    """My answer for everything a claim may replace: retire the old ones, or leave both. Inside the caller's
    transaction. Returns the ids retired."""
    import writes
    retired, now = [], store.now()
    for old in waiting(db, claim_id):
        if replaced:
            current = db.execute("SELECT * FROM current_claims WHERE id = ?", (old["id"],)).fetchone()
            version = writes.add_version(db, old["id"], current, {}, "superseded", "me", f"replaced by {claim_id}")
            writes.carry_evidence(db, old["id"], current["version"], version)
            db.execute("INSERT OR IGNORE INTO links VALUES ('claim', ?, 'supersedes', 'claim', ?, 'me', ?)", (claim_id, old["id"], now))
            db.execute("INSERT INTO audit_log (at, actor, action, item_type, item_id) VALUES (?, 'me', 'set_status', 'claim', ?)",
                       (now, old["id"]))
            retired.append(old["id"])
    db.execute("UPDATE replacements SET answer = ?, answered_at = ? WHERE new_claim_id = ? AND answer IS NULL",
               ("replaced" if replaced else "both", now, claim_id))
    return retired
