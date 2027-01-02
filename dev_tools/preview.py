"""Preview Eng-Track screens in main menu order."""

import argparse
import sys

from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from card.add import manual_entry
from card.add.api_entry import batch, single
from card.add.helpers.google_api import Translator
from card.add.helpers.batch.report import Entry, WordListReport
from card.add.helpers.batch.txt import classify
from card.add.helpers import card_form
from card.edit import menu as edit

from data.helpers.create_card import create_card
from data.helpers.open_db import open_database
from data.helpers.quiz_history import start_quiz, record_answer
from data.helpers.quiz_selection import quiz_candidates

from quiz import retry
from quiz.helpers import session
from quiz.new import manual, priority, review

from set import card_transfer_menu, menus
from set.helpers.app_prompts import read_text
from set.helpers import app_env, google_display, ui_language

from stats import view


LIMIT = app_env.DEFAULT_MONTHLY_WORD_LIMIT


# Keep previous preview commands available.
ALIASES = {
    "key": "set-api-key-error",
    "limit": "set-limit-reached",
    "batch": "api-batch",
    "cards": "edit-search",
    "empty": "edit-empty",
    "quiz": "quiz-manual",
    "wrong": "quiz-wrong",
    "partial": "quiz-partial",
    "retry": "retry-search",
    "statistic": "statistics",
}


def screens(db=None):
    """Group each screen and its simulated keystrokes by menu."""

    def quiz(run):
        return lambda m: run(db, quiz_candidates(db), m)

    return {

        # 1. Settings
        "settings": {
            "set-ui-lang": (
                menus.choose_ui_language,
            ),
            "set-guide": (
                menus.open_api_guide,
            ),
            "set-api-key": (
                menus.google_api_key,
            ),
            "set-translate-lang": (
                menus.google_translate_direction,
            ),
            "set-limit": (
                menus.set_monthly_limit,
            ),
            "set-data": (
                card_transfer_menu.open_transfer_menu,
            ),
            "set-api-key-error": (
                lambda m: print(m["settings_key_invalid"]),
            ),
            "set-limit-reached": (
                lambda m: google_display.show_limit_notice(
                    m["settings_limit_reached"].format(
                        limit=LIMIT
                    )
                ),
            ),
        },

        # 2. Create flashcards
        "add": {
            "manual": (
                manual_entry.enter_card,
                "apple", "蘋果", "", "1", "apples",
            ),
            "api-single": (
                single.enter_single,
                "apple", "Y",
            ),
            "api-batch": (
                batch.enter_batch,
            ),
        },

        # 3. Edit flashcards
        "edit": {
            "edit-search": (
                edit.open_edit_menu, "",
            ),
            "edit-card": (
                lambda m: edit.show_card(db, 1, m),
            ),
            "edit-empty": (
                edit.open_edit_menu, "",
            ),
        },

        # 4. Spelling quiz
        "quiz": {
            "quiz-manual": (
                quiz(manual.run_manual),
                "", "N", "1", "Y",
            ),
            "quiz-review": (
                quiz(review.run_review),
            ),
            "quiz-priority": (
                quiz(priority.run_priority),
                "5", "2", "1", "N", "L",
            ),
            "quiz-wrong": (
                lambda m: session.show_results(
                    [("apple", 0, 1), ("pear", 0, 2)], m,
                    "20261226-01",
                ),
            ),
            "quiz-partial": (
                lambda m: session.show_results(
                    [("apple", 0, 1), ("pear", None, 2)], m,
                    "20261228-02",
                ),
            ),
        },

        # 5. Retry a quiz
        "retry": {
            "retry-search": (
                retry.open_retry_menu, "",
            ),
            "retry-review": (
                retry.open_retry_menu, "", "1", "Y",
            ),
        },

        # 6. Statistics
        "statistics": {
            "statistics": (
                view.open_statistics_menu,
            ),
        },
    }


def sample_data(db):
    """Create 100 flashcards and 12 quizzes in memory."""

    ids = [
        create_card(
            db,
            f"word{i}",
            f"clue{i}",
            i % 3 + 1,
        )
        for i in range(100)
    ]

    for i in range(12):

        quiz_id, _ = start_quiz(db, ids[:3])

        record_answer(
            db, quiz_id, ids[0], correct=True
        )

        record_answer(
            db, quiz_id, ids[1], correct=False
        )

        # Leave half of the quizzes unfinished.
        if i % 2 == 0:
            record_answer(
                db, quiz_id, ids[2], correct=True
            )


