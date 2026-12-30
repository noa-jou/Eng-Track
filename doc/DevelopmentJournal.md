<p align="center">
  <img src="./pic/7.png"
       width="150"
       height="150"
       alt="logo">
</p>
# Eng-Track Development Journal

[Return to README](../README.md) | [返回繁體中文首頁](../README.zh-TW.md)

---

## 18 November 2026

1. I wrote the outline for the new terminal edition. ChatGPT reviewed it for bugs and asked how I wanted the app to handle unclear cases. I explained what I wanted, and we revised the plan together.
2. ChatGPT helped draft and edit the English and Traditional Chinese READMEs (`README.md` and `README.zh-TW.md`). I decided to give the old and new editions their own comparison (`docs/Desktop-vs-Terminal.md`), and we started this journal.

## 21 November 2026

1. ChatGPT drafted the SQLite schema and tests. I reviewed the code and clarified how related words should work. My example became a test case: if I delete the `studying` card, I still want `studying` to appear as a related word on my `study` card. I ran all seven schema tests locally, and they passed. I also checked that a saved card and its related word survived reopening the database.
2. We finished the initial four-table schema, including quiz history. I questioned whether we needed to store every typed answer or maintain a separate migration file. We settled on one schema file and three possible results per word: correct, incorrect, or unanswered. I tested a three-word quiz and confirmed that one correct answer, one mistake, and one unanswered word gave 50% accuracy. Next comes the Python code that runs the quiz.
3. I asked ChatGPT to draft more demanding tests for quiz history. I added them to test_schema.py and ran the full suite. All ten tests passed, including checks that editing a card preserves past results and that practising unfinished words in a new quiz keeps the original score intact.

## 22 November 2026

1. ChatGPT helped turn my quiz design into Python. I clarified two rules while reviewing the code. Statistics should show how many questions I answered across all quizzes and how many I got right. I also revised a test to show that I can retry a missed word even if I leave the original quiz unfinished. ChatGPT updated the query, and I ran all 15 tests successfully.
2. I tried a one-word quiz in the terminal, refined the feedback after each answer, and confirmed on my Chromebook that scrolling up could no longer reveal the preview once the quiz started.
3. We added manual flashcard entry. I noticed the form needed a place to add related words and asked for clearer prompts. I linked `study` to `studying`, then created the `studying` card with its related-word field empty. The two cards linked automatically.

## 23 November 2026

1. I tested a two-card quiz, both to completion and with Ctrl+C halfway through. ChatGPT and I revised the related-word prompts so it’s clear how to finish adding words. The quiz now shows all related words on one line after an answer.
2. I chose English as the default and asked for separate English and Traditional Chinese language files. ChatGPT helped me build the Settings menu and store the language choice and optional Google Cloud Translation API key in a local `.env` file. I verified that my language choice survived a restart.
3. I confirmed that both language files load and contain the same message keys. I then switched Settings to Traditional Chinese and checked that the API key screen showed its prompts in Chinese and correctly reported that no key was saved.

## 25 November 2026

1. I set up Google Cloud Translation for Eng-Track. I first ended up on the Gemini API key page, so I wanted the in-app guide to give beginners two direct links. One opens the Cloud Translation API page, and the other opens the credentials page. I enabled the translation API and restricted the key to that service.
2. When I looked for my remaining free translations, the console showed a daily character quota marked “unlimited.” That still didn’t tell me how many words I could look up for free. I decided that Eng-Track should let each user choose a monthly word limit and label it as a local limit. Google Cloud’s billing report is where users can check their actual charges.

## 26 November 2026

1. **Settings.** First-run defaults are now saved in `.env`: English → Traditional Chinese and a local limit of 2,000 words per month. The API setup and billing guide can be reopened from Settings.
2. **Single-word translation.** I created cards with the live Google API and confirmed that `STUDY` was recognised as a duplicate of `study`. Two improvements remain: let me append a clue such as `學習+ing` and add related words before saving.
3. **JSON transfer.** I exported and reimported three cards with their links intact. A second import added no duplicates. All 21 automated tests passed, including transfer and TXT validation tests.
4. **TXT batch creation.** The preview flags duplicates and long lines, asks about warnings, and shows each entry’s original line number. In an offline demo, 12 entries produced 10 Level 1 cards and 2 simulated failures. I also verified that I could cancel before any lookup.

