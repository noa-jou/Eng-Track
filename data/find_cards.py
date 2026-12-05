from sqlite3 import IntegrityError


EDIT_COLUMNS = {
    "spelling": "spelling",
    "clue": "pre_quiz_hint",
    "note": "post_answer_hint",
    "level": "level",
}


def find_cards(db, query):
    date_prefix = None
    if query.isascii() and query.isdigit() and len(query) in (4, 6, 8):
        date_prefix = query
        if len(query) == 8 and query.endswith("00"):
            date_prefix = query[:6]

    return db.execute(
        """
        SELECT c.id, c.spelling, c.pre_quiz_hint
        FROM cards AS c
        WHERE :query = ''
           OR instr(lower(c.spelling), lower(:query)) > 0
           OR instr(lower(c.pre_quiz_hint), lower(:query)) > 0
           OR instr(lower(c.post_answer_hint), lower(:query)) > 0
           OR strftime('%Y%m%d', c.created_at, 'localtime')
                  LIKE :date_prefix || '%'
           OR EXISTS (
               SELECT 1 FROM card_related_words AS r
               WHERE r.card_id = c.id
                 AND instr(lower(r.spelling), lower(:query)) > 0
           )
        ORDER BY (c.spelling = :query COLLATE NOCASE) DESC,
                 c.created_at DESC, c.id DESC
        """,
        {"query": query, "date_prefix": date_prefix},
    ).fetchall()


def get_card_details(db, card_id):
    row = db.execute(
        """
        SELECT spelling, pre_quiz_hint, post_answer_hint, level,
               datetime(created_at, 'localtime')
        FROM cards WHERE id = ?
        """,
        (card_id,),
    ).fetchone()
    if row is None:
        return None

    related = db.execute(
        """
        SELECT spelling FROM card_related_words
        WHERE card_id = ?
        ORDER BY spelling COLLATE NOCASE
        """,
        (card_id,),
    ).fetchall()

    spelling, clue, note, level, created = row
    return {
        "spelling": spelling,
        "clue": clue,
        "note": note,
        "level": level,
        "created": created,
        "related": [item[0] for item in related],
    }


def update_field(db, card_id, field, value):
    column = EDIT_COLUMNS[field]
    try:
        with db:
            updated = db.execute(
                f"UPDATE cards SET {column} = ? WHERE id = ?",
                (value, card_id),
            )
    except IntegrityError as error:
        if field == "spelling" and db.execute(
            "SELECT 1 FROM cards WHERE spelling = ? AND id <> ?",
            (value, card_id),
        ).fetchone():
            return "edit_duplicate"
        raise

    return "edit_saved" if updated.rowcount else "edit_card_missing"


def change_relation(db, card_id, action, word):
    with db:
        db.execute("BEGIN IMMEDIATE")
        owner = db.execute(
            "SELECT spelling FROM cards WHERE id = ?", (card_id,)
        ).fetchone()
        if owner is None:
            return "edit_card_missing"

        match = db.execute(
            """
            SELECT related_card_id FROM card_related_words
            WHERE card_id = ? AND spelling = ? COLLATE NOCASE
            """,
            (card_id, word),
        ).fetchone()

        if action == "A":
            if owner[0].casefold() == word.casefold():
                return "manual_self_link"
            if match is not None:
                return "edit_already_related"

            # The schema links this spelling if its card already exists.
            db.execute(
                "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
                (card_id, word),
            )
        elif match is None:
            return "edit_not_related"
        elif match[0] is None:
            db.execute(
                "DELETE FROM related_words WHERE card_id = ? AND related_spelling = ?",
                (card_id, word),
            )
        else:
            other_id = match[0]
            db.execute(
                """
                DELETE FROM related_words
                WHERE (card_id = ? AND related_card_id = ?)
                   OR (card_id = ? AND related_card_id = ?)
                """,
                (card_id, other_id, other_id, card_id),
            )

    return "edit_saved"


def delete_card(db, card_id):
    with db:
        deleted = db.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    return "edit_deleted" if deleted.rowcount else "edit_card_missing"