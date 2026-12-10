from sqlite3 import IntegrityError

from data.create_card import create_card


class CardCancelled(Exception):
    """The user entered 0 to leave the current card flow."""


def ask(prompt):
    value = input(prompt).strip()
    if value == "0":
        raise CardCancelled
    return value


def ask_level(prompt, retry_prompt):
    while True:
        value = ask(prompt)
        if value in ("1", "2", "3"):
            return int(value)
        prompt = retry_prompt


def card_exists(db, spelling):
    return db.execute(
        "SELECT 1 FROM cards WHERE spelling = ? COLLATE NOCASE",
        (spelling,),
    ).fetchone() is not None


def save_new_card(db, spelling, clue, level, note=None, related_words=()):
    """Return the new card ID, or None if the spelling already exists."""
    try:
        return create_card(
            db, spelling, clue, level,
            post_answer_hint=note,
            related_words=related_words,
        )
    except IntegrityError as error:
        if error.sqlite_errorname == "SQLITE_CONSTRAINT_UNIQUE" and card_exists(db, spelling):
            return None
        raise


def finish_card(db, spelling, clue, messages, dash=3):
    """Collect the remaining details and save one interactive card."""
    
    print()
    print("-"*(dash+1))
    note = ask(messages["manual_note"]) or None
    
    print()
    print("-"*(dash+2))
    level = ask_level(messages["manual_level"], messages["manual_level_retry"])

    print()
    print("-"*(dash+3))
    print(messages["manual_related_help"].format(word=spelling))
    print()
    
    related_words = []
    while True:
        word = ask(messages["manual_related_word"])
        if not word:
            break
        if word.casefold() == spelling.casefold():
            print(messages["manual_self_link"])
            continue
        related_words.append(word)


    card_id = save_new_card(db, spelling, clue, level, note, related_words)
    key = "manual_duplicate" if card_id is None else "manual_saved"
    
    print()
    print("-"*(dash+4))
    print(messages[key].format(word=spelling))

    return card_id