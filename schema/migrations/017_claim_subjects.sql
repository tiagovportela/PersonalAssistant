-- Schema 16 -> 17: subjects and relations for decisions and facts, and replacements waiting for my answer.
-- store.py runs this in one transaction and backs the store up first.

-- What a decision or a fact is about (docs/sota_plan.md, step 2.4): a subject and a relation, such as
-- "billing-service" and "retry policy", as Claude named them, and from when the value holds if the source says.
-- The keys are the same words lowercased and without accents, for matching. Two current claims on a project with
-- the same pair are the old and the new value of one thing: the layer never retires one by itself, it asks me.
CREATE TABLE claim_subjects (
    claim_id      TEXT PRIMARY KEY REFERENCES claims(id) ON DELETE CASCADE,
    subject       TEXT NOT NULL,
    relation      TEXT NOT NULL,
    subject_key   TEXT NOT NULL,
    relation_key  TEXT NOT NULL,
    true_from     TEXT                           -- a date, when the source says from when it holds
) STRICT;
CREATE INDEX claim_subjects_by_key ON claim_subjects (subject_key, relation_key);

-- A new claim that may replace an older one on the same subject and relation, waiting for my answer:
-- 'replaced' retires the old one (status superseded, with a supersedes link), 'both' leaves both standing.
CREATE TABLE replacements (
    new_claim_id  TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    old_claim_id  TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    proposed_at   TEXT NOT NULL,
    answer        TEXT CHECK (answer IN ('replaced', 'both')),
    answered_at   TEXT,
    PRIMARY KEY (new_claim_id, old_claim_id)
) STRICT;
CREATE INDEX replacements_by_old ON replacements (old_claim_id);

UPDATE schema_version SET version = 17;
