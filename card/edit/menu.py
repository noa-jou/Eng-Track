from contextlib import closing

from data.helpers.find_cards import (
    change_relation,
    delete_card,
    find_cards,
    get_card_details,
    update_field,
)
from data.helpers.open_db import DB_PATH, open_database


# Limit each page to nine cards for single-digit selection.
PAGE_SIZE = 9

# Map menu choices to editable fields and their message keys.
FIELDS = {
    "1": ("spelling", "edit_spelling"),
    "2": ("clue", "edit_clue"),
    "3": ("note", "edit_note"),
    "4": ("level", "edit_level"),
}


def open_edit_menu(messages):
    """Search for flashcards or browse all cards with an empty query."""
    
    with closing(open_database(DB_PATH)) as db:
        while True:
            print(f"\n--\n{messages['menus_home_edit']}")
            print()
            query = input(messages["edit_search_prompt"]).strip()
            if query == "0":
                return
            show_results(db, query, messages)


def show_results(db, query, messages):
    """Display paginated search results and let the user select a card."""
    
    page = 0
    while True:
        results = find_cards(db, query)
        if not results:
            print(messages["edit_no_results"])
            return

        pages = (len(results) + PAGE_SIZE - 1) // PAGE_SIZE
        page = min(page, pages - 1)
        start = page * PAGE_SIZE
        items = results[start:start + PAGE_SIZE]

        print("\n---")
        print(messages["edit_results"].format(
            count=len(results), page=page + 1, pages=pages
        ))
        for number, (_, spelling, clue) in enumerate(items, start=1):
            print(f"{number}. {spelling} — {clue}")

        print()
        if page > 0:
            print(messages["edit_previous"])
        if page + 1 < pages:
            print(messages["edit_next"])
        print(messages["edit_back_search"])

        print()
        choice = input(messages["common_choose_option"]).strip().upper()
        if choice == "0":
            return
        if choice == "U" and page > 0:
            page -= 1
        elif choice == "N" and page + 1 < pages:
            page += 1
        elif len(choice) == 1 and choice in "123456789" and int(choice) <= len(items):
            show_card(db, items[int(choice) - 1][0], messages)
        else:
            print(messages["common_invalid_option"])


def show_card(db, card_id, messages):
    """Display card details and let the user edit or delete the card."""
    
    while True:
        card = get_card_details(db, card_id)
        if card is None:
            print(messages["edit_card_missing"])
            return

        print(f"\n----\n{messages['menus_home_edit']} · {card['spelling']}")
        print(f"{messages['edit_created']}: {card['created']}\n")
        for number, (field, label) in FIELDS.items():
            value = card[field] if card[field] is not None else messages["edit_empty"]
            print(f"{number}. {messages[label]}: {value}")

        related = ", ".join(card["related"]) or messages["edit_empty"]
        print(f"5. {messages['edit_related']}: {related}")
        print(messages["edit_delete_option"])
        print(messages["edit_back_results"])

        print()
        choice = input(messages["edit_choose_field"]).strip().upper()
        if choice == "0":
            return
        if choice in FIELDS:
            field, label = FIELDS[choice]
            edit_field(db, card_id, card, field, label, messages)
        elif choice == "5":
            edit_related(db, card_id, messages)
        elif choice == "D":
            confirm = input(messages["edit_delete_confirm"].format(
                word=card["spelling"]
            )).strip().casefold()
            if confirm in ("y", "yes"):
                print(messages[delete_card(db, card_id)])
                return
        else:
            print(messages["common_invalid_option"])


def edit_field(db, card_id, card, field, label, messages):
    """Edit the spelling, clue, note or difficulty of a flashcard."""
    
    current = card[field] if card[field] is not None else messages["edit_empty"]
    print(f"\n-----\n{messages[label]}: {current}")

    if field == "note" and card["note"] is not None:
        print(messages["edit_note_options"])
        while True:
            choice = input(messages["common_choose_option"]).strip()
            if choice == "0":
                return
            if choice == "2":
                print(messages[update_field(db, card_id, field, None)])
                return
            if choice == "1":
                break
            print(messages["common_invalid_option"])

    prompt = messages["edit_new_level" if field == "level" else "edit_new_value"]
    while True:
        value = input(prompt).strip()
        if value in ("", "0"):
            return
        if field == "level":
            if value not in ("1", "2", "3"):
                print(messages["common_level_retry"])
                continue
            value = int(value)

        status = update_field(db, card_id, field, value)
        print(messages[status])
        if status != "edit_duplicate":
            return


def edit_related(db, card_id, messages):
    """Add or remove related words from a flashcard."""
    
    while True:
        card = get_card_details(db, card_id)
        if card is None:
            return
        related = ", ".join(card["related"]) or messages["edit_empty"]
        print(f"\n-----\n{messages['edit_related']}: {related}")
        action = input(messages["edit_relation_action"]).strip().upper()
        if action == "0":
            return
        if action not in ("A", "D"):
            print(messages["common_invalid_option"])
            continue

        word = input(messages["edit_relation_word"]).strip()
        if word in ("", "0"):
            continue
        print(messages[change_relation(db, card_id, action, word)])