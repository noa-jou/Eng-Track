from http.client import HTTPException
from json import JSONDecodeError
from urllib.error import HTTPError, URLError

from data.open import normalize_spelling

from setting.helpers.load import (
    load_language,
    load_messages,
)

from setting.helpers.save import (
    count_success,
    remaining_words,
)

from ..helpers.api import (
    MissingAPIKeyError,
    Translator,
)

from ..helpers.check import (
    card_duplicate,
    check_env_setting,
)

from ..helpers.save import (
    CardCancelled,
    ask,
    finish_card,
)


def main(messages=None):
    """Create flashcards using Google Cloud Translation."""

    if messages is None:
        messages = load_messages(load_language())

    # Check translation settings before starting.
    if not check_env_setting(messages):
        return

    try:
        translator = Translator()

        while True:
            remain = remaining_words()

            # Display translation settings.
            print("\n---")
            print(messages["add_translate"])
            print()

            print(
                messages["single_direction"].format(
                    source=translator.source,
                    target=translator.target,
                )
            )

            print(
                messages["single_limit"].format(
                    remain=remain
                )
            )

            if remain < 1:
                return

            print()
            print(messages["single_intro"])
            print(messages["manual_cancel_help"])

            # Read and normalize the spelling.
            print("\n----")

            word = normalize_spelling(
                ask(messages["single_word"])
            )

            if not word:
                return

            # Check for an existing flashcard.
            duplicate = card_duplicate(word, messages)

            if duplicate is None:
                return

            if duplicate:
                continue

            # Confirm the translation request.
            print()

            prompt = messages["single_confirm"].format(
                word=word,
                count=len(word),
            )

            answer = ask(prompt).lower()

            while answer not in ("", "y", "yes", "n", "no"):
                print(messages["single_yes_no"])
                print()

                answer = ask(prompt).lower()

            if answer in ("n", "no"):
                continue

            # Check the allowance immediately before sending.
            if remaining_words() < 1:
                print(
                    messages["single_limit"].format(
                        remain=0
                    )
                )
                return

            # Request a translation from Google.
            try:
                suggestion = translator.translate_word(word)

            except MissingAPIKeyError:
                print(messages["key_settings_missing"])
                return

            except HTTPError as error:
                print(
                    messages["single_http_error"].format(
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
                print(messages["single_connection_error"])
                return

            if not suggestion:
                print(messages["single_empty_translation"])
                return

            # Display the successful translation.
            print()

            print(
                messages["single_suggestion"].format(
                    suggestion=suggestion
                )
            )

            # Count the successful translation once.
            count_success()

            # Let the user customize the pre-quiz clue.
            print()
            print("-----")

            edited = ask(messages["single_clue"])

            if edited.startswith("+"):
                clue = suggestion + edited
            else:
                clue = edited or suggestion

            # Collect the remaining details and save the card.
            finish_card(
                word,
                clue,
                messages,
                5,
            )

    except CardCancelled:
        return

    except (OSError, ValueError):
        print(messages["settings_file_error"])