## 1 December 2026

1. **Terminal app.** I organised the files by feature and connected Settings and all three card-entry options to `eng-start.py`. On my Chromebook, I ran `python3 eng-start.py`, switched to Traditional Chinese, and saved a card manually. I also confirmed that after a duplicate-word warning, entering `0` took me back to the card menu.
2. **Related words.** I added `studying` as a related word on `study`, then created `studying` and `pencil` from a TXT file. The batch-created `studying` card linked back to `study` automatically. `pencil` had no related words.
3. **JSON restore and merge.** I restored three cards and their links into an empty database. Importing two overlapping exports exposed a bug: the importer skipped a missing hint and kept the lower level. I fixed it and confirmed that it now preserves my existing hint, fills the missing one, keeps the higher level, and merges related words. Importing the same file again made no further changes.

## 4 December 2026

1. **Finding my place in the terminal.** As I moved between menus, I found it hard to tell which level I was on. I added a line of dashes above each page: `-` for Home, `--` for the card menu, and `---` for a creation mode. I also changed the TXT path prompt. Pressing Enter by accident now asks for the path again. Entering `0` takes me back one level.
2. **Finishing a translated card.** I tried translating `hello` and noticed that choosing a difficulty saved the card before I could add related words. Manual and translated cards now share the same prompts for notes, difficulty, and related words. I tested this by translating `greeting` and adding both `hello` and `hi` before saving. I can also keep Google's translation and append my own spelling clue by typing `+ing`, which was still on my list on 26 November.
3. **Moving tested code into the app.** I moved the translation code out of the `try_*.py` scripts and made the offline batch demo call the same function as the app. All three creation modes now use the same duplicate checks and card-saving code. I also split each language file into five smaller files, so I can change the TXT prompts in `batch.json` without searching through Settings or manual-entry text. I checked that all 90 messages in each language survived the split.
4. **Editing flashcards.** When I opened `hello` and typed `1`, I expected to edit the first field. I gave each editable field a number and set the search results to nine cards per page so `0` could still mean “back.” Pressing Enter lets me browse all cards, and typing `202612` finds cards from December 2026. I changed the hint on `hello` and saw the new text when I returned to the results.
5. **Translation allowance.** I wanted to see how many words I could still translate that month. Eng-Track now reads the limit and the current month’s successful translation count from `.env`. The TXT demo went from 2,000 words to 1,998 while my real usage stayed at zero. I then translated `lantern`, saved the card, and saw my remaining allowance drop from 1,000 to 999.

## 5 December 2026

1. **Building a quiz.** I connected Spelling quiz to the home menu. When the prompt offered me 1–8 words, I wondered what had happened to the 50-word limit. The screen now shows both the size of my collection and the limit per quiz. It also shows how many Easy, Medium, and Hard cards I have. With only one Medium card and no Hard cards, I can reserve at most one Medium place, and the quiz skips the Hard question.
2. **Choosing words.** I wanted to pick the words I care about first. I can now choose individual cards before Eng-Track asks how to fill the remaining places. A word I have picked disappears from subsequent searches. For the remaining words, I can favour older or newer cards, favour words I have practised more or less often, or leave either preference open.
3. **Reading the terminal.** On my Chromebook, long prompts wrapped in the middle of words. I shortened the questions and put the choices on their own lines. Difficulty, personal selection, and random selection each have a `---` heading. The `----` preview shows the final words and their difficulty counts. During setup, Enter skips an optional choice and `0` goes back. At the preview, Enter starts the quiz.
4. **Keeping each attempt.** I completed a five-word quiz from the home menu. I also checked what happened when I left just after answering `study`. On reopening the database, `study` was correct and `pencil` was still unanswered. In a separate retry check, I missed `study` on the original quiz and got it right on the retry. Both results survived under separate quiz IDs. Next comes the menu for finding an earlier quiz and choosing what to retake.

## 6 December 2026

