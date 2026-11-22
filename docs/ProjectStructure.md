# Eng-Track file guide

This guide describes the terminal edition as of 22 November 2026. We’ll review the filenames once the main features are in place.

## Where to make a change

| If you want to… | Open | What it does |
| --- | --- | --- |
| Change what learners see when creating a card | `card_entry.py` | `enter_card()` checks for duplicates and asks for the spelling, quiz clue, optional note, difficulty level, and related words. It passes those values to `create_card()`. |
| Change how a card is saved | `cards.py` | `create_card()` saves the card and its related words together, then returns the card ID. |
| Change how Eng-Track opens a database | `database.py` | `open_database()` opens a SQLite connection and sets up a new database when needed. |
| Change how data is stored or words link automatically | `schema.sql` | Defines the tables, constraints, views, and triggers. For example, when `studying` gets its own card, a trigger connects it to any card that already lists it as a related word. |
| Change how quizzes, retakes, or statistics work | `quiz.py` | Starts quizzes, saves answers, finds missed or unanswered cards for retakes, and counts how many answers were submitted and how many were correct. |
| Change what learners see during the quiz demo | `try_quiz.py` | Runs a one-card spelling quiz. It shows the preview, clears the terminal, asks for an answer, displays feedback, and offers a level change. It calls `quiz.py` to start the quiz and save the result. |
| Check the database and quiz rules | `test_schema.py` | Contains the automated tests for card relationships, quiz history, retakes, and scoring. |

## What you can run today

From the project root:

- `python3 test_schema.py` runs the automated tests.
- `python3 try_quiz.py` starts the interactive quiz demo. It uses an in-memory database, so each run starts fresh.

## Documentation and assets

| Path | Purpose |
| --- | --- |
| `README.md` | Introduces Eng-Track in English. |
| `README.zh-TW.md` | Introduces Eng-Track in Traditional Chinese. |
| `docs/Desktop-vs-Terminal.md` | Compares the original desktop edition with the planned terminal edition. |
| `docs/DevelopmentJournal.md` | Records what Noa and ChatGPT worked on and how they reached design decisions. |
| `docs/assets/eng-track-logo.png` | The project icon used in the README. |

Python creates `__pycache__/` automatically when it imports modules. You can ignore that directory when working on the app.