<p align="center">
  <img src="docs/assets/eng-track-logo.png"
       width="100"
       height="100"
       alt="An inky cat paw print on an open English–Chinese dictionary">
</p>

# Eng-Track

[繁體中文版](README.zh-TW.md)

Eng-Track began with a familiar experience. I would see an English word and think, "I know this one." Then I would try to write it and discover that I couldn't spell it. The word had left a trace in my memory. I wanted somewhere to keep it and a reason to come back and try again.

Eng-Track was my first GitHub project and the first project that made me feel like a software engineer. I showed it at job interviews, and it helped me get my first job offer as a software engineer. It also earned me the **Arctic Code Vault Contributor** badge through the 2020 GitHub Archive Program. I'm grateful for what this little program brought into my life.

I'm now rebuilding Eng-Track as a personal spelling notebook for the terminal. The idea is simple: save a word, write a clue that means something to you, and see if you can spell it the next time it comes up.

## Planned features

- **Build your own collection.** Enter a word and write your own clue, or use your Google Cloud Translation API key to get a translation you can edit. To add several words at once, put them in a plain-text file, one word per line.
- **Find and refine your cards.** Search by word, clue, related word, or creation date. If a clue gives away the answer, you can rewrite it. You can also record a related word before it has a card of its own.
- **Practise spelling in short sessions.** Choose up to 50 words based on how well you know them, when you added them, or how often you've been quizzed on them. You can also select individual words yourself. After each answer, press Enter to keep the word's current familiarity level, or enter a new level.
- **Keep your progress when you stop.** Eng-Track will save each answer as you go. If you stop halfway through, your accuracy will be based on the questions you answered. Later, you can start a new quiz with the words you didn't reach or retry the words you missed in a completed quiz.
- **Take your collection with you.** Import and export your cards and the links between them as JSON. Your API key stays out of the export.

## How the terminal edition is designed to run

The terminal edition is being developed for **Linux, macOS, and Windows**. On each platform, the same Python program will display prompts in a terminal and read what you type. Python's `sqlite3` module will store your cards in a local database file, so you can add cards by hand and practise spelling offline without setting up a database server. Only automatic translation will need an internet connection.

I plan to test the application on all three operating systems to verify support. The interface will be available in Traditional Chinese (the default) and English.

## Why I'm rebuilding Eng-Track

Returning to Eng-Track years later, I can see plenty of room for improvement. I still want to keep track of the words I come across. What has changed is my understanding of what would make me open the app again tomorrow.

[Compare the old desktop and this new terminal editions](docs/Desktop-vs-Terminal.md)

With help from ChatGPT, I'm also keeping a development journal as I rebuild the project. It records the decisions I make, what I try, and how I check that each part works.

[Development journal and database milestones](docs/DevelopmentJournal.md)