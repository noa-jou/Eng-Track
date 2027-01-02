<p align="center">
  <img src="../pic/2.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Eng-Track — File Structure

[Developer Guide](DeveloperGuide.md) |
[Development Tools](DevTools.md) |
[Module Dependencies](ModuleDependencies.md)

---

## Project structure

Run `python3 eng-start.py` from the project root.

Local settings, study data and exports are listed
separately below.

```text
Eng-Track/
├── eng-start.py                    Startup and main menu
├── README.md
├── README.zh-TW.md
├── .gitignore
│
├── card/
│   ├── add/
│   │   ├── menu.py                 Card creation menu
│   │   ├── manual_entry.py         Manual card creation
│   │   ├── api_entry/
│   │   │   ├── single.py           Translate one word
│   │   │   └── batch.py            Create cards from a TXT file
│   │   └── helpers/
│   │       ├── card_form.py        Collect card details and flag duplicates
│   │       ├── google_api.py       Send translation requests to Google
│   │       ├── prepare_web.py      Check settings and translation allowance
│   │       └── batch/
│   │           ├── report.py       Inspection and batch results
│   │           ├── run.py          Translate and save entries
│   │           ├── show.py         Reports and progress
│   │           └── txt.py          Inspect TXT files and select entries
│   └── edit/
│       └── menu.py                 Find, edit and delete cards
│
├── data/
│   ├── schema.sql                  SQLite tables, views and triggers
│   ├── export/
│   │   └── .gitignore              Keep exported collections out of Git
│   ├── import/
│   │   └── .gitignore              Keep personal import files out of Git
│   └── helpers/
│       ├── app_statistics.py       Query study progress
│       ├── card_hints.py           Split, join and merge clues and notes
│       ├── card_transfer.py        Export, import and merge cards
│       ├── card_validation.py      Validate card fields and related words
│       ├── create_card.py          Insert cards and save related words
│       ├── find_quizzes.py         Find quizzes and load quiz results
│       ├── local_files.py          Select TXT and JSON files
│       ├── lock_db.py              Limit sessions to one per database
│       ├── manage_cards.py         Find, edit and delete cards
│       ├── open_db.py              Open, create and upgrade the database
│       ├── quiz_history.py         Record quizzes and answers
│       └── quiz_selection.py       Load answer counts and daily results
│
├── quiz/
│   ├── retry.py                    Find and retry previous quizzes
│   ├── new/
│   │   ├── menu.py                 Choose a quiz mode
│   │   ├── manual.py               Pick individual words
│   │   ├── review.py               Schedule automatic review
│   │   └── priority.py             Select by criteria and quotas
│   └── helpers/
│       ├── prompts.py              Quiz sizes and quotas
│       └── session.py              Run and score new quizzes and retries
│
├── set/
│   ├── menus.py                    Settings menus
│   ├── card_transfer_menu.py       JSON import and export menus
│   ├── helpers/
│   │   ├── api_key.py              Manage the Google API key
│   │   ├── app_env.py              Paths, defaults and .env access
│   │   ├── app_limits.py           Shared limits and defaults
│   │   ├── app_prompts.py          Read and validate input
│   │   ├── google_display.py       Show setup instructions and usage notices
│   │   ├── google_urls.py          Google service links
│   │   ├── monthly_usage.py        Track local translation usage
│   │   ├── search_pagination.py    Browse and select search results
│   │   ├── translation_settings.py Languages and monthly limit
│   │   └── ui_language.py          Load messages and save language
│   └── lang/
│       ├── en/                     English
│       └── zh/                     Traditional Chinese
│
├── stats/
│   └── view.py                     Display learning statistics
│
├── dev_tools/
│   ├── check.py                    Run checks and tests
│   ├── check_docs.py               Check local documentation links
│   ├── check_lang.py               Check messages and Python references
│   ├── dependencies.py             Check or refresh the dependency map
│   ├── preview.py                  Preview screens with scripted input
│   ├── sandbox.py                  Run an interactive offline session
│   └── tests/
│       ├── test_cards.py           Card rules, editing and pagination
│       ├── test_instance.py        Session lock and recovery
│       ├── test_quiz.py            Selection, input, scoring and results
│       ├── test_sandbox.py         Offline application workflows
│       ├── test_transfer.py        JSON transfers and merging
│       ├── test_translation.py     Allowance, Google replies and errors
│       └── test_words.py           Spelling and related word validation
│
└── docs/
    ├── index.md
    ├── pic/                        Logo and guide illustrations
    ├── Desktop-vs-Terminal.md
    ├── DevelopmentJournal.md
    ├── dev/
    │   ├── DeveloperGuide.md
    │   ├── DevTools.md
    │   ├── FileStructure.md
    │   └── ModuleDependencies.md
    └── use/
        ├── en/                     English guides
        └── zh/                     Traditional Chinese guides
```

