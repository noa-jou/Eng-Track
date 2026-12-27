from data.helpers.validation import card_error
from data.helpers.hints import join_hints
from http.client import HTTPException
from json import JSONDecodeError
from sqlite3 import Error
from urllib.error import HTTPError, URLError

from set.helpers.google_guides import show_remaining, show_translation_header

from set.helpers.monthly_usage import (
    count_success,
    remaining_words,
)

from ..api import (
    MissingAPIKeyError,
    Translator,
)

from ..single.check import (
    check_card_exists,
    check_translation_settings,
)

from ..single.save import (
    CardCancelled,
    ask_level,
    save_new_card,
)

from .report import BatchReport

from .show import show_batch_limit, show_progress


def prepare_batch(messages):
    """Check the settings and prepare the translator."""

    if not check_translation_settings(messages):
        return None

    try:
        translator = Translator()
        remain = remaining_words()

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return None

    show_translation_header(
        messages["batch_file_intro"], translator, remain, messages
    )

    return translator


def confirm_batch(entries, messages):
    """Check the allowance and confirm the difficulty level."""

    try:
        remain = remaining_words()

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return None

    print()

    show_remaining(remain, messages)

    # Check whether the entire batch can be translated.
    if len(entries) > remain:
        show_batch_limit(messages)
        return None

    # Choosing a level confirms the batch.
    try:
        return ask_level(
            messages["batch_level"],
            messages,
            allow_empty=True,
        )

    except CardCancelled:
        print(messages["batch_cancelled"])
        return None


def run_batch(entries, level, translator):
    """Translate and save the confirmed entries."""

    result = BatchReport()

    total = len(entries)

    print("\n-----")

    for index, entry in enumerate(entries):

        show_progress(index + 1, total, entry)

        # A card may have been created after the preview.
        try:
            if check_card_exists(entry.text):
                result.skipped.append(entry)
                continue

        except (Error, OSError, ValueError):
            result.stop(
                "batch_check_error",
                entries,
                index,
            )
            break

        # Check the allowance before each request.
        try:
            if remaining_words() < 1:
                result.stop(
                    "batch_limit",
                    entries,
                    index,
                )
                break

        except (OSError, ValueError):
            result.stop(
                "settings_file_error",
                entries,
                index,
            )
            break

        # Request a translation from Google.
        try:
            translation = translator.translate_word(
                entry.text
            )

        except MissingAPIKeyError:
            result.stop(
                "settings_key_missing",
                entries,
                index,
            )
            break

        except HTTPError as error:
            result.failed.append(entry)

            if (
                error.code in (401, 403, 429)
                or error.code >= 500
            ):
                result.http_code = error.code

                result.stop(
                    "common_http_error",
                    entries,
                    index + 1,
                )
                break

            continue

        except (
            URLError,
            TimeoutError,
            ConnectionError,
            HTTPException,
        ):
            result.failed.append(entry)

            result.stop(
                "common_connection_error",
                entries,
                index + 1,
            )
            break

        except JSONDecodeError:
            result.failed.append(entry)
            continue

        except (OSError, ValueError):
            result.failed.append(entry)

            result.stop(
                "batch_translation_error",
                entries,
                index + 1,
            )
            break

        if not translation:
            result.failed.append(entry)
            continue

        # Count each successful translation once.
        try:
            count_success()

        except (OSError, ValueError):
            result.unsaved.append(entry)

            result.stop(
                "batch_usage_error",
                entries,
                index + 1,
            )
            break

        error = card_error(translation)
        if error:
            result.rejected.append((entry, error))
            continue

        # Save the translated flashcard.
        try:
            card_id = save_new_card(
                entry.text,
                join_hints(translation),
                level,
            )

        except (Error, OSError, ValueError):
            result.unsaved.append(entry)

            result.stop(
                "batch_save_error",
                entries,
                index + 1,
            )
            break

        if card_id is None:
            result.skipped.append(entry)
        else:
            result.created += 1

    return result
