import argparse
from contextlib import closing
from datetime import datetime
from http.client import HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from zoneinfo import ZoneInfo

from data.open import open_database
from setting.settings import (
    load_api_key,
    load_language,
    load_messages,
    load_translation_settings,
)
from .try_translation import BILLING_URL, DB_PATH, reserve_word, translate_word
from card.add.word_list import inspect_word_list, review_word_list, show_entries


def remaining_words(db, limit):
    # reserve_word() creates this table on the first translation attempt.
    exists = db.execute(
        """
        SELECT 1 FROM sqlite_master
        WHERE type = 'table' AND name = 'monthly_translation_words'
        """
    ).fetchone()
    if not exists:
        return limit

    month = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m")
    row = db.execute(
        "SELECT words FROM monthly_translation_words WHERE month = ?",
        (month,),
    ).fetchone()
    used = row[0] if row else 0
    return max(0, limit - used)


def demo_translation(entry):
    if entry.line == 4:
        return ""
    if entry.line == 8:
        raise URLError("Simulated connection failure")
    return f"[demo] {entry.text}"


def run_batch(db, path, messages, source, target, limit, lookup):
    try:
        report = inspect_word_list(path, db)
    except (OSError, UnicodeError) as error:
        print(messages["batch_file_error"].format(error=error))
        return

    entries = review_word_list(report, messages)
    if not entries:
        return

    title = messages["batch_preview"].format(
        count=len(entries), source=source, target=target
    )
    print(f"\n{title}")
    for number, entry in enumerate(entries, start=1):
        print(messages["batch_preview_item"].format(
            number=number,
            text=entry.text,
            line=entry.line,
        ))

    remaining = remaining_words(db, limit)
    print(messages["batch_remaining"].format(count=remaining))
    if len(entries) > remaining:
        print(messages["batch_limit"])
        print(BILLING_URL)
        return

    while True:
        choice = input(messages["batch_level"]).strip()
        if choice == "0":
            print(messages["batch_cancelled"])
            return
        if choice in ("1", "2", "3"):
            level = int(choice)
            break

    created = 0
    failed = []
    skipped = []
    unsent = []

    for index, entry in enumerate(entries):
        # Another running copy may have created the card since the preview.
        exists = db.execute(
            "SELECT 1 FROM cards WHERE spelling = ? COLLATE NOCASE",
            (entry.text,),
        ).fetchone()
        if exists:
            skipped.append(entry)
            continue

        # Reserve immediately before sending, just like single-word mode.
        if not reserve_word(db, limit):
            unsent = entries[index:]
            break

        try:
            translation = lookup(entry)
        except (URLError, OSError, HTTPException, ValueError, KeyError, IndexError, TypeError):
            failed.append(entry)
            continue

        if not isinstance(translation, str) or not translation.strip():
            failed.append(entry)
            continue

        with db:
            saved = db.execute(
                """
                INSERT INTO cards (spelling, pre_quiz_hint, post_answer_hint, level)
                VALUES (?, ?, NULL, ?)
                ON CONFLICT(spelling) DO NOTHING
                """,
                (entry.text, translation.strip(), level),
            )
        if saved.rowcount:
            created += 1
        else:
            skipped.append(entry)

    print(messages["batch_summary"].format(count=created, level=level))
    show_entries(messages["batch_failed"], failed)
    show_entries(messages["batch_skipped"], skipped)
    if unsent:
        show_entries(messages["batch_unsent"], unsent)
        print(messages["batch_limit"])
        print(BILLING_URL)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    messages = load_messages(load_language())
    source, target, limit = load_translation_settings()

    if args.demo:
        print(messages["batch_demo"])
        with TemporaryDirectory() as folder:
            with closing(open_database(Path(folder) / "demo.sqlite")) as db:
                run_batch(
                    db, args.file, messages, source, target,
                    limit=2000, lookup=demo_translation,
                )
        return

    key = load_api_key()
    if not key or limit is None:
        print(messages["batch_settings_missing"])
        return

    def lookup(entry):
        return translate_word(entry.text, source, target, key)

    with closing(open_database(DB_PATH)) as db:
        run_batch(db, args.file, messages, source, target, limit, lookup)


if __name__ == "__main__":
    main()