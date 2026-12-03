-- Personal Work Intelligence layer: SQLite schema (schema version 10).
-- A store made by an older version is upgraded by the files in migrations/.
--
-- Times are UTC text, 'YYYY-MM-DDTHH:MM:SSZ'. Ids that come from a source are
-- natural keys (git:commit:<sha>), so re-reading a source updates rows instead
-- of duplicating them. The service must run `PRAGMA foreign_keys = ON` on every
-- connection; SQLite doesn't remember it.
--
-- Read tools query only the *_for_claude views, which apply the allowlist,
-- confidential labels and retraction in one place. See README.md for the rules.

PRAGMA journal_mode = WAL;

CREATE TABLE schema_version (version INTEGER NOT NULL) STRICT;
INSERT INTO schema_version VALUES (18);

-- Sources: each allowlisted repository, folder or profile ------------------

CREATE TABLE sources (
    id          INTEGER PRIMARY KEY,
    kind        TEXT NOT NULL CHECK (kind IN
                    ('git_repo', 'claude_code', 'firefox', 'app_usage', 'calendar', 'notes_folder', 'recorder')),
    locator     TEXT NOT NULL,                  -- repo path, ~/.claude/projects, Firefox profile, folder
    name        TEXT NOT NULL,
    enabled     INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),  -- the allowlist switch
    cursor      TEXT,                           -- collector's incremental position (last visit id, last scan)
    added_at    TEXT NOT NULL,
    UNIQUE (kind, locator)
) STRICT;

-- One row per collection pass: freshness, lag, duplication and gaps come from here.
CREATE TABLE collector_runs (
    id          INTEGER PRIMARY KEY,
    source_id   INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
    trigger     TEXT NOT NULL CHECK (trigger IN ('schedule', 'stale_read', 'catch_up', 'manual')),
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    status      TEXT NOT NULL CHECK (status IN ('running', 'ok', 'error')),
    seen        INTEGER NOT NULL DEFAULT 0,     -- records read
    inserted    INTEGER NOT NULL DEFAULT 0,     -- new events
    changed     INTEGER NOT NULL DEFAULT 0,     -- re-read with different content (corrections)
    unchanged   INTEGER NOT NULL DEFAULT 0,     -- re-read, identical (duplicates avoided)
    gone        INTEGER NOT NULL DEFAULT 0,     -- source records that disappeared
    error       TEXT
) STRICT;
CREATE INDEX collector_runs_by_source ON collector_runs (source_id, started_at);

-- Projects: the same work across repos, sessions, tasks and meetings --------

CREATE TABLE projects (
    id          TEXT PRIMARY KEY,               -- short slug, e.g. 'pwi'
    name        TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'paused', 'done')),
    created_at  TEXT NOT NULL
) STRICT;

-- Rule-based linking: an event whose repo, cwd or page matches an alias belongs to that project.
-- The online kinds tell Claude where the project lives in each connector: a Notion page or
-- database, a Drive folder, a Gmail search, a Google Chat space, a calendar keyword.
CREATE TABLE project_aliases (
    kind        TEXT NOT NULL CHECK (kind IN
                    ('repo_path', 'git_remote', 'github_repo', 'claude_code_cwd', 'notion', 'calendar_match',
                     'drive_folder', 'gmail_query', 'chat_space')),
    value       TEXT NOT NULL,
    project_id  TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    method      TEXT NOT NULL CHECK (method IN ('rule', 'claude', 'me')),
    created_at  TEXT NOT NULL,
    PRIMARY KEY (kind, value)                   -- an alias points at exactly one project
) STRICT;

