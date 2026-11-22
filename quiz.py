def start_quiz(db, card_ids, source_quiz_id=None):
    """Save a new quiz and its selected words. Return the new quiz ID."""
    card_ids = list(card_ids)
    if not 1 <= len(card_ids) <= 50:
        raise ValueError("A quiz must contain between 1 and 50 cards.")

    with db:
        quiz_id = db.execute(
            "INSERT INTO quizzes (source_quiz_id) VALUES (?)",
            (source_quiz_id,),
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

    return quiz_id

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
        
def overall_performance(db):
    """Return (total answered, total correct) across all quizzes."""
    return db.execute(
        "SELECT COUNT(result), COALESCE(SUM(result), 0) FROM quiz_items"
    ).fetchone()
    
    
def unanswered_cards(db, quiz_id):
    """Return the current cards for words left unanswered in this quiz."""
    return db.execute(
        """
        SELECT cards.id, cards.spelling
        FROM quiz_items
        JOIN cards ON cards.id = quiz_items.card_id
        WHERE quiz_items.quiz_id = ?
          AND quiz_items.result IS NULL
        ORDER BY cards.spelling COLLATE NOCASE
        """,
        (quiz_id,),
    ).fetchall()
    
def missed_cards(db, quiz_id):
    """Return surviving cards answered incorrectly in this quiz."""
    return db.execute(
        """
        SELECT cards.id, cards.spelling
        FROM quiz_items
        JOIN cards ON cards.id = quiz_items.card_id
        WHERE quiz_items.quiz_id = ?
          AND quiz_items.result = 0
        ORDER BY cards.spelling
        """,
        (quiz_id,),
    ).fetchall()