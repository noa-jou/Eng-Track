from set.helpers.limits import MAX_QUIZ_SIZE, DEFAULT_REVIEW_SIZE
import random
from datetime import date
from data.helpers.quiz_selection import review_days
from .helpers.prompts import ask_number
from .session import run_quiz


# Review intervals in days, indexed by successful days.
INTERVALS = (1, 1, 3, 7, 14, 30, 60, 90)


def review_groups(cards, rows, today):
    """Separate due, unseen and upcoming flashcards."""

    last_day = {}
    streaks = {}

    # Rebuild each card's learning history.
    for card_id, day, correct in rows:
        last_day[card_id] = date.fromisoformat(day)

        streaks[card_id] = (
            streaks.get(card_id, 0) + 1
            if correct
            else 0
        )

    due = []
    unseen = []
    upcoming = []

    for card_id, *_ in cards:

        # Cards that have never been answered.
        if card_id not in last_day:
            unseen.append(card_id)
            continue

        streak = streaks[card_id]

        interval = INTERVALS[
            min(streak, len(INTERVALS) - 1)
        ]

        late = (
            today - last_day[card_id]
        ).days - interval

        if late >= 0:
            # Give recently missed cards extra priority.
            bonus = 1 if streak == 0 else 0

            due.append(
                (late + bonus, card_id)
            )

        else:
            upcoming.append(
                (late, card_id)
            )

    def ordered(group):
        """Prioritise overdue cards and randomise ties."""

        random.shuffle(group)

        group.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        return [
            card_id
            for _, card_id in group
        ]

    random.shuffle(unseen)

    return (
        ordered(due),
        unseen,
        ordered(upcoming),
    )


def run_review(db, cards, messages):
    """Automatically select cards for spaced review."""

    maximum = min(MAX_QUIZ_SIZE, len(cards))
    default = min(DEFAULT_REVIEW_SIZE, maximum)

    due, unseen, upcoming = review_groups(
        cards,
        review_days(db),
        date.today(),
    )

    while True:
        print(
            messages["quiz_review"].format(
                due=len(due),
                unseen=len(unseen),
                high=maximum,
                default=default,
            )
        )

        count = ask_number(
            messages,
            1,
            maximum,
            default,
        )

        if count is None:
            return None

        # Reserve about 20% for unseen cards.
        new_count = min(
            len(unseen),
            round(count / 5),
        )

        # Fill shortages before using upcoming cards.
        ids = (
            unseen[:new_count]
            + due
            + unseen[new_count:]
            + upcoming
        )[:count]

        random.shuffle(ids)

        quiz_id = run_quiz(
            messages,
            db,
            ids,
            preview=False,
        )

        if quiz_id is not None:
            return quiz_id