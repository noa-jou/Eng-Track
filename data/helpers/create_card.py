from .find_cards import get_related_words
from .open_db import normalize_spelling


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

    spelling = normalize_spelling(spelling)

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
            word = normalize_spelling(word)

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