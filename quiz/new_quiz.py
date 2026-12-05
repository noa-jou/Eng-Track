import json
import random
from collections import Counter
from contextlib import closing
from pathlib import Path

from data.open import DB_PATH, open_database
from data.quiz_selection import quiz_candidates, search_quiz_cards
from quiz.session import run_quiz
from setting.settings import load_language


LEVELS = (1, 2, 3)
PAGE_SIZE = 9
MAX_QUIZ_WORDS = 50


def load_quiz_messages(messages):
    """Also support settings loaders that use a fixed list of language files."""
    if "quiz_random_title" in messages:
        return messages

    folder = {"en": "en", "zh-TW": "zh"}[load_language()]
    project = Path(__file__).resolve().parents[1]
    path = project / "setting" / "lang" / folder / "quiz.json"

    with path.open(encoding="utf-8") as file:
        return {**messages, **json.load(file)}


def show_heading(depth, title):
    print()
    print("-" * depth)
    print(title)


def ask_choice(prompt, choices, messages):
    while True:
        answer = input(prompt).strip().upper()
        if answer in choices:
            return answer
        print(messages["quiz_input_invalid"])


def ask_number(prompt, minimum, maximum, messages):
    while True:
        answer = input(prompt).strip()
        if answer.isascii() and answer.isdigit() and len(answer) <= 2:
            number = int(answer)
            if minimum <= number <= maximum:
                return number
        print(messages["quiz_input_invalid"])


def show_level_counts(level_counts, messages):
    for level in LEVELS:
        print(messages["quiz_level_count_row"].format(
            label=messages[f"quiz_level_{level}"],
            count=level_counts[level],
        ))


def ask_level_quotas(count, level_counts, messages):
    while True:
        show_heading(3, messages["quiz_level_counts"])
        show_level_counts(level_counts, messages)
        print()
        print(messages["quiz_level_plan_info"].format(count=count))
        print()

        choice = ask_choice(
            messages["quiz_level_plan_prompt"], ("Y", "", "0"), messages,
        )
        if choice == "0":
            return None

        quotas = {level: 0 for level in LEVELS}
        if choice == "":
            return quotas

        remaining = count
        back = False

        for level in LEVELS:
            maximum = min(remaining, level_counts[level])
            if maximum == 0:
                continue

            prompt = messages["quiz_level_count_prompt"].format(
                label=messages[f"quiz_level_{level}"],
                remaining=maximum,
            )
            choices = ["", "0", *(str(n) for n in range(1, maximum + 1))]
            answer = ask_choice(prompt, choices, messages)

            if answer == "0":
                back = True
                break
            if answer:
                quotas[level] = int(answer)
                remaining -= quotas[level]

        if not back:
            if remaining:
                print(messages["quiz_open_places"].format(remaining=remaining))
            return quotas


def pick_cards(db, count, messages, chosen):
    while len(chosen) < count:
        print()
        query = input(messages["quiz_pick_search"]).strip()
        if query == "0":
            return False

        page = 0
        while True:
            selected_ids = set(chosen)
            rows = [
                row for row in search_quiz_cards(db, query)
                if row[0] not in selected_ids
            ]
            if not rows:
                print(messages["quiz_pick_no_match"])
                break

            pages = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
            page = min(page, pages - 1)
            start = page * PAGE_SIZE
            visible = rows[start:start + PAGE_SIZE]

            print()
            print(messages["quiz_pick_page"].format(page=page + 1, pages=pages))
            for number, (_, word, level) in enumerate(visible, start=1):
                print(f"{number}. {word} — {messages[f'quiz_level_{level}']}")

            if page + 1 < pages:
                print(messages["quiz_pick_next"])
            if page > 0:
                print(messages["quiz_pick_previous"])

            choice = input(messages["quiz_pick_number"]).strip().upper()
            if choice == "0":
                break
            if choice == "N" and page + 1 < pages:
                page += 1
                continue
            if choice == "U" and page > 0:
                page -= 1
                continue
            if choice not in [str(n) for n in range(1, len(visible) + 1)]:
                print(messages["quiz_input_invalid"])
                continue

            card_id, word, _ = visible[int(choice) - 1]
            chosen.append(card_id)
            print(messages["quiz_pick_added"].format(
                word=word, n=len(chosen), total=count,
            ))
            if len(chosen) == count:
                return True

            action = ask_choice(
                messages["quiz_pick_again"], ("Y", "", "0"), messages,
            )
            if action == "":
                return True
            if action == "Y":
                break
            # 0 returns to these results. The card just picked stays selected.

    return True


