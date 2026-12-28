from contextlib import closing, redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from data.helpers.create_card import create_card
from data.helpers.open_db import open_database
from data.helpers.quiz_history import quiz_results
from data.helpers.quiz_selection import quiz_candidates
from quiz.manual import run_manual
from quiz.session import run_quiz, show_answer_groups
from set.helpers.ui_language import load_messages


class QuizTests(TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(open_database(":memory:")))
        self.out = self.enterContext(redirect_stdout(StringIO()))
        self.m = load_messages("zh-TW")
        self.ids = [create_card(self.db, w, "hint", 1) for w in ("café", "pear", "tea")]

    def test_spelling(self):
        keys = ["", "CAFE\u0301", "", "peer", "", "tea", ""]
        with patch("builtins.input", side_effect=keys):
            q = run_quiz(self.m, self.db, self.ids)
        results = dict(quiz_results(self.db, q))
        self.assertEqual(results, {"café": 1, "pear": 0, "tea": 1})

    def test_blank_is_wrong_but_stop_is_unanswered(self):
        with patch("builtins.input", side_effect=["", "", "", "0"]):
            q = run_quiz(self.m, self.db, self.ids)
        results = dict(quiz_results(self.db, q))
        self.assertEqual(results, {"café": 0, "pear": None, "tea": None})
        counts = [r["answered"] for r in quiz_candidates(self.db)]
        self.assertEqual(counts, [1, 0, 0])

    def test_bad_input_then_preview_and_cancel(self):
        bad = UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid")
        with patch("builtins.input", side_effect=[bad, "\udcff", "v", "0"]):
            q = run_quiz(self.m, self.db, self.ids, preview=False)
        self.assertIsNone(q)
        output = self.out.getvalue()
        self.assertEqual(output.count(self.m["common_input_error"]), 2)
        self.assertIn(self.m["quiz_preview_title"], output)
        self.assertIsNone(self.db.execute("SELECT id FROM quizzes").fetchone())

    def test_back_keeps_selected_cards(self):
        keys = ["pear", "1", "y", "0", "", "0", "tea", "1", "y", "", "0"]
        with patch("builtins.input", side_effect=keys):
            q = run_manual(self.db, quiz_candidates(self.db), self.m)
        self.assertEqual(dict(quiz_results(self.db, q)), {"pear": None, "tea": None})

    def test_results_in_both_languages(self):
        for lang in ("en", "zh-TW"):
            with self.subTest(lang=lang), redirect_stdout(StringIO()) as out:
                m = load_messages(lang)
                show_answer_groups([("apple", 1), ("pear", 0), ("tea", None)], m)
                self.assertEqual(out.getvalue().splitlines(), [
                    m["common_correct"].format(words="apple"),
                    m["common_incorrect"].format(words="pear"),
                    m["common_unanswered"].format(words="tea"),
                ])