1. **Finding a quiz to retry.** A quiz ID alone didn’t help me recognise the quiz I wanted. I can now browse all quizzes or search by year, month, date, or full ID. Each result shows how far I got and how many answers I got right, for example `5/10 answered | 2/5 correct`. Before choosing a retry, I can review the actual words under Correct, Incorrect, and Unanswered. Each retry gets its own ID and preserves the original results.
2. **Statistics.** I added an overall summary and a separate view of today’s progress. Accuracy uses the words I actually answered. I decided that a quiz belongs to the day I started it, even if I finish it after midnight.
3. **Terminal wording.** I reviewed all nine English and Traditional Chinese message files side by side. I shortened prompts for narrow terminal windows and used `=` for labels and key meanings. A colon at the end of a prompt now tells me where the app is waiting for input. I also prepared a 20-word TXT list for manual testing so I can check navigation across three pages of nine cards each.

## 7-12 December 2026

1. **Code organisation.** I reorganised Settings and flashcard creation into smaller modules. Shared functions now handle input, validation, database access, translation requests, and configuration. ChatGPT helped me review the dependencies and resolve circular imports, outdated function calls, and duplicated logic.

2. **Google API settings.** I centralised Google Cloud URLs and environment variable names. Eng-Track now checks a new API key by requesting Google's supported language list before saving it. A failed verification leaves the existing key unchanged. I also updated the setup instructions in English and Traditional Chinese.

3. **Translation requests.** I wanted to keep API keys out of the card creation screens. A shared `Translator` class now loads the key when the first translation is requested and reuses it during the session. Both translation modes display the translation direction and remaining monthly allowance.

4. **Database connections.** I was concerned about keeping SQLite connections open while waiting for user input or Google API responses. Database connections now remain open only for the relevant database operations. Saving a card and its related words uses a single transaction.

5. **Spelling rules.** I decided to preserve letter case because words such as `Apple` and `apple` can have different meanings. Card creation, duplicate checks, and related words now use case-sensitive comparisons and Unicode NFC normalisation. I also decided that spelling quizzes should follow the same rule.

6. **Flashcard search.** Searching should be more forgiving than practising spelling. I revised the search function to ignore letter case and prioritise exact matches, followed by case-insensitive matches, partial spellings, and matches in clues, notes, or related words.

7. **TXT processing.** I questioned whether loading every saved spelling into memory was necessary for a short TXT list. The revised implementation uses SQLite's existing unique index to check only the submitted words. It automatically trims surrounding whitespace and preserves original line numbers for error reports.

8. **Batch translation.** I removed the offline demo logic from the production workflow. Eng-Track checks whether the entire batch fits within the remaining allowance before starting and checks again before each request. Database failures stop further translations. The summary distinguishes failed translations, existing cards, unsaved translations, and unsent entries.

9. **Interface messages.** I reviewed the English and Traditional Chinese card creation messages, aligned their placeholders, and removed unused entries. I restored the missing database error messages after discussing what should happen when a card cannot be saved.

10. **Testing.** ChatGPT ran isolated SQLite checks and simulated translation requests, including duplicate detection, transaction rollback, allowance handling, and batch failures. I removed my old development database so the next run can initialise the revised schema. Full integration testing on my Chromebook is still pending.

## 13 December 2026

1. **Project structure.** I reorganised the Settings, flashcard creation, quiz and statistics modules. I renamed `statistics/` to `stats/` to avoid a conflict with Python’s standard library and centralised Google Cloud URLs in `settings/helpers/link.py`.
2. **Settings.** I simplified configuration handling by removing unnecessary file path arguments and reusing the same monthly word limit validation. I also reviewed first-run initialisation and interface language switching.
3. **API key management.** I separated local key retrieval from online verification. New keys are verified before saving, with separate messages for verification and storage failures. A failed verification returns the user to the settings menu.
4. **Translation allowance.** Single-word and batch translation now share the same function for displaying local allowance warnings and links to Google Cloud quotas, pricing and billing.
5. **Documentation.** I updated the project file structure and continued working on the English and Traditional Chinese user guides and Google Cloud API setup instructions.

## 18 December 2026

