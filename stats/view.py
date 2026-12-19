from contextlib import closing

from data.helpers.open_db import DB_PATH, open_database
from data.helpers.statistics import get_statistics


def show_quiz_stats(stats, messages):
    print(messages["stats_quiz_counts"].format(
        total=stats.total,
        completed=stats.completed,
        unfinished=stats.unfinished,
    ))
    print(messages["stats_answered"].format(count=stats.answered))

    accuracy = stats.accuracy
    if accuracy is None:
        print(messages["stats_no_answers"])
    else:
        percent = f"{accuracy:.1f}".removesuffix(".0")
        print(messages["stats_correct"].format(
            correct=stats.correct,
            answered=stats.answered,
            percent=percent,
        ))


def open_statistics_menu(messages):
    with closing(open_database(DB_PATH)) as db:
        stats = get_statistics(db)

    print("\n--")
    print(messages["home_statistics"])

    print()
    print(messages["stats_overall"])
    print(messages["stats_cards"].format(count=stats.cards))
    show_quiz_stats(stats.overall, messages)

    print()
    print(messages["stats_today"])
    print(messages["stats_cards_added"].format(count=stats.cards_added_today))
    show_quiz_stats(stats.today, messages)

    print()
    while input(messages["stats_back_prompt"]).strip() not in ("", "0"):
        print("\n" + messages["stats_back_invalid"])