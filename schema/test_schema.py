"""Checks the rules schema.sql enforces by itself, against an in-memory database.

Run: python3 -I test_schema.py
"""

import hashlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "service"))
import store  # noqa: E402
from store import UPSERT_EVENT  # noqa: E402  the statement the collectors write with

SCHEMA = (HERE / "schema.sql").read_text()
NOW = "2026-11-02T17:00:00Z"


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def raises(db, sql, params=()):
    try:
        db.execute(sql, params)
    except sqlite3.DatabaseError as e:
        return str(e)
    return None


def event(sha, title, observed_at=NOW, occurred_at="2026-11-02T23:30:00Z", project="pwi", source_id=1):
    payload = json.dumps({"files_changed": 2})
    return {
        "id": f"git:commit:{sha}", "source_id": source_id, "type": "git.commit", "actor": "me", "project_id": project,
        "occurred_at": occurred_at, "utc_offset_min": 60, "ended_at": None, "observed_at": observed_at,
        "title": title, "payload": payload, "payload_ref": f"/repos/PersonalAssistant@{sha}",
        "content_hash": hashlib.sha256((title + payload).encode()).hexdigest(),
    }


def add_version(db, claim_id, version, status, text, changed_by="claude"):
    db.execute(
        "insert into claim_versions (claim_id, version, status, text, project_id, method, changed_by, created_at)"
        " values (?, ?, ?, ?, 'pwi', 'claude', ?, ?)", (claim_id, version, status, text, changed_by, NOW))


