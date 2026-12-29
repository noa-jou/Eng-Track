<p align="center">
  <img src="../assets/1.png"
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

| Module | Responsibility |
| --- | --- |
| `data/helpers/validation.py` | Flashcard content validation |
| `data/helpers/instance.py` | Hold the per-database lock until exit |
| `data/helpers/hints.py` | Splitting, joining and merging hints |
| `data/helpers/files.py` | TXT and JSON file selection |
| `set/helpers/app_limits.py` | Shared application limits |
| `set/helpers/app_prompts.py` | Common input validation |
| `set/helpers/search_pagination.py` | Search result navigation |

See [File Structure](FileStructure.md) for the
complete project layout.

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

Use `word=True` with `read_card_text()` for spellings
and related words. Keep Unicode word checks in `validation.py`.
Use `checked_word()` for storage. JSON export and import share `_read_card()`.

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
| `quiz.json` | `quiz_pick_search` |
| `settings.json` | `settings_saved` |

Keep keys in alphabetical order.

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

Keep the English and Traditional Chinese user
documentation consistent.

[Quiz Design](../en/QuizDesign.md)

---

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)