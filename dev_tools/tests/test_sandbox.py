import subprocess
import sys
from pathlib import Path
from unittest import TestCase

from set.helpers.app_env import DEFAULT_MONTHLY_WORD_LIMIT
from set.helpers.ui_language import load_messages


def sandbox(lang, keys, *options):
    """Run a fresh offline session and capture its output."""
    script = Path(__file__).resolve().parents[1] / "sandbox.py"
    return subprocess.check_output(
        [sys.executable, "-I", "-B", "-X", "utf8", script, lang, *options],
        input="\n".join(keys) + "\n", encoding="utf-8", timeout=20,
    )


class SandboxTests(TestCase):
    def test_batch_skips_bad_translation_and_continues(self):
        for lang, code in (("zh", "zh-TW"), ("en", "en")):
            with self.subTest(lang=lang):
                m = load_messages(code)
                # Import batch.txt, then browse the saved cards.
                keys = ["2", "3", "1", "n", "1", "0", "3", "", "0", "0", "0"]
                out = sandbox(lang, keys, "--empty")
                left = DEFAULT_MONTHLY_WORD_LIMIT - 4
                self.assertIn(m["batch_bad_quotes"], out)
                self.assertIn(m["common_remaining"].format(count=left), out)
                self.assertIn(m["edit_results"].format(count=3), out)
                for word in ("apple", "good luck", "pear"):
                    self.assertIn(f"{word} — ", out)
                self.assertNotIn("quote — ", out)

    def test_invalid_txt(self):
        out = sandbox("en", ["2", "3", "2", "0", "0"], "--empty")
        self.assertIn(load_messages("en")["batch_encoding_error"], out)

    def test_deleted_quiz_card(self):
        out = sandbox("zh", ["5", "", "1", "0", "0", "0", "0"])
        # The empty quiz is hidden. The first visible quiz includes word0.
        correct = load_messages("zh-TW")["common_correct"]
        self.assertIn(correct.format(words="word0"), out)
