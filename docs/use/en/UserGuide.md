<p align="center">
  <img src="../../pic/8.png" width="150" height="150" alt="Eng-Track">
</p>

# Eng-Track User Guide

[繁體中文](../zh/UserGuide.md) · [Installation Guide](Installation.md)

## 1. Getting started

Open a terminal in the Eng-Track folder and run `python3 eng-start.py`.
On Windows, use `py -3 eng-start.py`.

Enter the number beside the menu option you want and press Enter.

To switch to Traditional Chinese, choose
**Settings → Interface language → 繁體中文**.

| I want to… | Home menu |
| --- | --- |
| Change languages, set up translation or back up cards | [Settings](#2-settings) |
| Add a word or a whole list | [Create flashcards](#3-creating-flashcards) |
| Find, change or delete a card | [Edit flashcards](#4-finding-and-editing-flashcards) |
| Practise spelling | [Spelling quiz](#5-spelling-quizzes) |
| Repeat a quiz or practise missed words | [Retry a quiz](#6-retrying-a-quiz) |
| Check my progress | [Statistics](#7-statistics) |

For your first quiz, choose
**Create flashcards → Create a complete flashcard manually**.

Then return home and choose
**Spelling quiz → Automatic review**.

Both work offline.

## 2. Settings

**Interface language** controls the menus.
Choose the source and target languages under **Google translation languages**.

Set up your API key using the
[Google Translation Setup Guide](GoogleAPISetUp.md).

The monthly word limit counts successful translations on this device.

**Google bills by character. The local limit cannot cap your charges.**

### Export and import flashcards

Open **Settings → Local database management**.

- Export saves all your cards as a JSON file in `data/export/`.
- To import, place an Eng-Track JSON export in `data/import/` and select it from the list.

Spelling matches are case-sensitive during import.

Matching cards combine clues, notes and related words
and keep the higher difficulty.

### Preserving your learning history

JSON excludes original creation dates, quiz history and settings.

To keep your learning history, close Eng-Track
and back up `data/eng-track.sqlite`.

Check private notes before sharing cards.
Keep `.env` private because it may contain your API key.

## 3. Creating flashcards

| Method | How to use it |
| --- | --- |
| Manual entry | Write your clue and note. Finish the related-word list with a blank line to save. |
| Single-word translation | Translate a word with Google, then keep or edit the translation. |
| TXT batch | Place a UTF-8 text file in `data/import/` with one word or phrase per line. |

If only one group is available, press `Y` to select it.
With both groups, `Y` selects entries without warnings and `N` selects both.

Choosing a difficulty starts translation.

## 4. Finding and editing flashcards

Choose **Edit flashcards**.

Press Enter to browse all cards or search by spelling,
clue, note, related word or date added.

Search ignores case.
Use `YYYY`, `YYYYMM` or `YYYYMMDD` for dates.

Open a card and choose a field.
After saving, the updated card is displayed.
Press `0` to return to the results or Enter to search again.

See [Pre-quiz clues and post-answer notes](CardHints.md).

**Deleting a card also removes its past quiz results.**

## 5. Spelling quizzes

| Mode | How it works |
| --- | --- |
| Pick individual words | Choose each word yourself. |
| Automatic review | Practise words selected from your answer history. |
| Choose by criteria | Select by difficulty, date added and number of previous answers. |

Each quiz has up to 50 questions.

See [Quiz Design](QuizDesign.md) for details.

Press `Y` at the start prompt.

A blank answer counts as incorrect.

Enter `0` at the spelling prompt to stop and leave
the current and remaining questions unanswered.

## 6. Retrying a quiz

Press Enter to browse past quizzes or search by year,
month, date or full quiz ID, such as `20261226-03`.

Press `Y` to confirm the quiz, `0` to return to the results,
or Enter to search again.

Each retry gets a new ID and preserves your earlier results.

## 7. Statistics

View your overall and daily progress, including card counts,
quiz completion, questions answered and accuracy.

Only answered questions count towards accuracy.

---

[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md)