# Eng-Track file structure

Updated 6 December 2026.

## Project root

| File | Purpose |
| --- | --- |
| `eng-start.py` | Application entry point. Displays the home menu and opens Settings, Create flashcards, Edit flashcards, Spelling quiz, Retry a quiz, and Statistics. |
| `README.md` | English project overview. |
| `README.zh-TW.md` | Traditional Chinese project overview. |
| `.gitignore` | Defines which local files Git should ignore. |

## `card/`

The `add/` folder contains the three card creation flows. The `edit/` folder contains the card editor.

| Path | Purpose |
| --- | --- |
| `add/menu.py` | Displays the Create flashcards menu and opens the selected creation mode. |
| `add/card_manual_entry.py` | Collects the spelling and pre-quiz clue for a manually entered card. |
| `add/card_helpers.py` | Shares cancellation, difficulty, duplicate checks, and saving logic across creation modes. `finish_card()` collects the note, difficulty, and related words for manual and single-word entry. |
| `add/api_translation/single.py` | Handles single-word translation, request confirmation, and editing the translated clue. Provides `translate_word()` for batch mode as well. |
| `add/api_translation/batch.py` | Coordinates TXT file selection, preview, allowance checks, batch translation, and the results summary. |
| `add/api_translation/txt_review.py` | Checks TXT entries for duplicates, existing cards, invalid lines, and entries needing confirmation. Preserves the original line numbers. |
| `add/api_translation/quota.py` | Counts successful translations for the current month and calculates the allowance shared by single-word and batch translation. |
| `edit/menu.py` | Displays card search results in pages of nine. Handles field edits, related-word changes, and deletion confirmation. |

## `data/`

Contains the database schema and the functions that store, retrieve, and transfer application data.

| File | Purpose |
| --- | --- |
| `open.py` | Opens the database and initialises a new one from `schema.sql`. |
| `schema.sql` | Defines tables, views, constraints, and triggers, including the rule that links a related spelling when it gets its own card. |
| `create_card.py` | Saves a flashcard and its related words in one transaction. |
| `find_cards.py` | Finds flashcards by spelling, hint, related word, or creation date. Supports year, month, and day searches. |
| `quiz_selection.py` | Selects distinct cards for a new quiz using manual choices, difficulty counts, card age, and practice frequency. |
| `quiz_history.py` | Creates quiz attempts, records answers, and retrieves results. Links each retry to its source quiz while preserving both sets of results. |
| `find_quizzes.py` | Finds saved quizzes by year, month, date, or full quiz ID. Supplies the total, answered, and correct counts for each search result. |
| `statistics.py` | Calculates overall statistics and today's progress. Accuracy uses submitted answers. Daily quiz counts use the date each quiz started. |
| `transfer.py` | Exports flashcards and related words to JSON. Restores a backup or merges it with existing cards. |

## `quiz/`

Contains the terminal screens for new quizzes, retries, and statistics.

| File | Purpose |
| --- | --- |
| `new_quiz.py` | Collects the quiz size, difficulty counts, manually chosen words, and selection preferences. Passes the selected cards to the quiz session. |
| `retry.py` | Displays quiz history and the original correct, incorrect, and unanswered words. Offers retry choices for groups containing at least one word. |
| `session.py` | Runs the preview, spelling questions, feedback, difficulty changes, and results summary for both new quizzes and retries. |
| `statistics_view.py` | Displays the figures calculated by `data/statistics.py` using labels from `statistics.json`. |

## `setting/`

| Path | Purpose |
| --- | --- |
| `settings.py` | Manages the Settings screens, reads and writes preferences, and loads messages for the selected interface language. |
| `lang/en/` | English interface messages. |
| `lang/zh/` | Traditional Chinese interface messages for the `zh-TW` setting. |

Both language folders contain the same nine files.

| File | Messages |
| --- | --- |
| `menus.json` | Home menu, Create flashcards menu, and shared navigation labels. |
| `settings.json` | Interface language, API key, translation languages, monthly limit, and Google Cloud setup guide. |
| `manual.json` | Manual card entry and shared prompts for notes, difficulty, related words, cancellation, and saving. |
| `single.json` | Single-word translation, request confirmation, remaining allowance, errors, and suggested clues. |
| `batch.json` | TXT file selection, validation warnings, preview, batch difficulty, and results. |
| `edit.json` | Card searches, paged results, field editing, related words, and deletion. |
| `quiz.json` | Quiz setup, word selection, preview, spelling questions, feedback, and results. |
| `retry.json` | Quiz history search, progress and scores, original results, and retry choices. |
| `statistics.json` | Headings and labels for overall statistics and today's progress. |

## `test/`

Contains automated tests, development scripts, and sample data.

| Path | Purpose |
| --- | --- |
| `__init__.py` | Marks `test` as a Python package. |
| `test_schema.py` | Checks card storage, related words, quiz history, JSON transfer, and TXT validation. |
| `test_edit_cards.py` | Checks pagination, selection on later pages, deletion confirmation, and preservation of related spellings and quiz history after deletion. |
| `try_batch.py` | Exercises batch creation with an offline translation demo. |
| `try_quiz.py` | Exercises quiz sessions and saved answers. |
| `try_translation.py` | Exercises single-word translation during development. |
| `batch-test.txt` | Sample entries for TXT validation and simulated translation failures. |
| `step2-words.txt` | Contains `studying` and `pencil` for checking batch creation and automatic linking. |
| `pagination-20.txt` | Twenty-word sample for manual pagination checks. |
| `merge-*/` | Saved merge checks. `small.json` and `large.json` are overlapping inputs. `merged.json` and `repeated.json` capture the results before and after repeating the import. |
| `restore-*/` | Saved restore check. `cards.json` is the original backup. `new-machine/` contains the copied backup and `after-restore.json` for comparison. |

## `docs/`

| Path | Purpose |
| --- | --- |
| `Desktop-vs-Terminal.md` | Compares the original desktop edition with the terminal edition. |
| `DevelopmentJournal.md` | Records dated design decisions, implementation changes, and test results. |
| `FilesStructure.md` | Describes the project folders and files. |
| `assets/eng-track-logo.png` | Project logo used in the README. |