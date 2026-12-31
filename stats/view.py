from contextlib import closing

from data.helpers.open_db import open_database
from data.helpers.app_statistics import get_statistics
from set.helpers.app_prompts import ask_choice

def show_quiz_stats(stats, messages):
    print(messages["statistics_total"].format(total=stats.total))

    if not stats.total:
        return

    print(messages["statistics_quiz_counts"].format(
        completed=stats.completed,
        unfinished=stats.unfinished,
    ))
    print(messages["statistics_answered"].format(count=stats.answered))

    accuracy = stats.accuracy
    if accuracy is None:
        print(messages["statistics_no_answers"])
    else:
        percent = f"{accuracy:.1f}".removesuffix(".0")
        print(messages["statistics_correct"].format(
            correct=stats.correct,
            answered=stats.answered,
            percent=percent,
        ))


def open_statistics_menu(messages):
    with closing(open_database()) as db:
        stats = get_statistics(db)

    print("\n--")
    print(messages["menus_home_statistics"])

    print()
    print(messages["statistics_overall"])
    print(messages["common_cards"].format(count=stats.cards))
    show_quiz_stats(stats.overall, messages)

    print()
    print(messages["statistics_today"])
    print(messages["common_cards_added"].format(count=stats.cards_added_today))
    show_quiz_stats(stats.today, messages)

    print()

    ask_choice(
        messages["statistics_back_prompt"],
        ("0", ""),
        messages,
    )