def sample_report():
    """Create a sample TXT inspection report."""

    report = WordListReport(
        total=5,
        blank_lines=[1],
    )

    words = (
        "apple",
        "good luck",
        "123",
        "a\tb",
    )

    for number, word in enumerate(words, 2):
        classify(Entry(number, word), report)

    return report


def preview(name, m, db, action, *answers):
    """Stop at the first prompt without a scripted answer."""

    keys = iter(answers)

    def read(prompt):
        """Simulate user input."""

        key = next(keys, None)

        print(prompt + (key or ""))

        if key is None:
            raise EOFError

        return key

    # Prepare sample flashcards and quizzes.
    if name == "edit-card":

        create_card(
            db,
            "free",
            "自由的",
            1,
            "I am free.",
            related_words=["freedom"],
        )

    elif (
        name in ("edit-search", "statistics")
        or name.startswith(("quiz-", "retry-"))
    ):
        sample_data(db)

    # Prepare temporary translation settings.
    settings = {
        app_env.SOURCE: "en",
        app_env.TARGET: "zh-TW",
        app_env.LIMIT: str(LIMIT),
        app_env.API_KEY_SETTING: (
            "demo" if name.startswith("api-") else None
        ),
    }

    # Isolate previews from personal data and Google services.
    with (
        patch("builtins.input", read),
        patch("sqlite3.connect", side_effect=AssertionError("Use the preview database")),
        patch("set.helpers.api_key.getpass", read),
        patch("set.helpers.api_key.validate_api_key", return_value="settings_key_invalid"),

        patch.object(app_env, "read_setting", settings.get),
        patch.object(app_env, "save_setting"),

        patch.object(
            Translator,
            "translate_word",
            return_value="蘋果",
        ),

        patch.object(
            card_form,
            "check_card_exists",
            return_value=False,
        ),

        patch.object(
            card_form,
            "save_new_card",
            return_value=1,
        ),

        patch.object(
            batch,
            "read_txt",
            return_value=sample_report(),
        ),

        patch.object(card_transfer_menu, "open_database", return_value=db),
        patch.object(edit, "open_database", return_value=db),
        patch.object(retry, "open_database", return_value=db),
        patch.object(view, "open_database", return_value=db),
    ):

        try:
            action(m)

        except EOFError:
            pass


def main():
    """Open the preview menu or display one screen."""

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        "screen",
        nargs="?",
        default="menu",
        help="menu, list, all, a screen name or a number (e.g. 3.2)",
    )

    parser.add_argument(
        "lang",
        nargs="?",
        choices=("en", "zh"),
        default="zh",
    )

    args = parser.parse_args()

    m = ui_language.load_messages(
        "zh-TW" if args.lang == "zh" else "en"
    )

    # Build the numbered preview menu.
    codes = {}
    lines = []

    for n, (section, pages) in enumerate(
        screens().items(), 1
    ):

        lines.append(
            f"\n{n}. {m['menus_home_' + section]}"
        )

        for i, name in enumerate(pages, 1):

            code = f"{n}.{i}"

            codes[code] = name
            lines.append(f"   {code}  {name}")

    menu = "\n".join(lines)

    # Display the available screens.
    if args.screen in ("menu", "list"):
        print(menu)

    if args.screen == "list":
        return

    while True:

        key = args.screen

        # Interactive preview mode.
        if key == "menu":

            print(f"\n{m['common_back']}")

            key = read_text("preview.py [list/all] > ", m).lower()

            if key in ("", "0"):
                return

            if key == "list":
                print(menu)
                continue

        # Accept a screen number, name or previous alias.
        name = codes.get(
            key,
            ALIASES.get(key, key),
        )

        if name != "all" and name not in codes.values():

            if args.screen != "menu":
                parser.error(
                    "Unknown screen. Use 'list' to see the choices."
                )

            print(m["common_invalid_option"])
            continue

        targets = codes.values() if name == "all" else (name,)
        for target in targets:
            print(f"\n=== {target} ===")
            with closing(open_database(":memory:")) as db:
                for pages in screens(db).values():
                    if target in pages:
                        preview(target, m.copy(), db, *pages[target])
                        break

        if args.screen != "menu":
            return


if __name__ == "__main__":
    try:
        main()

    except (EOFError, KeyboardInterrupt):
        print()