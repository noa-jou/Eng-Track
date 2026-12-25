from sqlite3 import DatabaseError

from quiz.menu import open_quiz_menu
from card.add.menu import open_add_menu
from set.menus import open_setting_menu
from card.edit.menu import open_edit_menu
from quiz.retry import open_retry_menu
from stats.view import open_statistics_menu

from set.helpers.save import ensure_settings_file
from set.helpers.load import load_ui_language, load_messages
from set.helpers.prompts import ask_choice


def main():
    """Start Eng-Track and display the main menu."""

    ensure_settings_file()

    while True:

        # Reload the language when returning from Settings.
        messages = load_messages(load_ui_language())

        print(f"\n-\n{messages['menus_home_title']}\n")

        print(f"1. {messages['menus_home_settings']}")
        print(f"2. {messages['menus_home_add']}")
        print(f"3. {messages['menus_home_edit']}")
        print(f"4. {messages['menus_home_quiz']}")
        print(f"5. {messages['menus_home_retry']}")
        print(f"6. {messages['menus_home_statistics']}")
        print(messages["menus_home_exit"])

        print()

        choice = ask_choice(
            messages["common_choose_option"],
            ("", "0", "1", "2", "3", "4", "5", "6"),
            messages,
        )

        if choice in ("0", ""):
            return

        # Open the selected menu.
        try:
            if choice == "1":
                open_setting_menu(messages)

            elif choice == "2":
                open_add_menu(messages)

            elif choice == "3":
                open_edit_menu(messages)

            elif choice == "4":
                open_quiz_menu(messages)

            elif choice == "5":
                open_retry_menu(messages)

            elif choice == "6":
                open_statistics_menu(messages)

        # Return home if a database operation fails.
        except DatabaseError:
            print("\n" + messages["common_database_error"])


if __name__ == "__main__":
    try:
        main()

    except (KeyboardInterrupt, EOFError):
        print()