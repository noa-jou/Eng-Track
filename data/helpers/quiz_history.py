from datetime import date
from set.helpers.app_limits import MAX_QUIZ_SIZE

def start_quiz(db, card_ids):
    """Save an independent quiz and return its ID and code."""
    card_ids = list(card_ids)
    if not 1 <= len(card_ids) <= MAX_QUIZ_SIZE:
        raise ValueError(f"A quiz must contain between 1 and {MAX_QUIZ_SIZE} cards.")

    with db:
        if not db.in_transaction:
            db.execute("BEGIN IMMEDIATE")
        day = date.today().strftime("%Y%m%d")
        number = db.execute(
            "SELECT COALESCE(MAX(CAST(substr(quiz_code, 10) AS INTEGER)), 0) + 1 "
            "FROM quizzes WHERE quiz_code GLOB ?",
            (day + "-*",),
        ).fetchone()[0]
        code = f"{day}-{number:02d}"
        quiz_id = db.execute(
            "INSERT INTO quizzes (quiz_code) VALUES (?)",
            (code,),
        ).lastrowid

        for card_id in card_ids:
            item = db.execute(
                """
                INSERT INTO quiz_items (quiz_id, card_id, spelling_at_start)
                SELECT ?, id, spelling
                FROM cards
                WHERE id = ?
                """,
                (quiz_id, card_id),
            )
            if item.rowcount == 0:
                raise ValueError(f"Card {card_id} no longer exists.")

    return quiz_id, code


def record_answer(db, quiz_id, spelling_at_start, *, correct):
    """Save the first result for one word in a quiz."""
    if not isinstance(correct, bool):
        raise TypeError("correct must be True or False.")

    with db:
        cursor = db.execute(
            """
            UPDATE quiz_items
            SET result = ?
            WHERE quiz_id = ?
              AND spelling_at_start = ?
              AND result IS NULL
            """,
            (int(correct), quiz_id, spelling_at_start),
        )

        if cursor.rowcount == 0:
            raise ValueError("This quiz item does not exist or already has a result.")
        
def load_quiz_cards(db, card_ids):
    """Load the selected cards in quiz order."""
    cards = []
    for card_id in card_ids:
        card = db.execute(
            """
            SELECT id, spelling, pre_quiz_hint, post_answer_hint, level
            FROM cards WHERE id = ?
            """,
            (card_id,),
        ).fetchone()
        if card is None:
            raise ValueError(f"Card {card_id} no longer exists.")
        cards.append(card)
    return cards


def update_card_level(db, card_id, level):
    with db:
        db.execute("UPDATE cards SET level = ? WHERE id = ?", (level, card_id))


def quiz_results(db, quiz_id):
    return db.execute(
        """
        SELECT spelling_at_start, result FROM quiz_items
        WHERE quiz_id = ? ORDER BY spelling_at_start
        """,
        (quiz_id,),
    ).fetchall()
