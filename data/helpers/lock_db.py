"""Allow one Eng-Track session per database path."""

import sqlite3

from .open_db import DB_PATH


def acquire_instance_lock(path=DB_PATH):
    """Keep this connection open for the entire session, then close it."""

    database = path.resolve()
    lock_file = database.with_name(database.name + ".lock")
    lock = sqlite3.connect(lock_file, timeout=0)
    try:
        # SQLite releases this lock even after a crash. Never unlink the file.
        lock.execute("BEGIN IMMEDIATE")
    except BaseException:
        lock.close()
        raise
    return lock
