<p align="center">
  <img src="doc/assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="logo">
</p>

# Eng-Track

[繁體中文版](README.zh-TW.md)

Eng-Track began with a familiar moment. I would see an English word and think, “I know this one.” Then I would try to write it and realise I couldn’t spell it. The word had left a trace in my memory. I wanted somewhere to write it down and a reason to come back and try again.

Eng-Track was my first GitHub project and the first one that made me feel like a software engineer. I showed it at job interviews, and it helped me get my first software engineering job offer. It also earned me the **Arctic Code Vault Contributor** badge through the 2020 GitHub Archive Program. I’m still grateful for the opportunities this little program gave me.

When I came back to Eng-Track years later, I could see how much I could improve.

## Why I’m rebuilding Eng-Track

[Compare the original desktop edition with the new terminal edition](doc/Desktop-vs-Terminal.md)

With help from ChatGPT, I’m keeping a development journal as I rebuild Eng-Track. It records what I decided, what I tried, and how I checked that each part worked.

[Development journal and database milestones](doc/DevelopmentJournal.md)

[Current File Structure of this project](doc/FileStructure.md)

## Features

- **Cross-platform support —**  
The terminal version is designed for Linux, macOS, and Windows. The same Python codebase uses `sqlite3` to store flashcards locally. You can create flashcards manually and practise spelling offline. Only Google Cloud Translation requires an internet connection.

- **Choose the languages you want to practise —**  
You can change the source and target languages independently in Settings and practise with languages supported by Google Cloud Translation. When creating flashcards manually, you can write both words and clues in the languages of your choice.

- **Build your own vocabulary collection —**  
Write your own pre-quiz clues or use your Google Cloud Translation API key to retrieve translations. To create flashcards in batches, prepare a TXT file with one word per line and review the list before translation begins.

- **Find your flashcards and refine your clues over time —**  
Search by spelling, clue, related word, or creation date, then select the field you want to edit. For example, you can add `studying` as a related word to `study`. When you later create a flashcard for `studying`, the two cards are automatically linked.

- **Practise spelling whenever you have a few minutes —**  
Choose every word yourself, let Eng-Track arrange a review based on your learning history, or create a quiz using difficulty quotas and selection preferences. Automatic review uses spaced repetition to help you revisit words over time. Review your notes and related words after each answer.

- **Take a break without losing your progress —**  
Each answer is recorded immediately. Unanswered questions are marked as such and excluded from your accuracy calculation. The retry menu lets you repeat an entire quiz, revisit your mistakes, or practise only the words you have yet to answer.

- **Take your vocabulary collection with you —**  
Export your flashcards and related words together as a JSON file and import them on another computer. When importing overlapping collections, matching flashcards are merged. Importing the same collection again will not create duplicates.

## Modifications and commercial use

Copyright © Shin Jou (Noa). 

You’re welcome to modify Eng-Track for personal use, including translating the interface or adding another interface language. 

But, if you plan to use the original or a modified version for commercial purposes, notify me first.

## How to use 

Please follow the User Guide [here](doc/en/UserGuide.md).