def main():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    check("schema applies", db.execute("select version from schema_version").fetchone() == (store.SCHEMA_VERSION,))

    db.execute("insert into sources (id, kind, locator, name, added_at) values"
               " (1, 'git_repo', '/repos/PersonalAssistant', 'PersonalAssistant', ?),"
               " (2, 'git_repo', '/repos/Other', 'Other', ?)", (NOW, NOW))
    db.execute("insert into projects (id, name, created_at) values ('pwi', 'Personal Work Intelligence', ?),"
               " ('secret', 'Secret project', ?)", (NOW, NOW))

    # Ingestion
    first = db.execute(UPSERT_EVENT, event("abc123", "Add bridge reconnect")).rowcount
    again = db.execute(UPSERT_EVENT, event("abc123", "Add bridge reconnect", observed_at="2026-11-02T18:00:00Z")).rowcount
    check("re-reading the same commit changes nothing", (first, again) == (1, 0)
          and db.execute("select count(*), max(changed_at) from events").fetchone() == (1, None))
    db.execute(UPSERT_EVENT, event("abc123", "Add bridge reconnect (amended)", observed_at="2026-11-02T19:00:00Z"))
    check("a changed re-read updates the row and records when",
          db.execute("select title, observed_at, changed_at from events").fetchone()
          == ("Add bridge reconnect (amended)", NOW, "2026-11-02T19:00:00Z"))
    check("local_day uses the local offset (23:30Z at +01:00 is the next day)",
          db.execute("select local_day from events").fetchone() == ("2026-11-03",))
    check("non-UTC timestamps are rejected",
          raises(db, UPSERT_EVENT, event("bad", "x", occurred_at="2026-11-02 23:30:00+01:00")) is not None)
    db.execute(UPSERT_EVENT, {**event("body1", "Switch the cache"),
                              "payload": json.dumps({"body": "A latência estava alta", "files": ["service/cache_store.py"]})})
    def search_events(term):
        return [r[0] for r in db.execute("select e.id from events_fts f join events e on e.seq = f.rowid"
                                         " where events_fts match ?", (term,))]
    check("search finds a commit by its message body, accents folded, and by a file path",
          search_events("latencia") == ["git:commit:body1"] and search_events("cache_store") == ["git:commit:body1"])
    db.execute("delete from events where id = 'git:commit:body1'")
    check("payload must be valid JSON",
          raises(db, UPSERT_EVENT, {**event("bad2", "x"), "payload": "{not json"}) is not None)

    # Claims
    db.execute("insert into claims (id, type, created_at) values ('clm_1', 'decision', ?)", (NOW,))
    add_version(db, "clm_1", 1, "proposed", "Use SQLite for the store, decisão final")
    check("claim versions can't skip numbers",
          "numbered" in (raises(db, "insert into claim_versions (claim_id, version, status, text, method, changed_by,"
                                    " created_at) values ('clm_1', 3, 'proposed', 'x', 'claude', 'claude', ?)", (NOW,))
                         or ""))
    check("claim versions can't be edited in place",
          "append-only" in (raises(db, "update claim_versions set text = 'changed'") or ""))
    check("Claude can't mark a claim supported",
          raises(db, "insert into claim_versions (claim_id, version, status, text, method, changed_by, created_at)"
                     " values ('clm_1', 2, 'supported', 'x', 'claude', 'claude', ?)", (NOW,)) is not None)
    add_version(db, "clm_1", 2, "supported", "Use SQLite for the store", changed_by="me")
    check("current_claims shows the latest version",
          db.execute("select version, status, text from current_claims where id = 'clm_1'").fetchone()
          == (2, "supported", "Use SQLite for the store"))

    def search_claims(term):
        return db.execute("select cc.id, cc.version from claims_fts f join current_claims cc on cc.seq = f.rowid"
                          " where claims_fts match ?", (term,)).fetchall()
    check("search matches current text only", search_claims("sqlite") == [("clm_1", 2)]
          and search_claims("final") == [])
    db.execute("insert into claims (id, type, created_at) values ('clm_2', 'fact', ?)", (NOW,))
    add_version(db, "clm_2", 1, "proposed", "A decisão foi adiada")
    check("search folds diacritics ('decisao' finds 'decisão')", search_claims("decisao") == [("clm_2", 1)])

    # Evidence and what Claude sees
    db.execute("insert into evidence (id, event_id, created_at) values (1, 'git:commit:abc123', ?)", (NOW,))
    db.execute("insert into claim_evidence values ('clm_1', 2, 1)")
    db.execute(UPSERT_EVENT, event("def456", "Secret work", project="secret"))
    db.execute(UPSERT_EVENT, event("ghi789", "Other repo work", source_id=2))
    visible = lambda: {r[0] for r in db.execute("select id from events_for_claude")}
    check("everything is visible before any label", len(visible()) == 3)
    db.execute("insert into labels values ('project', 'secret', 'confidential', 'me', ?)", (NOW,))
    check("a confidential project hides its events", "git:commit:def456" not in visible())
    db.execute("update sources set enabled = 0 where id = 2")
    check("removing a source from the allowlist hides its events", visible() == {"git:commit:abc123"})
    db.execute("insert into labels values ('event', 'git:commit:abc123', 'confidential', 'claude', ?)", (NOW,))
    check("a claim citing confidential evidence is hidden from Claude",
          [r[0] for r in db.execute("select id from claims_for_claude")] == ["clm_2"])
    add_version(db, "clm_2", 2, "retracted", "A decisão foi adiada", changed_by="me")
    check("retracted claims are hidden from Claude",
          db.execute("select count(*) from claims_for_claude").fetchone() == (0,))

    # Retention and deletion
    db.execute("delete from events where id = 'git:commit:abc123'")
    expired = db.execute("select event_id, expired_at from evidence where id = 1").fetchone()
    check("expiring an event keeps the evidence row, pointer cleared and expiry recorded",
          expired[0] is None and expired[1] is not None)
    check("deleting an event removes its labels",
          db.execute("select count(*) from labels where item_type = 'event'").fetchone() == (0,))
    db.execute("insert into links values ('claim', 'clm_1', 'contradicts', 'claim', 'clm_2', 'claude', ?)", (NOW,))
    db.execute("delete from claims where id = 'clm_1'")
    check("deleting a claim removes its versions, evidence links and links",
          db.execute("select (select count(*) from claim_versions where claim_id = 'clm_1'),"
                     " (select count(*) from claim_evidence), (select count(*) from links)").fetchone() == (0, 0, 0))
    for table in ("events_fts", "claims_fts", "artifacts_fts"):
        db.execute(f"insert into {table} ({table}) values ('integrity-check')")
    check("search indexes are consistent after updates and deletes", True)
    check("foreign keys hold", db.execute("pragma foreign_key_check").fetchall() == [])
    test_wiki(db)
    test_migration()


