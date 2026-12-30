import json

from contextlib import redirect_stdout
from io import BytesIO, StringIO
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from card.add.api_entry import single
from card.add.helpers import google_api, prepare_web
from card.add.helpers.batch import run, show
from card.add.helpers.batch.report import Entry
from set.helpers.ui_language import load_messages


def translation(text):
    data = {"data": {"translations": [{"translatedText": text}]}}
    return BytesIO(json.dumps(data).encode())


def error(code, message):
    body = BytesIO(json.dumps({"error": {"message": message}}).encode())
    return HTTPError("https://example.invalid", code, "Error", {}, body)


class TranslationTests(TestCase):
    def setUp(self):
        self.out = self.enterContext(redirect_stdout(StringIO()))
        self.request = self.enterContext(patch.object(google_api, "urlopen"))
        self.enterContext(patch.object(google_api, "load_api_key", return_value="demo"))
        self.enterContext(patch.object(
            google_api, "load_translation_settings", return_value=("en", "zh-TW", 20)
        ))
        self.enterContext(
            patch.object(
                prepare_web,
                "load_api_key",
                return_value="demo",
            )
        )

        self.balance = self.enterContext(
            patch.object(
                prepare_web,
                "remaining_words",
                return_value=20,
            )
        )
        self.m = load_messages("zh-TW")
        
    def test_allowance(self):
        """Check single and batch translation allowances."""

        self.balance.return_value = 3

        self.assertTrue(prepare_web.check_allowance(None))
        self.assertTrue(prepare_web.check_allowance(self.m, 3))
        self.assertFalse(prepare_web.check_allowance(self.m, 4))

        self.balance.return_value = 0

        self.assertFalse(prepare_web.check_allowance(None))

    def test_single_blank_reply_is_not_counted(self):
        self.request.return_value = translation("&nbsp; \u3000")
        self.enterContext(patch("card.add.helpers.card_form.check_card_exists", return_value=False))
        self.enterContext(patch("builtins.input", side_effect=["apple", ""]))
        count = self.enterContext(patch.object(single, "count_success"))
        save = self.enterContext(patch.object(single, "finish_card"))
        single.enter_single(self.m)
        self.assertIn(self.m["single_empty_translation"], self.out.getvalue())
        count.assert_not_called()
        save.assert_not_called()

    def batch(self, *responses):
        entries = [Entry(i, word) for i, word in enumerate(("one", "two", "three"), 1)]
        self.request.side_effect = responses
        with (
            patch.object(run, "check_card_exists", return_value=False),
            patch.object(run, "count_success") as count,
            patch.object(run, "save_new_card") as save,
            patch.object(show, "remaining_words", return_value=20),
        ):
            result = run.run_batch(entries, 1, google_api.Translator())
            show.show_summary(result, 1, self.m)
            show.show_summary(result, 1, load_messages("en"))
        self.assertEqual(count.call_count, result.created)
        self.assertEqual(save.call_count, result.created)
        return result

    def test_batch_continues_after_blank_and_generic_bad_request(self):
        result = self.batch(translation("&#x3000;"), error(400, "Bad input"), translation("三"))
        self.assertEqual(result.created, 1)
        self.assertIn(self.m["common_empty_translation"], self.out.getvalue())
        self.assertIn("HTTP 400", self.out.getvalue())
        self.assertNotIn("batch_bad_languages", [reason for _, reason, _ in result.failed])

    def test_batch_stops_on_shared_failures(self):
        for failure, key in (
            (error(400, "Invalid target language"), "batch_bad_languages"),
            (error(403, "Forbidden"), "batch_access_denied"),
            (error(429, "Too many requests"), "batch_rate_limit"),
            (error(503, "Unavailable"), "batch_unavailable"),
            (URLError("offline"), "batch_connection_error"),
        ):
            with self.subTest(reason=key):
                result = self.batch(translation("一"), failure)
                self.assertEqual(result.created, 1)
                self.assertEqual(result.failed[0][:2], (Entry(2, "two"), key))
                self.assertEqual(result.unsent, [Entry(3, "three")])
                self.assertIn(self.m[key].format(code=result.failed[0][2]), self.out.getvalue())
