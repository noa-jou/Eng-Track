import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from ..quiz.quiz import record_answer, start_quiz, overall_performance, unanswered_cards, missed_cards


SCHEMA = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA)

    def card(self, spelling, hint="A quiz clue", level=2):
        return self.db.execute(
            "INSERT INTO cards (spelling, pre_quiz_hint, level) VALUES (?, ?, ?)",
            (spelling, hint, level),
        ).lastrowid

    def link(self, card_id, spelling):
        self.db.execute(
            "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
            (card_id, spelling),
        )

    def related(self, card_id):
        return self.db.execute(
            """
            SELECT spelling, related_card_id
            FROM card_related_words
            WHERE card_id = ?
            ORDER BY spelling
            """,
            (card_id,),
        ).fetchall()

    def test_study_lifecycle(self):
        study = self.card("study")
        self.link(study, "studying")

        self.assertEqual(self.related(study), [("studying", None)])
        self.assertEqual(
            self.db.execute("SELECT spelling FROM cards").fetchall(),
            [("study",)],
        )

        studying = self.card("studying")
        self.assertEqual(self.related(study), [("studying", studying)])
        self.assertEqual(self.related(studying), [("study", study)])

        self.db.execute("DELETE FROM cards WHERE id = ?", (studying,))
        self.assertEqual(self.related(study), [("studying", None)])
        self.assertEqual(
            self.db.execute("SELECT spelling FROM cards").fetchall(),
            [("study",)],
        )

    def test_multiple_matches_and_deleting_from_either_end(self):
        first = self.card("study")
        second = self.card("student")
        for source in (first, second):
            self.link(source, "studying")

        target = self.card("studying")
        third = self.card("learn")
        self.link(target, "Learn")

        self.assertEqual(
            self.related(target),
            [("learn", third), ("student", second), ("study", first)],
        )

        self.db.execute("DELETE FROM cards WHERE id = ?", (target,))
        for survivor in (first, second, third):
            self.assertEqual(self.related(survivor), [("studying", None)])

    def test_edit_card_and_optional_hint(self):
        study = self.card("study")
        read = """
            SELECT pre_quiz_hint, post_answer_hint, level
            FROM cards WHERE id = ?
        """
        self.assertEqual(
            self.db.execute(read, (study,)).fetchone(),
            ("A quiz clue", None, 2),
        )

        self.db.execute(
            """
            UPDATE cards
            SET pre_quiz_hint = ?, post_answer_hint = ?, level = 3
            WHERE id = ?
            """,
            ("To learn", "Verb", study),
        )
        self.assertEqual(
            self.db.execute(read, (study,)).fetchone(),
            ("To learn", "Verb", 3),
        )

        self.db.execute("UPDATE cards SET post_answer_hint = NULL WHERE id = ?", (study,))
        self.assertIsNone(self.db.execute(read, (study,)).fetchone()[1])

    def test_invalid_cards_and_links(self):
        study = self.card("study")
        learn = self.card("learn")
        self.link(study, "learn")
        self.link(study, "studying")

        for args in (("Study",), ("  ",), ("read", " "), ("read", "clue", 4)):
            with self.subTest(args=args), self.assertRaises(sqlite3.IntegrityError):
                self.card(*args)

        for source, spelling in (
            (study, "Study"),      # Self-link
            (learn, "study"),      # Existing link in reverse
            (study, "Studying"),   # Duplicate text reference
        ):
            with self.subTest(spelling=spelling), self.assertRaises(sqlite3.IntegrityError):
                self.link(source, spelling)

        insert = """
            INSERT INTO related_words (card_id, related_card_id, related_spelling)
            VALUES (?, ?, ?)
        """
        for row in (
            (study, None, None),     # Missing target
            (study, learn, "learn"), # Two targets supplied
            (study, 999, None),      # Unknown card ID
        ):
            with self.subTest(row=row), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(insert, row)

    def test_edit_unlink_and_rename(self):
        study = self.card("study")
        other = self.card("studing")
        self.link(study, "studing")
        self.link(study, "studying")

        # Correcting the typo brings two references together into one link.
        self.db.execute("UPDATE cards SET spelling = 'studying' WHERE id = ?", (other,))
        self.assertEqual(self.related(study), [("studying", other)])

        # Edit a relation by removing it and entering its replacement together.
        with self.db:
            self.db.execute(
                "DELETE FROM related_words WHERE card_id = ? AND related_card_id = ?",
                (study, other),
            )
            self.link(study, "studied")

        self.assertEqual(self.related(other), [])
        self.assertEqual(self.related(study), [("studied", None)])

    def test_failed_creation_rolls_back_and_can_be_retried(self):
        study = self.card("study")
        self.link(study, "studying")
        self.db.commit()

        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                self.card("studying")
                self.card("STUDYING")  # Force a failure before commit.

        self.assertEqual(self.related(study), [("studying", None)])

        target = self.card("studying")
        self.assertEqual(self.related(study), [("studying", target)])

    def test_reopen_populated_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.sqlite"

            with closing(sqlite3.connect(path)) as db:
                self.db.backup(db)
                with db:
                    db.execute("""
                        INSERT INTO cards (id, spelling, pre_quiz_hint, level)
                        VALUES (1, 'study', 'To learn', 1)
                    """)
                    db.execute("""
                        INSERT INTO related_words (card_id, related_spelling)
                        VALUES (1, 'studying')
                    """)
                before = db.execute("SELECT * FROM cards").fetchall()

            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT * FROM cards").fetchall(), before)
                self.assertEqual(
                    db.execute("SELECT * FROM card_related_words").fetchall(),
                    [(1, None, "studying")],
                )

    def start_test_quiz(self, card_ids, source_quiz_id=None):
        return start_quiz(self.db, card_ids, source_quiz_id)

    def test_old_quiz_survives_rename_delete_and_recreation(self):
        study_id = self.card("study")
        self.link(study_id, "studying")
        form_id = self.card("studying")
        quiz_id = self.start_test_quiz([form_id])
        self.db.execute(
            "UPDATE quiz_items SET result = 1 WHERE quiz_id = ?", (quiz_id,)
        )

        # The quiz should remember the spelling used on the day of the quiz.
        self.db.execute(
            "UPDATE cards SET spelling = 'studied' WHERE id = ?", (form_id,)
        )
        history = """
            SELECT spelling_at_start, card_id, result
            FROM quiz_items WHERE quiz_id = ?
        """
        self.assertEqual(
            self.db.execute(history, (quiz_id,)).fetchall(),
            [("studying", form_id, 1)],
        )

        # Deleting the card leaves its latest spelling on the study card.
        self.db.execute("DELETE FROM cards WHERE id = ?", (form_id,))
        self.assertEqual(self.related(study_id), [("studied", None)])

        # Recreating it restores the reminder link. The old quiz stays historical.
        new_id = self.card("studied")
        self.assertEqual(self.related(study_id), [("studied", new_id)])
        self.assertEqual(
            self.db.execute(history, (quiz_id,)).fetchall(),
            [("studying", None, 1)],
        )

    def test_remaining_words_get_an_independent_quiz(self):
        study_id = self.card("study")
        learn_id = self.card("learn")
        first_id = self.start_test_quiz([study_id, learn_id])

        stats = """
            SELECT COUNT(*), COUNT(result), AVG(result)
            FROM quiz_items WHERE quiz_id = ?
        """
        self.assertEqual(
            self.db.execute(stats, (first_id,)).fetchone(),
            (2, 0, None),
        )

        # Answer "study" incorrectly and leave "learn" unanswered.
        mark = "UPDATE quiz_items SET result = ? WHERE quiz_id = ? AND card_id = ?"
        self.db.execute(mark, (0, first_id, study_id))

        remaining = self.db.execute("""
            SELECT card_id FROM quiz_items
            WHERE quiz_id = ? AND result IS NULL AND card_id IS NOT NULL
        """, (first_id,)).fetchall()
        self.assertEqual(remaining, [(learn_id,)])

        # Answer "learn" correctly in a new quiz.
        retry_id = self.start_test_quiz([row[0] for row in remaining], first_id)
        self.assertNotEqual(first_id, retry_id)
        self.db.execute(mark, (1, retry_id, learn_id))

        self.assertEqual(
            self.db.execute(stats, (first_id,)).fetchone(),
            (2, 1, 0.0),
        )
        self.assertEqual(
            self.db.execute(stats, (retry_id,)).fetchone(),
            (1, 1, 1.0),
        )

    def test_duplicate_word_rolls_back_quiz_creation(self):
        study_id = self.card("study")
        original_id = self.start_test_quiz([study_id])

        # The second copy fails after the new quiz and its first item were inserted.
        with self.assertRaises(sqlite3.IntegrityError):
            self.start_test_quiz([study_id, study_id], original_id)

        self.assertEqual(
            self.db.execute("SELECT id FROM quizzes").fetchall(),
            [(original_id,)],
        )
        self.assertEqual(
            self.db.execute("SELECT quiz_id, card_id FROM quiz_items").fetchall(),
            [(original_id, study_id)],
        )

    def test_deleted_card_prevents_partial_quiz(self):
        study_id = self.card("study")
        learn_id = self.card("learn")
        self.db.execute("DELETE FROM cards WHERE id = ?", (learn_id,))
        self.db.commit()

        with self.assertRaisesRegex(ValueError, "no longer exists"):
            start_quiz(self.db, [study_id, learn_id])

        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM quizzes").fetchone(), (0,))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM quiz_items").fetchone(), (0,))
        self.assertEqual(self.db.execute("SELECT spelling FROM cards").fetchall(), [("study",)])

    def test_each_answer_is_saved_once(self):
        study = self.card("study")
        studying = self.card("studying")
        quiz_id = start_quiz(self.db, [study, studying])

        record_answer(self.db, quiz_id, "studying", correct=False)

        with self.assertRaises(ValueError):
            record_answer(self.db, quiz_id, "studying", correct=True)

        results = dict(self.db.execute(
            "SELECT spelling_at_start, result FROM quiz_items WHERE quiz_id = ?",
            (quiz_id,),
        ))
        self.assertEqual(results, {"study": None, "studying": 0})

        record_answer(self.db, quiz_id, "study", correct=True)
        totals = self.db.execute(
            "SELECT COUNT(result), SUM(result) FROM quiz_items WHERE quiz_id = ?",
            (quiz_id,),
        ).fetchone()
        self.assertEqual(totals, (2, 1))
        
    def test_overall_performance_across_quizzes(self):
        study = self.card("study")
        confident = self.card("confident")

        first = start_quiz(self.db, [study, confident])
        self.assertEqual(overall_performance(self.db), (0, 0))

        record_answer(self.db, first, "study", correct=True)
        # "confident" stays unanswered in the first quiz.

        second = start_quiz(self.db, [study, confident])
        record_answer(self.db, second, "study", correct=False)
        record_answer(self.db, second, "confident", correct=True)

        self.assertEqual(overall_performance(self.db), (3, 2))
        
    def test_unanswered_preview_uses_only_surviving_cards(self):
        study = self.card("study")
        studying = self.card("studying")
        confident = self.card("confident")
        original = start_quiz(self.db, [study, studying, confident])

        record_answer(self.db, original, "study", correct=False)
        with self.db:
            self.db.execute("DELETE FROM cards WHERE id = ?", (studying,))

        self.assertEqual(unanswered_cards(self.db, original), [
            (confident, "confident"),
        ])

    def test_missed_cards_are_available_before_quiz_is_complete(self):
        study = self.card("study")
        studying = self.card("studying")
        confident = self.card("confident")
        quiz_id = start_quiz(self.db, [study, studying, confident])

        record_answer(self.db, quiz_id, "study", correct=False)
        self.assertEqual(missed_cards(self.db, quiz_id), [(study, "study")])

        record_answer(self.db, quiz_id, "confident", correct=True)
        self.assertEqual(missed_cards(self.db, quiz_id), [(study, "study")])
        
        with self.db:
            self.db.execute("DELETE FROM cards WHERE id = ?", (studying,))
        self.assertEqual(missed_cards(self.db, quiz_id), [(study, "study")])
        
        with self.db:
            self.db.execute("DELETE FROM cards WHERE id = ?", (study,))
        self.assertEqual(missed_cards(self.db, quiz_id), [])
        
        
