from contextlib import closing

from card.add.api_translation.batch import add_from_txt
from card.add.api_translation.single import main as translate_single
from card.add.card_manual_entry import enter_card
from data.open import DB_PATH, open_database

def open_add_menu(messages):
    while True:
        print(f"\n--\n{messages['home_add']}")
        print(f"1. {messages['add_manual']}")
        print(f"2. {messages['add_translate']}")
        print(f"3. {messages['add_batch']}")
        print(f"0. {messages['back']}")

        print()
        choice = input(messages["choose_option"]).strip()
        
        if choice in ("1", "2", "3"):
            print("\n---")

        if choice in ("","0"):
            return
        if choice == "1":
            with closing(open_database(DB_PATH)) as db:
                card_id = enter_card(db, messages)
            if card_id is None:
                continue
            return
        if choice == "2":
            translate_single(messages)
            continue
        if choice == "3":
            add_from_txt(messages)
            continue

        print(messages["menu_invalid"])

