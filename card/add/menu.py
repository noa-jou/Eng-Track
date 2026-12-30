from set.helpers.app_prompts import ask_menu_choice

from .api_entry.batch import enter_batch
from .api_entry.single import enter_single
from .manual_entry import enter_card


def open_add_menu(messages):
    """Open the flashcard creation menu."""

    actions = {
        "1": enter_card,
        "2": enter_single,
        "3": enter_batch,
    }

    while True:
        print("\n--")
        print(messages["menus_home_add"])
        print()

        print(f"1. {messages['menus_add_manual']}")
        print(f"2. {messages['menus_add_translate']}")
        print(f"3. {messages['menus_add_batch']}")
        print(messages["common_back"])

        print()

        choice = ask_menu_choice(actions, messages)

        if choice is None:
            return

        actions[choice](messages)
