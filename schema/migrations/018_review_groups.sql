-- Schema 17 -> 18: the review asks fewer, better questions (docs/sota_plan.md, step 5.3). Each item says which card
-- it's on, and whether it's one of the low-risk claims a project's card lists together to be confirmed with one
-- click. Older reviews keep NULL and are drawn five to a card, as they were posted. store.py runs this in one
-- transaction and backs the store up first.

ALTER TABLE review_items ADD COLUMN card INTEGER;
ALTER TABLE review_items ADD COLUMN grouped INTEGER NOT NULL DEFAULT 0 CHECK (grouped IN (0, 1));

UPDATE schema_version SET version = 18;
