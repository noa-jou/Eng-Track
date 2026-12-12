from .api_translation.batch import add_from_txt
from .api_translation.single import main as translate_single
from .manual_entry import enter_card


def open_add_menu(messages):
    """Open the flashcard creation menu."""

    while True:
        print("\n---")
        print(messages["home_add"])
        print()

        print(f"1. {messages['add_manual']}")
        print(f"2. {messages['add_translate']}")
        print(f"3. {messages['add_batch']}")
        print(f"0. {messages['back']}")

        print()

        choice = input(messages["choose_option"]).strip()

        if choice in ("", "0"):
            return

        if choice == "1":
            enter_card(messages)

        elif choice == "2":
            translate_single(messages)

        elif choice == "3":
            add_from_txt(messages)

        else:
            print(messages["menu_invalid"])