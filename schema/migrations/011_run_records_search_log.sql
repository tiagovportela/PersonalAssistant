-- Schema 10 -> 11: what each unattended run used, and a log of every search (docs/sota_plan.md, step 1).
-- store.py runs this in one transaction and backs the store up first.

-- What each unattended run used (docs/sota_plan.md, step 1): the model I pinned and the ones that
-- answered, Claude Code's version, which instructions, turns, tokens, cost, the tools denied and how
-- it ended. Never work content. One row per eod_runs or wiki_runs row; kept with the audit trail.
CREATE TABLE run_records (
    id                 INTEGER PRIMARY KEY,
    kind               TEXT NOT NULL CHECK (kind IN ('eod', 'eod_finish', 'wiki')),
    run_id             INTEGER NOT NULL,            -- eod_runs.id, or wiki_runs.id for kind 'wiki'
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
CREATE INDEX run_records_by_run ON run_records (kind, run_id);

-- Every search Claude ran through the layer, found or not: the words (redacted), the filters, what
-- came back in order, and which results Claude opened next. It's where the evaluation's real test
-- queries come from. Content, under the 'search_miss' retention, never shown to Claude; a result's
-- row goes when the item it names is deleted.
CREATE TABLE search_log (
    id          INTEGER PRIMARY KEY,
    at          TEXT NOT NULL,
    query       TEXT NOT NULL,                  -- redacted
    kinds       TEXT NOT NULL CHECK (json_valid(kinds)),
    project_id  TEXT,
    since       TEXT,
    until       TEXT,
    found       INTEGER NOT NULL                -- how many results came back
) STRICT;
CREATE INDEX search_log_by_time ON search_log (at);
CREATE TABLE search_log_results (
    log_id      INTEGER NOT NULL REFERENCES search_log(id) ON DELETE CASCADE,
    position    INTEGER NOT NULL,               -- 1 is the best match
    item_type   TEXT NOT NULL CHECK (item_type IN ('event', 'claim', 'artifact', 'wiki')),
    item_id     TEXT NOT NULL,                  -- a wiki result is its page, or page#section
    opened_at   TEXT,                           -- when Claude read it in full, if it did
    PRIMARY KEY (log_id, position)
) STRICT;
CREATE INDEX search_log_results_by_item ON search_log_results (item_type, item_id);
CREATE TRIGGER search_log_forgets_events AFTER DELETE ON events BEGIN
    DELETE FROM search_log_results WHERE item_type = 'event' AND item_id = OLD.id;
END;
CREATE TRIGGER search_log_forgets_claims AFTER DELETE ON claims BEGIN
    DELETE FROM search_log_results WHERE item_type = 'claim' AND item_id = OLD.id;
END;
CREATE TRIGGER search_log_forgets_artifacts AFTER DELETE ON artifacts BEGIN
    DELETE FROM search_log_results WHERE item_type = 'artifact' AND item_id = OLD.id;
END;
CREATE TRIGGER search_log_forgets_wiki_pages AFTER DELETE ON wiki_pages BEGIN
    DELETE FROM search_log_results WHERE item_type = 'wiki' AND (item_id = OLD.id OR item_id LIKE OLD.id || '#%');
END;

UPDATE schema_version SET version = 11;
