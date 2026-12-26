from contextlib import closing
from sqlite3 import Error

from data.helpers.files import select_file
from data.helpers.open_db import open_database

from data.helpers.transfer_db import (
    InvalidCard,
    ReservedSpelling,
    SpellingConflict,
    default_export_path,
    export_summary,
    export_cards,
    import_cards,
)

from .helpers.prompts import (
    ask_choice,
    ask_confirm,
)


def open_transfer_menu(messages):
    """Open the flashcard data management menu."""

    while True:

        print("\n---")
        print(messages["transfer_title"])
        print()

        print(f"1. {messages['transfer_export']}")
        print(f"2. {messages['transfer_import']}")

        print()
        print(messages["common_back"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            ("1", "2", "0", ""),
            messages,
        )

        if choice in ("", "0"):
            return

        if choice == "1":
            export_json(messages)

        elif choice == "2":
            import_json(messages)
            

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
            added = import_cards(db, path)

    except SpellingConflict as error:
        print(messages["transfer_import_conflict"].format(word=error))
        return

    except OSError:
        print(messages["transfer_import_file_error"])
        return

    except ReservedSpelling as error:
        print(
            messages["transfer_import_reserved"].format(
                number=error.args[0]
            )
        )
        return

    except InvalidCard as error:
        number, field, reason = error.args
        print(messages["transfer_card_error"].format(
            number=number, field=field, reason=messages[reason]
        ))
        return

    except ValueError:
        print(messages["transfer_import_format_error"])
        return

    except (Error, RuntimeError):
        print(messages["transfer_import_database_error"])
        return

    # Display the import result.
    print("\n------")

    print(
        messages["transfer_import_done"].format(
            count=added
        )
    )