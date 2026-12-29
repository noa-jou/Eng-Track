import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from data.helpers.create_card import create_card
from data.helpers.manage_cards import get_card_details
from data.helpers.open_db import open_database
from data.helpers.card_transfer import export_cards, import_cards


class TransferTests(TestCase):
    def setUp(self):
        self.db = self.enterContext(closing(open_database(":memory:")))
        self.path = Path(self.enterContext(TemporaryDirectory())) / "cards.json"

    def test_merge_only_once(self):
        card = create_card(self.db, "study", "學習", 3, "I am studying.",
                           related_words=["learn"])
        with closing(open_database(":memory:")) as source:
            create_card(source, "study", "研究", 1, "I study English.",
                        related_words=["learn", "studied"])
            export_cards(source, self.path)

        self.assertEqual(import_cards(self.db, self.path), (0, 1, 0, []))
        self.assertEqual(import_cards(self.db, self.path), (0, 0, 1, []))
        saved = get_card_details(self.db, card)
        self.assertEqual(saved["clue"], "學習 + 研究")
        self.assertEqual(saved["note"], "I am studying. + I study English.")
        self.assertEqual(saved["level"], 3)
        self.assertCountEqual(saved["related"], ["learn", "studied"])

    def test_skip_invalid_and_keep_literal_plus(self):
        card = dict(spelling="cpp", pre_quiz_hint='"C++" + 語言',
                    level=1, related_words=[])
        data = dict(format="eng-track-cards", version=1, hint_format="mixed-plus",
                    cards=[dict(card, spelling="a\tb"), card,
                           dict(card, related_words=["x" * 51])])
        self.path.write_text(json.dumps(data), encoding="utf-8")

        added, merged, skipped, errors = import_cards(self.db, self.path)
        self.assertEqual((added, merged, skipped), (1, 0, 0))
        self.assertEqual([(n, field, reason) for n, _, field, reason in errors], [
            (1, "spelling", "common_controls"),
            (3, "related_words[0]", "common_too_long"),
        ])
        rows = self.db.execute("SELECT spelling, pre_quiz_hint FROM cards")
        self.assertEqual(rows.fetchall(), [("cpp", '"C++" + 語言')])