def test_wiki(db):
    db.execute("insert into wiki_pages (id, kind, title, project_id, created_at) values ('pwi', 'project', 'P', 'pwi', ?)", (NOW,))
    def version(n):
        return raises(db, "insert into wiki_versions (page_id, version, written_by, written_at) values ('pwi', ?, 'claude', ?)",
                      (n, NOW))
    check("wiki versions are numbered 1, 2, 3 with no gaps", version(2) is not None and version(1) is None and version(3) is not None)
    check("wiki versions are append-only",
          "append-only" in (raises(db, "update wiki_versions set summary = 'x' where page_id = 'pwi'") or ""))
    check("a project page needs its project, and a person page an email",
          raises(db, "insert into wiki_pages (id, kind, title, created_at) values ('x', 'project', 'X', ?)", (NOW,)) is not None
          and raises(db, "insert into wiki_pages (id, kind, title, created_at) values ('y', 'person', 'Y', ?)", (NOW,)) is not None)
    section = db.execute("insert into wiki_sections (page_id, version, section_id, position, heading)"
                         " values ('pwi', 1, 'overview', 0, 'What it is')").lastrowid
    statement = db.execute("insert into wiki_statements (section_seq, position, style, text)"
                           " values (?, 0, 'paragraph', 'The store is one SQLite file.')", (section,)).lastrowid
    cite = "insert into wiki_citations (statement_seq, position, claim_id, commit_sha, source_id) values (?, ?, ?, ?, ?)"
    check("a citation names exactly one thing, and a commit names its repository",
          raises(db, cite, (statement, 0, "clm_x", "abc1234", 1)) is not None
          and raises(db, cite, (statement, 1, None, "abc1234", None)) is not None
          and raises(db, cite, (statement, 2, None, None, None)) is not None
          and raises(db, cite, (statement, 3, None, "abc1234", 1)) is None)
    db.execute("insert into wiki_links values (?, 'other-page')", (statement,))
    db.execute("insert into wiki_fts (rowid, heading, text) values (?, 'What it is', 'The store is one SQLite file.')", (statement,))
    v1 = db.execute("select seq from wiki_versions where page_id = 'pwi'").fetchone()[0]
    db.execute("insert into wiki_pages_fts (rowid, title, key_terms, summary) values (?, 'P', 'armazenamento', '')", (v1,))
    check("wiki search finds statements and page key terms, accents ignored",
          db.execute("select count(*) from wiki_fts where wiki_fts match 'sqlite'").fetchone() == (1,)
          and db.execute("select count(*) from wiki_pages_fts where wiki_pages_fts match 'armazenamento'").fetchone() == (1,))
    db.execute("delete from wiki_pages where id = 'pwi'")
    check("deleting a page removes its versions, sections, statements, citations, links and search rows",
          db.execute("select (select count(*) from wiki_versions) + (select count(*) from wiki_sections)"
                     " + (select count(*) from wiki_statements) + (select count(*) from wiki_citations)"
                     " + (select count(*) from wiki_links) + (select count(*) from wiki_fts)"
                     " + (select count(*) from wiki_pages_fts)").fetchone() == (0,))
    db.execute("insert into projects (id, name, created_at) values ('solo', 'Solo', ?)", (NOW,))
    db.execute("insert into wiki_pages (id, kind, title, project_id, created_at) values ('solo', 'project', 'S', 'solo', ?)", (NOW,))
    db.execute("delete from projects where id = 'solo'")
    check("deleting a project removes its wiki page", db.execute("select count(*) from wiki_pages").fetchone() == (0,))
    for table in ("wiki_fts", "wiki_pages_fts"):
        db.execute(f"insert into {table} ({table}) values ('integrity-check')")
    check("wiki search indexes are consistent after deletes", True)


# The search index of schema version 1, to rebuild a version 1 store for the migration test.
V1_SEARCH = """
DROP TRIGGER events_fts_insert; DROP TRIGGER events_fts_delete; DROP TRIGGER events_fts_update; DROP TABLE events_fts;
CREATE VIRTUAL TABLE events_fts USING fts5 (
    title, content = 'events', content_rowid = 'seq', tokenize = 'unicode61 remove_diacritics 2');
CREATE TRIGGER events_fts_insert AFTER INSERT ON events BEGIN
    INSERT INTO events_fts (rowid, title) VALUES (NEW.seq, NEW.title);
END;
CREATE TRIGGER events_fts_delete AFTER DELETE ON events BEGIN
    INSERT INTO events_fts (events_fts, rowid, title) VALUES ('delete', OLD.seq, OLD.title);
END;
CREATE TRIGGER events_fts_update AFTER UPDATE OF title ON events BEGIN
    INSERT INTO events_fts (events_fts, rowid, title) VALUES ('delete', OLD.seq, OLD.title);
    INSERT INTO events_fts (rowid, title) VALUES (NEW.seq, NEW.title);
END;
DROP TABLE connectors;
DROP TABLE settings;
DROP VIEW claims_for_claude;
DROP VIEW claims_shareable;
DROP VIEW current_claims;
ALTER TABLE claim_versions DROP COLUMN type;
ALTER TABLE claim_versions DROP COLUMN counterparty;
ALTER TABLE run_records DROP COLUMN transcript;
ALTER TABLE run_records DROP COLUMN contract;
ALTER TABLE evidence DROP COLUMN said_by;
ALTER TABLE evidence DROP COLUMN quote;
ALTER TABLE review_items DROP COLUMN rule_offer;
DROP TABLE review_items; DROP TABLE review_messages; DROP TABLE review_batches; DROP TABLE eod_runs;
DROP VIEW wiki_current; DROP TABLE wiki_links; DROP TABLE wiki_citations; DROP TABLE wiki_statements;
DROP TABLE wiki_sections; DROP TABLE wiki_notes; DROP TABLE wiki_versions; DROP TABLE wiki_pages;
DROP TABLE wiki_fts; DROP TABLE wiki_pages_fts; DROP TABLE search_misses; DROP TABLE wiki_runs;
DROP TRIGGER IF EXISTS search_log_forgets_events; DROP TRIGGER IF EXISTS search_log_forgets_claims; DROP TRIGGER IF EXISTS search_log_forgets_artifacts;
DROP TRIGGER IF EXISTS search_log_forgets_wiki_pages; DROP TABLE IF EXISTS claim_checks; DROP TABLE IF EXISTS rules; DROP TABLE IF EXISTS replacements; DROP TABLE IF EXISTS claim_subjects; DROP TABLE search_log_results; DROP TABLE search_log; DROP TABLE run_records;
DELETE FROM retention WHERE item_type IN ('wiki_version', 'search_miss');
UPDATE schema_version SET version = 1;
"""


