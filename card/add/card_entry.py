from card.add.cards import create_card
from setting.settings import load_language, load_messages

class _CardCancelled(Exception):
    pass


def _ask(prompt):
    answer = input(prompt).strip()
    if answer == "0":
        raise _CardCancelled
    return answer


def enter_card(db, messages=None):
    """Return the saved card ID, or None if the user cancels."""
    try:
        return _enter_card(db, messages)
    except _CardCancelled:
        return None


def _enter_card(db, messages):
    """Prompt for one flashcard, save it, and return its ID."""
    if messages is None:
        messages = load_messages(load_language())

    print(f"\n{messages['manual_title']}")
    print(messages["manual_cancel_help"])

    while True:
        spelling = _ask(messages["manual_word"])
        if spelling == "0":
            return None
        if not spelling:
            print(messages["manual_word_required"])
            continue

        existing = db.execute(
            "SELECT id FROM cards WHERE spelling = ? COLLATE NOCASE",
            (spelling,),
        ).fetchone()
        if existing is None:
            break

        print(messages["manual_duplicate"].format(word=spelling))

    clue = _ask(messages["manual_clue"])
    while not clue:
        clue = _ask(messages["manual_clue_required"])

    note = _ask(messages["manual_note"]) or None

    level = _ask(messages["manual_level"])
    while level not in ("1", "2", "3"):
        level = _ask(messages["manual_level_retry"])

    print()
    print(messages["manual_related_help"].format(word=spelling))

    related_words = []
    while True:
        word = _ask(messages["manual_related_word"])
        if not word:
            break
        if word.casefold() == spelling.casefold():
            print(messages["manual_self_link"])
            continue
        related_words.append(word)

    card_id = create_card(
        db,
        spelling,
        clue,
        int(level),
        post_answer_hint=note,
        related_words=related_words,
    )
    print(messages["manual_saved"].format(word=spelling))
    return card_id

