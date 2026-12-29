from contextlib import closing, redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from card.add.helpers.card_form import ask_hint
from card.edit.menu import show_card
from data.helpers.create_card import create_card
from data.helpers.manage_cards import get_card_details
from data.helpers.open_db import open_database
from data.helpers.card_validation import card_error
from set.helpers.app_limits import PAGE_SIZE
from set.helpers.search_pagination import pick_item, render_card
from set.helpers.ui_language import load_messages


class CardTests(TestCase):
    def setUp(self):
        self.m = load_messages("zh-TW")
        self.enterContext(redirect_stdout(StringIO()))

    def test_card_characters(self):
        for word in (True, False):
            for char in ('"', "/", "\\", "\t", "\n", "\x00"):
                with self.subTest(word=word, char=char):
                    self.assertIsNotNone(card_error("a" + char, word=word))
            self.assertIsNone(card_error("don't C++ 「字」“好”", word=word))

    def test_word_length(self):
        self.assertIsNone(card_error("字" * 50, word=True))
        self.assertEqual(card_error("字" * 51, word=True), "common_too_long")
        self.assertIsNone(card_error("字" * 1000))

    def test_append_to_translation(self):
        with patch("builtins.input", side_effect=["+語言"]):
            self.assertEqual(ask_hint("", self.m, "C++"), '"C++語言"')

    def test_invalid_translation_needs_replacement(self):
        with patch("builtins.input", side_effect=["", '"bad"', "替代"]):
            self.assertEqual(ask_hint("", self.m, '"test"'), "替代")

    def test_enter_advances_then_returns(self):
        rows = [(i, str(i), "hint") for i in range(PAGE_SIZE + 1)]
        with patch("builtins.input", side_effect=["", ""]):
            result = pick_item(rows, self.m, render_card, title="Cards")
        self.assertEqual(result, (2, None))

    def test_edit_one_part(self):
        db = self.enterContext(closing(open_database(":memory:")))
        card = create_card(db, "cpp", '"C++" + 語言', 1, "A + B")
        keys = ["2", "2", "程式語言", "3", "1", "1", "A+", ""]
        with patch("builtins.input", side_effect=keys):
            show_card(db, card, self.m)
        saved = get_card_details(db, card)
        self.assertEqual(saved["clue"], '"C++" + 程式語言')
        self.assertEqual(saved["note"], '"A+" + B')
