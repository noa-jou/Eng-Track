from data.helpers.validation import card_error
from http.client import HTTPException
from json import JSONDecodeError
from urllib.error import HTTPError, URLError
from set.helpers.app_prompts import ask_choice
from data.helpers.open_db import normalize_spelling
from set.helpers.google_guides import show_limit_notice
from set.helpers.monthly_usage import (
    count_success,
    remaining_words,
)
from ..helpers.api import (
    MissingAPIKeyError,
    Translator,
)
from ..helpers.single.check import (
    card_duplicate,
    check_env_setting,
)
from ..helpers.single.save import (
    CardCancelled,
    ask,
    ask_hint,
    finish_card,
)


def enter_single(messages):
    """Create flashcards using Google Cloud Translation."""

    # Check translation settings before starting.
    if not check_env_setting(messages):
        return

    try:
        translator = Translator()
        remain = remaining_words()

        # Display translation settings.
        print("\n---")
        print(messages["menus_add_translate"])
        print()

        print(
            messages["common_direction"].format(
                source=translator.source,
                target=translator.target,
            )
        )

        print(
            messages["single_limit"].format(
                remain=remain
            )
        )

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
            if remaining_words() < 1:
                show_limit_notice(
                    messages["single_limit"].format(
                        remain=0
                    )
                )
                return

            # Request a translation from Google.
            try:
                suggestion = translator.translate_word(word)

            except MissingAPIKeyError:
                print(messages["settings_key_missing"])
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
            count_success()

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
            if remaining_words() < 1:
                show_limit_notice(
                    messages["single_limit"].format(
                        remain=0
                    )
                )
                return

    except CardCancelled:
        return

    except (OSError, ValueError):
        print(messages["settings_file_error"])