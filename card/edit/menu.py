from data.helpers.card_hints import join_hints, split_hints
from set.helpers.search_pagination import pick_item, render_card
from contextlib import closing

from data.helpers.manage_cards import (
    change_relation,
    delete_card,
    find_cards,
    get_card_details,
    update_field,
)

from data.helpers.open_db import open_database

from set.helpers.app_prompts import read_text, read_card_text, ask_choice, ask_confirm


# Map menu choices to editable fields and message keys.
FIELDS = {
    "1": ("spelling", "edit_spelling"),
    "2": ("clue", "edit_clue"),
    "3": ("note", "edit_note"),
    "4": ("level", "edit_level"),
}


def open_edit_menu(messages):
    """Search for cards or press Enter to browse all cards."""

    with closing(open_database()) as db:
        while True:
            print(f"\n--\n{messages['menus_home_edit']}\n")

            print(messages["common_card_search"])
            print()
            query = read_text(messages["common_search_prompt"], messages)

            if query == "0":
                return

            show_results(db, query, messages)


def show_results(db, query, messages):
    """Reload the results after editing or deleting a card."""
    page = 1
    while True:
        rows = find_cards(db, query)
        if not rows:
            print(messages["common_no_matching_cards"])
            return

        page, card = pick_item(
            rows, messages, render_card,
            title=messages["edit_results"].format(count=len(rows)),
            page=page,
        )
        if card is None:
            return
        show_card(db, card[0], messages)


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
            value = card[field] if card[field] is not None else messages["common_none"]
            print(f"{number}. {messages[label]}: {value}")

        related = ", ".join(card["related"]) or messages["common_none"]

        print(f"5. {messages['edit_related']}: {related}")
        print(messages["edit_delete_option"])
        print(messages["common_back_results"])
        print()

        choice = ask_choice(
            messages["edit_choose_field"],
            (*FIELDS, "5", "D", "0", ""),
            messages,
        )

        if choice in ("0", ""):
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

    current = card[field] if card[field] is not None else messages["common_none"]

    print(f"\n-----\n{messages[label]}: {current}")

    if field in ("clue", "note"):
        edit_hint(db, card_id, card, field, messages)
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
            value = read_card_text(messages["edit_new_value"], messages, word=True)

        if value in ("", "0"):
            return

        if field == "level":
            value = int(value)

        # Save the change.
        status = update_field(db, card_id, field, value)

        print(messages[status])

        if status != "edit_duplicate":
            return


def edit_hint(db, card_id, card, field, messages):
    """Replace one segment or add a new one without retyping quotes."""

    parts = split_hints(card[field])
    index = 0

    if parts and field == "note":
        print(messages["edit_note_options"])
        choice = ask_choice(messages["common_choose_option"], ("1", "2", "0", ""), messages)
        if choice in ("0", ""):
            return
        if choice == "2":
            print(messages[update_field(db, card_id, field, None)])
            return

    if len(parts) > 1:
        for n, part in enumerate(parts, 1):
            print(f"{n}. {part}")
        print(messages["edit_parts"])
        numbers = [str(n) for n in range(1, len(parts) + 1)]
        choice = ask_choice(messages["common_choose_option"],
                            [*numbers, "A", "", "0"], messages)
        if choice in ("", "0"):
            return
        index = len(parts) if choice == "A" else int(choice) - 1

    while True:
        value = read_card_text(messages["edit_new_value"], messages)
        if value in ("", "0"):
            return
        if value in parts:
            if index < len(parts) and value == parts[index]:
                return
            print(messages["edit_same_part"])
            continue
        parts[index:index + 1] = [value]
        print(messages[update_field(db, card_id, field, join_hints(*parts))])
        return


def edit_related(db, card_id, messages):
    """Add or remove related words without changing their case."""

    while True:
        card = get_card_details(db, card_id)

        if card is None:
            return

        related = ", ".join(card["related"]) or messages["common_none"]

        print(f"\n-----\n{messages['edit_related']}: {related}")

        action = ask_choice(
            messages["edit_relation_action"],
            ("A", "D", "0", ""),
            messages,
        )

        if action in ("0", ""):
            return

        prompt = f"{messages['common_back']}\n\n{messages['common_related_word']}"
        if action == "A":
            word = read_card_text(prompt, messages, word=True)
        else:
            word = read_text(prompt, messages)

        if word in ("", "0"):
            continue

        print(messages[change_relation(db, card_id, action, word)])