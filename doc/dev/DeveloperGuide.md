<p align="center">
  <img src="../pic/1.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Developer Guide

This guide describes the coding conventions and
maintenance practices used in Eng-Track.

[Development Tools](DevTools.md) |
[File Structure](FileStructure.md) |
[Module Dependencies](ModuleDependencies.md) |
[Development Journal](../DevelopmentJournal.md)

---

## 1. Getting started

Use Python 3.11 or later.

Eng-Track uses the Python standard library.

Run commands from the project root directory.

```bash
python3 eng-start.py
```

For development and experimentation, use the
[offline sandbox](DevTools.md#4-offline-sandbox)
with temporary settings and sample data.

---

## 2. Code organisation

- Keep Python files short and focused on a clear purpose.
- Keep menus responsible for user interaction.
- Keep feature-specific helpers close to their feature.
- Store reusable database operations in `data/helpers/`.
- Reuse existing helpers wherever appropriate.
- Write function docstrings in English.
- Add comments when the reasoning behind a decision
  may be difficult to remember.

### Shared responsibilities

| Task | Module |
| --- | --- |
| Collect card details and show duplicate warnings | [`card_form.py`](../../card/add/helpers/card_form.py) |
| Check settings and allowance for both translation modes | [`prepare_web.py`](../../card/add/helpers/prepare_web.py) |
| Send requests and read Google replies | [`google_api.py`](../../card/add/helpers/google_api.py) |
| Show translation settings and usage notices | [`google_display.py`](../../set/helpers/google_display.py) |
| Confirm the batch, translate entries and save cards | [`batch/run.py`](../../card/add/helpers/batch/run.py) |
| Track monthly usage on this device | [`monthly_usage.py`](../../set/helpers/monthly_usage.py) |
| Validate spellings, related words, clues, notes and levels | [`card_validation.py`](../../data/helpers/card_validation.py) |
| Find existing cards and check for duplicates | [`manage_cards.py`](../../data/helpers/manage_cards.py) |
| Save a card and its related words together | [`create_card.py`](../../data/helpers/create_card.py) |
| Split, join and merge clues and notes | [`card_hints.py`](../../data/helpers/card_hints.py) |
| Select TXT and JSON files | [`local_files.py`](../../data/helpers/local_files.py) |
| Prevent concurrent sessions on the same database | [`lock_db.py`](../../data/helpers/lock_db.py) |
| Define shared limits | [`app_limits.py`](../../set/helpers/app_limits.py) |
| Prompt again after invalid input | [`app_prompts.py`](../../set/helpers/app_prompts.py) |
| Navigate search results | [`search_pagination.py`](../../set/helpers/search_pagination.py) |

### Creating and importing cards

Manual entry and single-word translation share `ask_spelling()`.
A duplicate returns `None` so the caller can prompt again.
At the spelling prompt, Enter or `0` raises `CardCancelled`.

Use `card_exists(db, spelling)` with an open connection.
For a single lookup, `check_card_exists(spelling)` opens its own.

| Function | When to use it |
| --- | --- |
| `save_new_card()` | Save one card using a short-lived connection. |
| `create_card()` | Save a card and its related words in one transaction. |
| `insert_card()` | Validate and insert one card within the caller's transaction. Returns the ID and normalised spelling. |

In [`card_transfer.py`](../../data/helpers/card_transfer.py),
`_read_cards()` separates valid entries from errors.
Then `import_cards()` runs three steps in a single transaction.

1. `_prepare_existing()` matches spellings to existing card IDs.
2. `_merge_cards()` creates or updates cards.
3. `_import_relations()` adds missing links once all cards are in place.

Either card can appear first in the JSON file.

### Translation

Both modes call `prepare_translation(messages, title)` once.
It returns a translator when the settings are valid and at least
one word remains in the monthly allowance. Otherwise it returns `None`.

For a batch, `confirm_batch()` calls `check_allowance(messages, len(entries))`
before asking for a difficulty level. If the selection exceeds the
remaining allowance, Eng-Track sends nothing.

Both modes call `check_allowance(None)` silently before each request.
`count_success()` records each non-blank translation once,
even if the card is later discarded or rejected.

### Quizzes

`quiz/new/` contains the menu and three selection modes.
New quizzes and [retries](../../quiz/retry.py) share
[`session.py`](../../quiz/helpers/session.py) for questions,
scoring and results.

Results and retries share [`get_quiz_items()`](../../data/helpers/find_quizzes.py).
Each row contains `(spelling, result, card_id)`.

`quiz_candidates()` uses `COUNT(i.result)` to count both correct and
incorrect answers. Unanswered questions have a `NULL` result and do not count.

See [Database](FileStructure.md#database) for upgrades and deletion rules.

---

## 3. User input

Reuse the functions in `set/helpers/app_prompts.py`.

| Function | Purpose |
| --- | --- |
| `read_text()` | Retry unreadable input and allow empty responses |
| `read_card_text()` | Validate flashcard content before trimming spaces |
| `ask_until()` | Repeat a prompt until the validation rule passes |
| `ask_choice()` | Accept one of the available options |
| `ask_menu_choice()` | Return the selected option or `None` for `0` or Enter |
| `ask_confirm()` | Require explicit confirmation |

Letter choices are case-insensitive.

For numbered menus, map each option to its function in `actions`.
Pass `actions` to `ask_menu_choice()`. If it returns `None`, leave the menu.
Otherwise, call `actions[choice](messages)`.

See [the card creation menu](../../card/add/menu.py).

Use `read_card_text(prompt, messages, word=True)` for spellings and related words.
Keep character and length rules in [`card_validation.py`](../../data/helpers/card_validation.py).
Use `checked_word()` for spellings and related words, `card_fields_error()`
for the clue, optional note and level, and `hint_error()` for individual
hint segments. Split stored hints before checking them so the quotes
around `"C++"` are treated as formatting.
JSON import and export share `_read_card()` in [`card_transfer.py`](../../data/helpers/card_transfer.py).

`ask_confirm()` accepts `Y` or `YES` as confirmation.

Keep quiz-specific number validation in
`quiz/helpers/prompts.py`.

### Interface conventions

- Display available options before requesting input.
- Explain the purpose of Enter and `0`.
- Avoid repeating the entire menu after invalid input.
- Keep error messages short and actionable.
- Explain what has already been saved when an operation
  is interrupted.

---

## 4. Maintaining language files

Interface messages are stored in two directories.

- `set/lang/en/` — English
- `set/lang/zh/` — Traditional Chinese

Keep both directories consistent.

### Naming conventions

Each key begins with its JSON filename followed by
an underscore.

| File | Example |
| --- | --- |
| `common.json` | `common_choose_option` |
| `batch.json` | `batch_blank_lines` |
| `quiz.json` | `quiz_pick_number` |
| `settings.json` | `settings_limit` |

Keep keys in alphabetical order.

All three searches use `common_search_prompt`. Longer prompts
can include a shared label like `{common_choose_option}`.
Shared references expand once. Python fills in `{count}` later.

Place messages shared by several features in
`common.json`.

Keep message types and formatting placeholders
consistent across languages.

When adding a language file, register it in
`MESSAGE_FILES` in `set/helpers/ui_language.py`.

Update `DYNAMIC` in `dev_tools/check_lang.py` when
introducing new patterns for dynamically generated keys.

---

## 5. Testing changes

Before committing changes:

1. Review the affected screens in both interface languages.
2. Test valid input, invalid input and cancellation.
3. Add regression tests when fixing bugs.
4. Update the relevant documentation.
5. Run all development checks and review the Git diff.

```bash
python3 dev_tools/check.py
```

Keep automated tests in `dev_tools/tests/`.

Use temporary databases and simulated translation
responses when testing operations that modify data
or consume translation allowance.

See [Development Tools](DevTools.md) for individual
commands, interface previews, sandbox usage and
automated testing.

---

## 6. Maintaining documentation

| Change | Document |
| --- | --- |
| Installation requirements | Installation |
| User interaction | User Guide |
| Google API configuration | Google API Setup Guide |
| Quiz selection and review rules | Quiz Design |
| Files and directories | File Structure |
| Internal imports | Module Dependencies |
| Coding conventions | Developer Guide |
| Development tools and tests | Development Tools |
| Development progress | Development Journal |

Keep `doc/use/en/` and `doc/use/zh/` in sync.
Store shared images in `doc/pic/`.

Quiz Design · [English](../use/en/QuizDesign.md) | [繁體中文](../use/zh/QuizDesign.md)

---

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)