---

## Language files

Both `set/lang/en/` and `set/lang/zh/` contain the same files.

| File | Messages |
| --- | --- |
| `batch.json` | TXT inspection and batch translation |
| `common.json` | Shared prompts, navigation and errors |
| `edit.json` | Flashcard editing |
| `manual.json` | Manual card creation |
| `menus.json` | Main, card creation and quiz menus |
| `quiz.json` | Quiz selection, questions and results |
| `retry.json` | Quiz history and retries |
| `settings.json` | Interface and translation settings |
| `single.json` | Single-word translation |
| `statistics.json` | Learning statistics |
| `transfer.json` | JSON import and export |

---

## Local data

| Path | Contents |
| --- | --- |
| `.env` | Settings, API key and monthly usage |
| `data/eng-track.sqlite` | Flashcards and quiz history |
| `data/eng-track.sqlite.lock` | Session lock. Leave this file in place, even after exit. |
| `data/import/` | TXT word lists and JSON files for import |
| `data/export/` | Exported JSON collections |
| `__pycache__/` | Generated Python bytecode |

Personal settings, study data and exported collections
are excluded from version control.

---

## Database

[`open_db.py`](https://github.com/noa-jou/Eng-Track/blob/main/data/helpers/open_db.py) creates `data/eng-track.sqlite`
from [`schema.sql`](https://github.com/noa-jou/Eng-Track/blob/main/data/schema.sql) on first use.

Opening a v3 database upgrades it to v4 in one transaction.
Only questions that still reference a card carry over.

| Table | Contents |
| --- | --- |
| `cards` | Current spelling, clue, note, difficulty and creation time |
| `related_words` | A link to another card or a spelling awaiting a card |
| `quizzes` | Internal IDs and fixed quiz codes |
| `quiz_items` | One row per `(quiz_id, card_id)`. Results are `1` for correct, `0` for incorrect and `NULL` for unanswered. |

### Related words

Python records the relationship once. SQLite triggers link a stored
spelling to its card when the card becomes available.

The `card_related_words` view shows the link in both directions.

### Quiz history

Results use the current spelling from `cards`. Renaming a card keeps
its scores. Deleting it removes its quiz items through `ON DELETE CASCADE`.
Cards linked to it keep its spelling as a related word.

Empty quizzes keep their codes to prevent reuse. They disappear from
search results and statistics.

### JSON exports

JSON exports include flashcards and related words.
They exclude quiz history and personal settings.

---

## User documentation

| Guide | English | Traditional Chinese |
| --- | --- | --- |
| Installation | [EN](../use/en/Installation.md) | [繁中](../use/zh/Installation.md) |
| User Guide | [EN](../use/en/UserGuide.md) | [繁中](../use/zh/UserGuide.md) |
| Google API Setup | [EN](../use/en/GoogleAPISetUp.md) | [繁中](../use/zh/GoogleAPISetUp.md) |
| Quiz Design | [EN](../use/en/QuizDesign.md) | [繁中](../use/zh/QuizDesign.md) |
| Card hints | [EN](../use/en/CardHints.md) | [繁中](../use/zh/CardHints.md) |

---

[Module Dependencies](ModuleDependencies.md)

[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md) |
[返回繁體中文首頁](https://github.com/noa-jou/Eng-Track/blob/main/README.zh-TW.md)