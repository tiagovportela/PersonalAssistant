-- Schema 11 -> 12: the checker's verdicts (docs/sota_plan.md, step 2), and checker runs in run_records.
-- SQLite can't change a CHECK in place, so run_records is rebuilt with its rows. store.py runs this in one
-- transaction and backs the store up first.

CREATE TABLE run_records_v12 (
    id                 INTEGER PRIMARY KEY,
    kind               TEXT NOT NULL CHECK (kind IN ('eod', 'eod_finish', 'wiki', 'check')),
    run_id             INTEGER NOT NULL,            -- eod_runs.id, wiki_runs.id for 'wiki'; for 'check', its own id
    recorded_at        TEXT NOT NULL,
    model              TEXT,                        -- the model I pinned (eod.model); NULL: Claude Code's default
    models_used        TEXT NOT NULL DEFAULT '[]' CHECK (json_valid(models_used)),
    claude_version     TEXT,
    instructions       TEXT,                        -- the installed commit, and a hash of the prompt sent
    ended              TEXT NOT NULL,               -- success, or why not: an error subtype, timeout, no result
    turns              INTEGER,
    duration_ms        INTEGER,
    input_tokens       INTEGER,
    output_tokens      INTEGER,
    cache_read_tokens  INTEGER,
    cache_write_tokens INTEGER,
    cost_usd           REAL,
    denied             TEXT NOT NULL DEFAULT '[]' CHECK (json_valid(denied))
) STRICT;
INSERT INTO run_records_v12 SELECT * FROM run_records;
DROP TABLE run_records;
ALTER TABLE run_records_v12 RENAME TO run_records;
CREATE INDEX run_records_by_run ON run_records (kind, run_id);

-- The checker's verdicts (docs/sota_plan.md, step 2): another Claude model than the writer's reads a claim beside
-- its evidence, as the layer holds it, and says whether the evidence supports it, quoting the passage. Code checks
-- that the quote is in the evidence; a verdict without one counts as can't tell. In shadow mode these only sit
-- here, to be compared with my blind labels; they change nothing I see. They go with their claim.
CREATE TABLE claim_checks (
    id            INTEGER PRIMARY KEY,
    claim_id      TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    version       INTEGER NOT NULL,
    checked_at    TEXT NOT NULL,
    model         TEXT NOT NULL,
    verdict       TEXT NOT NULL CHECK (verdict IN ('supported', 'partly', 'not_supported', 'cant_tell')),
    said          TEXT NOT NULL,               -- the checker's own verdict, before the quote check
    quote         TEXT,                        -- the passage it quoted, as it gave it
    quote_found   INTEGER NOT NULL DEFAULT 0,  -- 1 when code found the quote in the evidence
    evidence      TEXT NOT NULL CHECK (evidence IN ('local', 'online', 'mixed', 'none')),
    run_id        INTEGER                      -- run_records.id of the checker run, kind 'check'
) STRICT;
CREATE INDEX claim_checks_by_claim ON claim_checks (claim_id, version);

UPDATE schema_version SET version = 12;
