-- Schema 13 -> 14: a short quote beside a piece of evidence (docs/sota_plan.md, step 2): the passage that says what
-- the claim says, at most 300 characters, redacted. For online items it's the only content the layer keeps, so a
-- claim resting on mail, chat or a document can be checked later. It goes with its evidence, which goes with its
-- claim. store.py runs this in one transaction and backs the store up first.

ALTER TABLE evidence ADD COLUMN quote TEXT;

UPDATE schema_version SET version = 14;
