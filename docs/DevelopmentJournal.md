<p align="center">
  <img src="./pic/7.png"
       width="150"
       height="150"
       alt="Eng-Track">
</p>

# Eng-Track Development Journal

[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md) | [返回繁體中文首頁](https://github.com/noa-jou/Eng-Track/blob/main/README.zh-TW.md)

---

## Development milestones

| Period | Main focus |
| --- | --- |
| 18–26 November 2026 | Planning, database design and early prototypes |
| 1–6 December 2026 | Connecting the main features into a working application |
| 7–20 December 2026 | Code organisation, translation and data management |
| 22–24 December 2026 | Quiz redesign, language files and shared input handling |
| 25–29 December 2026 | Usability, bug fixes, development tools and regression tests |
| 30–31 December 2026 | Simplification, usability and documentation |
| 1–2 January 2027 | Manual testing, interface refinements and pre-release checks |
---

## 18 November 2026

1. **The initial plan.** I wrote an outline for rebuilding Eng-Track
   as a terminal application. I wanted to keep the parts of the
   original desktop edition that I found useful and reconsider the
   features that had made it inconvenient to use regularly.

2. **Reviewing the requirements.** I asked ChatGPT to review my
   outline for potential bugs and missing requirements. It raised
   questions about situations I had not described clearly. I
   explained how I wanted the application to behave, and we revised
   the plan together.

3. **Documentation.** ChatGPT helped draft and edit the English and
   Traditional Chinese READMEs. I decided to document the differences
   between the desktop and terminal editions separately. We also
   started this development journal to record our collaboration,
   design decisions and testing process.

## 21 November 2026

1. **Database design.** ChatGPT drafted the SQLite schema and initial
   tests. I reviewed the relationships between flashcards, related
   words and quiz history. I also questioned whether every typed
   answer needed to be stored and whether a separate migration file
   was necessary at this stage.

2. **Related words.** I explained that deleting the flashcard for
   `studying` should still leave `studying` as a related word on the
   `study` card. ChatGPT turned this example into a database test.
   I ran all seven initial tests successfully and checked that saved
   data survived reopening the database.

3. **Quiz results.** We agreed on three possible outcomes for each
   question — correct, incorrect and unanswered. I tested a three-word
   quiz with one correct answer, one mistake and one unanswered
   question. The resulting accuracy was 50%, exactly as I intended.

4. **Further testing.** I asked ChatGPT to challenge the database
   design with more demanding cases, including editing existing cards
   and retrying unfinished quizzes. I added the proposed tests and
   ran them locally. All ten passed.

## 22 November 2026

1. **From SQL to Python.** ChatGPT helped turn my quiz design into
   Python code. While reviewing the implementation, I clarified how
   statistics should count answered questions across multiple quizzes
   and how unfinished attempts should be handled.

2. **Retrying a quiz.** I wanted to practise a word I had answered
   incorrectly even if I had left the original quiz unfinished.
   I revised a test to demonstrate this behaviour. ChatGPT updated
   the query, and I ran all 15 tests successfully.

3. **Trying the quiz myself.** I completed a one-word quiz in the
   terminal and refined the feedback shown after each answer. 
   I also checked that scrolling upwards could no longer reveal 
   the word list once the quiz had started.

4. **Manual flashcard creation.** I noticed that the form needed
   somewhere to enter related words. I added `studying` to the
   `study` card, then created a separate `studying` card without
   entering any related words. The two cards linked automatically.

## 23 November 2026

1. **Interrupted quizzes.** I tested a two-card quiz both to
   completion and with Ctrl+C halfway through. ChatGPT and I also
   revised the related-word prompts to make it clearer how to finish
   entering a list.

2. **Interface languages.** I chose English as the default language
   and requested separate English and Traditional Chinese message
   files. I wanted interface text to be maintainable independently
   of the Python code.

3. **Local settings.** ChatGPT helped implement the Settings menu and
   store the selected interface language and optional Google Cloud
   Translation API key in a local `.env` file.

4. **Verification.** I switched the interface to Traditional Chinese,
   checked that the API key screen displayed the correct messages
   and confirmed that my language preference survived a restart.
   Both language files contained matching message keys.

## 25 November 2026

1. **Setting up Google Cloud Translation.** I configured the service
   myself and initially ended up on the Gemini API key page. That
   experience made me realise how easily a beginner could become
   confused. I wanted the setup guide to provide direct links to
   the correct API and credentials pages.

2. **Understanding the charges.** When I looked for my remaining
   free translations, Google Cloud displayed a daily character quota
   marked “unlimited”. This still did not tell me how many words
   I could translate without incurring charges.

3. **A local monthly limit.** I decided that Eng-Track should allow
   users to set their own monthly word limit. The application would
   explain that this limit was maintained locally and direct users
   to Google Cloud for their actual usage and billing information.

## 26 November 2026

1. **First live translations.** I successfully created flashcards
   using the Google Cloud Translation API. The initial configuration
   used English as the source language, Traditional Chinese as the
   target language and a local monthly allowance of 2,000 words.

2. **Reviewing the creation process.** While testing translated
   cards, I realised that I sometimes wanted to keep Google's
   translation and append my own spelling clue. I also wanted to
   enter related words before saving the card.

3. **JSON transfers.** I exported three flashcards and imported them
   into another database. Their relationships remained intact.
   Importing the same file again created no duplicate cards.

4. **Batch creation.** We developed an initial TXT inspection process
   that identified repeated spellings, long entries and other
   potential problems while preserving the original line numbers.

5. **Testing.** I ran an offline batch demonstration containing
   12 entries. Ten cards were created and two simulated translations
   failed. I also confirmed that I could cancel before sending any
   requests. All 21 automated tests passed.

---

## 1 December 2026

1. **Connecting the application.** I organised the Python files by
   feature and connected Settings and all three flashcard creation
   methods to `eng-start.py`. I could finally navigate between these
   features from the same terminal application.

2. **Manual testing.** I switched the interface language,
   created a card manually and checked how duplicate spellings and
   cancellation were handled.

3. **Related words across creation methods.** I added `studying` as
   a related word on the `study` card, then created `studying` and
   `pencil` from a TXT file. The batch-created `studying` card
   automatically linked back to `study`.

4. **Overlapping JSON imports.** Importing two partly overlapping
   collections exposed a problem with missing hints and difficulty
   levels. I corrected the merge behaviour and verified that
   repeating the import made no further changes.

## 4 December 2026

1. **Terminal navigation.** I found it difficult to tell which menu
   level I was on. I introduced lines of dashes above each screen,
   beginning with `-` for Home and adding another dash at each
   deeper level.

2. **Completing translated cards.** I discovered that selecting a
   difficulty saved a translated card before I could add related
   words. Manual and translated cards began sharing the same
   completion process. I also added the ability to append text
   to Google's translation.

3. **Integrating tested code.** I moved translation code from the
   experimental scripts into the application. The three creation
   methods began sharing duplicate checks and card-saving operations.

4. **Editing flashcards.** I introduced numbered editing fields and
   nine search results per page, leaving `0` available for navigation.
   I tested searching by creation date and confirmed that edited
   clues appeared immediately in the results.

5. **Translation usage.** I tested the monthly counter using both
   simulated and live requests. Translating `lantern` reduced my
   remaining allowance from 1,000 to 999 words.

## 5 December 2026

1. **Building a quiz.** I connected spelling quizzes to the home
   menu. With only eight cards in my collection, I initially wondered
   what had happened to the 50-word limit. I revised the screen to
   show both the collection size and the maximum quiz size.

2. **Choosing words.** I wanted to select important words myself
   before allowing Eng-Track to fill the remaining places. I also
   introduced preferences for older or newer cards and words I had
   practised more or less frequently.

3. **Reading the terminal.** Several prompts wrapped awkwardly in
   smaller terminal windows. I shortened the questions, separated the 
   choices and introduced clearer headings for each stage of quiz setup.

4. **Saving progress.** I completed a five-word quiz and tested
   another interrupted attempt. After reopening the database,
   answered and unanswered questions retained their correct states.
   I also confirmed that retries preserved the original results.

## 6 December 2026

1. **Finding an earlier quiz.** A quiz ID alone did not help me
   recognise which quiz I wanted to retry. I introduced date-based
   searches and a screen showing the correct, incorrect and
   unanswered words before choosing a retry.

2. **Statistics.** I added separate summaries for overall performance
   and today's progress. Accuracy included answered questions only.
   I decided that a quiz should belong to the day it started, even
   if it continued past midnight.

3. **Interface wording.** I reviewed the English and Traditional
   Chinese message files side by side and shortened prompts for
   smaller terminal windows.

4. **Manual testing.** I prepared a 20-word TXT file to test searching
   and navigation across three pages of results.

---

## 7–12 December 2026

1. **Code organisation.** I divided Settings and flashcard creation
   into smaller modules. ChatGPT reviewed their dependencies and
   helped resolve circular imports, outdated function calls and
   duplicated logic.

2. **Translation and database access.** We separated translation
   requests from configuration handling and shortened the lifetime
   of database connections. Saving a card and its related words
   became a single transaction.

3. **Spelling and search.** I decided that `Apple` and `apple`
   could represent different words. We adopted case-sensitive
   spelling comparisons and Unicode NFC normalisation while keeping
   searches more forgiving.

4. **Batch processing.** I questioned whether inspecting a short TXT
   file required loading every saved spelling into memory. We revised
   the database queries and improved allowance checks and failure
   reporting.

5. **Verification.** ChatGPT ran isolated SQLite checks and simulated
   translation requests covering duplicate detection, transaction
   rollback, allowance handling and batch failures.

## 13 December 2026

1. I reorganised several application modules and renamed
   `statistics/` to `stats/` to avoid a conflict with Python's
   standard library.

2. I simplified configuration handling and separated local API key
   retrieval from online verification.

3. We consolidated translation allowance warnings and Google Cloud
   links. I also revised the setup instructions and project
   documentation.

## 18 December 2026

1. After reviewing `batch.py` with ChatGPT, I decided that the file
   should contain only `enter_batch()`. I prefer short files with
   clear responsibilities.

2. ChatGPT drafted separate helpers for TXT inspection, report
   structures, terminal output and batch execution. I reviewed
   their names and decided which operations could be shared with
   single-card creation.

3. We improved progress reporting and explained unexpected batch
   interruptions in both interface languages.

## 19 December 2026

1. I reorganised the project directories and introduced
   `data/import/`. I wanted users to select files by number without
   needing to understand terminal file paths.

2. My manual tests exposed confusing batch behaviour. ChatGPT helped
   redesign the inspection report so that every line in the original
   TXT file could be accounted for.

3. I increased the spelling limit to 50 characters and requested
   both entry counts and character counts before translation.
   Invalid entries would be skipped individually.

4. I placed JSON import and export together under Settings.
   ChatGPT helped consolidate file selection and prepare an export
   confirmation screen.

5. ChatGPT tested repeated JSON imports in an isolated database.
   I continued testing the terminal workflows and updated the
   project documentation.

## 20 December 2026

1. I reorganised the bilingual documentation into separate language
   directories with matching filenames.

2. I wanted the dependency map to show which parts of the application
   would be affected by changes to a shared module. We reorganised
   it from the bottom up.

3. ChatGPT checked the Markdown links and identified an outdated
   filename. I corrected it and improved navigation between documents.

---

## 22 December 2026

1. **Rethinking quiz selection.** After asking ChatGPT how the
   existing selection algorithm worked, I realised that describing
   it as random could give users the wrong impression. I proposed
   three separate modes — choosing individual words, automatic
   review and selection by criteria.

2. **Automatic review.** I asked ChatGPT to consider research on
   memory retention and spaced repetition. It proposed a schedule
   based on previous answers and successful practice days. I adopted
   the approach, with the intention of evaluating it through regular
   use.

3. **Difficulty quotas.** I defined how users should allocate
   questions and how Eng-Track should compensate when a particular
   difficulty had too few cards. ChatGPT helped develop and test
   the selection algorithm.

4. **Shared input handling.** I noticed that several features were
   validating user input in similar ways. I suggested introducing
   common prompt functions while keeping quiz-specific rules
   separate.

5. **Testing.** ChatGPT tested quiz selection, quota adjustments
   and bilingual workflows using isolated SQLite databases.

## 23 December 2026

1. **Language files.** I wanted message keys to be alphabetically
   sorted and identifiable by filename. ChatGPT prepared a migration
   script, which I reviewed and ran on a separate Git branch.

2. **Shared messages.** We introduced `common.json` and extended
   shared input validation across the application. I manually tested
   invalid selections, repeated prompts and language switching.

3. **Settings.** I separated translation languages from the monthly
   word limit. After testing unusually large values, I decided to
   restrict the local monthly limit to 1–9,999 words.

4. **Development tools.** ChatGPT helped improve the language checker
   and reviewed bilingual workflows. I removed unused messages,
   leaving 258 keys across 11 files per language.

5. **Documentation.** I updated the Developer Guide, project file
   structure and module dependency map.

## 24 December 2026

1. ChatGPT reviewed the bilingual settings, navigation and JSON
   transfer workflows. Reimporting a collection of 41 cards produced
   no duplicates.

2. I integrated the language refactoring work into the terminal
   edition and updated `master`. All three branches shared the
   same commit.

3. I revised the manual flashcard creation title in both languages
   to make its purpose clearer.

## 25 December 2026

1. **Testing on another computer.** I had already prepared a GitHub
   release when I began noticing usability problems on another
   machine. I decided to spend more time reviewing the application.

2. **Shared helpers.** I started the `refactor-shared-helpers`
   branch. ChatGPT proposed shared pagination, centralised limits
   and common search rules. I reviewed the suggestions and selected
   the changes I wanted to introduce.

3. **Spelling and JSON imports.** ChatGPT helped investigate problems
   with Unicode handling and prepared revisions to spelling
   assessment and JSON validation.

4. **Development tools.** ChatGPT drafted tools for checking
   documentation, generating dependency maps, previewing terminal
   screens and running development checks together.

5. **Preview navigation.** I found the original preview menu
   unintuitive and requested that its organisation follow the
   application’s main menu.

## 26 December 2026

1. **Manual testing.** I tested all three search workflows and
   discovered that returning from manual quiz selection could
   crash the application. ChatGPT helped diagnose the problem
   and prepare the correction.

2. **Search behaviour.** I wanted quiz search results to display
   pre-quiz clues alongside spellings. I also introduced Enter
   as a shortcut for advancing through pages or returning from
   the final page.

3. **Code review.** ChatGPT identified redundant queries and repeated
   menu operations. I applied the proposed simplifications and
   renamed several helpers so that I could remember their
   responsibilities more easily.

4. **Quiz navigation.** I requested that returning from a quiz
   preview preserve manually selected cards. I also wanted quiz IDs
   displayed at the beginning and end of each attempt, including
   interrupted quizzes.

5. **Project illustrations.** I introduced new illustrations and
   updated the READMEs and supporting documents.

## 27 December 2026

1. **Unexpected input.** I encountered a `UnicodeDecodeError` during
   automatic review. ChatGPT investigated the failure and helped
   revise the shared input functions to recover without accidentally
   accepting a default option.

2. **Merging flashcards.** I proposed an example involving two
   different meanings of `study`. I wanted both meanings and both
   example sentences to survive an import. ChatGPT developed the
   merging logic, and I tested repeated imports.

3. **Special characters.** The word `C++` raised another question.
   How could we distinguish a literal plus sign from a separator
   between hints? We developed a quoting convention and revised
   the validation rules for flashcards.

4. **Development priorities.** I divided the remaining work into
   five stages covering bug fixes, simplification, user experience,
   development tools and documentation. I wanted the main
   application to be reliable before expanding its testing tools.

5. **Offline sandbox.** ChatGPT drafted `sandbox.py`. I tested a
   batch of four simulated translations and confirmed that three
   cards were saved while one invalid translation was reported
   and skipped.

## 28 December 2026

1. **Regression tests.** I wanted automated tests to protect against
   problems we had already encountered. ChatGPT drafted 16 tests
   covering flashcards, quizzes, JSON transfers and the sandbox.
   I added them to the repository and ran them successfully.

2. **Development documentation.** I requested a separate guide
   explaining every development tool and its commands. ChatGPT
   helped prepare `DevTools.md` and revise the developer
   documentation.

3. **User documentation.** We updated both User Guides and expanded
   `QuizDesign.md` with practical examples of review intervals,
   difficulty quotas and selection preferences.

4. **Verification.** I ran the combined development checks.
   All 16 automated tests passed, together with the syntax,
   language, documentation and dependency checks.

## 29 December 2026

1. **Another review.** I asked ChatGPT to revisit the earlier stages
   of development. I was concerned that later changes might have
   undone previous improvements. We addressed simultaneous database
   access, invalid translations and hidden characters in spellings.

2. **Permanent quiz IDs.** ChatGPT pointed out that changing time
   zones could affect dynamically generated quiz IDs. I had assumed
   that each ID was permanently assigned when a quiz began.
   I proposed storing the quiz code directly in SQLite.

3. **Independent retries.** I questioned whether a retry needed
   a permanent relationship with its original quiz. After discussing
   the alternatives, I decided that every attempt should be
   independent. We removed the additional relationship table.

4. **Shared responsibilities.** I reviewed flashcard validation,
   database operations and translation preparation with ChatGPT.
   We consolidated shared operations, and I chose `prepare_web.py`
   for translation setup and allowance checks.

5. **Verification.** I reviewed the revised project layout and ran
   the development checks. The regression suite had grown to
   32 passing tests.

## 30 December 2026

1. **Starting a quiz.** I wanted to browse a word list without
   accidentally beginning a quiz. I decided that all three quiz
   modes and retries should require an explicit `Y` to start.

2. **Small collections.** Testing with only two flashcards made me
   question the usefulness of several setup questions. I requested
   that unnecessary difficulty quotas and ranking preferences be
   skipped for very small collections.

3. **Consistent controls.** I preferred individual choices on
   separate lines and wanted similar actions to use the same
   wording. ChatGPT helped revise the quiz controls and consolidate
   shared interface messages.

## 31 December 2026

1. **Simplifying quiz history.** I decided that storing a second
   copy of each spelling in quiz history was unnecessary.
   ChatGPT helped revise the schema and database queries.
   Correcting a spelling now updates its appearance in earlier
   quizzes without changing the original marks. Deleting a card
   removes its questions from scores and statistics.

2. **Questioning complexity.** I asked ChatGPT to review the
   application for redundant data, duplicated logic and unnecessary
   functions. I reviewed each suggestion individually and asked
   for explanations before agreeing to changes. My priority was
   to keep the application simple enough to maintain myself.

3. **Editing merged hints.** I questioned how users could edit
   individual meanings after importing and merging flashcards.
   ChatGPT proposed a revised editing workflow, which I tested
   in the sandbox. I also shortened the Traditional Chinese User
   Guide and requested separate bilingual guides for card hints.

4. **Testing with an empty database.** While testing on another
   machine, I noticed that several menus offered actions that
   could not be performed. I asked ChatGPT to identify similar
   situations throughout the application. We reviewed which
   choices could be omitted and which decisions should remain
   with the user, particularly when translation charges were
   involved.

5. **Improving maintenance.** After repeatedly arranging language
   keys by hand, I asked whether this could be automated.
   ChatGPT proposed and tested a `--sort` option for
   `check_lang.py`, while keeping ordinary checks read-only.
   We also revised the developer documentation and this journal
   to make the development process and our individual
   contributions clearer.

---

## 2 January 2027

1. **Publishing the documentation.** I decided to publish the
   documentation through GitHub Pages so readers could navigate
   the guides more easily. With guidance from ChatGPT, I renamed
   `doc/` to `docs/`, prepared the landing page and updated
   the images and links.

2. **Reconsidering quiz selection.** During manual testing, I
   realised that even a collection of two flashcards could
   benefit from selection preferences. I revised the rules
   so that creation date preferences become available with
   two or more cards, and answer count preferences become
   available once quiz history contains a question.

3. **Making navigation predictable.** I distinguished returning
   to search results from starting a new search. I also chose
   `L` for listing selected words throughout manual quiz
   selection. An explicit `Y` remains necessary to start
   a quiz.

4. **Keeping the interface simple.** I adjusted the wording and
   layout of several prompts and made related-word editing
   return to the updated flashcard after saving. When ChatGPT
   suggested adding another language key, I questioned whether
   an existing shared message could serve the same purpose.
   We reused it and removed another unnecessary key.

5. **Verification.** I applied the changes and updated the
   existing regression tests. ChatGPT reviewed the submitted
   code and verified the revised behaviour in both interface
   languages, including small collections, interrupted quizzes,
   pagination and the 50-card selection limit. All 35 automated
   tests passed. Manual acceptance testing is still in progress.