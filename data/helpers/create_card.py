from contextlib import closing
from sqlite3 import IntegrityError

from .manage_cards import card_exists, get_related_words
from .open_db import open_database
from .card_validation import checked_word


def create_card(
    db,
    spelling,
    pre_quiz_hint,
    level,
    post_answer_hint=None,
    *,
    related_words=(),
):
    """Save a flashcard and its related words together."""

    spelling = checked_word(spelling)

    with db:
        # Create the flashcard.
        cursor = db.execute(
            """
            INSERT INTO cards (
                spelling,
                pre_quiz_hint,
                level,
                post_answer_hint
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                spelling,
                pre_quiz_hint,
                level,
                post_answer_hint,
            ),
        )

        card_id = cursor.lastrowid

        if not related_words:
            return card_id

        # The insert trigger may already have linked existing cards.
        seen = {spelling}
        seen.update(get_related_words(db, card_id))

        # Save additional related words.
        for word in related_words:
            word = checked_word(word)

            if word in seen:
                continue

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

            seen.add(word)

    return card_id


def save_new_card(
    spelling,
    clue,
    level,
    note=None,
    related_words=(),
):
    """Save one flashcard using a short database connection."""

    with closing(open_database()) as db:
        try:
            return create_card(
                db,
                spelling,
                clue,
                level,
                post_answer_hint=note,
                related_words=related_words,
            )

        except IntegrityError:
            if card_exists(db, spelling):
                return None

            raise
