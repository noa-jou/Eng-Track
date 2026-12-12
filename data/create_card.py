from .open import DB_PATH, open_database
from contextlib import closing

def create_card(
    db, spelling, pre_quiz_hint, level, post_answer_hint=None, *, related_words=()
):
    """Save a flashcard and its related words together."""
    with closing(open_database(DB_PATH)) as db:
        cursor = db.execute(
            """
            INSERT INTO cards (spelling, pre_quiz_hint, level, post_answer_hint)
            VALUES (?, ?, ?, ?)
            """,
            (spelling, pre_quiz_hint, level, post_answer_hint),
        )
        card_id = cursor.lastrowid

        for word in related_words:
            linked = db.execute(
                """
                SELECT 1 FROM card_related_words
                WHERE card_id = ? AND spelling = ? COLLATE NOCASE
                """,
                (card_id, word),
            ).fetchone()
            if linked is not None:
                continue

            target = db.execute(
                "SELECT id FROM cards WHERE spelling = ? COLLATE NOCASE",
                (word,),
            ).fetchone()

            if target is None:
                db.execute(
                    "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
                    (card_id, word),
                )
            else:
                first_id, second_id = sorted((card_id, target[0]))
                db.execute(
                    "INSERT INTO related_words (card_id, related_card_id) VALUES (?, ?)",
                    (first_id, second_id),
                )

    return card_id