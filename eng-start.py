from contextlib import closing
from sqlite3 import DatabaseError, SQLITE_BUSY, SQLITE_LOCKED

from data.helpers.lock_db import acquire_instance_lock

from quiz.new.menu import open_quiz_menu
from card.add.menu import open_add_menu
from set.menus import open_setting_menu
from card.edit.menu import open_edit_menu
from quiz.retry import open_retry_menu
from stats.view import open_statistics_menu

from set.helpers.app_env import ensure_settings_file
from set.helpers.ui_language import load_ui_language, load_messages
from set.helpers.app_prompts import ask_menu_choice


def startup_error(key):
    """Report a failure before the interface language is available."""
    for code in ("zh-TW", "en"):
        print(load_messages(code)[key])
    raise SystemExit(1) from None


def main():
    """Lock this database before initializing settings or opening menus."""
    try:
        lock = acquire_instance_lock()
    except (OSError, DatabaseError) as error:
        if getattr(error, "sqlite_errorcode", None) in (SQLITE_BUSY, SQLITE_LOCKED):
            startup_error("menus_database_busy")
        startup_error("menus_lock_error")

    with closing(lock):
        home_menu()


def home_menu():
    """Display the main menu until the user exits."""

    messages = None
    while True:
        try:
            if messages is None:
                ensure_settings_file()
            language = load_ui_language()
        except (OSError, UnicodeError):
            startup_error("settings_startup_error")

        messages = load_messages(language)

        print(f"\n-\n{messages['menus_home_title']}\n")

        print(f"1. {messages['menus_home_settings']}")
        print(f"2. {messages['menus_home_add']}")
        print(f"3. {messages['menus_home_edit']}")
        print(f"4. {messages['menus_home_quiz']}")
        print(f"5. {messages['menus_home_retry']}")
        print(f"6. {messages['menus_home_statistics']}")
        print(messages["menus_home_exit"])

        print()

        choice = ask_menu_choice(("1", "2", "3", "4", "5", "6"), messages)

        if choice is None:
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