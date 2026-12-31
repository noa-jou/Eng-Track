from json import JSONDecodeError
from .helpers.app_limits import MAX_WORD_LENGTH
from contextlib import closing
from sqlite3 import Error
from data.helpers.manage_cards import has_cards
from data.helpers.local_files import select_file
from data.helpers.open_db import open_database
from data.helpers.card_transfer import (
    InvalidCard,
    SpellingConflict,
    default_export_path,
    export_summary,
    export_cards,
    import_cards,
)
from .helpers.app_prompts import (
    ask_menu_choice,
    ask_confirm,
)


def open_transfer_menu(messages):
    """Open the flashcard data management menu."""

    while True:

        # Refresh available options after each import.
        with closing(open_database()) as db:
            can_export = has_cards(db)

        print("\n---")
        print(messages["transfer_title"])
        print()

        actions = {"2": import_json}

        if can_export:
            actions["1"] = export_json
            print(f"1. {messages['transfer_export']}")

        print(f"2. {messages['transfer_import']}")
        print()
        print(messages["common_back"])
        print()

        choice = ask_menu_choice(actions, messages)

        if choice is None:
            return

        actions[choice](messages)


def export_json(messages):
    """Preview and export all flashcards to a JSON file."""

    print("\n----")
    print(messages["transfer_export"])
    print()
    print(messages["transfer_export_intro"])
    print()

    try:
        # Retrieve the export summary.
        with closing(open_database()) as db:
            count, earliest, latest = export_summary(db)

        # Stop if there are no flashcards.
        if not count:
            print(messages["transfer_export_empty"])
            return

        # Display the number of cards and creation dates.
        print(
            messages["transfer_export_summary"].format(
                count=count,
                earliest=earliest,
                latest=latest,
            )
        )

        # Confirm the export.
        if not ask_confirm(
            messages["transfer_export_confirm"],
            messages,
        ):
            return

        # Export all flashcards.
        path = default_export_path()

        with closing(open_database()) as db:
            count = export_cards(db, path)

    except InvalidCard as error:
        number, field, reason = error.args
        print(messages["transfer_export_invalid"])
        print(messages["transfer_card_error"].format(
            number=number, word=error.word, field=field,
            reason=messages[reason].format(limit=MAX_WORD_LENGTH),
        ))
        return

    except (OSError, ValueError, RuntimeError, Error):
        print(messages["transfer_export_error"])
        return

    # Display the export result.
    print("\n-----")

    print(
        messages["transfer_export_done"].format(
            count=count,
            path=path,
        )
    )


def import_json(messages):
    """Import and merge flashcards from a JSON file."""

    print("\n----")
    print(messages["transfer_import"])
    print()
    print(messages["transfer_import_intro"])

    try:
        # Select a JSON file.
        path = select_file(".json", messages)

        if path is None:
            return

        # Confirm the import.
        print("\n-----")

        prompt = messages["transfer_import_confirm"].format(
            filename=path.name
        )

        if not ask_confirm(prompt, messages):
            return
        
        # Import flashcards into the database.
        with closing(open_database()) as db:
            added, merged, unchanged, errors = import_cards(db, path)

    except SpellingConflict as error:
        print(messages["transfer_import_conflict"].format(word=error))
        return

    except OSError:
        print(messages["transfer_import_file_error"])
        return

    except JSONDecodeError as error:
        print(messages["transfer_syntax"].format(line=error.lineno, col=error.colno))
        return

    except ValueError:
        print(messages["transfer_import_format_error"])
        return

    except (Error, RuntimeError):
        print(messages["transfer_import_database_error"])
        return

    # Display the import result.
    print("\n------")

    if not (added or merged or unchanged):
        print(messages["transfer_no_valid" if errors else "transfer_empty"])
    else:
        print(messages["transfer_import_done"].format(
            count=added, merged=merged, unchanged=unchanged
        ))

    if errors:
        print(messages["transfer_errors"].format(count=len(errors)))
        for number, word, field, reason in errors:
            print(messages["transfer_card_error"].format(
                number=number, word=word, field=field,
                reason=messages[reason].format(limit=MAX_WORD_LENGTH),
            ))