1. **Batch refactoring.** I reviewed `batch.py` with ChatGPT and decided to keep only `enter_batch()` in the entry-point module. I prefer short files with clear responsibilities, even when a helper is used by only one workflow.

2. **Helper organisation.** I reorganised the flashcard creation helpers into `single/` and `batch/`. Batch creation can reuse individual flashcard operations, while batch-specific functions remain in their own directory. The translation API remains shared by both workflows.

3. **Batch reports.** I separated TXT processing, report data structures, terminal output, and batch execution into `txt.py`, `report.py`, `show.py`, and `run.py`. I also introduced `BatchReport` alongside `WordListReport` to keep the results of inspection and execution organised.

4. **Progress and error handling.** I added progress feedback during batch translation and improved the handling of unexpected translation errors. I updated both English and Traditional Chinese messages to explain why a batch stopped.

## 19 December 2026

1. **Project organisation.** I renamed `settings/` to `set/` and `docs/` to `doc/`. I also moved the Python database modules into `data/helpers/`, renamed `open.py` to `open_db.py` and `transfer.py` to `transfer_db.py`, and updated their imports and file paths. I wanted database files, imported files, exported files and implementation details to have clearly defined locations.

2. **TXT file selection.** I realised that asking users to enter a file path might be inconvenient for people unfamiliar with terminal commands. I introduced `data/import/` and added numbered file selection, directory refresh and manual path entry. A local `.gitignore` keeps the directory available after cloning while excluding personal word lists from version control.

3. **Testing batch inspection.** I manually tested word lists containing blank lines, repeated spellings, existing flashcards, punctuation, symbols, numbers and spaces. During testing, I noticed that skipping all flagged entries could return the user to the menu without explaining what had happened.

4. **Inspection reports.** I redesigned the inspection report so users can see how every line of the original TXT file is handled. The report groups blank lines, existing flashcards, clean entries, entries requiring attention, ineligible entries and duplicates. An entry with multiple warnings appears once with all applicable reasons.

5. **Entry validation.** I decided to keep the first occurrence of a repeated spelling and skip subsequent occurrences. Invalid entries are skipped individually so that users can continue with the remaining words. I also increased the maximum entry length from 20 to 50 characters to accommodate longer words in different languages.

6. **Translation confirmation.** I added entry counts and character counts to the batch selection prompt because Google Cloud Translation charges depend on the submitted text. Users can choose to translate only clean entries or include entries with warnings. Pressing Enter or entering 0 cancels the batch. The local monthly allowance continues to use word counts.

7. **Terminal interaction.** I simplified repeated prompts during single-word and batch creation. Existing flashcards can be skipped without displaying the translation settings again. Invalid selections can be followed by a shorter prompt, and the batch difficulty selection allows cancellation before translation begins.

8. **Data management.** I reviewed the existing JSON import and export functions and realised that they had not yet been connected to the terminal interface. I decided to place both operations under Data Management in Settings, since users are likely to need them when transferring their flashcards between computers.

9. **Shared file utilities.** I moved file discovery and selection into `data/helpers/files.py` so that TXT batch creation and JSON import can share the same interface. Each workflow remains responsible for interpreting its own file format.

10. **JSON transfer.** I added an export confirmation step showing the number of flashcards and the earliest and latest creation times. I retained the existing JSON format, which transfers flashcards and related words without preserving quiz history, original creation dates or personal settings.

11. **Testing and review.** ChatGPT tested the existing JSON import logic using an exported collection of three flashcards and a separate SQLite database. Importing the same collection twice created no duplicate cards. We also checked batch classification and character counting using a 30-line test file. The two translation options contained 11 entries with 96 characters and 20 entries with 188 characters respectively.

12. **Documentation.** I revised the file structure and module dependency documentation to reflect the reorganised directories, shared file selection and data management workflows.

## 20 December 2026

1. **Documentation organisation.** I reorganised the user documentation into `doc/en/` and `doc/zh/`. Both directories now use identical filenames, making it easier to maintain different language versions and add new languages in the future.

2. **Module dependencies.** I changed the dependency documentation to a bottom-up structure. Each module now lists the files that directly import it, together with the number of importers. This makes it easier to identify which parts of the application may be affected when modifying a shared module.