def test_migration():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "store.db"
        db = sqlite3.connect(path, isolation_level=None)
        db.executescript(SCHEMA)
        db.executescript(V1_SEARCH)
        db.execute("insert into sources (id, kind, locator, name, added_at) values (1, 'git_repo', '/r', 'r', ?)", (NOW,))
        db.execute("insert into projects (id, name, created_at) values ('pwi', 'P', ?)", (NOW,))
        db.execute(UPSERT_EVENT, {**event("old1", "Old commit"), "payload": json.dumps({"body": "porque sim"})})
        db.execute("insert into audit_log (at, actor, action, item_type, item_id) values (?, 'me', 'settings', 'source', '1')", (NOW,))
        db.execute("create table audit_check as select sql from sqlite_master where name = 'audit_log'")
        db.close()
        store.create_or_check(path)
        db = sqlite3.connect(path)
        check("an older store is upgraded to the current schema version, keeping its data",
              db.execute("select version from schema_version").fetchone() == (store.SCHEMA_VERSION,)
              and db.execute("select count(*) from events").fetchone() == (1,))
        check("the audit trail keeps its rows through the upgrade, and can record confidential reads",
              db.execute("select count(*) from audit_log").fetchone() == (1,)
              and db.execute("insert into audit_log (at, actor, action, item_type) values (?, 'claude',"
                             " 'read_confidential', 'event')", (NOW,)).rowcount == 1)
        check("the upgrade adds the online-sources allowlist, with Gmail, Chat and Drive off until I turn them on",
              dict(db.execute("select provider, enabled from connectors").fetchall())
              == {"github": 1, "google_calendar": 1, "notion": 1, "gmail": 0, "google_chat": 0, "google_drive": 0}
              and db.execute("insert into project_aliases values ('gmail_query', 'label:x', 'pwi', 'me', ?)", (NOW,)).rowcount == 1)
        check("the upgrade adds the wiki, search misses, and their retention and audit",
              db.execute("select count(*) from wiki_pages").fetchone() == (0,)
              and db.execute("select count(*) from search_misses").fetchone() == (0,)
              and db.execute("select count(*) from wiki_runs").fetchone() == (0,)
              and dict(db.execute("select item_type, days from retention where item_type in ('wiki_version', 'search_miss')"))
              == {"wiki_version": 90, "search_miss": 90}
              and db.execute("insert into audit_log (at, actor, action, item_type) values (?, 'claude', 'read_repo', 'repo')",
                             (NOW,)).rowcount == 1)
        db.execute(UPSERT_EVENT, event("tmp1", "A commit to delete"))
        db.execute("insert into search_log (at, query, kinds, found) values (?, 'old', '[]', 1)", (NOW,))
        db.execute("insert into search_log_results (log_id, position, item_type, item_id) values (1, 1, 'event', 'git:commit:tmp1')")
        db.execute("delete from events where id = 'git:commit:tmp1'")
        check("the upgrade adds the run records and the search log, whose results go with the item they name",
              db.execute("select count(*) from run_records").fetchone() == (0,)
              and db.execute("select count(*) from search_log").fetchone() == (1,)
              and db.execute("select count(*) from search_log_results").fetchone() == (0,))
        check("after the upgrade, existing events are searchable by message body",
              db.execute("select count(*) from events_fts where events_fts match 'porque'").fetchone() == (1,))
        backup = sqlite3.connect(Path(tmp) / "store.db.bak-v1")
        check("the store is backed up before the upgrade, at its old version",
              backup.execute("select version from schema_version").fetchone() == (1,))
        db.execute("update schema_version set version = 99")
        db.commit()
        try:
            store.create_or_check(path)
            check("a store from newer code is refused, not downgraded", False)
        except RuntimeError as e:
            check("a store from newer code is refused, not downgraded", "newer than this code" in str(e))


if __name__ == "__main__":
    main()
