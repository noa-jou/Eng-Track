# Eng-Track User Guide

Eng-Track is a terminal-based flashcard application that helps you build your own vocabulary collection, practise spelling, and keep track of your learning progress.

You decide which words to learn, how to remember them, and when to practise them again.

All learning features are available offline. Automatic translation is optional and provided by Google Cloud Translation.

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

For installation instructions, see [Installation](Installation.md).

Open a terminal in the Eng-Track project folder and run:

```bash
python3 eng-start.py
```

The home menu provides six main features.

| Menu | Feature | Purpose |
| --- | --- | --- |
| 1 | Settings | Manage your preferences, translation settings, and flashcard transfers. |
| 2 | Create flashcards | Add words manually or through automatic translation. |
| 3 | Edit flashcards | Find, update, or delete flashcards. |
| 4 | Spelling quiz | Create a personalised spelling quiz. |
| 5 | Retry a quiz | Practise words from previous quizzes. |
| 6 | Statistics | Review your learning progress. |

### Navigation

Follow the instructions displayed in the terminal.

Enter the number or command beside an option and press Enter.

- Enter `0` to go back or cancel where indicated.
- Press Enter to accept a default value or skip an optional field.
- Enter `Y` or `N` to answer confirmation questions.
- Press `Ctrl+C` to exit the application.

You can start by creating a few flashcards manually and taking your first spelling quiz.

## 2. Settings

Open Settings to customise Eng-Track and manage your flashcard collection.

### Interface language

Eng-Track supports English and Traditional Chinese.

You can change the interface language at any time without affecting your flashcards or translation languages.

### Automatic translation

If you prefer to look up translations automatically, you can connect Eng-Track to Google Cloud Translation using your own API key.

From Settings, you can:

- Read the built-in setup instructions.
- Add, replace, or remove an API key.
- Change the source and target languages.
- Adjust your monthly translation limit.

Eng-Track verifies your API key before saving it.

The default translation settings are:

| Setting | Default |
| --- | --- |
| Translate from | English (`en`) |
| Translate into | Traditional Chinese (`zh-TW`) |
| Monthly word limit | 2,000 words |
| API key | Not set |

Single-word and batch translations share the same local monthly allowance.

The allowance is calculated on your device. It cannot determine your remaining free usage or actual charges with the translation provider.

Google Cloud Translation is a third-party service and may involve additional charges.

For instructions on setting up an API key, managing translation quotas, and reviewing potential charges, see the [Google Cloud Translation Setup Guide](GoogleAPISetUpGuide.md).

### Exporting flashcards

Use Export to save your flashcard collection as a JSON file.

The exported collection includes your flashcards, their contents, difficulty levels, and related words.

You can use this file to:

- Keep a copy of your vocabulary collection.
- Transfer flashcards to another computer.
- Share vocabulary collections with other learners.
- Combine collections from different installations of Eng-Track.

Exported files are stored in `data/export/`.

Your API key, personal settings, and quiz history are excluded from the export.

### Importing flashcards

Use Import to load a JSON collection previously exported from Eng-Track.

You can import flashcards into an empty collection or combine them with your existing collection.

Eng-Track checks existing flashcards, merges relevant information, and skips unchanged entries.

For example, if you already have a flashcard for `study` and the imported collection contains additional related words, Eng-Track can add those relationships to your existing card.

You do not need to delete your current collection before importing another one.

## 3. Creating flashcards

Open Create flashcards to add new vocabulary.

Eng-Track provides three ways to create flashcards.

- Manual entry.
- Single-word translation.
- Batch translation from a TXT file.

### Understanding a flashcard

Each flashcard contains information that helps you remember and practise a word.

| Field | Example |
| --- | --- |
| Spelling | `study` |
| Pre-quiz clue | `學習` |
| Post-answer note | `I study English every day.` |
| Difficulty | `2` |
| Related words | `studying`, `studied`, `studies` |

The **pre-quiz clue** appears before you answer a spelling question.

The **post-answer note** appears afterwards. You can use it for example sentences, grammar explanations, pronunciation notes, or anything else you find helpful.

### Difficulty levels

Choose a difficulty based on how familiar you are with the spelling.

| Level | Difficulty |
| --- | --- |
| 1 | Easy |
| 2 | Medium |
| 3 | Hard |

You can change the difficulty later as you become more familiar with the word.

### Manual entry

Enter the spelling, write your own clue, and choose a difficulty level.