3. **Documentation navigation.** I updated the relative links between Markdown files and added return links to both READMEs. ChatGPT checked the internal links and identified one remaining reference to an old filename, which I corrected.


## 22 December 2026

1. **Quiz redesign.** I reorganised the spelling quiz into three independent modes: manual word selection, automatic review and selection by criteria. All three modes share the same quiz session and answer recording workflow.

2. **Automatic review.** After discussing research on memory retention and spaced repetition with ChatGPT, I introduced a review schedule based on previous answers and successful practice days, using the existing database without changing its schema.

3. **Selection criteria.** I simplified difficulty allocation and introduced automatic quota adjustments when cards are insufficient. Creation dates and answered attempts remain optional ranking preferences.

4. **Shared input validation.** I introduced reusable prompt functions in `set/helpers/prompts.py` and separated quiz-specific input rules into `quiz/helpers/prompts.py`. I will continue applying these shared functions across the application.

5. **Testing and documentation.** ChatGPT tested quiz selection, quota adjustments and bilingual workflows using isolated SQLite databases. I also prepared updates to the project structure, module dependencies and user guides.

## 23 December 2026

1. **Language reorganisation.** I reorganised the English and Traditional Chinese language files, introduced `common.json`, standardised message prefixes and removed unused entries. Each language now contains 258 keys across 11 files.

2. **Shared input validation.** I extended the shared prompt functions across Eng-Track, simplified repeated prompts and improved the consistency of cancellation and return options.

3. **Settings.** I separated translation languages from the monthly word limit, improved the settings menu and restricted the local monthly limit to 1–9,999 words.

4. **Development tools and testing.** I improved the language consistency checker. ChatGPT also tested bilingual workflows using temporary databases and identified several improvements to interface wording and error handling.

5. **Documentation.** I revised the Developer Guide, project file structure and bottom-up module dependency map to reflect the latest changes.

## 24 December 2026

1. **Final review before merging.** ChatGPT tested the English and Traditional Chinese settings, menu navigation and JSON transfer workflows. Exporting 41 cards into an empty database and importing the same file again produced no duplicates.

2. **Branch integration.** I merged the language refactoring work into the terminal edition and updated `master`. The three branches shared the same commit after the merge.

3. **Interface wording.** I revised the manual flashcard creation title in both languages to make it clearer that users can create a complete flashcard themselves.

## 25 December 2026

1. **Testing on another computer.** While testing Eng-Track on a different machine, I noticed several usability issues. I added a reminder explaining how to leave single-word translation and improved the spacing of the retry search screen.

2. **Shared helpers.** I started the `refactor-shared-helpers` branch. I introduced shared pagination, centralised application limits and unified the search rules used by flashcard editing and manual quiz selection.

3. **Spelling and JSON imports.** I improved Unicode handling in spelling assessment and JSON imports so that equivalent Unicode representations of the same spelling could be recognised consistently.

4. **Development tools.** I added tools for checking documentation links, generating module dependencies, previewing terminal screens and running development checks together. I also reorganised the preview menu to follow the application's main menu order.

## 26 December 2026

1. **Search and pagination.** I manually tested flashcard editing, quiz selection and retry searches. I changed quiz search results to display pre-quiz clues alongside spellings and added Enter as a shortcut for moving to the next page or returning to search from the last page.

2. **Bug fixes.** I discovered that returning from manual quiz search results could crash the application. I corrected the selection workflow, restored automatic review and improved JSON import validation and error reporting.

3. **Code organisation.** I removed redundant database queries, shared related-word lookups and simplified repeated menu operations. I also reorganised `set/helpers/` into modules with clearer names and responsibilities.

4. **Quiz navigation.** I decided that returning from the quiz preview should preserve manually selected cards. I also added quiz IDs at the beginning and end of each session, including interrupted quizzes. Retries now display both their own ID and the original quiz ID.

5. **Visual identity.** I introduced new illustrations for the project documentation and updated the READMEs and Markdown files to use them.

## 27 December 2026

1. **Input handling.** After encountering a `UnicodeDecodeError` during automatic review, I improved the shared input functions so that unreadable input could be handled safely without crashing the application or accidentally accepting a default option.

