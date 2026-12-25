from .find_cards import search_cards


def quiz_candidates(db):
    """Return each card once, with its creation date and answered attempts."""
    return db.execute(
        """
        SELECT c.id, c.spelling, c.level, c.created_at,
               COALESCE(attempts.total, 0)
        FROM cards AS c
        LEFT JOIN (
            SELECT card_id, COUNT(result) AS total
            FROM quiz_items
            GROUP BY card_id
        ) AS attempts ON attempts.card_id = c.id
        ORDER BY c.id
        """
    ).fetchall()


def search_quiz_cards(db, text):
    """Return card IDs, spellings and levels for manual selection."""
    return [(i, word, level) for i, word, _, level in search_cards(db, text)]


def review_days(db):
    """Return one result per card per local calendar day."""

    return db.execute(
        """
        SELECT
            i.card_id,
            date(q.started_at, 'localtime') AS day,
            MIN(i.result)

        FROM quiz_items AS i

        JOIN quizzes AS q
            ON q.id = i.quiz_id

        WHERE i.result IS NOT NULL
          AND i.card_id IS NOT NULL

        GROUP BY i.card_id, day

        ORDER BY i.card_id, day
        """
    )