def preference_ranks(values, descending):
    """Give the most preferred value rank 0."""
    ordered = sorted(set(values), reverse=descending)
    scale = max(1, len(ordered) - 1)
    return {value: index / scale for index, value in enumerate(ordered)}


def assemble_quiz(cards, count, quotas, chosen, date_pref, usage_pref):
    level_by_id = {card[0]: card[2] for card in cards}
    chosen_levels = Counter(level_by_id[card_id] for card_id in chosen)

    # Hand-picked cards use their own level's places first.
    slots = {}
    excess = 0
    for level in LEVELS:
        matched = min(quotas[level], chosen_levels[level])
        slots[level] = quotas[level] - matched
        excess += chosen_levels[level] - matched

    # Then use open places, followed by other levels from lowest to highest.
    open_places = count - sum(quotas.values())
    to_borrow = max(0, excess - open_places)
    for level in LEVELS:
        borrowed = min(slots[level], to_borrow)
        slots[level] -= borrowed
        to_borrow -= borrowed

    selected = set(chosen)
    pool = [card for card in cards if card[0] not in selected]
    random.shuffle(pool)

    dates = {}
    uses = {}
    if date_pref != "0":
        dates = preference_ranks(
            (card[3] for card in pool), descending=(date_pref == "N"),
        )
    if usage_pref != "0":
        uses = preference_ranks(
            (card[4] for card in pool), descending=(usage_pref == "M"),
        )

    # Equal preference scores keep their shuffled order.
    pool.sort(key=lambda card: dates.get(card[3], 0) + uses.get(card[4], 0))

    result = list(chosen)
    for card_id, _, level, _, _ in pool:
        if slots.get(level, 0) > 0:
            result.append(card_id)
            selected.add(card_id)
            slots[level] -= 1

    for card_id, _, _, _, _ in pool:
        if len(result) == count:
            break
        if card_id not in selected:
            result.append(card_id)
            selected.add(card_id)

    random.shuffle(result)
    return result


