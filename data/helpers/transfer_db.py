import json
from datetime import datetime
from pathlib import Path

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
        {"format": "eng-track-cards", "version": 1, "cards": cards},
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

    added = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        entries = []
        words = set()

        # Validate the file before changing any stored spellings.
        for number, card in enumerate(data["cards"], start=1):
            if not isinstance(card, dict):
                raise ValueError("Invalid card entry.")

            spelling = card.get("spelling")
            clue = card.get("pre_quiz_hint")
            note = card.get("post_answer_hint")
            level = card.get("level")
            related = card.get("related_words")

            if (
                not isinstance(spelling, str) or not spelling.strip()
                or not isinstance(clue, str)
                or (note is not None and not isinstance(note, str))
                or type(level) is not int or level not in (1, 2, 3)
                or not isinstance(related, list)
                or not all(isinstance(word, str) and word.strip() for word in related)
            ):
                raise ValueError(f"Invalid card entry: {spelling!r}")

            # Reserve 0 for leaving a quiz.
            if spelling.strip() == "0":
                raise ReservedSpelling(number)

            spelling = normalize_spelling(spelling)
            related = [normalize_spelling(word) for word in related]
            words.add(spelling)
            words.update(related)
            entries.append((spelling, clue, note, level, related))

        ids, pending_links = _prepare_existing(db, words)

        for spelling, clue, note, level, related in entries:
            card_id = ids.get(spelling)
            if card_id is None:
                card_id = db.execute(
                    """
                    INSERT INTO cards (spelling, pre_quiz_hint, post_answer_hint, level)
                    VALUES (?, ?, ?, ?)
                    """,
                    (spelling, clue, note, level),
                ).lastrowid
                ids[spelling] = card_id
                added += 1
            else:
                db.execute(
                    """
                    UPDATE cards
                    SET pre_quiz_hint = CASE
                            WHEN trim(coalesce(pre_quiz_hint, '')) = ''
                                 AND trim(coalesce(?, '')) <> ''
                            THEN ? ELSE pre_quiz_hint
                        END,
                        post_answer_hint = CASE
                            WHEN trim(coalesce(post_answer_hint, '')) = ''
                                 AND trim(coalesce(?, '')) <> ''
                            THEN ? ELSE post_answer_hint
                        END,
                        level = max(level, ?)
                    WHERE id = ?
                    """,
                    (clue, clue, note, note, level, card_id),
                )

            pending_links.append((card_id, related))

        for card_id, related in pending_links:
            for word in related:
                linked = db.execute(
                    """
                    SELECT 1 FROM card_related_words
                    WHERE card_id = ? AND spelling = ?
                    """,
                    (card_id, word),
                ).fetchone()

                if linked is None:
                    db.execute(
                        """
                        INSERT INTO related_words (card_id, related_spelling)
                        VALUES (?, ?)
                        """,
                        (card_id, word),
                    )

    return added