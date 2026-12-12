from http.client import HTTPException
from json import JSONDecodeError
from pathlib import Path
from sqlite3 import Error
from urllib.error import HTTPError, URLError

from setting.helpers.dict import URLS

from setting.helpers.save import (
    count_success,
    remaining_words,
)

from ..helpers.api import (
    MissingAPIKeyError,
    Translator,
)

from ..helpers.check import (
    check_card_exists,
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


def show_limit(messages):
    """Display the local translation limit notice."""

    print(messages["batch_limit"].format(**URLS))
    print(URLS["quotas_url"])
    print(URLS["billing_url"])


def add_from_txt(messages):
    """Prepare a batch of flashcards from a TXT file."""

    # Check translation settings before starting.
    if not check_env_setting(messages):
        return

    try:
        translator = Translator()
        remain = remaining_words()

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return

    # Display translation settings.
    print("\n---")
    print(messages["batch_file_intro"])
    print()

    print(
        messages["single_direction"].format(
            source=translator.source,
            target=translator.target,
        )
    )

    print(
        messages["batch_remaining"].format(
            count=remain
        )
    )

    # Read and inspect the TXT file.
    print()

    try:
        path_text = ask(messages["batch_path_prompt"])

        if not path_text:
            return

        path = Path(path_text).expanduser()

        report = inspect_word_list(path)

    except CardCancelled:
        return

    except Error:
        print(messages["batch_database_error"])
        return

    except (OSError, ValueError, RuntimeError) as error:
        print(
            messages["batch_file_error"].format(
                error=error
            )
        )
        return

    # Review errors, warnings and existing cards.
    entries = review_word_list(report, messages)

    if not entries:
        return

    # Preview the selected entries.
    print("\n----")

    print(
        messages["batch_preview"].format(
            count=len(entries),
            source=translator.source,
            target=translator.target,
        )
    )

    print()

    for number, entry in enumerate(entries, start=1):
        print(
            messages["batch_preview_item"].format(
                number=number,
                text=entry.text,
                line=entry.line,
            )
        )

    # Check the allowance before confirming the batch.
    try:
        remain = remaining_words()

        print()

        print(
            messages["batch_remaining"].format(
                count=remain
            )
        )

        if len(entries) > remain:
            show_limit(messages)
            return

        # Choosing a level confirms the batch.
        level = ask_level(
            messages["batch_level"],
            messages["batch_level"],
        )

        # The allowance may have changed during confirmation.
        if len(entries) > remaining_words():
            show_limit(messages)
            return

    except CardCancelled:
        print(messages["batch_cancelled"])
        return

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return

    run_batch(
        entries,
        level,
        translator,
        messages,
    )


def run_batch(entries, level, translator, messages):
    """Translate and save the confirmed entries."""

    created = 0

    failed = []
    skipped = []
    unsaved = []
    unsent = []

    reason = None

    for index, entry in enumerate(entries):

        # A card may have been created after the preview.
        try:
            if check_card_exists(entry.text):
                skipped.append(entry)
                continue

        except (Error, OSError, ValueError):
            reason = "batch_check_error"
            unsent = entries[index:]
            break

        # Check the allowance before each request.
        try:
            if remaining_words() < 1:
                reason = "batch_limit"
                unsent = entries[index:]
                break

        except (OSError, ValueError):
            reason = "settings_file_error"
            unsent = entries[index:]
            break

        # Request a translation from Google.
        try:
            translation = translator.translate_word(
                entry.text
            )

        except MissingAPIKeyError:
            reason = "key_settings_missing"
            unsent = entries[index:]
            break

        except HTTPError as error:
            failed.append(entry)

            if (
                error.code in (401, 403, 429)
                or error.code >= 500
            ):
                print(
                    messages["single_http_error"].format(
                        code=error.code
                    )
                )

                unsent = entries[index + 1:]
                break

            continue

        except (
            URLError,
            TimeoutError,
            ConnectionError,
            HTTPException,
        ):
            failed.append(entry)
            reason = "single_connection_error"
            unsent = entries[index + 1:]
            break

        except JSONDecodeError:
            failed.append(entry)
            continue

        except (OSError, ValueError):
            failed.append(entry)
            unsent = entries[index + 1:]
            break

        if not translation:
            failed.append(entry)
            continue

        # Count each successful translation once.
        try:
            count_success()

        except (OSError, ValueError):
            reason = "batch_usage_error"
            unsaved.append(entry)
            unsent = entries[index + 1:]
            break

        # Save the translated flashcard.
        try:
            card_id = save_new_card(
                entry.text,
                translation,
                level,
            )

        except (Error, OSError, ValueError):
            reason = "batch_save_error"
            unsaved.append(entry)
            unsent = entries[index + 1:]
            break

        if card_id is None:
            skipped.append(entry)
        else:
            created += 1

    # Display the reason for stopping.
    print("\n---")

    if reason == "batch_limit":
        show_limit(messages)

    elif reason:
        print(messages[reason])

    # Display the batch summary.
    print()

    print(
        messages["batch_summary"].format(
            count=created,
            level=level,
        )
    )

    if reason not in (
        "batch_usage_error",
        "settings_file_error",
    ):
        try:
            print(
                messages["batch_remaining"].format(
                    count=remaining_words()
                )
            )

        except (OSError, ValueError):
            print(messages["settings_file_error"])

    show_entries(messages["batch_failed"], failed)
    show_entries(messages["batch_skipped"], skipped)
    show_entries(messages["batch_unsaved"], unsaved)
    show_entries(messages["batch_unsent"], unsent)