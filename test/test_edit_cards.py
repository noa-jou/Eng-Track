import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from card.edit.menu import show_results
from data.open import open_database
from setting.settings import load_messages


class EditCardTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)

        self.db = open_database(Path(folder.name) / "edit-test.sqlite")
        self.addCleanup(self.db.close)
        self.messages = load_messages("zh-TW")

    def add_card(self, spelling):
        # A fixed timestamp makes the order predictable: newest ID first.
        with self.db:
            cursor = self.db.execute(
                """
                INSERT INTO cards (spelling, pre_quiz_hint, level, created_at)
                VALUES (?, ?, 1, '2026-12-04 12:00:00')
                """,
                (spelling, f"hint for {spelling}"),
            )
        return cursor.lastrowid

    def add_numbered_cards(self, count):
        for number in range(1, count + 1):
            self.add_card(f"word{number:02}")

    def run_screen(self, *answers, query=""):
        """Capture what the user sees immediately before each answer."""
        remaining = iter(answers)
        screens = []
        output = io.StringIO()

        def answer_prompt(prompt):
            screens.append(output.getvalue() + prompt)
            output.seek(0)
            output.truncate(0)
            try:
                return next(remaining)
            except StopIteration:
                self.fail(f"程式多問了一次，最後的提示是 {prompt!r}")

        with redirect_stdout(output), patch("builtins.input", answer_prompt):
            show_results(self.db, query, self.messages)

        self.assertEqual(list(remaining), [], "程式提早返回，還有輸入未使用")
        return screens, output.getvalue()

    def assert_page(self, screen, count, page, pages):
        title = self.messages["edit_results"].format(
            count=count, page=page, pages=pages
        )
        self.assertIn(title, screen)

    def test_nine_cards_fit_on_one_page(self):
        self.add_numbered_cards(9)
        screens, _ = self.run_screen("0")

        self.assert_page(screens[0], 9, 1, 1)
        self.assertIn("9. word01 —", screens[0])
        self.assertNotIn(self.messages["edit_next"], screens[0])
        self.assertNotIn(self.messages["edit_previous"], screens[0])

    def test_pagination_and_selection_on_second_page(self):
        self.add_numbered_cards(11)
        screens, _ = self.run_screen("n", "1", "0", "u", "0")

        self.assert_page(screens[0], 11, 1, 2)
        self.assertIn("1. word11 —", screens[0])
        self.assertIn("9. word03 —", screens[0])
        self.assertNotIn("word02", screens[0])

        self.assert_page(screens[1], 11, 2, 2)
        self.assertIn("1. word02 —", screens[1])
        self.assertIn("2. word01 —", screens[1])
        self.assertIn(self.messages["edit_previous"], screens[1])
        self.assertNotIn(self.messages["edit_next"], screens[1])

        # Choosing 1 on page two must open word02, not word11.
        self.assertIn(f"{self.messages['home_edit']} · word02", screens[2])
        self.assert_page(screens[3], 11, 2, 2)
        self.assert_page(screens[4], 11, 1, 2)

    def test_invalid_page_commands_and_numbers(self):
        self.add_numbered_cards(10)
        screens, _ = self.run_screen("U", "N", "N", "2", "0")

        # U on the first page, N on the last page, and a missing item.
        for index, page in [(1, 1), (3, 2), (4, 2)]:
            with self.subTest(index=index):
                self.assertIn(self.messages["menu_invalid"], screens[index])
                self.assert_page(screens[index], 10, page, 2)

    def test_delete_requires_confirmation(self):
        card_id = self.add_card("hello")

        for answer in ("", "n"):
            with self.subTest(answer=answer):
                screens, _ = self.run_screen("1", "D", answer, "0", "0")
                self.assertIn(
                    self.messages["edit_delete_confirm"].format(word="hello"),
                    screens[2],
                )
                self.assertIn(f"{self.messages['home_edit']} · hello", screens[3])
                row = self.db.execute(
                    "SELECT spelling FROM cards WHERE id = ?", (card_id,)
                ).fetchone()
                self.assertEqual(row[0], "hello")

    def test_delete_last_item_on_second_page(self):
        self.add_numbered_cards(10)
        screens, _ = self.run_screen("N", "1", "D", "y", "0")

        # word01 was the only result on page two.
        self.assertIn(self.messages["edit_deleted"], screens[4])
        self.assert_page(screens[4], 9, 1, 1)
        self.assertNotIn(self.messages["edit_next"], screens[4])
        self.assertNotIn("word01", screens[4])

        words = {
            row[0] for row in self.db.execute("SELECT spelling FROM cards")
        }
        self.assertEqual(words, {f"word{n:02}" for n in range(2, 11)})

    def test_delete_preserves_related_spelling_and_quiz_history(self):
        study_id = self.add_card("study")
        studying_id = self.add_card("studying")

        with self.db:
            self.db.execute(
                "INSERT INTO related_words (card_id, related_card_id) VALUES (?, ?)",
                (study_id, studying_id),
            )
            quiz_id = self.db.execute("INSERT INTO quizzes DEFAULT VALUES").lastrowid
            self.db.execute(
                """
                INSERT INTO quiz_items
                    (quiz_id, card_id, spelling_at_start, result)
                VALUES (?, ?, 'studying', 1)
                """,
                (quiz_id, studying_id),
            )

        # An exact spelling match appears first, ahead of related matches.
        self.run_screen("1", "D", "y", "0", query="studying")

        self.assertIsNone(self.db.execute(
            "SELECT id FROM cards WHERE id = ?", (studying_id,)
        ).fetchone())

        related = self.db.execute(
            """
            SELECT spelling, related_card_id
            FROM card_related_words WHERE card_id = ?
            """,
            (study_id,),
        ).fetchall()
        self.assertEqual([tuple(row) for row in related], [("studying", None)])

        history = self.db.execute(
            """
            SELECT spelling_at_start, result, card_id
            FROM quiz_items WHERE quiz_id = ?
            """,
            (quiz_id,),
        ).fetchone()
        self.assertEqual(tuple(history), ("studying", 1, None))

    def test_delete_only_card_returns_from_empty_results(self):
        self.add_card("hello")
        _, final_output = self.run_screen("1", "D", "y")

        self.assertIn(self.messages["edit_deleted"], final_output)
        self.assertIn(self.messages["edit_no_results"], final_output)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM cards").fetchone()[0], 0
        )


if __name__ == "__main__":
    unittest.main()