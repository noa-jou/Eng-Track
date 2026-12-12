from contextlib import closing
from http.client import HTTPException
from pathlib import Path
from sqlite3 import Error

from data.open import DB_PATH, open_database

from setting.helpers.dict import URLS
from setting.helpers.env import SETTINGS_FILE

from setting.helpers.save import (
    count_success,
    remaining_words,
)

from ..helpers.api import translate_word

from ..helpers.check import (
    card_exists,
    check_env_setting,
)

from ..helpers.save import (
    CardCancelled,
    ask,
    ask_level,
    save_new_card,
)

from ..helpers.txt import (
    inspect_word_list,
    review_word_list,
    show_entries,
)


def add_from_txt(messages):
    """Create flashcards from a TXT word list."""

    config = check_env_setting(messages)

    if not config:
        return

    source, target, key = config

    print("\n---")
    print(messages["batch_file_intro"])
    print()

    try:
        path_text = ask(messages["batch_path_prompt"])

        if not path_text:
            return

        path = Path(path_text).expanduser()

    except CardCancelled:
        return

    except RuntimeError as error:
        print(
            messages["batch_file_error"].format(
                error=error
            )
        )
        return

    def lookup(entry):
        return translate_word(
            entry.text,
            source,
            target,
            key,
        )

    # Open the database before sending any requests.
    try:
        db = open_database(DB_PATH)

    except (Error, OSError, ValueError):
        print()
        print(messages["batch_database_error"])
        return

    with closing(db):
        try:
            remain = remaining_words()

        except (OSError, ValueError):
            print(messages["settings_file_error"])
            return

        run_batch(
            db,
            path,
            messages,
            source,
            target,
            remain,
            lookup,
            quota_path=SETTINGS_FILE,
        )


def show_limit(messages):
    """Display the local translation limit notice."""

    print(messages["batch_limit"].format(**URLS))
    print(URLS["quotas_url"])
    print(URLS["billing_url"])


def run_batch(
    db,
    path,
    messages,
    source,
    target,
    remain,
    lookup,
    *,
    quota_path=None,
):
    """Review, translate and save a batch of flashcards."""

    # Inspect the TXT file and existing cards.
    try:
        report = inspect_word_list(path, db)

    except Error:
        print()
        print(messages["batch_database_error"])
        return

    except (OSError, ValueError) as error:
        print(
            messages["batch_file_error"].format(
                error=error
            )
        )
        return

    entries = review_word_list(report, messages)

    if not entries:
        return

    # Display the translation preview.
    title = messages["batch_preview"].format(
        count=len(entries),
        source=source,
        target=target,
    )

    print(f"\n{title}")

    for number, entry in enumerate(entries, start=1):
        print(
            messages["batch_preview_item"].format(
                number=number,
                text=entry.text,
                line=entry.line,
            )
        )

    # Offline demos use the supplied allowance.
    if quota_path is not None:
        try:
            remain = remaining_words(quota_path)

        except (OSError, ValueError):
            print(messages["settings_file_error"])
            return

    print(
        messages["batch_remaining"].format(
            count=remain
        )
    )

    # Check the entire batch before sending any requests.
    if len(entries) > remain:
        show_limit(messages)
        return

    try:
        level = ask_level(
            messages["batch_level"],
            messages["batch_level"],
        )

    except CardCancelled:
        print(messages["batch_cancelled"])
        return

    created = 0

    failed = []
    skipped = []
    unsaved = []
    unsent = []

    stop_reason = None

    for index, entry in enumerate(entries):

        # Check for cards created after the preview.
        try:
            exists = card_exists(db, entry.text)

        except (Error, OSError):
            stop_reason = "batch_check_error"
            unsent = entries[index:]
            break

        if exists:
            skipped.append(entry)
            continue

        # Check the remaining allowance.
        if quota_path is not None:
            try:
                remain = remaining_words(quota_path)

            except (OSError, ValueError):
                stop_reason = "settings_file_error"
                unsent = entries[index:]
                break

        if remain < 1:
            stop_reason = "batch_limit"
            unsent = entries[index:]
            break

        # Request a translation.
        try:
            translation = lookup(entry)

        except (
            OSError,
            HTTPException,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
        ):
            failed.append(entry)
            continue

        if (
            not isinstance(translation, str)
            or not translation.strip()
        ):
            failed.append(entry)
            continue

        # Count the successful translation.
        if quota_path is not None:
            try:
                count_success(quota_path)

            except (OSError, ValueError):
                stop_reason = "batch_usage_error"
                unsaved.append(entry)
                unsent = entries[index + 1:]
                break

        remain -= 1

        # Save the translated flashcard.
        try:
            card_id = save_new_card(
                entry.text,
                translation.strip(),
                level,
                db=db,
            )

        except (Error, OSError):
            stop_reason = "batch_save_error"
            unsaved.append(entry)
            unsent = entries[index + 1:]
            break

        if card_id is None:
            skipped.append(entry)
        else:
            created += 1

    # Display the reason for stopping.
    if stop_reason:
        print("\n---")

        if stop_reason == "batch_limit":
            show_limit(messages)
        else:
            print(messages[stop_reason])

    # Display the batch summary.
    print("\n---")

    print(
        messages["batch_summary"].format(
            count=created,
            level=level,
        )
    )

    if stop_reason not in (
        "settings_file_error",
        "batch_usage_error",
    ):
        print(
            messages["batch_remaining"].format(
                count=remain
            )
        )

    show_entries(
        messages["batch_failed"],
        failed,
    )

    show_entries(
        messages["batch_skipped"],
        skipped,
    )

    show_entries(
        messages["batch_unsaved"],
        unsaved,
    )

    show_entries(
        messages["batch_unsent"],
        unsent,
    )