-- Online sources, read live by Claude through its connectors; the layer keeps no copy.
-- The allowlist for them: Claude uses a connector only when it's on, and only within
-- its scope (free text such as "label:work" or "the Engineering teamspace"), plus each
-- project's aliases. Default deny: Gmail, Chat and Drive start off.
CREATE TABLE connectors (
    provider    TEXT PRIMARY KEY CHECK (provider IN
                    ('github', 'google_calendar', 'notion', 'gmail', 'google_chat', 'google_drive')),
    enabled     INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0, 1)),
    scope       TEXT,
    changed_at  TEXT NOT NULL
) STRICT;
INSERT INTO connectors (provider, enabled, changed_at) VALUES
    ('github', 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')), ('google_calendar', 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    ('notion', 1, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')), ('gmail', 0, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    ('google_chat', 0, strftime('%Y-%m-%dT%H:%M:%SZ', 'now')), ('google_drive', 0, strftime('%Y-%m-%dT%H:%M:%SZ', 'now'));

-- Episodic memory: local events --------------------------------------------

CREATE TABLE events (
    seq            INTEGER PRIMARY KEY,         -- stable rowid for the search index
    id             TEXT NOT NULL UNIQUE,        -- natural key, see README "Event ids and types"
    source_id      INTEGER NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
    type           TEXT NOT NULL,               -- git.commit, git.push, claude_code.session, ...
    actor          TEXT NOT NULL DEFAULT 'me',  -- 'me', or a colleague's email or handle
    project_id     TEXT REFERENCES projects(id) ON DELETE SET NULL,
    occurred_at    TEXT NOT NULL CHECK (occurred_at GLOB
                       '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9]Z'),
    utc_offset_min INTEGER NOT NULL,            -- local offset when it happened
    local_day      TEXT GENERATED ALWAYS AS (date(occurred_at, utc_offset_min || ' minutes')) STORED,
    ended_at       TEXT,                        -- intervals: sessions, focus spans, recordings
    observed_at    TEXT NOT NULL,               -- first time the layer saw it
    changed_at     TEXT,                        -- last re-read that found different content
    gone_at        TEXT,                        -- source record disappeared (rebased away, session file deleted)
    title          TEXT,                        -- short and redacted: commit subject, session title
    payload        TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(payload)),  -- redacted metadata only
    payload_ref    TEXT,                        -- where the original lives: <repo path>@<sha>, session file
    content_hash   TEXT NOT NULL                -- of title + payload: tells corrections from repeats
) STRICT;
CREATE INDEX events_by_day ON events (local_day, occurred_at);
CREATE INDEX events_by_project ON events (project_id, occurred_at);
CREATE INDEX events_by_source ON events (source_id, occurred_at);

-- Things events and claims are about: branches, PRs, Notion tasks, documents, messages.
-- Online artifacts are references only (id, title, url); the layer never copies their content.
CREATE TABLE artifacts (
    seq           INTEGER PRIMARY KEY,
    id            TEXT NOT NULL UNIQUE,         -- git:branch:<repo>:<name>, github:pr:<owner/repo>#<n>, notion:<page id>
    kind          TEXT NOT NULL CHECK (kind IN
                      ('branch', 'file', 'pull_request', 'release', 'work_item', 'document',
                       'message', 'calendar_event', 'web_page')),
    title         TEXT,
    url           TEXT,
    project_id    TEXT REFERENCES projects(id) ON DELETE SET NULL,
    first_seen_at TEXT NOT NULL
) STRICT;

-- Evidence: one reading of a local event or an online artifact -----------

CREATE TABLE evidence (
    id             INTEGER PRIMARY KEY,
    event_id       TEXT REFERENCES events(id) ON DELETE SET NULL,
    artifact_id    TEXT REFERENCES artifacts(id) ON DELETE SET NULL,
    locator        TEXT,                        -- finer pointer: message id in a thread, line range in a session
    read_at        TEXT,                        -- online: when Claude read it
    source_version TEXT,                        -- online: revision or last-edited time seen, for "source changed"
    expired_at     TEXT,                        -- when the local event behind it was removed
    created_at     TEXT NOT NULL,
    quote          TEXT,                        -- the passage that says it, <= 300 characters, redacted (schema 14)
    said_by        TEXT,                        -- online evidence: who wrote the quoted words, as Claude read it: 'me' or an email (schema 15)
    CHECK (event_id IS NOT NULL OR artifact_id IS NOT NULL OR expired_at IS NOT NULL)
) STRICT;
CREATE INDEX evidence_by_event ON evidence (event_id);

-- When retention or I remove an event, the evidence row stays with event_id cleared,
-- so Claude can say a confirmed claim's evidence has expired. Runs before the
-- foreign key's SET NULL, so the CHECK above still holds.
CREATE TRIGGER evidence_expire BEFORE DELETE ON events BEGIN
    UPDATE evidence SET expired_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE event_id = OLD.id;
END;

-- Semantic and prospective memory: claims ----------------------------------

