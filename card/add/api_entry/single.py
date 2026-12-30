from http.client import HTTPException
from json import JSONDecodeError
from urllib.error import HTTPError, URLError

from data.helpers.card_validation import card_error
from data.helpers.open_db import normalize_spelling

from set.helpers.app_prompts import ask_choice
from set.helpers.google_display import (
    show_limit_notice,
    show_remaining,
)
from set.helpers.monthly_usage import count_success

from ..helpers.google_api import MissingAPIKeyError

from ..helpers.card_form import (
    CardCancelled,
    ask,
    ask_hint,
    card_duplicate,
    finish_card,
)

from ..helpers.prepare_web import (
    check_allowance,
    prepare_translation,
)


def enter_single(messages):
    """Create flashcards using Google Cloud Translation."""

    translator = prepare_translation(
        messages,
        messages["menus_add_translate"],
    )

    if translator is None:
        return

    try:
        print(messages["common_limit_warning"])
        print()
        print(messages["single_intro"])
        print(messages["common_cancel_help"])

        while True:

            # Read and normalize the spelling.
            print("\n----")

            word = normalize_spelling(
                ask(messages["single_word"], messages)
            )

            if not word: # Enter = ('') = return to upper page
                return

            # Check for an existing flashcard.
            duplicate = card_duplicate(word, messages)

            if duplicate is None: # DB broken
                return

            if duplicate:
                continue

            # Confirm the translation request.
            print()

            prompt = messages["single_confirm"].format(
                word=word,
                count=len(word),
            )

            answer = ask_choice(
                prompt,
                ("Y", "YES", "N", "NO", "0", ""),
                messages,
            )

            if answer == "0":
                return

            if answer in ("N", "NO"):
                continue

            # Check the allowance immediately before sending.
            if not check_allowance(None):
                break

            # Request a translation from Google.
            try:
                suggestion = translator.translate_word(word)

            except MissingAPIKeyError:
                print(messages["common_key_missing"])
                return

            except HTTPError as error:
                print(
                    messages["common_http_error"].format(
                        code=error.code
                    )
                )
                return

            except (
                URLError,
                TimeoutError,
                ConnectionError,
                HTTPException,
                JSONDecodeError,
                UnicodeDecodeError,
            ):
                print(messages["common_connection_error"])
                return

            if not suggestion:
                print(messages["single_empty_translation"])
                return

            # Display the successful translation.
            print()

            print(
                messages["single_suggestion"].format(
                    suggestion=repr(suggestion) if card_error(suggestion) else suggestion
                )
            )

            # Count each successful translation once.
            try:
                count_success()
            except (OSError, ValueError):
                print(messages["single_usage_error"])
                return

            # Let the user customize the pre-quiz clue.
            print("\n-----")

            clue = ask_hint(
                messages["single_clue"],
                messages,
                suggestion,
            )

            # Collect the remaining details and save the card.
            finish_card(
                word,
                clue,
                messages,
                5,
            )

            # Check the allowance before creating another card.
            if not check_allowance(None):
                break

        show_remaining(0, messages)
        show_limit_notice(messages["common_limit_warning"])

    except CardCancelled:
        return

    except (OSError, ValueError):
        print(messages["common_settings_error"])