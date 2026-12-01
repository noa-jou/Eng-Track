from contextlib import closing
from pathlib import Path

from card.add.card_entry import enter_card
from data.open import open_database
from setting.settings import (
    load_api_key,
    load_language,
    load_messages,
    load_translation_settings,
    open_settings,
)
from test.try_batch import run_batch
from test.try_translation import DB_PATH, main as translate_single, translate_word


def add_from_txt(messages):
    source, target, limit = load_translation_settings()
    key = load_api_key()

    if not key or limit is None:
        print(messages["batch_settings_missing"])
        return

    raw_path = input(messages["add_txt_path"]).strip()
    if not raw_path:
        return

    def lookup(entry):
        return translate_word(entry.text, source, target, key)

    with closing(open_database(DB_PATH)) as db:
        run_batch(
            db, Path(raw_path).expanduser(), messages,
            source, target, limit, lookup,
        )


def open_add_menu(messages):
    while True:
        print(f"\n{messages['home_add']}")
        print(f"1. {messages['add_manual']}")
        print(f"2. {messages['add_translate']}")
        print(f"3. {messages['add_batch']}")
        print(f"0. {messages['back']}")

        choice = input(messages["choose_option"]).strip()

        if choice == "0":
            return
        if choice == "1":
            with closing(open_database(DB_PATH)) as db:
                card_id = enter_card(db, messages)
            if card_id is None:
                continue
            return
        if choice == "2":
            translate_single()
            return
        if choice == "3":
            add_from_txt(messages)
            return

        print(messages["menu_invalid"])


def main():
    while True:
        # Reload the language when returning from Settings.
        messages = load_messages(load_language())

        print(f"\n{messages['home_title']}")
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