CREATE TABLE claims (
    id          TEXT PRIMARY KEY,               -- 'clm_' + random
    type        TEXT NOT NULL CHECK (type IN ('decision', 'commitment', 'blocker', 'fact', 'session_note')),
                                                -- the type first proposed; each version has its current one
    created_at  TEXT NOT NULL
) STRICT;

-- Append-only: every correction and every status change is a new version.
CREATE TABLE claim_versions (
    seq         INTEGER PRIMARY KEY,
    claim_id    TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    version     INTEGER NOT NULL CHECK (version >= 1),
    status      TEXT NOT NULL CHECK (status IN ('proposed', 'supported', 'disputed', 'superseded', 'retracted')),
    text        TEXT NOT NULL,
    project_id  TEXT REFERENCES projects(id) ON DELETE SET NULL,
    about_day   TEXT,                           -- the workday it's about: when decided, the session note's day
    due_at      TEXT,                           -- commitments and deadlines
    owner       TEXT,                           -- commitments: 'me', or a colleague's email or handle
    confidence  REAL CHECK (confidence BETWEEN 0 AND 1),
    method      TEXT NOT NULL CHECK (method IN ('rule', 'claude', 'me')),     -- how the content was extracted
    changed_by  TEXT NOT NULL CHECK (changed_by IN ('rule', 'claude', 'me')), -- who made this version
    reason      TEXT,                           -- 'correction', 'confirmed in review', ...
    created_at  TEXT NOT NULL,
    type        TEXT CHECK (type IS NULL OR type IN ('decision', 'commitment', 'blocker', 'fact', 'session_note')),  -- NULL: as in claims.type
    counterparty TEXT,                          -- commitments: who it's promised to: a colleague, or 'me'
    UNIQUE (claim_id, version),
    CHECK (status <> 'supported' OR changed_by = 'me')   -- only I can verify a claim
) STRICT;
CREATE INDEX claim_versions_by_project ON claim_versions (project_id, claim_id);

CREATE TRIGGER claim_versions_numbered BEFORE INSERT ON claim_versions
WHEN NEW.version <> COALESCE((SELECT MAX(version) FROM claim_versions WHERE claim_id = NEW.claim_id), 0) + 1
BEGIN
    SELECT RAISE(ABORT, 'claim versions must be numbered 1, 2, 3, ... with no gaps');
END;

CREATE TRIGGER claim_versions_append_only BEFORE UPDATE ON claim_versions
BEGIN
    SELECT RAISE(ABORT, 'claim versions are append-only; add a new version instead');
END;

CREATE TABLE claim_evidence (
    claim_id    TEXT NOT NULL,
    version     INTEGER NOT NULL,
    evidence_id INTEGER NOT NULL REFERENCES evidence(id) ON DELETE CASCADE,
    PRIMARY KEY (claim_id, version, evidence_id),
    FOREIGN KEY (claim_id, version) REFERENCES claim_versions (claim_id, version) ON DELETE CASCADE
) STRICT;

CREATE VIEW current_claims AS
SELECT c.id, COALESCE(v.type, c.type) AS type, c.type AS proposed_type, c.created_at AS first_proposed_at,
       v.version, v.status, v.text, v.project_id, v.about_day, v.due_at, v.owner, v.counterparty,
       v.confidence, v.method, v.changed_by, v.reason, v.created_at AS version_at, v.seq
FROM claims c
JOIN claim_versions v ON v.claim_id = c.id
WHERE v.version = (SELECT MAX(version) FROM claim_versions WHERE claim_id = c.id);

-- Links between any two items: cross-source work, contradictions, supersession --

CREATE TABLE links (
    from_type   TEXT NOT NULL CHECK (from_type IN ('event', 'artifact', 'claim', 'project')),
    from_id     TEXT NOT NULL,
    rel         TEXT NOT NULL CHECK (rel IN ('related', 'part_of', 'contradicts', 'supersedes', 'duplicates')),
    to_type     TEXT NOT NULL CHECK (to_type IN ('event', 'artifact', 'claim', 'project')),
    to_id       TEXT NOT NULL,
    method      TEXT NOT NULL CHECK (method IN ('rule', 'claude', 'me')),
    created_at  TEXT NOT NULL,
    PRIMARY KEY (from_type, from_id, rel, to_type, to_id)
) STRICT;
CREATE INDEX links_to ON links (to_type, to_id);

-- Confidential labels ------------------------------------------------------

