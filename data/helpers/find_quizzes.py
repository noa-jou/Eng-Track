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


def has_quizzes(db):
    """Return whether any quiz still has at least one question."""

    return db.execute(
        "SELECT 1 FROM quiz_items LIMIT 1"
    ).fetchone() is not None


def find_quizzes(db, prefix=""):
    """Find quizzes by date or exact quiz code. Blank lists all quizzes."""
    text = prefix.strip()
    _validate_search(text)

    rows = db.execute(
        """
        SELECT q.id, q.quiz_code,
            count(*) AS total,
            count(i.result) AS answered,
            count(CASE WHEN i.result = 1 THEN 1 END) AS correct
        FROM quizzes AS q
        JOIN quiz_items AS i ON i.quiz_id = q.id
        WHERE q.quiz_code GLOB :search
        GROUP BY q.id
        ORDER BY substr(q.quiz_code, 1, 8) DESC, q.id DESC
        """,
        {"search": text if "-" in text else text + "*"},
    )
    return [QuizSummary(*row) for row in rows]


def get_quiz_items(db, quiz_id):
    """Return (current spelling, result, card ID) for each quiz word."""
    return db.execute(
        """
        SELECT c.spelling, i.result, i.card_id
        FROM quiz_items AS i
        JOIN cards AS c ON c.id = i.card_id
        WHERE i.quiz_id = ?
        ORDER BY c.spelling COLLATE NOCASE
        """,
        (quiz_id,),
    ).fetchall()