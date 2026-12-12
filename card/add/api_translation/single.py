from http.client import HTTPException
from urllib.error import HTTPError

from setting.helpers.load import (
    load_language,
    load_messages,
)

from setting.helpers.save import (
    count_success,
    remaining_words,
)

from ..helpers.api import translate_word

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
    """Create flashcards using Google translation."""

    if messages is None:
        messages = load_messages(load_language())

    try:
        while True:
            config = check_env_setting(messages)

            if not config:
                return

            source, target, key = config

            remain = remaining_words()

            print("\n---")
            print(messages["add_translate"])
            print()

            print(
                messages["single_direction"].format(
                    source=source,
                    target=target,
                )
            )

            print(
                messages["single_limit"].format(
                    remain=remain
                )
            )

            print()
            print(messages["single_intro"])
            print(messages["manual_cancel_help"])

            print("\n----")

            word = ask(messages["single_word"])

            if not word:
                return

            duplicate = card_duplicate(word, messages)

            if duplicate is None: # DB Error
                return

            if duplicate:
                continue

            print()

            prompt = messages["single_confirm"].format(
                word=word,
                count=len(word),
            )

            answer = ask(prompt).casefold()

            while answer not in (
                "",
                "n",
                "no",
                "y",
                "yes",
            ):
                print(messages["single_yes_no"])
                print()

                answer = ask(prompt).casefold()

            if answer in ("n", "no"):
                continue

            # Check the allowance immediately before sending.
            if remaining_words() < 1:
                continue

            try:
                suggestion = translate_word(
                    word,
                    source,
                    target,
                    key,
                )

            except HTTPError as error:
                print(
                    messages["single_http_error"].format(
                        code=error.code
                    )
                )
                return

            except (OSError, HTTPException):
                print(messages["single_connection_error"])
                return

            except ValueError:
                suggestion = ""

            if not suggestion:
                print(messages["single_empty_translation"])
                return

            # Count a successful translation only once.
            count_success()

            print()

            print(
                messages["single_suggestion"].format(
                    suggestion=suggestion
                )
            )

            print()
            print("-----")

            edited = ask(messages["single_clue"])

            if edited.startswith("+"):
                clue = suggestion + edited
            else:
                clue = edited or suggestion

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