You can also add a post-answer note and related words.

Your clue does not have to be a translation. It can be a definition, a personal reminder, or a question.

For example:

| Field | Content |
| --- | --- |
| Spelling | `umbrella` |
| Pre-quiz clue | `Something you carry when it rains.` |
| Post-answer note | `Remember the double l.` |

Manual entry works entirely offline.

### Single-word translation (by Google)

Enter a word and review the translation direction and remaining monthly allowance.

After you confirm the request, Eng-Track retrieves a suggested translation from Google Cloud Translation and uses it as the pre-quiz clue.

You can accept, extend, or replace the suggestion.

For example, suppose `light` is translated as `光`.

| Your input | Saved clue |
| --- | --- |
| Press Enter | `光` |
| `+輕的` | `光+輕的` |
| `光線` | `光線` |

Complete the remaining fields to personalise your flashcard.

### Batch translation (by Google) from a TXT file

If you already have a vocabulary list, you can create multiple flashcards at once.

Prepare a UTF-8 plain-text file with one word per line.

```text
apple
banana
orange
pencil
study
studying
```

Enter the file path when prompted.

Eng-Track checks the file, identifies existing flashcards, and highlights entries that may need your attention.

Review the results and choose a difficulty level for the batch to begin translation.

Each successful translation is used as the pre-quiz clue for a new flashcard.

Successfully created flashcards are saved as the batch progresses.

If the process is interrupted, you can submit the same file again. Eng-Track skips flashcards that already exist.

You can personalise the newly created flashcards later through Edit flashcards.

### About translation quality

All automatic translations are provided by Google Cloud Translation.

Eng-Track does not independently verify these translations and makes no guarantee regarding their accuracy, completeness, or suitability for your learning needs.

A word may have several meanings depending on its context, and an automatically generated translation may not reflect the meaning you intend to learn.

You are encouraged to review the suggested translations and adjust them using your own knowledge or other reference materials.

### Related words

Related words help you organise vocabulary in a way that makes sense to you.

You might want to connect:

- Different forms of a word, such as `study`, `studied`, and `studying`.
- Words with similar meanings, such as `large` and `big`.
- Words with opposite meanings, such as `accept` and `reject`.
- Words you often confuse, such as `affect` and `effect`.

Enter one related word per line. Leave the line blank and press Enter when you have finished.

A related word does not need to have its own flashcard.

For example, you can add `studying` as a related word on the `study` flashcard today and create a separate `studying` flashcard next week.

Eng-Track automatically connects the two flashcards when both are available.

You can gradually build your own network of vocabulary as your collection grows.

## 4. Finding and editing flashcards

Open Edit flashcards to browse and organise your collection.

### Finding a flashcard

You can search by:

- Spelling.
- Pre-quiz clue.
- Post-answer note.
- Related word.
- Creation date.

Leave the search field blank and press Enter to browse all flashcards.

You do not need to remember the complete spelling.

For example, searching for `apple` can help you find `apple`, `Apple`, and `pineapple`.

You can also search using part of a date.

| Search | Results |
| --- | --- |
| `2026` | Flashcards created in 2026 |
| `202612` | Flashcards created in December 2026 |
| `20261212` | Flashcards created on 12 December 2026 |

Browse the results and select the flashcard you want to review.

### Editing a flashcard

You can update any of the following information.

- Spelling.
- Pre-quiz clue.
- Post-answer note.
- Difficulty level.
- Related words.

For example, you might add an example sentence after encountering a familiar word in a book, or lower its difficulty after learning how to spell it confidently.

You can also add or remove relationships between flashcards.

### Deleting a flashcard

Select a flashcard and confirm that you want to delete it.

If its spelling appears as a related word on another flashcard, that word can remain there even after the connection is removed.

Changes to your flashcards do not rewrite the answers recorded in previous quizzes.

## 5. Spelling quizzes

Open Spelling quiz to create a personalised practice session.

### Choosing what to practise

You can include up to 50 words in a quiz, depending on the size of your collection.

Choose:

- How many words to practise.
- How many words to include from each difficulty level.
- Whether to favour older or newer flashcards.
- Whether to favour frequently or less frequently practised words.
- Whether to select individual flashcards yourself.

You can combine these options to suit your learning goals.

For example, you could create a ten-word quiz containing:

| Difficulty | Number of words |
| --- | ---: |
| Easy | 2 |
| Medium | 3 |
| Hard | 5 |

