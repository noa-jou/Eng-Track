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

1. I tested the translation settings and asked for the defaults to be written into `.env` on the first run. The monthly limit starts at 2,000 words, and the translation direction starts at English (`en`) to Traditional Chinese (`zh-TW`). Users can change either language independently of the interface language.
2. I made my first real translation requests from the terminal. Google returned `學習` for both `study` and `studying`, and Eng-Track recognised `STUDY` as an existing card. Checking SQLite revealed a detail I would have missed on screen. When I typed `+ing`, the card saved only `+ing`. I want it to save `學習+ing` so I can keep the translation and add my own spelling clue. I also want a chance to add related words before saving.
3. I exported three cards to JSON and imported them into a temporary database. Importing the same file twice added zero cards the second time, and exporting the copy produced the same data as the original. We also tested three harder cases. A deleted related card survives the transfer as a spelling, imported links can be merged while keeping my existing hint, and an invalid second card rolls back the whole import.
4. I wanted the TXT checker to tell me exactly which lines to fix. For example, if `study`, `STUDY`, and `sTuDy` appear on lines 1, 2, and 4, the report should list all three. A line over 20 characters, including spaces, blocks the batch. An apostrophe in `don't` or a space in `Thank you` can be intentional, so the checker asks for confirmation and preserves the text.
5. I ran `python3 test_schema.py` on my Chromebook. All 21 tests passed, including the three JSON transfer tests and three TXT validation tests. The next step is to connect the reviewed TXT list to translation and keep the original line number if a word comes back without a translation.