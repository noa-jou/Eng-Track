from data.helpers.card_hints import join_hints, split_hints
from set.helpers.search_pagination import pick_item, render_card
from contextlib import closing

from data.helpers.manage_cards import (
    change_relation,
    delete_card,
    find_cards,
    get_card_details,
    has_cards,
    update_field,
)

from data.helpers.open_db import normalize_spelling, open_database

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
        while has_cards(db):
            print(f"\n--\n{messages['menus_home_edit']}\n")

            print(messages["common_card_search"])
            print()

            query = read_text(
                messages["common_search_prompt"], messages
            )

            if query == "0":
                return

            show_results(db, query, messages)

        print(messages["edit_empty"])


def show_results(db, query, messages):
    """Reload the results after editing or deleting a card."""

    rows = find_cards(db, query)

    if not rows:
        print(messages["common_no_matching_cards"])
        return

    page = 1

    while rows:
        page, card = pick_item(
            rows, messages, render_card,
            title=messages["edit_results"].format(
                count=len(rows)
            ),
            page=page,
        )

        if card is None:
            return

        if show_card(db, card[0], messages) == "search":
            return

        rows = find_cards(db, query)
        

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

        if choice == "":
            return "search"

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

    if field in ("clue", "note"):
        print(f"\n-----\n{messages[label]}\n")
        edit_hint(db, card_id, card, field, messages)
        return

    print(f"\n-----\n{messages[label]}: {card[field]}")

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
        else:
            value = normalize_spelling(value)

        if value == card[field]:
            return

        status = update_field(db, card_id, field, value)

        print(messages[status])

        if status != "edit_duplicate":
            return


def edit_hint(db, card_id, card, field, messages):
    """Edit one part at a time. Always keep at least one clue."""

    parts = split_hints(card[field])
    numbers = [str(i) for i in range(1, len(parts) + 1)]
    action = "A"

    if parts:
        for number, part in zip(numbers, parts):
            print(f"{number}. {part}")

        options = [*numbers, "A", "0", ""]
        print(messages["edit_parts"])

        if len(parts) > 1 or field == "note":
            options.append("D")
            print(messages["edit_remove_part"])

        if field == "note" and len(parts) > 1:
            options.append("C")
            print(messages["edit_clear_notes"])

        print(messages["common_back"])
        print()

        action = ask_choice(
            messages["common_choose_option"],
            options,
            messages,
        )

        if action in ("", "0"):
            return

    # Clear the entire post-answer note.
    if action == "C":
        if not ask_confirm(messages["edit_clear_confirm"], messages):
            return

        parts.clear()

    # Delete one part.
    elif action == "D":
        index = 0

        if len(parts) > 1:
            number = ask_choice(
                messages["edit_remove_number"],
                [*numbers, "0", ""],
                messages,
            )

            if number in ("", "0"):
                return

            index = int(number) - 1

        prompt = messages["edit_remove_confirm"].format(
            part=parts[index]
        )

        if not ask_confirm(prompt, messages):
            return

        parts.pop(index)

    # Add or replace one part.
    else:
        index = len(parts) if action == "A" else int(action) - 1

        while True:
            value = read_card_text(
                messages["edit_new_value"],
                messages,
            )

            if value in ("", "0"):
                return

            if index < len(parts) and value == parts[index]:
                return

            if value not in parts:
                break

            print(messages["edit_same_part"])

        parts[index:index + 1] = [value]

    # Save the updated clue or note.
    status = update_field(
        db,
        card_id,
        field,
        join_hints(*parts),
    )

    print(messages[status])


def edit_related(db, card_id, messages):
    """Add or remove related words without changing their case."""

    while True:
        card = get_card_details(db, card_id)

        if card is None:
            return

        related = ", ".join(card["related"]) or messages["common_none"]

        print(f"\n-----\n{messages['edit_related']}: {related}")

        choices = ["A", "0", ""]
        print(messages["edit_add_word"])
        if card["related"]:
            print(messages["edit_remove_word"])
            choices.append("D")
        print(messages["common_back"])
        print()
        action = ask_choice(messages["common_choose_option"], choices, messages)

        if action in ("0", ""):
            return

        prompt = f"{messages['common_back']}\n\n{messages['common_related_word']}"
        if action == "A":
            word = read_card_text(prompt, messages, word=True)
        else:
            word = read_text(prompt, messages)

        if word in ("", "0"):
            continue

        status = change_relation(db, card_id, action, word)

        print(messages[status])

        if status == "common_changes_saved":
            return