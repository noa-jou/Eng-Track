from quiz.new_quiz import open_new_quiz
from card.add.menu import open_add_menu
from setting.settings import (
    load_language,
    load_messages,
    open_settings,
)
from card.edit.menu import open_edit_menu
from quiz.retry import open_retry_quiz


def main():
    while True:
        # Reload the language when returning from Settings.
        messages = load_messages(load_language())

        print(f"\n-\n{messages['home_title']}")
        print(f"1. {messages['home_settings']}")
        print(f"2. {messages['home_add']}")
        print(f"3. {messages['home_edit']}")
        print(f"4. {messages['home_quiz']}")
        print(f"5. {messages['home_retry']}")
        print(f"0. {messages['home_exit']}")

        choice = input(messages["choose_option"]).strip()

        if choice == "0":
            return
        if choice == "1":
            open_settings()
        elif choice == "2":
            open_add_menu(messages)
        elif choice == "3":
            open_edit_menu(messages)
        elif choice == "4":
            open_new_quiz(messages)
        elif choice == "5":
            open_retry_quiz(messages)
        else:
            print(messages["menu_invalid"])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()