2. **JSON merging.** I redesigned how matching flashcards combine clues, notes and related words. I tested importing two different meanings of `study` and confirmed that repeating the import did not duplicate their content. Literal plus signs such as those in `C++` are also preserved.

3. **Flashcard validation.** I unified input rules across manual creation, Google translation, batch creation, editing and JSON imports. I introduced a shared validation module, applied the 50-character limit to spellings and related words, and allowed individual invalid cards to be skipped with an explanation.

4. **Code and interface review.** I simplified repeated application code, reviewed shared language messages and improved menu navigation in both languages. I made Enter and `0` interchangeable wherever appropriate and clarified error messages and cancellation behaviour.

5. **Offline testing.** I introduced `dev_tools/sandbox.py` to run Eng-Track with temporary data and simulated Google responses. I tested a batch containing four translations and confirmed that three cards were saved while one invalid translation was reported and skipped. I also improved the existing development tools.

## 28 December 2026

1. **Regression tests.** I added 16 automated tests covering flashcard validation, spelling assessment, quiz navigation, JSON merging and offline workflows. I wanted these tests to protect the application against problems we had already encountered during development.

2. **Developer documentation.** I updated the Developer Guide, project file structure and module dependency map. I also added `DevTools.md` to document the six development tools, their commands and the automated testing workflow.

3. **User documentation.** I revised the English and Traditional Chinese User Guides to reflect the current application behaviour, including flashcard validation, search navigation, quiz controls, JSON transfers and database backups.

4. **Quiz design.** I updated both versions of `QuizDesign.md` with practical examples explaining successful practice days, review intervals, difficulty quota adjustments and selection priorities. I also clarified which scheduling decisions were informed by memory research and which remain subject to evaluation through regular use.

5. **Development checks.** I ran `python3 dev_tools/check.py` successfully. All 16 regression tests passed, together with the syntax checks, dependency checks, 16 Markdown files and 284 message keys across 11 files per language.

## 29 December 2026

1. **Local data.** I added a database lock and excluded personal exports from Git. Removing the retry relationship table left four tables. Each quiz keeps its own code across time zones.

2. **Flashcards.** I separated card forms from database operations. Creation, editing, TXT input and JSON transfers now share `card_validation.py`. Spellings and related words must include a letter and exclude invisible characters and emoji.

3. **Translation.** I moved setup and allowance checks for both modes into `prepare_web.py` and clarified batch errors. With three words left, the sandbox accepted three and blocked four before sending. Only non-blank translations count, even if a card is rejected.

4. **Project layout.** I grouped the three quiz modes under `quiz/new/`. They share `quiz/helpers/session.py` with retries. I updated the file tree and import examples, including the new quiz paths.

5. **Verification.** I expanded the regression suite from 16 to 32 tests. All checks passed. I still plan to test a fresh installation on another computer.

## 30 December 2026

1. **Starting a quiz.** I wanted to browse a word list without accidentally starting a quiz. All three modes and retries now require `Y` to start. Once I have selected every card or reached 50, I can view the list once and then start or cancel.

2. **Small collections.** With only two cards in my collection, setting difficulty quotas and ranking preferences felt unnecessary. In *Choose by criteria*, I now pick just the quiz size when I have one or two cards.

3. **Shared prompts.** I put choices on separate lines and reused the same search prompt for editing cards, picking quiz words and finding past quizzes.

## 31 December 2026

1. **Quiz history.** I decided to keep one spelling per card. In schema v4, correcting a spelling updates past quizzes without changing the original marks. Deleting a card removes its questions from scores and statistics.

2. **Related words.** I wondered why the JSON importer needed to handle links when SQLite already had triggers. The importer records new relationships. SQLite connects the cards once both exist.

3. **Shared code.** Manual entry and single-word translation now share `ask_spelling()`. Card creation and JSON import use `insert_card()`, and quiz results and retries share `get_quiz_items()`.

4. **Menus.** I followed the quiz menu's example and mapped option numbers to functions in the home, settings, card creation and data management menus.

5. **Verification.** I ran `dev_tools/check.py`. All 35 tests passed, and both interface languages had 297 message keys.
