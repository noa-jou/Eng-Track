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