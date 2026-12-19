import sqlite3
import unicodedata

from pathlib import Path


SCHEMA_PATH = Path(__file__).with_name("schema.sql")
DATA_DIR = Path(__file__).resolve().parent.parent

DB_PATH = DATA_DIR / "eng-track.sqlite"
SCHEMA_PATH = DATA_DIR / "schema.sql"

APPLICATION_ID = 0x4554524B  # ETRK (Eng TRacK)
SCHEMA_VERSION = 1


def normalize_spelling(text):
    """Normalize Unicode spelling while preserving letter case."""

    return unicodedata.normalize("NFC", text)


def _is_current(db):
    """Check the database identity and schema version."""

    app_id = db.execute(
        "PRAGMA application_id"
    ).fetchone()[0]

    version = db.execute(
        "PRAGMA user_version"
    ).fetchone()[0]

    if app_id == APPLICATION_ID:
        if version != SCHEMA_VERSION:
            raise ValueError(
                f"Unsupported Eng-Track schema version {version}."
            )

        return True

    has_objects = db.execute(
        "SELECT 1 FROM sqlite_master LIMIT 1"
    ).fetchone()

    if app_id or version or has_objects:
        raise ValueError(
            "Not an Eng-Track database."
        )

    return False


def open_database(path=DB_PATH):
    """Open an existing database or initialize a new one."""

    db = sqlite3.connect(path)

    try:
        db.execute("PRAGMA foreign_keys = ON")

        # Existing databases do not need a write lock.
        if _is_current(db):
            return db

        # Initialize a new database.
        with db:
            db.execute("BEGIN IMMEDIATE")

            # Another process may have initialized it first.
            if _is_current(db):
                return db

            sql = SCHEMA_PATH.read_text(
                encoding="utf-8"
            )

            statement = ""

            for line in sql.splitlines(keepends=True):
                statement += line

                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""

            if statement.strip():
                raise ValueError(
                    "Incomplete SQL at the end of schema.sql."
                )

            db.execute(
                f"PRAGMA application_id = {APPLICATION_ID}"
            )

            db.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

        return db

    except BaseException:
        db.close()
        raise