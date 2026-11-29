"""Opens the layer's SQLite store, creating it from schema/schema.sql on first start."""

import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schema" / "schema.sql"
MIGRATIONS_DIR = SCHEMA_PATH.with_name("migrations")  # NNN_name.sql takes the store from version NNN-1 to NNN
SCHEMA_VERSION = 16

# The one way events are written: re-reading a record never duplicates it, and only
# a real content change (a correction, a session that grew) touches the row.
UPSERT_EVENT = """
INSERT INTO events (id, source_id, type, actor, project_id, occurred_at, utc_offset_min, ended_at, observed_at,
                    title, payload, payload_ref, content_hash)
VALUES (:id, :source_id, :type, :actor, :project_id, :occurred_at, :utc_offset_min, :ended_at, :observed_at,
        :title, :payload, :payload_ref, :content_hash)
ON CONFLICT (id) DO UPDATE SET
    actor = excluded.actor, title = excluded.title, payload = excluded.payload, payload_ref = excluded.payload_ref,
    project_id = excluded.project_id, occurred_at = excluded.occurred_at, ended_at = excluded.ended_at,
    utc_offset_min = excluded.utc_offset_min, content_hash = excluded.content_hash,
    changed_at = excluded.observed_at, gone_at = NULL
WHERE events.content_hash <> excluded.content_hash OR events.gone_at IS NOT NULL
"""


def utc(ts):
    """A Unix time as the store's UTC text, YYYY-MM-DDTHH:MM:SSZ."""
    return datetime.fromtimestamp(int(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now():
    return utc(datetime.now(timezone.utc).timestamp())


def setting(db, key, default=None):
    """One of my choices from the settings table, e.g. 'eod.vault'."""
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(db, key, value):
    """Saves a setting; None removes it."""
    if value is None:
        db.execute("DELETE FROM settings WHERE key = ?", (key,))
    else:
        db.execute("INSERT INTO settings VALUES (?, ?, ?) ON CONFLICT (key) DO UPDATE SET value = excluded.value,"
                   " changed_at = excluded.changed_at", (key, str(value), now()))


def local_offset_min(ts):
    """This machine's UTC offset, in minutes, at a Unix time (DST-aware)."""
    return int(datetime.fromtimestamp(ts, timezone.utc).astimezone().utcoffset().total_seconds() // 60)


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")  # SQLite doesn't remember it per database
    # A deleted row's bytes are overwritten with zeros, not left in the file's free pages: deleted means gone.
    db.execute("PRAGMA secure_delete = ON")
    return db


FTS_TABLES = ("events_fts", "claims_fts", "artifacts_fts", "wiki_fts", "wiki_pages_fts")


def scrub(db):
    """After a delete: what was deleted must not linger where SQLite keeps old bytes. The search indexes are merged,
    which drops the words of deleted rows from their segments, and the write-ahead log, which still holds the pages
    as they were before, is folded into the file and emptied. Call it outside a transaction."""
    for table in FTS_TABLES:
        db.execute(f"INSERT INTO {table} ({table}) VALUES ('optimize')")
    try:
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except sqlite3.OperationalError:
        pass  # another connection is mid-read; the next scrub, or the service's next start, does it


BACKUP_DAYS = 14  # a pre-upgrade copy is kept this long, then deleted: it holds what I've deleted since


def backups(path):
    path = Path(path)
    return sorted(path.parent.glob(path.name + ".bak-v*"))


def expire_backups(path, now=None, all_of_them=False):
    """Deletes the copies made before schema upgrades once they're BACKUP_DAYS old, or all of them (after a delete
    in the frontend, so a deleted item doesn't live on in a copy). Returns how many."""
    import time
    cutoff = (now or time.time()) - BACKUP_DAYS * 86400
    gone = 0
    for copy in backups(path):
        if all_of_them or copy.stat().st_mtime < cutoff:
            copy.unlink(missing_ok=True)
            gone += 1
    return gone


def statements(script):
    """The statements in a SQL script, keeping trigger bodies whole."""
    buffer = ""
    for line in script.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            yield buffer.strip()
            buffer = ""
    leftover = [line for line in buffer.splitlines() if line.strip() and not line.strip().startswith("--")]
    if leftover:
        raise ValueError(f"incomplete SQL statement: {leftover[0]}")


def migrate(path):
    """Upgrades an older store to SCHEMA_VERSION in one transaction, after backing it up once per version."""
    with closing(connect(path)) as db:
        version = db.execute("SELECT version FROM schema_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError(f"{path} has schema version {version}, newer than this code ({SCHEMA_VERSION}). "
                               "Install the newer code again.")
        if version == SCHEMA_VERSION:
            return
        backup = path.with_name(f"{path.name}.bak-v{version}")
        if not backup.exists():
            with closing(sqlite3.connect(backup)) as copy:
                db.backup(copy)
            os.chmod(backup, 0o600)
        db.execute("BEGIN IMMEDIATE")
        try:
            # Read again under the lock: the service and the CLI may both have started a migration.
            version = db.execute("SELECT version FROM schema_version").fetchone()[0]
            for number in range(version + 1, SCHEMA_VERSION + 1):
                [script] = MIGRATIONS_DIR.glob(f"{number:03d}_*.sql")
                for statement in statements(script.read_text(encoding="utf-8")):
                    db.execute(statement)
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise


def create_or_check(path):
    """Creates the store if it's missing, upgrades it if it's older, and checks its schema version."""
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.parent.chmod(0o700)
    if not path.exists():
        # Built under another name and renamed, so a failed first start never leaves a half-made store.
        new = path.with_name(path.name + ".new")
        new.unlink(missing_ok=True)
        db = connect(new)
        try:
            db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        finally:
            db.close()
        os.chmod(new, 0o600)
        new.replace(path)
    migrate(path)
    db = connect(path)
    try:
        version = db.execute("SELECT version FROM schema_version").fetchone()[0]
    finally:
        db.close()
    if version != SCHEMA_VERSION:
        raise RuntimeError(f"{path} has schema version {version}, but this code expects {SCHEMA_VERSION}")
