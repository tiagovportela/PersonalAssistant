-- Schema 15 -> 16: what code found when it checked a run against the store and the vault, and the name of the
-- transcript kept when the run failed (docs/sota_plan.md, step 5). store.py runs this in one transaction and backs
-- the store up first.

ALTER TABLE run_records ADD COLUMN contract TEXT;
ALTER TABLE run_records ADD COLUMN transcript TEXT;

UPDATE schema_version SET version = 16;
