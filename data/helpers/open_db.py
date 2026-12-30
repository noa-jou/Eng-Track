import sqlite3
import unicodedata

from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent

DB_PATH = DATA_DIR / "eng-track.sqlite"
SCHEMA_PATH = DATA_DIR / "schema.sql"

APPLICATION_ID = 0x4554524B  # ETRK (Eng TRacK)
SCHEMA_VERSION = 4


def normalize_spelling(text):
    """Normalize Unicode spelling while preserving letter case."""

    return unicodedata.normalize("NFC", text)


def _schema_version(db):
    """Check the database identity and schema version."""

    app_id = db.execute(
        "PRAGMA application_id"
    ).fetchone()[0]

    version = db.execute(
        "PRAGMA user_version"
    ).fetchone()[0]

    if app_id == APPLICATION_ID:
        if version not in (3, SCHEMA_VERSION):
            raise sqlite3.DatabaseError(
                f"Unsupported Eng-Track schema version {version}."
            )

        return version

    has_objects = db.execute(
        "SELECT 1 FROM sqlite_master LIMIT 1"
    ).fetchone()

    if app_id or version or has_objects:
        raise sqlite3.DatabaseError(
            "Not an Eng-Track database."
        )

    return 0


def _upgrade_v3(db):
    """Keep only quiz items that still reference a card."""

    db.execute("ALTER TABLE quiz_items RENAME TO quiz_items_v3")

    db.execute("""
        CREATE TABLE quiz_items (
            quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
            card_id INTEGER NOT NULL REFERENCES cards(id) ON DELETE CASCADE,
            result INTEGER CHECK (result IN (0, 1)),
            PRIMARY KEY (quiz_id, card_id)
        );
    """)

    db.execute("""
        INSERT INTO quiz_items (quiz_id, card_id, result)
        SELECT i.quiz_id, i.card_id, i.result
        FROM quiz_items_v3 AS i
        JOIN cards AS c ON c.id = i.card_id
    """)

    db.execute("DROP TABLE quiz_items_v3")


def open_database(path=DB_PATH):
    """Open, create or upgrade an Eng-Track database."""

    db = sqlite3.connect(path)

    try:
        db.execute("PRAGMA foreign_keys = ON")

        if _schema_version(db) == SCHEMA_VERSION:
            return db

        with db:
            db.execute("BEGIN IMMEDIATE")

            version = _schema_version(db)

            if version == SCHEMA_VERSION:
                return db

            if version == 3:
                _upgrade_v3(db)
                db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
                return db

            # Read the database schema.
            try:
                sql = SCHEMA_PATH.read_text(
                    encoding="utf-8"
                )

            except (OSError, UnicodeDecodeError) as error:
                raise sqlite3.DatabaseError(
                    "Cannot read data/schema.sql."
                ) from error

            statement = ""

            for line in sql.splitlines(keepends=True):
                statement += line

                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""

            if statement.strip():
                raise sqlite3.DatabaseError(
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