from contextlib import closing

from data.helpers.find_cards import (
    change_relation,
    delete_card,
    find_cards,
    get_card_details,
    update_field,
)

from data.helpers.open_db import DB_PATH, open_database

from set.helpers.prompts import ask_choice, ask_confirm


# Limit each page to nine cards.
PAGE_SIZE = 9

# Map menu choices to editable fields and message keys.
FIELDS = {
    "1": ("spelling", "edit_spelling"),
    "2": ("clue", "edit_clue"),
    "3": ("note", "edit_note"),
    "4": ("level", "edit_level"),
}


def open_edit_menu(messages):
    """Search for cards or press Enter to browse all cards."""

    with closing(open_database(DB_PATH)) as db:
        while True:
            print(f"\n--\n{messages['menus_home_edit']}\n")

            query = input(messages["edit_search_prompt"]).strip()

            if query == "0":
                return

            show_results(db, query, messages)


def show_results(db, query, messages):
    """Accept only the card numbers and commands on the current page."""

    page = 0

    while True:
        results = find_cards(db, query)

        if not results:
            print(messages["edit_no_results"])
            return

        # Deleting a card can remove the last page.
        pages = (len(results) + PAGE_SIZE - 1) // PAGE_SIZE
        page = min(page, pages - 1)

        start = page * PAGE_SIZE
        items = results[start:start + PAGE_SIZE]

        print("\n---")
        print(
            messages["edit_results"].format(
                count=len(results),
                page=page + 1,
                pages=pages,
            )
        )

        choices = {"0"}

        # Display the available cards.
        for number, (_, spelling, clue) in enumerate(items, 1):
            print(f"{number}. {spelling} — {clue}")
            choices.add(str(number))

        print()

        # Display available navigation options.
        if page > 0:
            print(messages["edit_previous"])
            choices.add("U")

        if page + 1 < pages:
            print(messages["edit_next"])
            choices.add("N")

        print(messages["edit_back_search"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            choices,
            messages,
        )

        if choice == "0":
            return

        if choice == "U":
            page -= 1

        elif choice == "N":
            page += 1

        else:
            card_id = items[int(choice) - 1][0]
            show_card(db, card_id, messages)


def show_card(db, card_id, messages):
    """Show the current card and offer editing or deletion."""

    while True:
        card = get_card_details(db, card_id)

        if card is None:
            print(messages["edit_card_missing"])
            return

        print(f"\n----\n{messages['menus_home_edit']} · {card['spelling']}")
        print(f"{messages['edit_created']}: {card['created']}\n")

        # Display editable fields.
        for number, (field, label) in FIELDS.items():
            value = card[field] if card[field] is not None else messages["edit_empty"]
            print(f"{number}. {messages[label]}: {value}")

        related = ", ".join(card["related"]) or messages["edit_empty"]

        print(f"5. {messages['edit_related']}: {related}")
        print(messages["edit_delete_option"])
        print(messages["edit_back_results"])
        print()

        choice = ask_choice(
            messages["edit_choose_field"],
            (*FIELDS, "5", "D", "0"),
            messages,
        )

        if choice == "0":
            return

        # Edit a standard field.
        if choice in FIELDS:
            field, label = FIELDS[choice]

            edit_field(
                db, card_id, card, field, label, messages
            )

        # Manage related words.
        elif choice == "5":
            edit_related(db, card_id, messages)

        # Confirm before deleting the card.
        elif choice == "D":
            prompt = messages["edit_delete_confirm"].format(
                word=card["spelling"]
            )

            if ask_confirm(prompt, messages):
                print(messages[delete_card(db, card_id)])
                return


def edit_field(db, card_id, card, field, label, messages):
    """Edit one field and retry if the spelling already exists."""

    current = card[field] if card[field] is not None else messages["edit_empty"]

    print(f"\n-----\n{messages[label]}: {current}")

    # Allow an existing note to be edited or cleared.
    if field == "note" and card["note"] is not None:
        print(messages["edit_note_options"])
        print()

        choice = ask_choice(
            messages["common_choose_option"],
            ("1", "2", "0"),
            messages,
        )

        if choice == "0":
            return

        if choice == "2":
            print(messages[update_field(db, card_id, field, None)])
            return

    # Read and validate the new value.
    while True:
        if field == "level":
            value = ask_choice(
                messages["edit_new_level"],
                ("1", "2", "3", "0", ""),
                messages,
            )

        else:
            value = input(messages["edit_new_value"]).strip()

        if value in ("", "0"):
            return

        if field == "level":
            value = int(value)

        # Save the change.
        status = update_field(db, card_id, field, value)

        print(messages[status])

        if status != "edit_duplicate":
            return


def edit_related(db, card_id, messages):
    """Add or remove related words without changing their case."""

    while True:
        card = get_card_details(db, card_id)

        if card is None:
            return

        related = ", ".join(card["related"]) or messages["edit_empty"]

        print(f"\n-----\n{messages['edit_related']}: {related}")

        action = ask_choice(
            messages["edit_relation_action"],
            ("A", "D", "0"),
            messages,
        )

        if action == "0":
            return

        word = input(messages["edit_relation_word"]).strip()

        if word in ("", "0"):
            continue

        print(messages[change_relation(db, card_id, action, word)])