-- A label on a source or project covers everything in it. Removing a label means
-- deleting its row, which only the frontend does.
CREATE TABLE labels (
    item_type   TEXT NOT NULL CHECK (item_type IN ('source', 'project', 'event', 'artifact', 'claim')),
    item_id     TEXT NOT NULL,                  -- sources.id as text
    label       TEXT NOT NULL CHECK (label = 'confidential'),
    set_by      TEXT NOT NULL CHECK (set_by IN ('claude', 'me')),   -- claude only with my approval
    set_at      TEXT NOT NULL,
    PRIMARY KEY (item_type, item_id, label)
) STRICT;

-- Polymorphic rows in links and labels have no foreign keys, so clean them up here.
CREATE TRIGGER events_cleanup AFTER DELETE ON events BEGIN
    DELETE FROM links WHERE (from_type = 'event' AND from_id = OLD.id) OR (to_type = 'event' AND to_id = OLD.id);
    DELETE FROM labels WHERE item_type = 'event' AND item_id = OLD.id;
END;
CREATE TRIGGER artifacts_cleanup AFTER DELETE ON artifacts BEGIN
    DELETE FROM links WHERE (from_type = 'artifact' AND from_id = OLD.id) OR (to_type = 'artifact' AND to_id = OLD.id);
    DELETE FROM labels WHERE item_type = 'artifact' AND item_id = OLD.id;
END;
CREATE TRIGGER claims_cleanup AFTER DELETE ON claims BEGIN
    DELETE FROM links WHERE (from_type = 'claim' AND from_id = OLD.id) OR (to_type = 'claim' AND to_id = OLD.id);
    DELETE FROM labels WHERE item_type = 'claim' AND item_id = OLD.id;
END;
CREATE TRIGGER projects_cleanup AFTER DELETE ON projects BEGIN
    DELETE FROM links WHERE (from_type = 'project' AND from_id = OLD.id) OR (to_type = 'project' AND to_id = OLD.id);
    DELETE FROM labels WHERE item_type = 'project' AND item_id = OLD.id;
END;
CREATE TRIGGER sources_cleanup AFTER DELETE ON sources BEGIN
    DELETE FROM labels WHERE item_type = 'source' AND item_id = CAST(OLD.id AS TEXT);
END;

-- What Claude may see ------------------------------------------------------

CREATE VIEW confidential_events AS
SELECT e.id FROM events e
WHERE EXISTS (SELECT 1 FROM labels l WHERE
          (l.item_type = 'event'   AND l.item_id = e.id) OR
          (l.item_type = 'source'  AND l.item_id = CAST(e.source_id AS TEXT)) OR
          (l.item_type = 'project' AND l.item_id = e.project_id));

CREATE VIEW events_for_claude AS
SELECT e.* FROM events e
JOIN sources s ON s.id = e.source_id
WHERE s.enabled = 1
  AND e.id NOT IN (SELECT id FROM confidential_events);

-- A claim is hidden if it, its project, or any evidence of its current version is confidential.
-- Claims with the confidential ones left out, whatever their status: what the layer may show outside the
-- store, such as the end-of-day review's cards in Google Chat, where a retracted claim still shows as retracted.
CREATE VIEW claims_shareable AS
SELECT cc.* FROM current_claims cc
WHERE 1
  AND NOT EXISTS (SELECT 1 FROM labels l WHERE
          (l.item_type = 'claim'   AND l.item_id = cc.id) OR
          (l.item_type = 'project' AND l.item_id = cc.project_id))
  AND NOT EXISTS (SELECT 1 FROM claim_evidence ce JOIN evidence ev ON ev.id = ce.evidence_id
                  WHERE ce.claim_id = cc.id AND ce.version = cc.version
                    AND (ev.event_id IN (SELECT id FROM confidential_events)
                         OR EXISTS (SELECT 1 FROM labels l
                                    WHERE l.item_type = 'artifact' AND l.item_id = ev.artifact_id)));

CREATE VIEW claims_for_claude AS
SELECT * FROM claims_shareable WHERE status <> 'retracted';

