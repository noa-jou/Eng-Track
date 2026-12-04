# Eng-Track Development Journal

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