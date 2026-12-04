import sqlite3
from pathlib import Path


SCHEMA_PATH = Path(__file__).with_name("schema.sql")
DB_PATH = Path(__file__).with_name("eng-track.sqlite")
APPLICATION_ID = 0x4554524B  # The letters ETRK (short for Eng-Track)
SCHEMA_VERSION = 1


def open_database(path):
    db = sqlite3.connect(path)

    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("BEGIN IMMEDIATE")

        with db:
            app_id = db.execute("PRAGMA application_id").fetchone()[0]
            version = db.execute("PRAGMA user_version").fetchone()[0]

            if app_id == APPLICATION_ID:
                if version != SCHEMA_VERSION:
                    raise ValueError(f"Unsupported Eng-Track schema version {version}.")
            else:
                has_objects = db.execute(
                    "SELECT 1 FROM sqlite_master LIMIT 1"
                ).fetchone()

                if app_id or version or has_objects:
                    raise ValueError(
                        "This database is not recognised as an Eng-Track collection."
                    )

                statement = ""
                for line in SCHEMA_PATH.read_text(encoding="utf-8").splitlines(keepends=True):
                    statement += line
                    if sqlite3.complete_statement(statement):
                        db.execute(statement)
                        statement = ""

                if statement.strip():
                    raise ValueError("Incomplete SQL at the end of schema.sql.")

                db.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

        return db

    except BaseException:
        db.close()
        raise