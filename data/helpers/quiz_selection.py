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
    """A blank search browses all cards. Text is matched literally."""
    text = text.strip()
    date = text.replace("-", "").replace("/", "")
    if not (date.isascii() and date.isdigit() and len(date) in (4, 6, 8)):
        date = None

    return db.execute(
        """
        SELECT c.id, c.spelling, c.level
        FROM cards AS c
        WHERE ? = ''
           OR instr(lower(c.spelling), lower(?)) > 0
           OR instr(lower(COALESCE(c.pre_quiz_hint, '')), lower(?)) > 0
           OR instr(lower(COALESCE(c.post_answer_hint, '')), lower(?)) > 0
           OR EXISTS (
               SELECT 1 FROM card_related_words AS r
               WHERE r.card_id = c.id AND instr(lower(r.spelling), lower(?)) > 0
           )
           OR replace(substr(c.created_at, 1, 10), '-', '') LIKE ? || '%'
        ORDER BY c.created_at DESC, c.id DESC
        """,
        (text, text, text, text, text, date),
    ).fetchall()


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