from sqlite3 import Row


def quiz_candidates(db):
    """Load the fields used for quiz selection."""

    cursor = db.cursor()
    cursor.row_factory = Row
    return cursor.execute(
        """
        SELECT c.id, c.level, c.created_at,
               COALESCE(attempts.total, 0) AS answered
        FROM cards AS c
        LEFT JOIN (
            SELECT card_id, COUNT(result) AS total
            FROM quiz_items
            GROUP BY card_id
        ) AS attempts ON attempts.card_id = c.id
        ORDER BY c.id
        """
    ).fetchall()


def review_days(db):
    """Return one result per card per local calendar day."""

    return db.execute(
        """
        SELECT
            i.card_id,
            substr(q.quiz_code, 1, 4) || '-' || substr(q.quiz_code, 5, 2)
                || '-' || substr(q.quiz_code, 7, 2) AS day,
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