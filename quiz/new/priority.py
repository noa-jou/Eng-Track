from set.helpers.app_limits import MAX_QUIZ_SIZE
import random
from collections import Counter
from ..helpers.session import run_quiz
from set.helpers.app_prompts import ask_choice
from ..helpers.prompts import ask_number
from data.helpers.find_quizzes import has_quizzes


def adjust_quotas(wanted, available):
    """Fill shortages using cards from nearby levels."""

    # Reserve the available cards for each requested level.
    actual = [
        min(w, a)
        for w, a in zip(wanted, available)
    ]

    easy, medium, hard = range(3)

    # Preferred replacement levels for each difficulty.
    sources = (
        (medium, hard),
        (hard, easy),
        (medium, easy),
    )

    for i, donors in enumerate(sources):
        missing = wanted[i] - actual[i]

        if missing <= 0:
            continue

        for j in donors:
            take = min(
                missing,
                available[j] - actual[j],
            )

            actual[j] += take
            missing -= take

    return tuple(actual)


def ranks(cards, column, preference):
    """Rank distinct values according to a preference."""

    if not preference:
        return {}

    values = {card[column] for card in cards}

    order = sorted(
        values,
        reverse=preference in ("N", "M"),
    )

    return {
        value: i
        for i, value in enumerate(order)
    }


def select_cards(cards, quotas, date_pref, usage_pref):
    """Rank candidates and fill each difficulty quota."""

    dates = ranks(cards, "created_at", date_pref)
    uses = ranks(cards, "answered", usage_pref)

    date_scale = max(1, len(dates) - 1)
    use_scale = max(1, len(uses) - 1)

    def score(card):
        # Give both preferences equal weight.
        # Integer scores preserve exact ties.
        return (
            dates.get(card["created_at"], 0) * use_scale
            + uses.get(card["answered"], 0) * date_scale
        )

    # Randomise candidates before ranking.
    pool = list(cards)
    random.shuffle(pool)

    if dates or uses:
        pool.sort(key=score)

    # Fill the adjusted quotas.
    remaining = list(quotas)
    ids = []

    for card in pool:
        index = card["level"] - 1
        if remaining[index]:
            ids.append(card["id"])
            remaining[index] -= 1

    # Randomise the question order.
    random.shuffle(ids)

    return ids


def ask_quotas(messages, count, available):
    """Ask for Easy and Medium. Assign the rest to Hard."""

    labels = [
        messages[f"quiz_level_{n}"]
        for n in (1, 2, 3)
    ]

    print(messages["quiz_stock"])

    for label, n in zip(labels, available):
        print(
            messages["quiz_cards"].format(
                label=label,
                n=n,
            )
        )

    print(messages["quiz_plan"].format(count=count))

    while True:
        # Level 1
        print(
            messages["quiz_quota"].format(
                label=labels[0],
                high=count,
            )
        )

        easy = ask_number(messages, 0, count)

        if easy is None:
            return None

        left = count - easy
        medium = 0

        # Level 2
        if left:
            print(
                messages["quiz_quota"].format(
                    label=labels[1],
                    high=left,
                )
            )

            medium = ask_number(messages, 0, left)

            if medium is None:
                continue

        break

    # Level 3 receives the remaining questions.
    wanted = (easy, medium, left - medium)

    actual = adjust_quotas(wanted, available)

    print(
        messages["quiz_summary"].format(
            count=count
        )
    )

    for label, n in zip(labels, actual):
        print(
            messages["quiz_questions"].format(
                label=label,
                n=n,
            )
        )

    # Explain any automatic adjustments.
    if actual != wanted:
        print(messages["quiz_adjusted"])

        for label, before, after in zip(
            labels, wanted, actual
        ):
            if before != after:
                print(f"{label}   {before} → {after}")

    return actual


def run_priority(db, cards, messages):
    """Create a quiz using user-defined selection criteria."""

    maximum = min(MAX_QUIZ_SIZE, len(cards))

    totals = Counter(card["level"] for card in cards)

    available = tuple(
        totals[n] for n in (1, 2, 3)
    )

    prompt = messages["common_choose_option"]

    # Show only applicable preferences.
    show_date = len(cards) > 1
    show_usage = has_quizzes(db)

    print(f"\n---\n{messages['menus_quiz_priority']}")

    if show_date or show_usage:
        print()
        print(messages["quiz_rules"])

    step = "count"

    while True:

        # Step 1: Quiz size.
        if step == "count":
            print("\n----")
            print(messages["quiz_size"].format(high=maximum))
            print(messages["common_back"])
            print()

            count = ask_number(messages, 1, maximum)

            if count is None:
                return None

            # Skip selection criteria when using all cards.
            if count == len(cards):
                ids = select_cards(cards, available, "", "")
                return run_quiz(messages, db, ids)

            use_quotas = len(totals) > 1

            if use_quotas:
                step = "quota"
            else:
                quotas = tuple(
                    min(n, count) for n in available
                )
                step = "date"

        # Step 2: Difficulty quotas.
        elif step == "quota":
            quotas = ask_quotas(
                messages, count, available
            )

            step = "count" if quotas is None else "date"

        # Step 3: Creation date.
        elif step == "date":
            date = ""

            if show_date:
                print(messages["quiz_date"])
                print(messages["common_no_preference"])
                print(messages["common_back_zero"])
                print()

                date = ask_choice(
                    prompt,
                    ("F", "N", "", "0"),
                    messages,
                )

            if date == "0":
                step = "quota" if use_quotas else "count"
                continue

            step = "usage"

        # Step 4: Answer count.
        elif step == "usage":
            usage = ""

            if show_usage:
                print(messages["quiz_usage"])
                print(messages["common_no_preference"])
                print(messages["common_back_zero"])
                print()

                usage = ask_choice(
                    prompt,
                    ("M", "L", "", "0"),
                    messages,
                )

            if usage == "0":
                step = "date" if show_date else "count"
                continue

            ids = select_cards(
                cards, quotas, date, usage
            )

            return run_quiz(messages, db, ids)