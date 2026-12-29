<p align="center">
  <img src="../pic/10.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Development Tools

[Developer Guide](DeveloperGuide.md) |
[File Structure](FileStructure.md)

Run all commands from the project root directory.

Python 3.11 or later is required.
All development tools use the Python standard library.

---

## 1. Before committing

```bash
python3 dev_tools/check.py
```

Run all development checks in sequence.

- Python syntax
- Language consistency
- Documentation links
- Module dependencies
- Automated tests

A syntax error stops the run.

Check that every stage passes and that the automated
tests finish with `OK`.

If `SKIP tests` appears, check whether `dev_tools/tests/`
exists.

---

## 2. Individual checks

### Language files

```bash
python3 dev_tools/check_lang.py
```

Check JSON syntax, duplicate keys, alphabetical ordering,
filename prefixes, formatting placeholders and Python
message references.

Both interface languages must have matching files,
keys and value types.

Review unused-key warnings before removing messages.
Some keys are selected dynamically at runtime.

### Documentation

```bash
python3 dev_tools/check_docs.py
```

Check local Markdown links, images, heading anchors
and matching English and Traditional Chinese guides.

Review external URLs and paths in plain text or code blocks manually.
This includes the [file tree](FileStructure.md#project-structure)
and [dependency examples](ModuleDependencies.md#how-to-read-the-map).

### Module dependencies

```bash
python3 dev_tools/dependencies.py
```

Check for missing internal modules, circular imports
and an outdated dependency map.

After changing internal imports, regenerate the map.

```bash
python3 dev_tools/dependencies.py --write
```

Review the changes in
[Module Dependencies](ModuleDependencies.md).

The dependency map covers application modules and
top-level development tools. It excludes `dev_tools/tests/`.

---

## 3. Interface previews

Preview individual screens using sample data and
simulated keyboard input.

### Interactive menu

```bash
python3 dev_tools/preview.py
python3 dev_tools/preview.py menu en
```

Traditional Chinese (`zh`) is the default.
Use `en` for English.

| Input | Action |
| --- | --- |
| `list` | Display available screens |
| `3.2` | Preview a screen by number |
| `edit-card` | Preview a screen by name |
| `all` | Preview every screen |
| `0` or Enter | Exit |

### Direct commands

```bash
python3 dev_tools/preview.py list
python3 dev_tools/preview.py edit-card zh
python3 dev_tools/preview.py 3.2 en
```

### Preview all screens

```bash
python3 dev_tools/preview.py all zh
python3 dev_tools/preview.py all en
```

Each preview uses a fresh in-memory database.

The preview stops at the first prompt without a
simulated answer. Use the sandbox for interactive testing.

---

## 4. Offline sandbox

Run Eng-Track with temporary settings, a separate
database and simulated Google translation responses.

```bash
python3 dev_tools/sandbox.py
```

### Available options

| Option | Purpose |
| --- | --- |
| `zh` | Traditional Chinese (default) |
| `en` | English |
| `--empty` | Start without flashcards or quizzes |
| `--bad-limit` | Simulate an invalid monthly word limit |

Options can be combined.

```bash
python3 dev_tools/sandbox.py en
python3 dev_tools/sandbox.py zh --empty
python3 dev_tools/sandbox.py en --bad-limit
```

### Sample data

A default session includes:

- 100 flashcards (`word0` to `word99`)
- 13 quizzes, including incomplete quizzes
- A quiz whose only flashcard has been deleted
- Sample TXT and JSON import files

The sample import files remain available when using
`--empty`.

### Simulated Google translation

Use `demo` as the API key.

| Input | Simulated translation |
| --- | --- |
| `apple` | 蘋果 |
| `quote` | `"test"` |
| Other words | `Demo` followed by the word |

The sandbox simulates translation requests and monthly
usage locally. No Google Cloud charges are incurred.

### Sample workflows

Start a fresh default session for each example.
Follow the options from the main menu.

| Input sequence | Expected result |
| --- | --- |
| `2 → 3 → 1 → N → 1` | Translate 4 entries and save 3 cards |
| `2 → 3 → 1 → Y → 1` | Translate 3 entries and save 2 cards |
| `2 → 3 → 2` | Report a UTF-8 error for `invalid.txt` |
| `1 → 6 → 2 → 1 → Y` | Reject the invalid card in `invalid.json` |
| `5 → Enter → 1` | Review a quiz whose only card was deleted |

In both batch examples, the translation for `quote`
contains double quotes.

Eng-Track counts the translation towards local usage,
skips the invalid card and continues processing the
remaining entries.

### Checking the batch allowance

Start a fresh sandbox. Enter `1 → 4 → 3 → 0` to set a limit of
three words and return to the main menu.

1. Enter `2 → 3 → 1 → N`. The four selected entries exceed the limit.
   Eng-Track sends nothing and returns to the card creation menu.
2. From that menu, enter `3 → 1 → Y → 1`. The three selected entries
   fit exactly. The sandbox translates all three and saves two cards.
   The translation for `quote` counts towards usage even though the
   card is rejected. The remaining allowance is zero.

### Ending a session

Press `0` or Enter at the main menu.

The temporary project, database, settings and exported
files are automatically removed on normal exit.

**Copy any exports you wish to keep before exiting.**

Manual file paths can still access files outside the
temporary directory.

---

## 5. Automated tests

Regression tests are stored in `dev_tools/tests/`.

### Run all tests

```bash
python3 -m unittest discover -s dev_tools/tests -v
```

### Run one test file

```bash
python3 -m unittest discover -s dev_tools/tests -p 'test_quiz.py' -v
```

### Run one test method

```bash
python3 -m unittest -v dev_tools.tests.test_quiz.QuizTests.test_spelling
python3 -m unittest -v dev_tools.tests.test_translation.TranslationTests.test_allowance
```

### Test coverage

| File | Purpose |
| --- | --- |
| `test_cards.py` | Card validation, translation clues, pagination and editing |
| `test_instance.py` | Concurrent launches, crashes and lock errors |
| `test_quiz.py` | Fixed codes, retries, spelling, input, selection and scoring |
| `test_transfer.py` | JSON export, import, merging and invalid entries |
| `test_sandbox.py` | Offline batch creation, invalid TXT files and deleted quiz cards |
| `test_translation.py` | Shared allowance checks, blank replies, network errors and HTTP status codes |
| `test_words.py` | Unicode, field editing, TXT and JSON validation |

Tests use in-memory databases or temporary sandbox
sessions.

### Understanding test results

| Output | Meaning |
| --- | --- |
| `.` | Test passed |
| `F` | An assertion failed |
| `E` | An unexpected error occurred |
| `OK` | The test run succeeded |

Use `-v` to display individual test names and results.

When fixing a bug, add a regression test to help
prevent it from returning.

---

[Return to the Developer Guide](DeveloperGuide.md)