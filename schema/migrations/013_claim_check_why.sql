-- Schema 12 -> 13: the checker's one-sentence reason beside its verdict, so a disagreement with my blind label can
-- be read (pwi check report --show). store.py runs this in one transaction and backs the store up first.

ALTER TABLE claim_checks ADD COLUMN why TEXT;

UPDATE schema_version SET version = 13;
