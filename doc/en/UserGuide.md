# Eng-Track User Guide

Eng-Track is a terminal-based vocabulary learning application that lets you
build your own flashcard collection, practise spelling and track your progress.

You decide which words to learn, how to remember them and when to practise them again.

The main learning features work offline. Automatic translation is an optional
service provided by Google Cloud Translation.

[繁體中文使用手冊](../zh/UserGuide.md)

## Contents

1. [Getting started](#1-getting-started)
2. [Settings](#2-settings)
3. [Creating flashcards](#3-creating-flashcards)
4. [Finding and editing flashcards](#4-finding-and-editing-flashcards)
5. [Spelling quizzes](#5-spelling-quizzes)
6. [Retrying a quiz](#6-retrying-a-quiz)
7. [Statistics](#7-statistics)
8. [Backups and privacy](#8-backups-and-privacy)

## 1. Getting started

See the [Installation Guide](Installation.md) for installation instructions.

Open a terminal in the Eng-Track project directory and run:

```bash
python3 eng-start.py
```

The home menu provides six main features.

| Option | Feature | Purpose |
| --- | --- | --- |
| 1 | Settings | Manage preferences, translation settings and flashcard data. |
| 2 | Create flashcards | Create flashcards manually or with automatic translation. |
| 3 | Edit flashcards | Find, edit or delete flashcards. |
| 4 | Spelling quiz | Configure a spelling practice session. |
| 5 | Retry | Practise words from previous quizzes. |
| 6 | Statistics | Review your learning progress. |

### Navigation

Enter the number or command beside an option and press Enter.

- Enter `0` to go back or cancel where indicated.
- Press Enter to accept a default value, skip an optional field or cancel, as indicated.
- Enter `Y` or `N` to answer confirmation questions.
- Press `Ctrl+C` to interrupt the application.

If you are new to Eng-Track, try creating a few flashcards manually before
starting your first spelling quiz.

### Selecting a file

Eng-Track provides a shared directory for importing files.

```text
Eng-Track/data/import/
```

Place your TXT or JSON files in this directory. Eng-Track lists the files
supported by the current operation.

| Input | Action |
| --- | --- |
| File number | Select a file |
| `R` | Refresh the file list |
| `M` | Enter a file path manually |
| `0` or Enter | Go back |

You can add files while the application is running and enter `R` to refresh
the list.

## 2. Settings

Open Settings to manage your preferences and flashcard collection.

### Interface language

Eng-Track supports English and Traditional Chinese.

Changing the interface language does not affect existing flashcards or
your translation language settings.

### Automatic translation

You can connect Eng-Track to Google Cloud Translation using your own API key.

The Settings menu allows you to:

- Add, replace or remove an API key.
- Change the source and target languages.
- Adjust the monthly word limit.
- Read the Google Cloud Translation setup guide.

The default translation settings are:

| Setting | Default |
| --- | --- |
| Source language | English (`en`) |
| Target language | Traditional Chinese (`zh-TW`) |
| Monthly word limit | 2,000 words |
| API key | Not configured |

Single-word and batch translations share the same local monthly allowance.

Eng-Track records successful translations by entry. Google Cloud Translation
charges depend on the number of characters submitted and the applicable pricing.

The local allowance cannot determine your remaining Google Cloud free usage
or actual charges.

See the [Google Cloud Translation Setup Guide](GoogleAPISetUpGuide.md)
for configuration and billing information.

### Data Management

Open **Settings → Data Management** to import or export flashcards.

Both operations work offline and require no API key.

#### Exporting flashcards

1. Select **Export flashcards to a JSON file**.
2. Review the flashcard count and the earliest and latest creation times.
3. Enter `Y` to export, or enter `N` or press Enter to cancel.

The exported JSON file is saved in:

```text
Eng-Track/data/export/
```

Each filename includes the export date and time so you can keep multiple
copies of your collection.

#### Importing flashcards

1. Place a JSON file exported by Eng-Track in `data/import/`.
2. Select **Import flashcards from a JSON file**.
3. Select a file or enter its path manually.
4. Enter `Y` to confirm the import.

You can import flashcards into an empty collection or merge them with
existing flashcards.

When a flashcard already exists, Eng-Track will:

- Preserve existing non-empty clues and notes.
- Add missing clues, notes and related words.
- Keep the higher difficulty level.

After importing, Eng-Track displays the number of new flashcards added.

## 3. Creating flashcards

Eng-Track provides three ways to create flashcards.

1. Manual entry.
2. Single-word translation with Google.
3. Batch translation from a TXT word list.

### Understanding a flashcard

| Field | Example |
| --- | --- |
| Spelling | `study` |
| Pre-quiz clue | `學習` |
| Post-answer note | `I study English every day.` |
| Difficulty level | `2` |
| Related words | `studying`, `studied`, `studies` |

The **pre-quiz clue** appears before you answer a spelling question.

The **post-answer note** appears after you submit your answer. You can use
it for example sentences, grammar notes, pronunciation reminders or other
learning material.

### Difficulty levels

Choose a difficulty level according to how difficult you find the spelling.

| Level | Difficulty |
| --- | --- |
| 1 | Easy |
| 2 | Medium |
| 3 | Hard |

You can change the difficulty later when editing a flashcard or reviewing
an answer during a quiz.

### Manual entry

Enter a word and a pre-quiz clue, then follow the prompts to complete
the flashcard.

A clue can be a translation, a definition, a personal reminder or a question.

For example:

| Field | Content |
| --- | --- |
| Spelling | `umbrella` |
| Pre-quiz clue | `Something you carry when it rains.` |
| Post-answer note | `Remember the double l.` |

If the flashcard already exists, Eng-Track will ask you to enter another word.

### Single-word translation

Enter a word and review the translation direction and remaining monthly
allowance.

After confirmation, Eng-Track requests a translation from Google Cloud
Translation and suggests it as the pre-quiz clue.

You can accept, extend or replace the suggestion.

For example, suppose Google translates `light` as `光`.

| Your input | Saved clue |
| --- | --- |
| Enter | `光` |
| `+輕的` | `光+輕的` |
| `光線` | `光線` |

Complete the remaining fields to save the flashcard.

A successful translation counts towards your local allowance even if
you subsequently cancel flashcard creation.

### Batch translation from a TXT file

You can create multiple flashcards from an existing word list.

#### Preparing a word list

Create a UTF-8 plain text file containing one word or short phrase per line.

```text
apple
banana
well-known
ice cream
study
studying
```

Save the file with a `.txt` extension, place it in `data/import/` and
select it from the batch creation menu.

#### Reviewing the inspection report

Eng-Track inspects the complete file before translation and displays
the original line numbers and classification results.

| Category | Behaviour |
| --- | --- |
| Blank lines | Skipped automatically. |
| Existing flashcards | Skipped automatically. |
| New entries without warnings | Eligible for translation. |
| New entries requiring attention | Entries containing spaces, punctuation or symbols. You can choose whether to include them. |
| Ineligible entries | Skipped automatically. |
| Repeated entries | The first occurrence is kept and subsequent occurrences are skipped. |

An entry is ineligible for translation if it:

- Exceeds 50 characters after trimming surrounding whitespace.
- Contains a tab or another control character.
- Contains no letters, such as `12345` or `!!!`.

An entry with multiple warnings is counted only once.

#### Choosing what to translate

Eng-Track displays the estimated number of entries and characters for
each option before translation.

| Input | Action |
| --- | --- |
| `Y` | Translate only new entries without warnings. |
| `N` | Include new entries requiring attention. |
| `0` or Enter | Cancel the entire batch. |

Google Cloud Translation charges depend on the number of characters
submitted. Spaces and punctuation also count as characters.

#### Starting the batch

After checking the remaining allowance, choose one difficulty level for
the entire batch.

Enter `1`, `2` or `3` to begin translation. Enter `0` or press Enter
to cancel.

Eng-Track displays the current progress during translation.

```text
[1/3] apple
[2/3] banana
[3/3] orange
```

Each successful translation becomes the pre-quiz clue of a new flashcard.

Flashcards are saved individually. If the batch stops early, previously
saved flashcards are retained.

The final report shows the number of cards created and lists failed,
skipped, unsaved and unsent entries.

You can review and update individual flashcards through Edit Flashcards.

### About translation quality

Automatic translations are provided by Google Cloud Translation.

A word may have different meanings depending on its context. Review and
adjust translations according to your learning needs.

### Related words

You can record relationships between words.

- Different forms, such as `study` and `studying`.
- Synonyms, such as `large` and `big`.
- Antonyms, such as `accept` and `reject`.
- Easily confused words, such as `affect` and `effect`.

Enter one related word at a time and press Enter. Leave the field empty
and press Enter to finish.

A related word can be recorded before it has its own flashcard.
Eng-Track automatically links the two flashcards when both exist.

## 4. Finding and editing flashcards

Open Edit Flashcards to browse and organise your collection.

### Finding a flashcard

You can search by spelling, pre-quiz clue, post-answer note, related word
or creation date.

Leave the search field empty and press Enter to browse all flashcards.

Partial spelling searches are supported. For example, searching for
`apple` can find `apple`, `Apple` and `pineapple`.

| Search | Results |
| --- | --- |
| `2026` | Flashcards created in 2026 |
| `202612` | Flashcards created in December 2026 |
| `20261212` | Flashcards created on 12 December 2026 |

### Editing a flashcard

Select a flashcard to change:

- Its spelling.
- The pre-quiz clue.
- The post-answer note.
- The difficulty level.
- Related words.

### Deleting a flashcard

Select the flashcard and confirm deletion.

If the deleted word is also a related word on another flashcard,
its spelling may remain in that flashcard's related word list.

Editing or deleting a flashcard does not rewrite previously recorded
quiz answers.

## 5. Spelling quizzes

Open Spelling Quiz to configure a practice session.

### Choosing what to practise

A quiz can contain up to 50 words, depending on the size of your collection.

You can choose:

- The number of words.
- The number of words from each difficulty level.
- Whether to prioritise older or more recently created flashcards.
- Whether to prioritise frequently or rarely practised words.
- Specific flashcards to include.

You can also select a few words yourself and let Eng-Track choose the
remaining words.

### Before the quiz

Eng-Track displays the selected words and their difficulty distribution
so you can review them before starting.

Each quiz receives a unique identifier, such as `20261213-01`.

Press Enter when you are ready to begin.

### During the quiz

Read the pre-quiz clue and enter the corresponding word.

After submitting your answer, you can review the correct spelling,
your result, the post-answer note and related words.

You can also adjust the difficulty level or press Enter to keep the
current level.

### After the quiz

Review your results to identify words that need more practice.

Eng-Track saves each answer as you progress. If you leave a quiz early,
submitted answers are retained and the remaining questions are recorded
as unanswered.

## 6. Retrying a quiz

Open Retry to find and practise previous quizzes.

| Search | Results |
| --- | --- |
| `2026` | Quizzes from 2026 |
| `202612` | Quizzes from December 2026 |
| `20261213` | Quizzes from 13 December 2026 |
| `20261213-01` | A specific quiz |

Select a quiz to review its words and recorded results.

Depending on the original results, you can practise:

- All words.
- Incorrect and unanswered words.
- Unanswered words only.
- Incorrect words only.

Each retry creates a new quiz with its own identifier.
The original quiz results are retained.

## 7. Statistics

Open Statistics to review your overall progress and today's activity.

### Overall progress

- Total flashcards.
- Total quizzes.
- Completed and incomplete quizzes.
- Total spelling questions answered.
- Overall spelling accuracy.

### Today's activity

- New flashcards and word relationships.
- Quizzes started and completed.
- Spelling questions answered.
- Spelling accuracy.

### Understanding your accuracy

Accuracy is calculated using the questions you have answered.

For example, suppose a quiz contains ten questions. You answer six
correctly, answer two incorrectly and leave two unanswered.

Your accuracy is 6 ÷ 8 = 75%.

Unanswered questions do not reduce your accuracy.

A quiz that continues past midnight is recorded under the day it started.

## 8. Backups and privacy

Eng-Track stores your learning data on your computer.

### Backing up your flashcards

Open **Settings → Data Management → Export flashcards** to create
a JSON copy of your collection.

This is suitable for transferring, sharing or merging flashcard collections.

### Backing up your learning history

To preserve flashcards, creation dates, quiz history and individual
answer results, close Eng-Track and copy the following database file.

```text
data/eng-track.sqlite
```

Store the backup in a safe location outside the application directory.

### Choosing a backup method

| Information | JSON export | SQLite backup |
| --- | :---: | :---: |
| Spellings, clues and notes | Yes | Yes |
| Difficulty levels | Yes | Yes |
| Related words | Yes | Yes |
| Original creation times | No | Yes |
| Quiz history | No | Yes |
| Answer results | No | Yes |
| Personal settings | No | No |
| API key | No | No |

New flashcards created through JSON import receive their creation time
at the time of import.

### Personal settings

Personal preferences, the API key and local translation usage are stored in:

```text
.env
```

The API key is stored in plain text. Keep this file private and avoid
publishing or sharing it.

### Privacy and third-party services

Manual flashcard creation, editing, importing, exporting and spelling
practice work offline.

When using automatic translation, the selected text and translation
language settings are sent to Google Cloud Translation.

Avoid submitting confidential or sensitive personal information.

Before sharing a JSON collection, check that its clues and personal
notes are suitable for sharing.

Remember to back up your learning data regularly.