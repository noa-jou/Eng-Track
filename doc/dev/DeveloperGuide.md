<p align="center">
  <img src="../assets/1.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Developer Guide

This guide describes the development tools and maintenance
conventions used in Eng-Track.

[File Structure](FileStructure.md) |
[Module Dependencies](ModuleDependencies.md) |
[Development Journal](../DevelopmentJournal.md)

---

## 1. Getting started

Use Python 3.11 or later.

Run commands from the project root directory.

```bash
python3 eng-start.py
```

Eng-Track uses the Python standard library.

Development and maintenance tools are stored in `dev_tools/`.
They are independent of the normal application workflow.

---

## 2. Code organisation

Keep Python files short and focused on a clear purpose.

- Keep menus responsible for user interaction.
- Keep feature-specific helpers close to their feature.
- Store reusable database operations in `data/helpers/`.
- Reuse existing helpers wherever appropriate.
- Write function docstrings in English.
- Add comments when the reasoning behind a decision
  may be difficult to remember.

---

## 3. Shared input validation

Common input functions are stored in `set/helpers/app_prompts.py`.

| Function | Purpose |
| --- | --- |
| `read_text()` | Retry unreadable input without accepting Enter. |
| `ask_until()` | Repeat a prompt until the input is valid. |
| `ask_choice()` | Accept one of the available options. |
| `ask_menu_choice()` | Return a menu option or `None` for `0` or Enter. |
| `ask_confirm()` | Require explicit confirmation. |

Letter choices are case-insensitive.

Include `""` and `"0"` in the available choices only when
the operation allows them.

`ask_confirm()` accepts `Y` or `YES` as confirmation.

Keep quiz-specific number validation in
`quiz/helpers/prompts.py`.

### Interface conventions

- Display available options before requesting input.
- Avoid repeating the entire menu after invalid input.
- Explain the purpose of Enter and `0` when necessary.
- Keep error messages short and actionable.
- Explain whether any data has already been saved
  when an operation is interrupted.

---

## 4. Maintaining language files

Interface messages are stored in two directories.

- `set/lang/en/` — English
- `set/lang/zh/` — Traditional Chinese

Both directories use identical filenames and message keys.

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

Place messages shared by several features in `common.json`.

Keep message types and formatting placeholders consistent
across languages.

When adding a new JSON file, register it in `MESSAGE_FILES`
in `set/helpers/ui_language.py`.

---

## 5. Language consistency checker

Run the following command after changing interface messages
or their Python references.

```bash
python3 dev_tools/check_lang.py
```

The checker examines:

- JSON syntax and duplicate keys.
- Alphabetical ordering and filename prefixes.
- Matching language files and message keys.
- Message types and formatting placeholders.
- Message references in application source files.
- Potentially unused message keys.

Missing keys cause the check to fail.

Review unused-key warnings before removing any messages.
Some references are generated dynamically.

Update `DYNAMIC` in `dev_tools/check_lang.py` when introducing
new groups of dynamically generated message keys.

The checker reads source files without running the application
or modifying project files.

---

## 6. Testing changes

Before committing changes:

1. Run the language consistency checker.
2. Test affected features in both interface languages.
3. Check valid input, invalid input and cancellation.
4. Verify that existing data remains intact.
5. Review the changes with Git.

Use a separate SQLite database when testing operations
that modify or delete data.

Simulate translation requests when testing API-related
workflows without using the live service.

Future automated tests can be stored in `dev_tools/tests/`.

---

## 7. Maintaining documentation

| Change | Document |
| --- | --- |
| Installation requirements | Installation |
| User interaction | User Guide |
| Google API configuration | Google API Setup Guide |
| Quiz selection and review rules | Quiz Design |
| Files and directories | File Structure |
| Internal imports | Module Dependencies |
| Development tools and conventions | Developer Guide |
| Development progress | Development Journal |

Keep the English and Traditional Chinese user documentation
consistent.

[Quiz Design](../en/QuizDesign.md)

---

[Return to README](../../README.md) |
[返回繁體中文首頁](../../README.zh-TW.md)