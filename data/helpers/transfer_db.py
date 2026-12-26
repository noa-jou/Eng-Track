import json
from datetime import datetime
from pathlib import Path
import unicodedata
from .hints import merge_hint
from .open_db import DATA_DIR, normalize_spelling
EXPORT_DIR = DATA_DIR / "export"

def export_summary(db):
    """Return the card count and creation time range."""

    return db.execute(
        """
        SELECT
            COUNT(*),
            datetime(MIN(created_at), 'localtime'),
            datetime(MAX(created_at), 'localtime')
        FROM cards
        """
    ).fetchone()

def default_export_path():
    EXPORT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    return EXPORT_DIR / f"eng-track-cards-{stamp}.json"

def export_cards(db, path=None):
    if path is None:
        path = default_export_path()

    # Read cards and links from the same SQLite snapshot.
    if db.in_transaction:
        raise RuntimeError("Finish the current transaction before exporting.")

    with db:
        db.execute("BEGIN")
        cards = []
        by_id = {}

        for card_id, spelling, clue, note, level in db.execute(
            """
            SELECT id, spelling, pre_quiz_hint, post_answer_hint, level
            FROM cards
            ORDER BY spelling COLLATE NOCASE
            """
        ):
            card = {
                "spelling": spelling,
                "pre_quiz_hint": clue,
                "post_answer_hint": note,
                "level": level,
                "related_words": [],
            }
            cards.append(card)
            by_id[card_id] = card

        for card_id, spelling in db.execute(
            """
            SELECT card_id, spelling
            FROM card_related_words
            ORDER BY card_id, spelling COLLATE NOCASE
            """
        ):
            by_id[card_id]["related_words"].append(spelling)

    content = json.dumps(
        {"format": "eng-track-cards", "version": 1, "hint_format": "double-quoted-plus", "cards": cards},
        ensure_ascii=False,
        indent=2,
    )

    # An existing export may be the user's only backup.
    with path.open("x", encoding="utf-8") as file:
        file.write(content + "\n")

    return len(cards)


class SpellingConflict(RuntimeError):
    """Two existing cards share the same normalized spelling."""


def _prepare_existing(db, words):
    """Normalize only spellings used by this import, keeping card IDs."""
    ids = {}
    updates = []

    for card_id, raw in db.execute("SELECT id, spelling FROM cards"):
        word = normalize_spelling(raw)
        if word not in words:
            continue
        if word in ids:
            raise SpellingConflict(word)

        ids[word] = card_id
        if raw != word:
            updates.append((word, card_id))

    db.executemany("UPDATE cards SET spelling = ? WHERE id = ?", updates)

    # Replay old text references after all cards exist, using the link trigger.
    remove = []
    pending = []
    for rowid, owner, raw in db.execute(
        "SELECT rowid, card_id, related_spelling FROM related_words "
        "WHERE related_spelling IS NOT NULL"
    ):
        word = normalize_spelling(raw)
        if word in words and raw != word:
            remove.append((rowid,))
            if ids.get(word) != owner:
                pending.append((owner, [word]))

    db.executemany("DELETE FROM related_words WHERE rowid = ?", remove)
    return ids, pending


class ReservedSpelling(ValueError):
    """The card spelling is also the command to leave a quiz."""


class InvalidCard(ValueError):
    """Report the card number, JSON field and reason for rejection."""