def open_new_quiz(messages):
    messages = load_quiz_messages(messages)

    with closing(open_database(DB_PATH)) as db:
        cards = quiz_candidates(db)
        total = len(cards)
        maximum = min(MAX_QUIZ_WORDS, total)
        level_by_id = {card[0]: card[2] for card in cards}
        level_counts = Counter(level_by_id.values())

        page = "count"
        chosen = []

        while True:
            if page == "count":
                show_heading(2, messages["home_quiz"])
                print(messages["quiz_word_count_info"].format(total=total))
                if total == 0:
                    print(messages["quiz_empty"])
                    return

                count = ask_number(
                    messages["quiz_word_count_prompt"].format(max=maximum),
                    0, maximum, messages,
                )
                if count == 0:
                    return

                chosen = []
                if count == total:
                    show_heading(3, messages["quiz_level_counts"])
                    show_level_counts(level_counts, messages)
                    ids = list(level_by_id)
                    random.shuffle(ids)
                    preview_back = "count"
                    page = "preview"
                else:
                    page = "levels"

            elif page == "levels":
                quotas = ask_level_quotas(count, level_counts, messages)
                page = "count" if quotas is None else "manual"

            elif page == "manual":
                show_heading(3, messages["quiz_manual_title"])
                if chosen:
                    print(messages["quiz_picked_so_far"].format(
                        words=", ".join(
                            word for card_id, word, *_ in cards
                            if card_id in chosen
                        )
                    ))

                choice = ask_choice(
                    messages["quiz_manual_prompt"], ("Y", "", "0"), messages,
                )
                if choice == "0":
                    page = "levels"
                    continue

                if choice == "Y":
                    # Opening the picker again starts a fresh manual selection.
                    chosen = []
                    if not pick_cards(db, count, messages, chosen):
                        continue

                if len(chosen) == count:
                    ids = chosen.copy()
                    random.shuffle(ids)
                    preview_back = "manual"
                    page = "preview"
                else:
                    page = "date"

            elif page == "date":
                show_heading(3, messages["quiz_random_title"])
                print(messages["quiz_random_remaining"].format(
                    count=count - len(chosen),
                ))
                print()
                date_pref = ask_choice(
                    messages["quiz_random_date"], ("F", "N", "", "0"), messages,
                )
                page = "manual" if date_pref == "0" else "usage"

            elif page == "usage":
                print()
                usage_pref = ask_choice(
                    messages["quiz_random_usage"], ("M", "L", "", "0"), messages,
                )
                if usage_pref == "0":
                    page = "date"
                    continue

                # assemble_quiz already uses "0" internally for no preference.
                ids = assemble_quiz(
                    cards, count, quotas, chosen,
                    date_pref or "0", usage_pref or "0",
                )
                preview_back = "usage"
                page = "preview"

            elif page == "preview":
                show_heading(4, messages["quiz_preview_heading"])
                if count < total:
                    totals = Counter(level_by_id[card_id] for card_id in ids)
                    show_level_counts(totals, messages)

                if run_quiz(db, ids) is not None:
                    return
                page = preview_back
    messages = load_quiz_messages(messages)

    with closing(open_database(DB_PATH)) as db:
        cards = quiz_candidates(db)
        total = len(cards)

        show_heading(2, messages["home_quiz"])
        print(messages["quiz_word_count_info"].format(total=total))
        if total == 0:
            print(messages["quiz_empty"])
            return

        maximum = min(MAX_QUIZ_WORDS, total)
        count = ask_number(
            messages["quiz_word_count_prompt"].format(max=maximum),
            0, maximum, messages,
        )
        if count == 0:
            return

        level_by_id = {card[0]: card[2] for card in cards}
        level_counts = Counter(level_by_id.values())

        show_heading(3, messages["quiz_level_counts"])
        show_level_counts(level_counts, messages)

        if count == total:
            ids = list(level_by_id)
            random.shuffle(ids)
        else:
            quotas = ask_level_quotas(count, level_counts, messages)
            if quotas is None:
                return

            show_heading(3, messages["quiz_manual_title"])
            manual = ask_choice(
                messages["quiz_manual_prompt"], ("Y", "N", "0"), messages,
            )
            if manual == "0":
                return

            chosen = pick_cards(db, count, messages) if manual == "Y" else []
            remaining = count - len(chosen)

            if remaining == 0:
                ids = chosen.copy()
                random.shuffle(ids)
            else:
                show_heading(3, messages["quiz_random_title"])
                print(messages["quiz_random_remaining"].format(count=remaining))
                print()
                date_pref = ask_choice(
                    messages["quiz_random_date"], ("F", "N", "0"), messages,
                )
                print()
                usage_pref = ask_choice(
                    messages["quiz_random_usage"], ("M", "L", "0"), messages,
                )
                ids = assemble_quiz(
                    cards, count, quotas, chosen, date_pref, usage_pref,
                )

        show_heading(3, messages["quiz_preview_heading"])
        if count < total:
            totals = Counter(level_by_id[card_id] for card_id in ids)
            show_level_counts(totals, messages)

        run_quiz(db, ids)