Alternatively, you could select a few words you particularly want to practise and let Eng-Track choose the remaining words.

### Before the quiz

Eng-Track displays the selected words and their difficulty distribution before the quiz begins.

Take a moment to review them.

Each quiz receives an ID so that you can find it again later.

For example, the first quiz created on 13 December 2026 may have the following ID.

```text
20261213-01
```

Press Enter when you are ready to begin.

### During the quiz

Eng-Track displays the pre-quiz clue and asks you to spell the word.

After submitting your answer, you can review:

- Whether your answer was correct.
- The correct spelling.
- Your post-answer note.
- Related words.

You can also reassess the difficulty of the word after answering.

Enter a new difficulty level or press Enter to keep the existing one.

This allows your collection to reflect your progress as you learn.

### After the quiz

Review your results and identify the words that need more practice.

Eng-Track saves your answers as you progress through the quiz.

If you leave before finishing, your recorded answers remain available, and the remaining questions are marked as unanswered.

You can return to those words through Retry a quiz.

## 6. Retrying a quiz

Open Retry a quiz to revisit a previous practice session.

You can search for a quiz using its year, month, date, or complete quiz ID.

For example:

| Search | Results |
| --- | --- |
| `2026` | Quizzes from 2026 |
| `202612` | Quizzes from December 2026 |
| `20261213` | Quizzes from 13 December 2026 |
| `20261213-01` | A specific quiz |

Each result shows how many questions you answered and how many answers were correct.

```text
5/10 answered | 2/5 correct
```

Select a quiz to review its words and their previous results.

Depending on the available results, you can choose to practise:

- All words.
- Incorrect and unanswered words.
- Unanswered words only.
- Incorrect words only.

For example, if you answered eight out of ten questions and made three mistakes, you can focus on the three mistakes, finish the two unanswered questions, or practise all ten words again.

Each retry creates a new quiz with its own ID.

Your original results remain available so that you can compare your attempts over time.

## 7. Statistics

Open Statistics to review your overall progress and today's learning activity.

### Overall progress

You can review:

- The size of your flashcard collection.
- The total number of quizzes.
- Completed and incomplete quizzes.
- The number of spelling questions answered.
- Your overall spelling accuracy.

### Today's activity

You can also see how much you have accomplished today, including:

- New flashcards.
- New relationships between words.
- Quizzes started and completed.
- Spelling questions answered.
- Spelling accuracy.

### Understanding your accuracy

Eng-Track calculates accuracy using the questions you have answered.

For example, suppose a ten-word quiz has the following results.

| Result | Words |
| --- | ---: |
| Correct | 6 |
| Incorrect | 2 |
| Unanswered | 2 |

Your accuracy is 75% because you answered six of the eight attempted questions correctly.

Unanswered questions do not reduce your accuracy.

A quiz belongs to the day it started, even if you finish it after midnight.

## 8. Backups and privacy

Eng-Track stores your learning data locally on your computer.

You can choose how much information you want to preserve or transfer.

### Backing up your flashcards

Use Export in Settings to create a JSON copy of your flashcard collection.

You can restore or combine these flashcards later using Import.

This is useful when moving vocabulary between computers or sharing a collection with another learner.

### Backing up your learning history

If you want to preserve your flashcards, related words, quiz history, and previous results together, make a backup of your SQLite database.

Close Eng-Track before copying the database file.

```text
data/eng-track.sqlite
```

Keep the copy in a safe location outside the application folder.

### Choosing a backup method

| Information | JSON export | Database backup |
| --- | :---: | :---: |
| Flashcards | Yes | Yes |
| Clues and notes | Yes | Yes |
| Difficulty levels | Yes | Yes |
| Related words | Yes | Yes |
| Quiz history | No | Yes |
| Previous answers and results | No | Yes |
| Application preferences | No | No |
| API key | No | No |

### Personal settings

Eng-Track stores your application preferences, API key, and local translation usage in:

```text
.env
```

Your API key is stored in plain text.

Keep this file private and avoid including it in public repositories, screenshots, or shared project archives.

### Privacy and third-party services

You can create, edit, and practise flashcards without an internet connection.

When you use automatic translation, the words you submit and your translation language settings are sent to Google Cloud Translation.

The availability, pricing, translation quality, and data handling practices of this external service are controlled by Google and may change over time.

Avoid submitting confidential or sensitive information to an external translation service.

Remember to make regular backups of your learning data.