-- Keyword search -----------------------------------------------------------
-- FTS5 tables keyed on the stable seq columns. Every claim version is indexed;
-- search joins current_claims so only current text matches. Diacritics are
-- folded, so 'decisao' finds 'decisão'.
--
-- events_fts keeps its own copy of an event's searchable text: the title, plus
-- `details` from the payload (a commit's redacted message body and file paths,
-- a push's branch, a Firefox visit's address, an app span's app), because the
-- reasons behind a change are usually in the body.

CREATE VIRTUAL TABLE events_fts USING fts5 (
    title, details, tokenize = 'unicode61 remove_diacritics 2');
CREATE TRIGGER events_fts_insert AFTER INSERT ON events BEGIN
    INSERT INTO events_fts (rowid, title, details) VALUES (NEW.seq, NEW.title,
        COALESCE(json_extract(NEW.payload, '$.body'), '') || ' ' || COALESCE(json_extract(NEW.payload, '$.branch'), '')
        || ' ' || COALESCE((SELECT group_concat(value, ' ') FROM json_each(NEW.payload, '$.files')), '')
        || ' ' || COALESCE(json_extract(NEW.payload, '$.url'), '') || ' ' || COALESCE(json_extract(NEW.payload, '$.app'), ''));
END;
CREATE TRIGGER events_fts_delete AFTER DELETE ON events BEGIN
    DELETE FROM events_fts WHERE rowid = OLD.seq;
END;
CREATE TRIGGER events_fts_update AFTER UPDATE OF title, payload ON events BEGIN
    DELETE FROM events_fts WHERE rowid = OLD.seq;
    INSERT INTO events_fts (rowid, title, details) VALUES (NEW.seq, NEW.title,
        COALESCE(json_extract(NEW.payload, '$.body'), '') || ' ' || COALESCE(json_extract(NEW.payload, '$.branch'), '')
        || ' ' || COALESCE((SELECT group_concat(value, ' ') FROM json_each(NEW.payload, '$.files')), '')
        || ' ' || COALESCE(json_extract(NEW.payload, '$.url'), '') || ' ' || COALESCE(json_extract(NEW.payload, '$.app'), ''));
END;

CREATE VIRTUAL TABLE claims_fts USING fts5 (
    text, content = 'claim_versions', content_rowid = 'seq', tokenize = 'unicode61 remove_diacritics 2');
CREATE TRIGGER claims_fts_insert AFTER INSERT ON claim_versions BEGIN
    INSERT INTO claims_fts (rowid, text) VALUES (NEW.seq, NEW.text);
END;
CREATE TRIGGER claims_fts_delete AFTER DELETE ON claim_versions BEGIN
    INSERT INTO claims_fts (claims_fts, rowid, text) VALUES ('delete', OLD.seq, OLD.text);
END;

CREATE VIRTUAL TABLE artifacts_fts USING fts5 (
    title, content = 'artifacts', content_rowid = 'seq', tokenize = 'unicode61 remove_diacritics 2');
CREATE TRIGGER artifacts_fts_insert AFTER INSERT ON artifacts BEGIN
    INSERT INTO artifacts_fts (rowid, title) VALUES (NEW.seq, NEW.title);
END;
CREATE TRIGGER artifacts_fts_delete AFTER DELETE ON artifacts BEGIN
    INSERT INTO artifacts_fts (artifacts_fts, rowid, title) VALUES ('delete', OLD.seq, OLD.title);
END;
CREATE TRIGGER artifacts_fts_update AFTER UPDATE OF title ON artifacts BEGIN
    INSERT INTO artifacts_fts (artifacts_fts, rowid, title) VALUES ('delete', OLD.seq, OLD.title);
    INSERT INTO artifacts_fts (rowid, title) VALUES (NEW.seq, NEW.title);
END;

-- The end-of-day agent ----------------------------------------------------

-- Its runs, and the reviews it posts to my direct message with the layer's Chat app, kept so a
-- click on a card can be checked against what was shown (docs/end_of_day_agent.md).
CREATE TABLE eod_runs (
    id          INTEGER PRIMARY KEY,
    day         TEXT NOT NULL,                  -- the workday it's about
    kind        TEXT NOT NULL CHECK (kind IN ('run', 'finish')),
    started_at  TEXT NOT NULL,
    finished_at TEXT,
    status      TEXT NOT NULL CHECK (status IN ('running', 'ok', 'failed')),
    detail      TEXT                            -- turns and duration, or the error; never work content
) STRICT;
CREATE INDEX eod_runs_by_day ON eod_runs (day, kind);

CREATE TABLE review_batches (
    id               TEXT PRIMARY KEY,          -- 'rvb_' + random
    day              TEXT NOT NULL,
    space            TEXT NOT NULL,             -- my direct message with the Chat app
    posted_at        TEXT NOT NULL,
    status           TEXT NOT NULL CHECK (status IN ('open', 'answered', 'replaced')),
    notes_updated_at TEXT                       -- when the finish run last rewrote the day's notes
) STRICT;

CREATE TABLE review_messages (
    name        TEXT PRIMARY KEY,               -- spaces/.../messages/...
    batch_id    TEXT NOT NULL REFERENCES review_batches(id) ON DELETE CASCADE,
    stale       INTEGER NOT NULL DEFAULT 0 CHECK (stale IN (0, 1))  -- its card doesn't show the latest answers yet
) STRICT;

CREATE TABLE review_items (
    id          TEXT PRIMARY KEY,               -- 'rvi_' + random; the card's buttons carry it
    batch_id    TEXT NOT NULL REFERENCES review_batches(id) ON DELETE CASCADE,
    position    INTEGER NOT NULL,               -- the number shown on the card
    claim_id    TEXT NOT NULL REFERENCES claims(id) ON DELETE CASCADE,
    version     INTEGER NOT NULL,               -- the version shown; a click applies only while it's current
    message     TEXT REFERENCES review_messages(name) ON DELETE SET NULL,
    answer      TEXT CHECK (answer IN ('confirmed', 'corrected', 'disputed', 'retracted', 'changed', 'moved', 'hidden')),
    answered_at TEXT,
    noted       INTEGER NOT NULL DEFAULT 0 CHECK (noted IN (0, 1)),  -- the day's notes were rewritten with this answer
    rule_offer  TEXT CHECK (rule_offer IN ('open', 'kept', 'declined')),  -- after a correction or retraction: keep the reason as a rule?
    card        INTEGER,                        -- which card of the review it's on; NULL in older reviews: five to a card (schema 18)
    grouped     INTEGER NOT NULL DEFAULT 0 CHECK (grouped IN (0, 1)),  -- listed with its project's other low-risk claims, confirmed together
    UNIQUE (batch_id, position)
) STRICT;
CREATE INDEX review_items_by_claim ON review_items (claim_id);

-- Settings -----------------------------------------------------------------

-- My choices that aren't an allowlist: 'app_usage.mode' is titles, apps or time.
CREATE TABLE settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    changed_at  TEXT NOT NULL
) STRICT;

