from contextlib import closing, redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from datetime import date
from data.helpers.find_quizzes import find_quizzes, get_quiz_items
from quiz.retry import review_quiz
from data.helpers.quiz_history import start_quiz, record_answer
from data.helpers.quiz_selection import review_days
from data.helpers.app_statistics import get_statistics
from data.helpers.create_card import create_card
from data.helpers.open_db import open_database
from data.helpers.quiz_selection import quiz_candidates
from quiz.new.manual import run_manual
from quiz.new.priority import run_priority
from quiz.helpers.session import run_quiz, show_answer_groups
from set.helpers.ui_language import load_messages


class QuizTests(TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(open_database(":memory:")))
        self.out = self.enterContext(redirect_stdout(StringIO()))
        self.m = load_messages("zh-TW")
        self.ids = [create_card(self.db, w, "hint", 1) for w in ("café", "pear", "tea")]

    def results(self, quiz_id):
        return {
            word: result
            for word, result, _ in get_quiz_items(self.db, quiz_id)
        }

    def test_fixed_codes(self):
        with patch("data.helpers.quiz_history.date") as clock:
            clock.today.return_value = date(2026, 12, 27)
            a, _ = start_quiz(self.db, self.ids)
            record_answer(self.db, a, self.ids[2], correct=True)
            clock.today.return_value = date(2026, 12, 28)
            start_quiz(self.db, self.ids)
            _, code = start_quiz(self.db, self.ids)
        self.assertEqual(code, "20261228-02")
        self.assertEqual(find_quizzes(self.db, "20261227-01")[0].quiz_id, a)
        self.assertEqual(list(review_days(self.db)), [(self.ids[2], "2026-12-27", 1)])
        self.assertEqual(get_statistics(self.db).overall.total, 3)

    def test_independent_retry(self):
        first, code = start_quiz(self.db, self.ids)
        record_answer(self.db, first, self.ids[2], correct=False)
        before = get_quiz_items(self.db, first)
        keys = ["Y", "4", "Y", "tea", ""]
        with patch("builtins.input", side_effect=keys):
            review_quiz(self.db, find_quizzes(self.db, code)[0], self.m)
        retry, original = find_quizzes(self.db)
        self.assertEqual(original.quiz_id, first)
        self.assertNotEqual(retry.quiz_code, code)
        self.assertEqual(get_quiz_items(self.db, first), before)
        self.assertEqual(get_quiz_items(self.db, retry.quiz_id), [("tea", 1, self.ids[2])])
        label = self.m["quiz_record"].format(code=retry.quiz_code)
        self.assertEqual(self.out.getvalue().count(label), 2)

    def test_daily_numbers(self):
        with patch("data.helpers.quiz_history.date") as clock:
            clock.today.return_value = date(2026, 1, 1)
            with self.assertRaises(ValueError):
                start_quiz(self.db, [999])
            for _ in range(100):
                start_quiz(self.db, self.ids)
        self.assertEqual(find_quizzes(self.db, "202601")[0].quiz_code, "20260101-100")
        self.assertEqual(len(find_quizzes(self.db, "20260101-10")), 1)

    def test_spelling(self):
        keys = ["Y", "CAFE\u0301", "", "peer", "", "tea", ""]
        with patch("builtins.input", side_effect=keys):
            q = run_quiz(self.m, self.db, self.ids)
        results = self.results(q)
        self.assertEqual(results, {"café": 1, "pear": 0, "tea": 1})

    def test_blank_is_wrong_but_stop_is_unanswered(self):
        with patch("builtins.input", side_effect=["Y", "", "", "0"]):
            q = run_quiz(self.m, self.db, self.ids)
        results = self.results(q)
        self.assertEqual(results, {"café": 0, "pear": None, "tea": None})
        counts = [r["answered"] for r in quiz_candidates(self.db)]
        self.assertEqual(counts, [1, 0, 0])

    def test_bad_input_then_preview_and_cancel(self):
        bad = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid")
        with patch("builtins.input", side_effect=[bad, "\udcff", "v", "0"]):
            q = run_quiz(self.m, self.db, self.ids, mode="review")
        self.assertIsNone(q)
        output = self.out.getvalue()
        self.assertEqual(output.count(self.m["common_input_error"]), 2)
        self.assertIn(self.m["quiz_preview_title"], output)
        self.assertIsNone(self.db.execute("SELECT id FROM quizzes").fetchone())

    def test_list_keeps_selected_cards(self):
        keys = ["pear", "1", "L", "", "tea", "1", "y", "Y", "0"]

        with patch("builtins.input", side_effect=keys):
            q = run_manual(self.db, quiz_candidates(self.db), self.m)

        self.assertEqual(
            self.results(q),
            {"pear": None, "tea": None},
        )

    def test_full_list_cannot_repeat_or_start_on_enter(self):
        keys = ["", "1", "", "", "1", "", "", "1", "", "L", "L", "", "0"]

        with patch("builtins.input", side_effect=keys):
            self.assertIsNone(
                run_manual(self.db, quiz_candidates(self.db), self.m)
            )

        title = self.m["quiz_pick_selected"].format(count=3)

        self.assertEqual(self.out.getvalue().count(title), 1)
        self.assertFalse(find_quizzes(self.db))

    def test_two_cards_offer_date_without_history(self):
        cards = quiz_candidates(self.db)[:2]

        with patch("builtins.input", side_effect=["1", "N", "y", "0"]):
            q = run_priority(self.db, cards, self.m)

        self.assertEqual(len(get_quiz_items(self.db, q)), 1)
        self.assertIn(self.m["quiz_date"], self.out.getvalue())
        self.assertNotIn(self.m["quiz_usage"], self.out.getvalue())
        self.assertNotIn(self.m["quiz_stock"], self.out.getvalue())

    def test_start_requires_y(self):
        for mode in ("manual", "priority", "review", "retry"):
            with self.subTest(mode=mode), patch(
                "builtins.input", side_effect=["", "0"]
            ):
                self.assertIsNone(
                    run_quiz(self.m, self.db, self.ids, mode=mode)
                )
                self.assertFalse(find_quizzes(self.db))

    def test_results_in_both_languages(self):
        for lang in ("en", "zh-TW"):
            with self.subTest(lang=lang), redirect_stdout(StringIO()) as out:
                m = load_messages(lang)
                show_answer_groups([("apple", 1, 1), ("pear", 0, 2), ("tea", None, 3)], m)
                self.assertEqual(out.getvalue().splitlines(), [
                    m["common_correct"].format(words="apple"),
                    m["common_incorrect"].format(words="pear"),
                    m["common_unanswered"].format(words="tea"),
                ])
