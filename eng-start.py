from quiz.new import open_quiz_menu
from card.add.menu import open_add_menu
from settings.menus import open_setting_menu
from card.edit.menu import open_edit_menu
from quiz.retry import open_retry_menu
from stats.view import open_statistics_menu
from settings.helpers.save import ensure_settings_file
from settings.helpers.load import load_ui_language, load_messages


def main():
    ensure_settings_file()
    while True:
        # Reload the language when returning from Settings.
        messages = load_messages(load_ui_language())

        print(f"\n-\n{messages['home_title']}\n")
        print(f"1. {messages['home_settings']}")
        print(f"2. {messages['home_add']}")
        print(f"3. {messages['home_edit']}")
        print(f"4. {messages['home_quiz']}")
        print(f"5. {messages['home_retry']}")
        print(f"6. {messages['home_statistics']}")
        print(f"0. {messages['home_exit']}")

        print()
        choice = input(messages["choose_option"]).strip()

        if choice in ("0",""):
            return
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
        else:
            print(messages["menu_invalid"])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()