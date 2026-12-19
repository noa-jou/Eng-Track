from dataclasses import dataclass

from data.helpers.quiz_history import overall_performance


@dataclass(frozen=True)
class QuizStats:
    total: int
    completed: int
    answered: int
    correct: int

    @property
    def unfinished(self):
        return self.total - self.completed

    @property
    def accuracy(self):
        if self.answered == 0:
            return None
        return 100 * self.correct / self.answered


@dataclass(frozen=True)
class Statistics:
    cards: int
    cards_added_today: int
    overall: QuizStats
    today: QuizStats


def get_statistics(db):
    """Read collection and quiz statistics for the local calendar day."""
    today = db.execute("SELECT date('now', 'localtime')").fetchone()[0]

    cards, cards_added_today = db.execute(
        """
        SELECT COUNT(*),
               COUNT(CASE WHEN date(created_at, 'localtime') = ? THEN 1 END)
        FROM cards
        """,
        (today,),
    ).fetchone()

    rows = db.execute(
        """
        WITH quiz_totals AS (
            SELECT q.id,
                   date(q.started_at, 'localtime') AS quiz_day,
                   COUNT(*) AS questions,
                   COUNT(i.result) AS answered,
                   COUNT(CASE WHEN i.result = 1 THEN 1 END) AS correct
            FROM quizzes AS q
            JOIN quiz_items AS i ON i.quiz_id = q.id
            GROUP BY q.id
        )
        SELECT quiz_day = ? AS is_today,
               COUNT(*) AS quizzes,
               SUM(answered = questions) AS completed,
               SUM(answered) AS answered,
               SUM(correct) AS correct
        FROM quiz_totals
        GROUP BY is_today
        """,
        (today,),
    ).fetchall()

    total_quizzes = 0
    total_completed = 0
    today_stats = QuizStats(0, 0, 0, 0)

    for is_today, quizzes, completed, answered, correct in rows:
        total_quizzes += quizzes
        total_completed += completed
        if is_today:
            today_stats = QuizStats(quizzes, completed, answered, correct)

    answered, correct = overall_performance(db)
    return Statistics(
        cards=cards,
        cards_added_today=cards_added_today,
        overall=QuizStats(total_quizzes, total_completed, answered, correct),
        today=today_stats,
    )