<p align="center">
  <img src="docs/assets/eng-track-logo.png"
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

[Compare the original desktop edition with the new terminal edition](docs/Desktop-vs-Terminal.md)

With help from ChatGPT, I’m keeping a development journal as I rebuild Eng-Track. It records what I decided, what I tried, and how I checked that each part worked.

[Development journal and database milestones](docs/DevelopmentJournal.md)

## Features

- **Run on Linux, macOS, and Windows.** The terminal edition is designed for all three platforms. The same Python program stores your cards locally using `sqlite3`. You can create cards by hand and practise spelling offline. Only Google translation needs an internet connection.
- **Build your own word collection.** Write your own quiz clue or get a translation with your Google Cloud Translation API key. Press Enter to keep the translation, start with `+` to add a clue, or type a replacement. To create cards in batches, put one word per line in a TXT file and review the list before translation.
- **Choose your practice language.** In Settings, you can change both the source and target languages to any pair Google Translation supports. For manual cards, you can write the word and clue in the languages of your choice. The interface is available in English and Traditional Chinese, independently of the languages you practise.
- **Find a card and refine its clues.** Search by spelling, clue, related word, or creation date, then choose the field you want to edit. For example, you can add `studying` as a related word on your `study` card. If you later create a card for `studying`, the two cards link automatically.
- **Practise spelling in short sessions.** Each quiz includes up to 50 words. Set counts for Easy, Medium, and Hard words, or pick individual cards yourself. Eng-Track fills the remaining places and can favour older or newer cards, or words you’ve practised more or less often. After each answer, you can review your note and related words and adjust the difficulty.
- **Keep your progress when you stop.** Each answer is saved as you go. Words you haven’t reached stay marked as unanswered, and accuracy counts only answered questions. The retry menu is in development. It will let you repeat a whole quiz, practise mistakes from a completed quiz, or try the words you didn’t reach in an unfinished one. Each retry gets a new quiz ID, so the original result stays intact.
- **Take your collection with you.** Export your cards and related words together as JSON and import them on another computer. Overlapping backups merge matching cards, so importing the same file twice won’t create duplicates. Your API key stays on your device.

## Modifications and commercial use

Copyright © Noa Jou. 
You’re welcome to modify Eng-Track for personal use, including translating the interface or adding another interface language. But, if you plan to use the original or a modified version for commercial purposes, please notify me first.