-- Retention and audit ------------------------------------------------------

-- Days to keep each kind of data; NULL keeps it until I delete it.
CREATE TABLE retention (
    item_type   TEXT PRIMARY KEY CHECK (item_type IN
                    ('git_repo', 'claude_code', 'firefox', 'app_usage', 'calendar', 'notes_folder',
                     'session_note', 'transcript', 'unconfirmed_claim', 'confirmed_claim', 'audio', 'audit',
                     'wiki_version', 'search_miss')),
    days        INTEGER CHECK (days IS NULL OR days > 0)
) STRICT;
INSERT INTO retention (item_type, days) VALUES
    ('git_repo', 90), ('claude_code', 90), ('firefox', 90), ('app_usage', 90), ('calendar', 90),
    ('notes_folder', 90), ('session_note', 90), ('transcript', 90), ('unconfirmed_claim', 90),
    ('confirmed_claim', NULL), ('audio', 30), ('audit', 90), ('wiki_version', 90), ('search_miss', 90);

-- What was collected, changed or deleted, and when. Ids and counts only, never content.
CREATE TABLE audit_log (
    id          INTEGER PRIMARY KEY,
    at          TEXT NOT NULL,
    actor       TEXT NOT NULL CHECK (actor IN ('collector', 'claude', 'me', 'retention')),
    action      TEXT NOT NULL CHECK (action IN
                    ('collect', 'propose', 'revise', 'set_status', 'label', 'unlabel', 'link',
                     'delete', 'expire', 'settings', 'read_confidential', 'read_repo')),
    item_type   TEXT NOT NULL,
    item_id     TEXT,
    count       INTEGER NOT NULL DEFAULT 1
) STRICT;
CREATE INDEX audit_log_by_time ON audit_log (at);

-- The knowledge wiki (docs/knowledge_wiki.md) ------------------------------
-- One page per project, person and recurring topic. Claude writes a page's compiled sections
-- through propose_wiki_update, and every version is kept. A section is a list of statements;
-- each statement cites claims, events, commits (or a file at a commit) and other pages. Labels
-- aren't stored: the layer works them out from the citations each time a page is read, and
-- hides a statement whose evidence is gone or confidential.