def _read_card(card, number):
    """Validate one imported card and normalize its spellings."""

    def read_word(value, field):
        if not isinstance(value, str) or not value:
            raise InvalidCard(number, field, "transfer_card_word")

        # Spellings and related words must fit on one input line.
        if any(
            unicodedata.category(char) in ("Cc", "Zl", "Zp")
            for char in value
        ):
            raise InvalidCard(number, field, "transfer_card_controls")

        if value != value.strip():
            raise InvalidCard(number, field, "transfer_card_word")

        return normalize_spelling(value)

    if not isinstance(card, dict):
        raise InvalidCard(number, "cards", "transfer_card_object")

    spelling = card.get("spelling")
    clue = card.get("pre_quiz_hint")
    note = card.get("post_answer_hint")
    level = card.get("level")
    related = card.get("related_words")

    # Reserve 0 for leaving a quiz.
    if isinstance(spelling, str) and spelling.strip() == "0":
        raise ReservedSpelling(number)

    spelling = read_word(spelling, "spelling")

    if not isinstance(clue, str) or not clue.strip():
        raise InvalidCard(number, "pre_quiz_hint", "transfer_card_clue")

    if note is not None and (not isinstance(note, str) or not note.strip()):
        raise InvalidCard(number, "post_answer_hint", "transfer_card_note")

    if type(level) is not int or level not in (1, 2, 3):
        raise InvalidCard(number, "level", "transfer_card_level")

    if not isinstance(related, list):
        raise InvalidCard(number, "related_words", "transfer_card_related")

    words = []
    for index, value in enumerate(related):
        field = f"related_words[{index}]"
        word = read_word(value, field)
        if word == spelling:
            raise InvalidCard(number, field, "common_self_link")
        words.append(word)

    return spelling, clue, note, level, words


def import_cards(db, path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or data.get("format") != "eng-track-cards"
        or type(data.get("version")) is not int
        or data["version"] != 1
        or not isinstance(data.get("cards"), list)
    ):
        raise ValueError("Expected an Eng-Track version 1 card export.")

    if db.in_transaction:
        raise RuntimeError("Finish the current transaction before importing.")

    entries = []
    words = set()

    for number, card in enumerate(data["cards"], start=1):
        spelling, clue, note, level, related = _read_card(card, number)
        entries.append((spelling, clue, note, level, related))
        words.add(spelling)
        words.update(related)

    hint_format = data.get("hint_format")

    added, changed, imported = set(), set(), set()

    with db:
        db.execute("BEGIN IMMEDIATE")
        ids, pending_links = _prepare_existing(db, words)

        for spelling, clue, note, level, related in entries:
            card_id = ids.get(spelling)
            old = (None, None, 0)

            # Load the existing hints and difficulty.
            if card_id is not None:

                old = tuple(db.execute(
                    """
                    SELECT pre_quiz_hint, post_answer_hint, level
                    FROM cards
                    WHERE id = ?
                    """,
                    (card_id,),
                ).fetchone())

            # Preserve distinct hints and the higher difficulty.
            values = (
                merge_hint(
                    old[0],
                    clue,
                    hint_format=hint_format,
                ),
                merge_hint(
                    old[1],
                    note,
                    "+ ",
                    hint_format=hint_format,
                ),
                max(old[2], level),
            )

            # Create a new flashcard.
            if card_id is None:

                card_id = db.execute(
                    """
                    INSERT INTO cards (
                        spelling,
                        pre_quiz_hint,
                        post_answer_hint,
                        level
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (spelling, *values),
                ).lastrowid

                ids[spelling] = card_id
                added.add(card_id)

            # Update only when the card has changed.
            elif values != old:

                db.execute(
                    """
                    UPDATE cards
                    SET pre_quiz_hint = ?,
                        post_answer_hint = ?,
                        level = ?
                    WHERE id = ?
                    """,
                    (*values, card_id),
                )

                changed.add(card_id)

            imported.add(card_id)
            pending_links.append((card_id, related))

        # A single relationship is visible on both cards.
        names = {
            i: word
            for word, i in ids.items()
        }

        seen = {
            (i, word)
            for i, word in db.execute(
                "SELECT card_id, spelling FROM card_related_words"
            )
        }

        links = []

        # Add only missing relationships.
        for owner, related in pending_links:

            for word in related:

                if (owner, word) in seen:
                    continue

                links.append((owner, word))
                seen.add((owner, word))
                changed.add(owner)

                if word in ids:

                    changed.add(ids[word])

                    if owner in names:
                        seen.add((ids[word], names[owner]))

        db.executemany(
            """
            INSERT INTO related_words (
                card_id,
                related_spelling
            )
            VALUES (?, ?)
            """,
            links,
        )

    # Count each imported card once.
    merged = (changed & imported) - added
    unchanged = imported - added - merged

    return len(added), len(merged), len(unchanged)
