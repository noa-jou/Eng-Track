import json
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from card.add.helpers.batch import txt
from card.add.helpers.card_form import CardCancelled, ask
from card.edit.menu import show_card
from data.helpers.create_card import create_card
from data.helpers.manage_cards import get_card_details
from data.helpers.open_db import open_database
from data.helpers.card_transfer import InvalidCard, export_cards, import_cards
from data.helpers.card_validation import card_error
from set.helpers.ui_language import load_messages


class WordTests(TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(open_database(":memory:")))
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.m = load_messages("zh-TW")
        self.enterContext(redirect_stdout(StringIO()))

    def test_words_and_clues(self):
        for value in ("C++", "C#", "2026 goals", "cafe\u0301", "ไทย", "日本語", "a b"):
            self.assertIsNone(card_error(value, word=True))
        for char in ("\u200b", "\ufeff", "\u00a0", "\u034f", "\u3000", "\u3164",
                     "\u2800", "\ufe0f", "\u202e", "🙂", "❤", "🇹🇼", "1️⃣", "👩‍💻"):
            self.assertEqual(card_error("a" + char, word=True), "common_word_symbols")
        self.assertIsNone(card_error("🙂"))

    def test_letters_and_commands(self):
        for word in ("+123", "!!!", "123", "0", "１２"):
            self.assertEqual(card_error(word, word=True), "common_no_letters")
        with patch("builtins.input", side_effect=["!!!", "0"]):
            with self.assertRaises(CardCancelled):
                ask("", self.m)
        with patch("builtins.input", side_effect=["+123", ""]):
            self.assertEqual(ask("", self.m), "")
        with self.assertRaises(ValueError):
            create_card(self.db, "apple", "123", 1, related_words=["!!!"])
        self.assertFalse(self.db.execute("SELECT * FROM cards").fetchall())

    def test_prompts_and_edit(self):
        with patch("builtins.input", side_effect=["a🙂", "+123", "study"]):
            self.assertEqual(ask("", self.m), "study")
        card = create_card(self.db, "study", "學習", 1)
        keys = ["1", "a\u200b", "123", "learn", "5", "a", "b🙂", "!!!", "study", "", ""]
        with patch("builtins.input", side_effect=keys):
            show_card(self.db, card, self.m)
        saved = get_card_details(self.db, card)
        self.assertEqual(saved["spelling"], "learn")
        self.assertEqual(saved["related"], ["study"])

    def test_txt(self):
        path = self.root / "list.txt"
        path.write_text("a\u200b\nb🙂\n\u00a0cat\n café \nC++\n+123\n", encoding="utf-8")
        with patch.object(txt, "open_database", return_value=open_database(":memory:")):
            report = txt.inspect_word_list(path)
        self.assertEqual([e.line for e in report.invalid], [1, 2, 3, 6])
        self.assertEqual([e.text for e in report.candidates], ["café", "C++"])

    def test_json_round_trip(self):
        path = self.root / "cards.json"
        create_card(self.db, "C++", "語言🙂", 2, related_words=["café"])
        export_cards(self.db, path)
        data = json.loads(path.read_text(encoding="utf-8"))
        card = data["cards"][0]
        data["cards"] += [dict(card, spelling="a\u200b"), dict(card, related_words=["x🙂"]),
                          dict(card, spelling="+123"), dict(card, related_words=["!!!"])]
        path.write_text(json.dumps(data), encoding="utf-8")
        with closing(open_database(":memory:")) as other:
            added, _, _, errors = import_cards(other, path)
            self.assertEqual(added, 1)
            self.assertEqual([e[2] for e in errors], ["spelling", "related_words[0]"] * 2)
            self.assertEqual(import_cards(other, path)[:3], (0, 0, 1))

    def test_export_never_writes_an_invalid_collection(self):
        with self.db:
            self.db.execute("INSERT INTO cards (spelling, pre_quiz_hint, level) VALUES ('a🙂','x',1)")
        path = self.root / "invalid.json"
        with self.assertRaises(InvalidCard):
            export_cards(self.db, path)
        self.assertFalse(path.exists())
