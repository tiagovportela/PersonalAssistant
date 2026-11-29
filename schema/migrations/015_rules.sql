-- Schema 14 -> 15: my rules, kept from corrections. store.py runs this in one transaction and backs the store up first.

-- My rules (docs/sota_plan.md, step 2.10): when I correct or retract a claim, the review offers to keep the reason
-- as a short rule, for one project or for all. A rule exists only after my click, in my words; every run reads the
-- ones that are on. It records the correction it came from (the claim and the version that was wrong), which is
-- also a case for the claims set. If that claim is deleted, the rule stays without it.
CREATE TABLE rules (
    id          INTEGER PRIMARY KEY,
    text        TEXT NOT NULL,
    project_id  TEXT REFERENCES projects(id) ON DELETE CASCADE,   -- NULL: every project
    enabled     INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
    claim_id    TEXT REFERENCES claims(id) ON DELETE SET NULL,    -- the claim I corrected or retracted
    version     INTEGER,                                          -- its version that was wrong
    answer      TEXT CHECK (answer IN ('corrected', 'retracted')),
    made_in     TEXT NOT NULL CHECK (made_in IN ('chat', 'frontend')),
    created_at  TEXT NOT NULL,
    changed_at  TEXT NOT NULL
) STRICT;
CREATE INDEX rules_by_claim ON rules (claim_id, version);

-- The offer's state, on the review item: open after a correction or a retraction, until I keep a rule or say no.
ALTER TABLE review_items ADD COLUMN rule_offer TEXT CHECK (rule_offer IN ('open', 'kept', 'declined'));

-- Who wrote the words an online item is quoted for, as Claude read it from the message: 'me' or the sender's email.
-- A commitment's owner must be the one who said it (step 2.5). Code works it out itself for local events.
ALTER TABLE evidence ADD COLUMN said_by TEXT;

UPDATE schema_version SET version = 15;
