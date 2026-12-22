from set.helpers.prompts import ask_choice

from .api_entry.batch import enter_batch
from .api_entry.single import enter_single
from .manual_entry import enter_card


def open_add_menu(messages):
    """Open the flashcard creation menu."""

    while True:
        print("\n--")
        print(messages["home_add"])
        print()

        print(f"1. {messages['add_manual']}")
        print(f"2. {messages['add_translate']}")
        print(f"3. {messages['add_batch']}")
        print(f"0. {messages['back']}")

        print()

        choice = ask_choice(
            messages["choose_option"],
            ("1", "2", "3", "0", ""),
            messages,
        )

        if choice in ("", "0"):
            return

        if choice == "1":
            enter_card(messages)

        elif choice == "2":
            enter_single(messages)

        elif choice == "3":
            enter_batch(messages)