<p align="center">
  <img src="../assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="logo">
</p>

# Developer Guide

This guide describes the development tools and maintenance
conventions used in Eng-Track.

[Back to README](../../README.md)

---

## 1. Before making changes

The following documents provide an overview of the project.

- [File Structure](FileStructure.md)
- [Module Dependencies](ModuleDependencies.md)
- [Development Journal](../DevelopmentJournal.md)
- [Quiz Design](../en/QuizDesign.md)

---

## 2. Development tools

Development and maintenance tools are stored in `dev_tools/`.

These tools are independent of the normal application workflow
and are not required to run Eng-Track.

| Tool | Purpose |
| --- | --- |
| `check_lang.py` | Check language files for consistency. |

Run development tools from the project root directory.

---

## 3. Maintaining language files

Interface messages are stored in:

- `set/lang/en/` — English
- `set/lang/zh/` — Traditional Chinese

### Naming conventions

Each message key must begin with its JSON filename,
followed by an underscore.

| File | Example |
| --- | --- |
| `batch.json` | `batch_blank_lines` |
| `common.json` | `common_choose_option` |
| `edit.json` | `edit_created` |
| `quiz.json` | `quiz_pick_search` |
| `settings.json` | `settings_title` |

### Maintenance rules

- Keep keys in alphabetical order.
- Use the same keys in both languages.
- Keep formatting placeholders consistent.
- Avoid duplicate keys.
- Store shared messages in `common.json`.
- Keep interface messages in language files.
- Register new language files in `set/helpers/load.py`.

### Checking language files

After modifying language files, run:

    python3 dev_tools/check_lang.py

The tool checks:

- JSON syntax.
- Duplicate keys.
- Alphabetical order.
- Filename prefixes.
- Missing language files.
- Missing message keys.
- Message types and formatting placeholders.

The tool reports problems without modifying any files.

It does not currently detect unused messages or verify
every Python reference.

---

## 4. Code organisation

Keep Python files short and focused on a clear purpose.

### Entry points and menus

Entry points and menus coordinate application workflows
and user interaction.

### Helpers

Keep feature-specific helpers close to the feature
that uses them.

Place shared functionality in an appropriate common location.

Avoid creating multiple implementations of the same operation.

### Database operations

Keep reusable database operations in `data/helpers/`.

Other modules should use these helpers when suitable.

### Input validation

Use shared input validation functions from
`set/helpers/prompts.py` where applicable.

Keep feature-specific validation within its own module.

### Comments

Use English docstrings to explain the purpose of functions.

Add comments where the reasoning behind a decision
may be difficult to remember.

---

## 5. Testing changes

Before committing changes:

- Run the language consistency check.
- Test affected features in both interface languages.
- Check valid and invalid input.
- Check cancellation and return options.
- Verify that existing data remains intact.
- Review the changes with Git.

Future automated tests will be stored in `dev_tools/tests/`.

---

## 6. Maintaining documentation

Update the relevant documents when changing the application.

| Change | Document |
| --- | --- |
| Installation requirements | Installation guides |
| User interaction | User guides |
| Google API configuration | Google API setup guides |
| Quiz selection or review rules | Quiz Design |
| Files or directories | File Structure |
| Module imports | Module Dependencies |
| Development tools or conventions | Developer Guide |
| Development progress and decisions | Development Journal |

Keep the English and Traditional Chinese user documentation
consistent.

---

[Back to README](../../README.md)