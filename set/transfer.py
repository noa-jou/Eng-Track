from contextlib import closing
from sqlite3 import Error

from data.helpers.files import select_file
from data.helpers.open_db import open_database

from data.helpers.transfer_db import (
    default_export_path,
    export_summary,
    export_cards,
    import_cards,
)


def open_transfer_menu(messages):
    """Open the flashcard data management menu."""

    while True:

        print("\n---")
        print(messages["transfer_title"])
        print()

        print(f"1. {messages['transfer_export']}")
        print(f"2. {messages['transfer_import']}")
        print(f"0. {messages['back']}")

        print()

        choice = input(
            messages["choose_option"]
        ).strip()

        if choice in ("", "0"):
            return

        if choice == "1":
            export_json(messages)

        elif choice == "2":
            import_json(messages)

        else:
            print(messages["menu_invalid"])


def export_json(messages):
    """Preview and export all flashcards to a JSON file."""

    print("\n----")
    print(messages["transfer_export"])
    print()
    print(messages["export_intro"])
    print()

    try:
        # Retrieve the export summary.
        with closing(open_database()) as db:
            count, earliest, latest = export_summary(db)

        # Stop if there are no flashcards.
        if not count:
            print(messages["export_empty"])
            return

        # Display the number of cards and creation dates.
        print(
            messages["export_summary"].format(
                count=count,
                earliest=earliest,
                latest=latest,
            )
        )

        # Confirm the export.
        while True:

            answer = input(
                messages["export_confirm"]
            ).strip().lower()

            if answer in ("", "0", "n", "no"):
                return

            if answer in ("y", "yes"):
                break

            print(messages["menu_invalid"])

        # Export all flashcards.
        path = default_export_path()

        with closing(open_database()) as db:
            count = export_cards(db, path)

    except (OSError, ValueError, RuntimeError, Error):
        print(messages["export_error"])
        return

    # Display the export result.
    print("\n-----")

    print(
        messages["export_done"].format(
            count=count,
            path=path,
        )
    )


def import_json(messages):
    """Import and merge flashcards from a JSON file."""

    print("\n----")
    print(messages["transfer_import"])
    print()
    print(messages["import_intro"])

    try:
        # Select a JSON file.
        path = select_file(".json", messages)

        if path is None:
            return

        # Confirm the import.
        print("\n-----")

        prompt = messages["import_confirm"].format(
            filename=path.name
        )

        while True:

            answer = input(prompt).strip().lower()

            if answer in ("", "0", "n", "no"):
                return

            if answer in ("y", "yes"):
                break

            print(messages["menu_invalid"])

        # Import flashcards into the database.
        with closing(open_database()) as db:
            added = import_cards(db, path)

    except OSError:
        print(messages["import_file_error"])
        return

    except ValueError:
        print(messages["import_format_error"])
        return

    except (Error, RuntimeError):
        print(messages["import_database_error"])
        return

    # Display the import result.
    print("\n------")

    print(
        messages["import_done"].format(
            count=added
        )
    )