import re
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class QuizSummary:
    quiz_id: int
    quiz_code: str
    total: int
    answered: int
    correct: int


def _validate_search(text):
    """Accept a year, month, day, or full quiz code."""
    if not text:
        return

    match = re.fullmatch(
        r"(?P<year>[0-9]{4})"
        r"(?:(?P<month>[0-9]{2})"
        r"(?:(?P<day>[0-9]{2})"
        r"(?:-(?P<number>[0-9]{2}|[1-9][0-9]{2,}))?)?)?",
        text,
    )
    if match is None or match["number"] == "00":
        raise ValueError("Invalid quiz search format.")

    # A missing month or day means the search covers that whole year or month.
    # date() also checks leap years and the number of days in each month.
    date(
        int(match["year"]),
        int(match["month"] or 1),
        int(match["day"] or 1),
    )


_QUIZ_CODES = """
WITH RECURSIVE dated AS (
    SELECT id, strftime('%Y%m%d', started_at, 'localtime') AS day
    FROM quizzes
),
numbered AS (
    SELECT id, day,
           row_number() OVER (
               PARTITION BY day ORDER BY id
           ) AS daily_number
    FROM dated
),
labelled AS (
    SELECT id, day, daily_number,
           printf('%s-%02d', day, daily_number) AS quiz_code
    FROM numbered
)
"""


def quiz_references(db, quiz_id):
    """Return the current quiz code and the original code for retries."""

    rows = db.execute(
        _QUIZ_CODES + """
        , history(id, parent) AS (
            SELECT id, source_quiz_id
            FROM quizzes
            WHERE id = :id

            UNION

            SELECT q.id, q.source_quiz_id
            FROM quizzes AS q
            JOIN history AS h ON q.id = h.parent
        )
        SELECT quiz_code
        FROM labelled JOIN history USING (id)
        WHERE id = :id OR parent IS NULL
        ORDER BY (id = :id) DESC
        """,
        {"id": quiz_id},
    )

    return [code for (code,) in rows]


def find_quizzes(db, prefix=""):
    """Find quizzes by date or exact quiz code. Blank lists all quizzes."""
    text = prefix.strip()
    _validate_search(text)

    rows = db.execute(
        _QUIZ_CODES + """
        SELECT q.id, q.quiz_code,
            count(*) AS total,
            count(i.result) AS answered,
            count(CASE WHEN i.result = 1 THEN 1 END) AS correct
        FROM labelled AS q
        JOIN quiz_items AS i ON i.quiz_id = q.id
        WHERE q.quiz_code = :search OR q.day LIKE :search || '%'
        GROUP BY q.id, q.quiz_code, q.day, q.daily_number
        ORDER BY q.day DESC, q.daily_number DESC
        """,
        {"search": text},
    )
    return [QuizSummary(*row) for row in rows]


def get_quiz_items(db, quiz_id):
    """Return (original spelling, result, current card ID) for each quiz word."""
    return db.execute(
        """
        SELECT spelling_at_start, result, card_id
        FROM quiz_items
        WHERE quiz_id = ?
        ORDER BY spelling_at_start COLLATE NOCASE
        """,
        (quiz_id,),
    ).fetchall()