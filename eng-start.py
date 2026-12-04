from card.add.menu import open_add_menu
from setting.settings import (
    load_language,
    load_messages,
    open_settings,
)


def main():
    while True:
        # Reload the language when returning from Settings.
        messages = load_messages(load_language())

        print(f"\n-\n{messages['home_title']}")
        print(f"1. {messages['home_settings']}")
        print(f"2. {messages['home_add']}")
        print(f"0. {messages['home_exit']}")

        choice = input(messages["choose_option"]).strip()

        if choice == "0":
            return
        if choice == "1":
            open_settings()
        elif choice == "2":
            open_add_menu(messages)
        else:
            print(messages["menu_invalid"])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()