import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from data.transfer import export_cards, import_cards
from data.open import open_database
from unittest.mock import patch

from setting.settings import load_messages
from card.add.api_translation.txt_review import inspect_word_list, review_word_list


class CardTransferTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.export_path = self.folder / "cards.json"

        self.db = open_database(":memory:")
        self.addCleanup(self.db.close)

    def card(self, spelling, clue, level=1, note=None):
        with self.db:
            return self.db.execute(
                """
                INSERT INTO cards (spelling, pre_quiz_hint, post_answer_hint, level)
                VALUES (?, ?, ?, ?)
                """,
                (spelling, clue, note, level),
            ).lastrowid

    def link(self, card_id, spelling):
        with self.db:
            self.db.execute(
                "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
                (card_id, spelling),
            )

    def related(self, db, spelling):
        return db.execute(
            """
            SELECT r.spelling, r.related_card_id
            FROM card_related_words AS r
            JOIN cards AS c ON c.id = r.card_id
            WHERE c.spelling = ?
            ORDER BY r.spelling
            """,
            (spelling,),
        ).fetchall()

    def test_deleted_related_card_survives_transfer_as_a_spelling(self):
        study = self.card("study", "學習", level=2, note="I study English.")
        self.link(study, "studying")
        studying = self.card("studying", "學習+ing")

        with self.db:
            self.db.execute("DELETE FROM cards WHERE id = ?", (studying,))

        self.assertEqual(export_cards(self.db, self.export_path), 1)

        with closing(open_database(":memory:")) as target:
            self.assertEqual(import_cards(target, self.export_path), 1)
            self.assertEqual(self.related(target, "study"), [("studying", None)])

            row = target.execute(
                "SELECT pre_quiz_hint, post_answer_hint, level FROM cards"
            ).fetchone()
            self.assertEqual(row, ("學習", "I study English.", 2))

            # Creating the missing card later should reconnect both ends.
            with target:
                new_id = target.execute(
                    """
                    INSERT INTO cards (spelling, pre_quiz_hint, level)
                    VALUES ('studying', '正在學習', 1)
                    """
                ).lastrowid
            study_id = target.execute(
                "SELECT id FROM cards WHERE spelling = 'study'"
            ).fetchone()[0]

            self.assertEqual(self.related(target, "study"), [("studying", new_id)])
            self.assertEqual(self.related(target, "studying"), [("study", study_id)])

    def test_import_merges_links_and_keeps_my_existing_hint(self):
        confident = self.card("confident", "有自信的")
        self.card("confidence", "自信")
        self.link(confident, "confidence")
        export_cards(self.db, self.export_path)

        with closing(open_database(":memory:")) as target:
            with target:
                local_id = target.execute(
                    """
                    INSERT INTO cards (spelling, pre_quiz_hint, level)
                    VALUES ('confident', 'My own adjective clue', 3)
                    """
                ).lastrowid
                target.execute(
                    "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
                    (local_id, "certain"),
                )

            self.assertEqual(import_cards(target, self.export_path), 1)
            self.assertEqual(import_cards(target, self.export_path), 0)

            row = target.execute(
                "SELECT pre_quiz_hint, level FROM cards WHERE id = ?", (local_id,)
            ).fetchone()
            self.assertEqual(row, ("My own adjective clue", 3))

            confidence_id = target.execute(
                "SELECT id FROM cards WHERE spelling = 'confidence'"
            ).fetchone()[0]
            self.assertEqual(
                self.related(target, "confident"),
                [("certain", None), ("confidence", confidence_id)],
            )
            self.assertEqual(
                self.related(target, "confidence"), [("confident", local_id)]
            )

    def test_invalid_second_card_rolls_back_the_whole_import(self):
        self.card("banana", "香蕉")
        self.card("study", "學習")
        export_cards(self.db, self.export_path)

        data = json.loads(self.export_path.read_text(encoding="utf-8"))
        data["cards"][1]["level"] = 99
        self.export_path.write_text(json.dumps(data), encoding="utf-8")

        with closing(open_database(":memory:")) as target:
            with target:
                target.execute(
                    """
                    INSERT INTO cards (spelling, pre_quiz_hint, level)
                    VALUES ('apple', '蘋果', 1)
                    """
                )

            with self.assertRaises(ValueError):
                import_cards(target, self.export_path)

            self.assertEqual(
                target.execute("SELECT spelling FROM cards").fetchall(),
                [("apple",)],
            )

    def test_txt_reports_all_duplicate_lines_and_blocks_the_batch(self):
        path = self.folder / "words.txt"
        path.write_text(
            "study\nSTUDY\nBANANA\nsTuDy\nbanana\ndon't\nThank you\n",
            encoding="utf-8-sig",
        )

        report = inspect_word_list(path, self.db)

        self.assertEqual(
            [[entry.line for entry in group] for group in report.repeated],
            [[1, 2, 4], [3, 5]],
        )
        self.assertEqual([e.line for e in report.punctuation], [6])
        self.assertEqual([e.line for e in report.spaces], [7])

        with patch("builtins.print"), patch("builtins.input") as prompt:
            self.assertEqual(review_word_list(report, load_messages("en")), [])
            prompt.assert_not_called()

    def test_txt_warnings_require_confirmation_and_preserve_the_text(self):
        self.card("study", "學習")
        path = self.folder / "words.txt"
        path.write_text("STUDY\n\nl’été\nThank you\n", encoding="utf-8")

        report = inspect_word_list(path, self.db)
        messages = load_messages("en")

        self.assertFalse(report.has_errors)
        self.assertEqual([e.line for e in report.existing], [1])

        with patch("builtins.print"), patch("builtins.input", return_value=""):
            self.assertEqual(review_word_list(report, messages), [])

        with patch("builtins.print"), patch("builtins.input", return_value="y"):
            approved = review_word_list(report, messages)

        self.assertEqual(
            [(e.line, e.text) for e in approved],
            [(3, "l’été"), (4, "Thank you")],
        )

    def test_txt_checks_length_including_spaces_and_reports_tabs(self):
        path = self.folder / "words.txt"
        path.write_text(
            "甲" * 20 + "\n"              # Exactly 20: accepted.
            + "乙" * 10 + " " + "丙" * 10 + "\n"  # 21: blocked.
            + "word\tmeaning\n",
            encoding="utf-8",
        )

        report = inspect_word_list(path, self.db)

        self.assertEqual([e.line for e in report.candidates], [1])
        self.assertEqual([e.line for e in report.too_long], [2])
        self.assertEqual([e.line for e in report.controls], [3])     

if __name__ == "__main__":
    unittest.main(verbosity=2)