CREATE TABLE wiki_pages (
    id          TEXT PRIMARY KEY,               -- a slug: the project's id, or one made from the title
    kind        TEXT NOT NULL CHECK (kind IN ('project', 'person', 'topic')),
    title       TEXT NOT NULL,
    project_id  TEXT UNIQUE REFERENCES projects(id) ON DELETE CASCADE,  -- project pages
    email       TEXT UNIQUE,                    -- person pages, lower case
    created_at  TEXT NOT NULL,
    CHECK ((kind = 'project') = (project_id IS NOT NULL)),
    CHECK ((kind = 'person') = (email IS NOT NULL))
) STRICT;

-- Append-only, like claim versions. built_from: {"<source id>": "<commit>"}, the repositories read.
CREATE TABLE wiki_versions (
    seq         INTEGER PRIMARY KEY,            -- stable rowid for the search index
    page_id     TEXT NOT NULL REFERENCES wiki_pages(id) ON DELETE CASCADE,
    version     INTEGER NOT NULL CHECK (version >= 1),
    summary     TEXT,
    key_terms   TEXT NOT NULL DEFAULT '[]' CHECK (json_valid(key_terms)),
    built_from  TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(built_from)),
    written_by  TEXT NOT NULL CHECK (written_by IN ('claude', 'me')),
    reason      TEXT,
    written_at  TEXT NOT NULL,
    UNIQUE (page_id, version)
) STRICT;

CREATE TRIGGER wiki_versions_numbered BEFORE INSERT ON wiki_versions
WHEN NEW.version <> COALESCE((SELECT MAX(version) FROM wiki_versions WHERE page_id = NEW.page_id), 0) + 1
BEGIN
    SELECT RAISE(ABORT, 'wiki versions must be numbered 1, 2, 3, ... with no gaps');
END;

CREATE TRIGGER wiki_versions_append_only BEFORE UPDATE ON wiki_versions
BEGIN
    SELECT RAISE(ABORT, 'wiki versions are append-only; add a new version instead');
END;

CREATE VIEW wiki_current AS
SELECT v.* FROM wiki_versions v
WHERE v.version = (SELECT MAX(version) FROM wiki_versions WHERE page_id = v.page_id);

CREATE TABLE wiki_sections (
    seq         INTEGER PRIMARY KEY,
    page_id     TEXT NOT NULL,
    version     INTEGER NOT NULL,
    section_id  TEXT NOT NULL,
    position    INTEGER NOT NULL,
    heading     TEXT NOT NULL,
    summary     TEXT,
    UNIQUE (page_id, version, section_id),
    FOREIGN KEY (page_id, version) REFERENCES wiki_versions (page_id, version) ON DELETE CASCADE
) STRICT;

CREATE TABLE wiki_statements (
    seq         INTEGER PRIMARY KEY,            -- stable rowid for the search index
    section_seq INTEGER NOT NULL REFERENCES wiki_sections(seq) ON DELETE CASCADE,
    position    INTEGER NOT NULL,
    style       TEXT NOT NULL CHECK (style IN ('paragraph', 'bullet')),
    text        TEXT NOT NULL,                  -- a diagram's or image's words, for search
    kind        TEXT CHECK (kind IS NULL OR kind IN ('diagram', 'image')),  -- NULL: a statement
    block       TEXT CHECK (block IS NULL OR json_valid(block))  -- a diagram's description, or an image's file
) STRICT;
CREATE INDEX wiki_statements_by_section ON wiki_statements (section_seq, position);

-- What a statement rests on: exactly one of a claim, an event, a commit (in a repository, optionally
-- one file), or another page. Claims and events have no foreign keys: when one is deleted, its
-- citation is gone, and the statement shows without it, or not at all.
CREATE TABLE wiki_citations (
    statement_seq INTEGER NOT NULL REFERENCES wiki_statements(seq) ON DELETE CASCADE,
    position    INTEGER NOT NULL,
    claim_id    TEXT,
    event_id    TEXT,
    source_id   INTEGER,                        -- the repository a commit is in
    commit_sha  TEXT,
    path        TEXT,
    page_id     TEXT,
    section_id  TEXT,
    PRIMARY KEY (statement_seq, position),
    CHECK ((claim_id IS NOT NULL) + (event_id IS NOT NULL) + (commit_sha IS NOT NULL) + (page_id IS NOT NULL) = 1),
    CHECK ((commit_sha IS NULL) = (source_id IS NULL)),
    CHECK (path IS NULL OR commit_sha IS NOT NULL),
    CHECK (section_id IS NULL OR page_id IS NOT NULL)
) STRICT;
CREATE INDEX wiki_citations_by_claim ON wiki_citations (claim_id);

