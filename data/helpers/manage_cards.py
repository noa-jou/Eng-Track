from contextlib import closing
from sqlite3 import IntegrityError

from .open_db import normalize_spelling, open_database
from .card_validation import checked_word


EDIT_COLUMNS = {
    "spelling": "spelling",
    "clue": "pre_quiz_hint",
    "note": "post_answer_hint",
    "level": "level",
}


def card_exists(db, spelling):
    """Check whether a flashcard already exists."""

    return db.execute(
        """
        SELECT 1
        FROM cards
        WHERE spelling = ?
        """,
        (normalize_spelling(spelling),),
    ).fetchone() is not None
    
    
def has_cards(db):
    """Return whether the collection contains any flashcards."""

    return db.execute(
        "SELECT 1 FROM cards LIMIT 1"
    ).fetchone() is not None


def check_card_exists(spelling):
    """Check one spelling using a short database connection."""

    with closing(open_database()) as db:
        return card_exists(db, spelling)


def _search_key(text):
    """Normalize text for case-insensitive searches."""

    return " ".join(normalize_spelling(text or "").casefold().split())


def find_cards(db, query):
    """Return card IDs, spellings and clues for editing or quiz selection."""

    query = normalize_spelling(query.strip())

    # Browse all cards when the search field is empty.
    if not query:
        return db.execute(
            """
            SELECT id, spelling, pre_quiz_hint
            FROM cards
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

    # Register Unicode-aware search on this connection.
    db.create_function(
        "search_key",
        1,
        _search_key,
        deterministic=True,
    )

    # Support YYYY, YYYYMM and YYYYMMDD.
    date_prefix = None

    if (
        query.isascii()
        and query.isdigit()
        and len(query) in (4, 6, 8)
    ):
        date_prefix = query

    return db.execute(
        """
        SELECT c.id,
               c.spelling,
               c.pre_quiz_hint

        FROM cards AS c

        WHERE instr(
            search_key(c.spelling), :key
        ) > 0

        OR instr(
            search_key(c.pre_quiz_hint), :key
        ) > 0

        OR instr(
            search_key(c.post_answer_hint), :key
        ) > 0

        OR (
            :date_prefix IS NOT NULL
            AND strftime(
                '%Y%m%d',
                c.created_at,
                'localtime'
            ) LIKE :date_prefix || '%'
        )

        OR c.id IN (
            SELECT card_id
            FROM card_related_words
            WHERE instr(
                search_key(spelling), :key
            ) > 0
        )

        ORDER BY
            CASE
                WHEN c.spelling = :query THEN 1
                WHEN search_key(c.spelling) = :key THEN 2
                WHEN instr(
                    search_key(c.spelling), :key
                ) > 0 THEN 3
                ELSE 4
            END,

            c.created_at DESC,
            c.id DESC
        """,
        {
            "query": query,
            "key": _search_key(query),
            "date_prefix": date_prefix,
        },
    ).fetchall()


def get_related_words(db, card_id):
    """Return related words sorted by spelling."""
    rows = db.execute(
        """
        SELECT spelling FROM card_related_words
        WHERE card_id = ? ORDER BY spelling
        """,
        (card_id,),
    )
    return [word for (word,) in rows]


def get_card_details(db, card_id):
    """Load a flashcard and its related words."""

    row = db.execute(
        """
        SELECT spelling,
               pre_quiz_hint,
               post_answer_hint,
               level,
               datetime(created_at, 'localtime')

        FROM cards
        WHERE id = ?
        """,
        (card_id,),
    ).fetchone()

    if row is None:
        return None

    spelling, clue, note, level, created = row

    return {
        "spelling": spelling,
        "clue": clue,
        "note": note,
        "level": level,
        "created": created,
        "related": get_related_words(db, card_id),
    }


def update_field(db, card_id, field, value):
    """Update one editable flashcard field."""

    column = EDIT_COLUMNS[field]

    if field == "spelling":
        value = checked_word(value)

    try:
        with db:
            updated = db.execute(
                f"""
                UPDATE cards
                SET {column} = ?
                WHERE id = ?
                """,
                (value, card_id),
            )

    except IntegrityError:
        if field == "spelling":
            duplicate = db.execute(
                """
                SELECT 1
                FROM cards
                WHERE spelling = ?
                  AND id <> ?
                """,
                (value, card_id),
            ).fetchone()

            if duplicate:
                return "edit_duplicate"

        raise

    return (
        "common_changes_saved"
        if updated.rowcount
        else "edit_card_missing"
    )


def change_relation(db, card_id, action, word):
    """Add or remove a related word."""

    action = action.upper()

    if action not in ("A", "D"):
        return "common_invalid_option"

    word = checked_word(word) if action == "A" else normalize_spelling(word)

    with db:
        db.execute("BEGIN IMMEDIATE")

        # Check whether the original card still exists.
        owner = db.execute(
            """
            SELECT spelling
            FROM cards
            WHERE id = ?
            """,
            (card_id,),
        ).fetchone()

        if owner is None:
            return "edit_card_missing"

        # Find an existing relation.
        match = db.execute(
            """
            SELECT related_card_id
            FROM card_related_words
            WHERE card_id = ?
              AND spelling = ?
            """,
            (card_id, word),
        ).fetchone()

        # Add a related word.
        if action == "A":
            if owner[0] == word:
                return "common_self_link"

            if match is not None:
                return "edit_already_related"

            db.execute(
                """
                INSERT INTO related_words (
                    card_id,
                    related_spelling
                )
                VALUES (?, ?)
                """,
                (card_id, word),
            )

        # The requested relation does not exist.
        elif match is None:
            return "edit_not_related"

        # Remove an unlinked text relation.
        elif match[0] is None:
            db.execute(
                """
                DELETE FROM related_words
                WHERE card_id = ?
                  AND related_spelling = ?
                """,
                (card_id, word),
            )

        # Remove a relation between two existing cards.
        else:
            other_id = match[0]

            db.execute(
                """
                DELETE FROM related_words
                WHERE (card_id = ? AND related_card_id = ?)
                   OR (card_id = ? AND related_card_id = ?)
                """,
                (card_id, other_id, other_id, card_id),
            )

    return "common_changes_saved"


def delete_card(db, card_id):
    """Delete a flashcard."""

    with db:
        deleted = db.execute(
            """
            DELETE FROM cards
            WHERE id = ?
            """,
            (card_id,),
        )

    return (
        "edit_deleted"
        if deleted.rowcount
        else "edit_card_missing"
    )