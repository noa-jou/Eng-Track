from data.helpers.create_card import save_new_card
from data.helpers.manage_cards import check_card_exists
from data.helpers.card_validation import card_error
from data.helpers.card_hints import join_hints
from http.client import HTTPException
from json import JSONDecodeError, loads
from sqlite3 import Error
from urllib.error import HTTPError, URLError

from set.helpers.google_display import show_remaining, show_translation_header

from set.helpers.monthly_usage import (
    count_success,
    remaining_words,
)

from ..google_api import (
    MissingAPIKeyError,
    Translator,
)

from ..card_form import CardCancelled, ask_level
from ..prepare_add import check_translation_settings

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


def _http_reason(error):
    """Identify shared API failures without displaying Google's raw response."""

    if error.code in (401, 403):
        return "batch_access_denied"
    if error.code == 429:
        return "batch_rate_limit"
    if error.code >= 500:
        return "batch_unavailable"

    # HTTP 400 can also be caused by one particular entry.
    if error.code == 400:
        try:
            message = loads(error.read(8192))["error"]["message"]
        except (OSError, HTTPException, ValueError, TypeError, KeyError):
            return "common_http_error"

        if isinstance(message, str) and any(
            term in message.casefold()
            for term in (
                "source language", "target language", "language code",
                "language pair", "unsupported language", "invalid language",
            )
        ):
            return "batch_bad_languages"

    return "common_http_error"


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
            with error:
                reason = _http_reason(error)
            result.fail(entry, reason, error.code)
            if reason == "common_http_error":
                continue

            result.stop("batch_stopped", entries, index + 1)
            break

        except (URLError, TimeoutError, ConnectionError, HTTPException):
            result.fail(entry, "batch_connection_error")
            result.stop("batch_stopped", entries, index + 1)
            break

        except (JSONDecodeError, UnicodeDecodeError):
            result.fail(entry, "batch_bad_response")
            continue

        except (OSError, ValueError):
            result.fail(entry, "batch_translation_error")
            result.stop("batch_stopped", entries, index + 1)
            break

        if not translation:
            result.fail(entry, "batch_empty_translation")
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
