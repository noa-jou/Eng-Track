<p align="center">
  <img src="../pic/10.png" width="150" height="150" alt="Eng-Track">
</p>

# Development Tools

Run commands from the Eng-Track project root.

The tools use Python 3.11 or later and the standard library.

## Contents

| I want to… | Use |
| --- | --- |
| [Check everything before committing](#1-before-committing) | `check.py` |
| [Check English and Traditional Chinese messages](#language-files) | `check_lang.py` |
| [Check documentation links and the project tree](#documentation) | `check_docs.py` |
| [Check imports or refresh the dependency map](#module-dependencies) | `dependencies.py` |
| [See how a screen looks](#3-interface-previews) | `preview.py` |
| [Try a workflow with disposable data](#4-offline-sandbox) | `sandbox.py` |
| [Run a specific test or the full suite](#5-automated-tests) | `unittest` |

---

## 1. Before committing

```bash
python3 dev_tools/check.py
```

This runs the following checks in order.

1. Python syntax
2. Language files
3. Documentation
4. Module dependencies
5. Automated tests

### Understanding the output

| Output | What to do |
| --- | --- |
| `Syntax FAIL` | Fix the reported Python error first. The remaining checks did not run. |
| `FAIL` | Read the error above that line. Later checks may still pass. |
| `WARNING` | Review the message even if the check passes. |
| `SKIP tests` | Check that `dev_tools/tests/` exists. |
| All stages pass | Confirm that tests ran and finished with `OK`. |

Previews and interactive sandbox sessions are separate.

Use them when changing a screen or its behaviour.

---

## 2. Individual checks

### Language files

```bash
python3 dev_tools/check_lang.py
```

Checks the English and Traditional Chinese language files.

- JSON syntax and duplicate keys
- Alphabetical ordering
- Filename prefixes
- Matching keys and value types
- Formatting placeholders
- Python message references

Before deleting a key marked `possibly unused`,
check whether Python builds its name at runtime.

#### Automatically sort keys

```bash
python3 dev_tools/check_lang.py --sort
```

Use `--sort` after adding or renaming message keys.

Only files with unsorted keys are rewritten.
All other checks must pass before any files are updated.

Running `check_lang.py` without `--sort` leaves all files unchanged.

### Documentation

```bash
python3 dev_tools/check_docs.py
```

Checks the following items.

- Local Markdown links
- Image paths
- Heading anchors
- Matching English and Traditional Chinese guide filenames
- Paths listed in the [project tree](FileStructure.md#project-structure)

Review external links and the accuracy of translated
content manually.

### Module dependencies

```bash
python3 dev_tools/dependencies.py
```

Checks for missing internal modules, circular imports
and an outdated [dependency map](ModuleDependencies.md).

The map covers application modules and top-level
development tools, excluding `dev_tools/tests/`.

If the map is outdated, regenerate it and review the changes.

```bash
python3 dev_tools/dependencies.py --write
git diff -- docs/dev/ModuleDependencies.md
```

The `--write` option updates the generated sections
of `ModuleDependencies.md`.

---

## 3. Interface previews

Use a preview to check wording, spacing and menu choices.

Each screen starts with a fresh in-memory database
and simulated keyboard input.

### Open the preview menu

Traditional Chinese is the default.

```bash
python3 dev_tools/preview.py
```

For English:

```bash
python3 dev_tools/preview.py menu en
```

### Preview menu controls

| Input | Action |
| --- | --- |
| `list` | Display available screens |
| `3.2` | Preview a screen by number |
| `edit-card` | Preview a screen by name |
| `all` | Preview every screen |
| `0` or Enter | Exit |

### Direct commands

| Task | Command |
| --- | --- |
| List screen names and numbers | `python3 dev_tools/preview.py list` |
| Preview by name | `python3 dev_tools/preview.py edit-card zh` |
| Preview by number | `python3 dev_tools/preview.py 3.2 en` |
| Preview every screen in Chinese | `python3 dev_tools/preview.py all zh` |
| Preview every screen in English | `python3 dev_tools/preview.py all en` |

A preview stops when it runs out of simulated answers.

To enter your own answers, use the
[offline sandbox](#4-offline-sandbox).

---

## 4. Offline sandbox

```bash
python3 dev_tools/sandbox.py
```

The sandbox runs Eng-Track with temporary settings,
a separate database and simulated Google responses.

The API key `demo` is already configured.

No Google Cloud charges are incurred.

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
python3 dev_tools/sandbox.py en --empty --bad-limit
```

### Sample data

A fresh default session includes:

- 100 flashcards (`word0` to `word99`)
- 12 visible quizzes, including incomplete quizzes
- Sample TXT and JSON import files

Sample import files remain available with `--empty`.

### Simulated translations

| Input | Translation |
| --- | --- |
| `apple` | 蘋果 |
| `quote` | `"test"` |
| Other words | `Demo` followed by the word |

The translation for `quote` deliberately contains
double quotes to test invalid translation handling.

### Sample workflows

Start a **fresh default session for each row**.

Follow the choices from the home menu.

| Input sequence | Expected result |
| --- | --- |
| `2 → 3 → 1 → Y → 1` | Translate 3 entries and save 2 cards. |
| `2 → 3 → 1 → N → 1` | Include `good luck`, translate 4 entries and save 3 cards. |
| `2 → 3 → 2` | Report invalid UTF-8 in `invalid.txt`. |
| `1 → 6 → 2 → 1 → Y` | Skip the invalid card in `invalid.json`. No cards change. |
| `5 → Enter → 1` | Review the quiz ending in `-12`. Quiz `-13` has no cards left and is hidden. |

Both batch examples count `quote` towards monthly usage,
reject its translation and continue processing
the remaining words.

### Checking the batch allowance

Start a fresh sandbox and complete all three steps
**in the same session**.

#### Step 1. Set a three-word limit

From the home menu, enter:

```text
1 → 5 → 3 → 0
```

The monthly word limit becomes three.

#### Step 2. Exceed the allowance

```text
2 → 3 → 1 → N
```

Four entries exceed the remaining allowance.

Nothing is sent.
You return to Create flashcards with three words left.

#### Step 3. Use the exact allowance

From Create flashcards, enter:

```text
3 → 1 → Y → 1
```

Three entries fit exactly.

| Result | Expected value |
| --- | --- |
| Successful translations | 3 |
| Saved flashcards | 2 |
| Rejected translations | 1 |
| Remaining allowance | 0 |

### Ending a session

Press `0` or Enter at the home menu.

The temporary project, database, settings and exported
files are automatically removed on normal exit.

**Copy any exports you want to keep before exiting.**

Manual file paths can still access files outside
the sandbox.

---

## 5. Automated tests

Regression tests are stored in `dev_tools/tests/`.

Use `-v` to display individual test names and results.

### Run all tests

```bash
python3 -m unittest discover -s dev_tools/tests -v
```

### Run one test file

```bash
python3 -m unittest discover -s dev_tools/tests -p 'test_quiz.py' -v
```

### Run one test method

Check spelling evaluation.

```bash
python3 -m unittest -v dev_tools.tests.test_quiz.QuizTests.test_spelling
```

Check translation allowance.

```bash
python3 -m unittest -v dev_tools.tests.test_translation.TranslationTests.test_allowance
```

### Test coverage

| File | What it covers |
| --- | --- |
| `test_cards.py` | Card input, translation clues, pagination and editing |
| `test_instance.py` | Concurrent launches, crashes and database lock errors |
| `test_quiz.py` | Quiz codes, retries, selection, input and scoring |
| `test_sandbox.py` | Offline batches, invalid TXT files and deleted quiz cards |
| `test_transfer.py` | JSON imports, merging and literal plus signs |
| `test_translation.py` | Allowance, blank replies, network and HTTP errors |
| `test_words.py` | Unicode, field validation, TXT input and JSON round trips |

### Understanding test results

| Output | Meaning |
| --- | --- |
| `.` | Test passed |
| `F` | An assertion failed |
| `E` | An unexpected error occurred |
| `OK` | The test run succeeded |

When fixing a bug, add a regression test to the
relevant file.

Run that test first, then repeat the
[full check](#1-before-committing).

---

[Back to contents](#contents) |
[Developer Guide](DeveloperGuide.md) |
[File Structure](FileStructure.md)