-- The pages a statement links to, from [[page]] in its text or a page citation.
CREATE TABLE wiki_links (
    statement_seq INTEGER NOT NULL REFERENCES wiki_statements(seq) ON DELETE CASCADE,
    target      TEXT NOT NULL,
    PRIMARY KEY (statement_seq, target)
) STRICT;
CREATE INDEX wiki_links_to ON wiki_links (target);

-- My notes on a page: edited only in the frontend, read by Claude as mine.
CREATE TABLE wiki_notes (
    page_id     TEXT PRIMARY KEY REFERENCES wiki_pages(id) ON DELETE CASCADE,
    text        TEXT NOT NULL,
    changed_at  TEXT NOT NULL
) STRICT;

-- Searches that found nothing in the layer, so the evaluation can tell whether keyword search is
-- too weak. This is content, under retention ('search_miss'), not part of the audit trail.
CREATE TABLE search_misses (
    id          INTEGER PRIMARY KEY,
    at          TEXT NOT NULL,
    query       TEXT NOT NULL,                  -- redacted
    kinds       TEXT NOT NULL CHECK (json_valid(kinds)),
    project_id  TEXT
) STRICT;
CREATE INDEX search_misses_by_time ON search_misses (at);

-- Search covers the current version of each page only; wiki.py moves the rows when it saves a
-- version. wiki_fts has one row per statement, keyed on wiki_statements.seq; wiki_pages_fts has
-- a page's title, key terms and summary, keyed on wiki_versions.seq.
CREATE VIRTUAL TABLE wiki_fts USING fts5 (
    heading, text, tokenize = 'unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE wiki_pages_fts USING fts5 (
    title, key_terms, summary, tokenize = 'unicode61 remove_diacritics 2');
CREATE TRIGGER wiki_statements_fts_delete AFTER DELETE ON wiki_statements BEGIN
    DELETE FROM wiki_fts WHERE rowid = OLD.seq;
END;
CREATE TRIGGER wiki_versions_fts_delete AFTER DELETE ON wiki_versions BEGIN
    DELETE FROM wiki_pages_fts WHERE rowid = OLD.seq;
END;

-- The wiki's compile runs: one headless Claude run per page, after the end-of-day agent or when I
-- ask (service/wiki_compile.py). Kept like the agent's runs: which page and why, never its content.
CREATE TABLE wiki_runs (
    id             INTEGER PRIMARY KEY,
    page_id        TEXT NOT NULL,               -- no foreign key: a project's page may not be written yet
    reason         TEXT NOT NULL,               -- why it was picked: stale and why, not written yet, asked
    started_at     TEXT NOT NULL,
    finished_at    TEXT,
    status         TEXT NOT NULL CHECK (status IN ('running', 'ok', 'failed')),
    version_before INTEGER NOT NULL DEFAULT 0,
    version_after  INTEGER,
    detail         TEXT                         -- turns and duration, or the error
) STRICT;
CREATE INDEX wiki_runs_by_page ON wiki_runs (page_id, started_at);

-- What each unattended run used (docs/sota_plan.md, step 1): the model I pinned and the ones that
-- answered, Claude Code's version, which instructions, turns, tokens, cost, the tools denied and how
-- it ended. Never work content. One row per eod_runs or wiki_runs row; kept with the audit trail.
CREATE TABLE run_records (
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
    denied             TEXT NOT NULL DEFAULT '[]' CHECK (json_valid(denied)),
    contract           TEXT,                        -- what code found against the run's own report: {ok, problems, found, reported} (schema 16)
    transcript         TEXT                         -- a failed run's kept transcript, by file name (schema 16)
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
    run_id        INTEGER,                     -- run_records.id of the checker run, kind 'check'
    why           TEXT                         -- the checker's one-sentence reason
) STRICT;
CREATE INDEX claim_checks_by_claim ON claim_checks (claim_id, version);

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
