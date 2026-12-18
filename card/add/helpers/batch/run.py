from http.client import HTTPException
from json import JSONDecodeError
from sqlite3 import Error
from urllib.error import HTTPError, URLError

from settings.helpers.load import load_limit

from settings.helpers.save import (
    count_success,
    remaining_words,
)

from ..api import (
    MissingAPIKeyError,
    Translator,
)

from ..single.check import (
    check_card_exists,
    check_env_setting,
)

from ..single.save import (
    CardCancelled,
    ask_level,
    save_new_card,
)

from .report import BatchReport

from .show import (
    show_progress,
    show_remaining,
    show_settings,
)


def prepare_batch(messages):
    """Check the settings and prepare the translator."""

    if not check_env_setting(messages):
        return None

    try:
        translator = Translator()
        remain = remaining_words()

    except (OSError, ValueError):
        print(messages["settings_file_error"])
        return None

    show_settings(translator, remain, messages)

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
        load_limit(messages["batch_limit"])
        return None

    # Choosing a level confirms the batch.
    try:
        return ask_level(
            messages["batch_level"],
            messages["batch_level"],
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
                "key_settings_missing",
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
                    "single_http_error",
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
                "single_connection_error",
                entries,
                index + 1,
            )
            break

        except JSONDecodeError:
            result.failed.append(entry)
            continue

        except (OSError, ValueError):
            result.failed.append(entry)
            result.unsent = entries[index + 1:]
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

        # Save the translated flashcard.
        try:
            card_id = save_new_card(
                entry.text,
                translation,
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

    """Translate and save one entry in the batch."""

    # A card may have been created after the preview.
    try:
        if check_card_exists(entry.text):
            result.skipped.append(entry)
            return

    except (Error, OSError, ValueError):
        result.reason = "batch_check_error"
        return

    # Check the allowance before each request.
    try:
        if remaining_words() < 1:
            result.reason = "batch_limit"
            return

    except (OSError, ValueError):
        result.reason = "settings_file_error"
        return

    # Request a translation from Google.
    try:
        translation = translator.translate_word(
            entry.text
        )

    except MissingAPIKeyError:
        result.reason = "key_settings_missing"
        return

    except HTTPError as error:
        result.failed.append(entry)

        # Stop for authentication, quota and server errors.
        if (
            error.code in (401, 403, 429)
            or error.code >= 500
        ):
            result.http_code = error.code
            result.reason = "single_http_error"

        return

    except (
        URLError,
        TimeoutError,
        ConnectionError,
        HTTPException,
    ):
        result.failed.append(entry)
        result.reason = "single_connection_error"
        return

    except JSONDecodeError:
        result.failed.append(entry)
        return

    except (OSError, ValueError):
        result.failed.append(entry)

        # Stop after an unexpected translation error.
        result.reason = "single_http_error" if False else None
        raise

    # Skip empty translation results.
    if not translation:
        result.failed.append(entry)
        return

    # Count each successful translation once.
    try:
        count_success()

    except (OSError, ValueError):
        result.unsaved.append(entry)
        result.reason = "batch_usage_error"
        return

    # Save the translated flashcard.
    try:
        card_id = save_new_card(
            entry.text,
            translation,
            level,
        )

    except (Error, OSError, ValueError):
        result.unsaved.append(entry)
        result.reason = "batch_save_error"
        return

    # A duplicate may have appeared during translation.
    if card_id is None:
        result.skipped.append(entry)
    else:
        result.created += 1