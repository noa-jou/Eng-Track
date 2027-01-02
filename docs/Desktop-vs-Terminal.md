<p align="center">
  <img src="./pic/9.png"
       width="150"
       height="150"
       alt="logo">
</p>

# Eng-Track: Desktop and Terminal Editions Compared

The original Eng-Track let me turn a whole article into a vocabulary list. I still like that idea. What kept me from using it regularly was the work between finishing an article and starting a spelling quiz. The terminal edition changes where I spend that effort.

The desktop edition is preserved under the `legacy-desktop` tag. The comparison below reflects the design planned for the `terminal-app` branch.

| When I want to... | Original desktop edition | Planned terminal edition |
| --- | --- | --- |
| Collect words from an article | I could import the whole text at once. That was convenient, although the parser could split `don't` into `don` and `t`. | I’ll choose which words to keep and type them individually or prepare a list with one word per line. This takes more effort up front. |
| Start a spelling quiz | I had to rate imported words on a five-point scale before I could practise them. | I’ll choose one of three levels when I create a card. Once I save it, it’ll be ready for a quiz. I can adjust the level after trying to spell the word. |
| Remember a difficult word form | Reducing words to their base forms helped remove duplicates, but it could also remove the spelling that had caught my attention. | I’ll keep the exact form I want to practise and decide which words to link to it. I can edit those connections later. |
| Review my progress | Charts made patterns easy to see at a glance. They also added plotting libraries to the desktop package. | A text summary will show which words I spelled correctly, which I missed, and which I left unanswered. I’ll lose the visual overview, but I’ll be able to start a new quiz with the words I missed. |
| Set up the app | The Windows edition required external CSV files, and I had to set up the database before first use. Dictionary lookup depended on the layout of a third-party webpage. | I’ll be able to create cards and practise offline with Python and a local SQLite database. Automatic translation will be optional. The target platforms are Linux, macOS, and Windows. |

## Why the trade-off works for me

The biggest improvement for me is being able to keep both a word and the connection I made while learning it. If I struggle to spell `studying`, I want to practise that exact form. I can add `study` as a related word even before it has a card of its own. I can also link `confidence` and `confident` simply because I keep mixing them up. Both connections are useful to me for different reasons.

Typing more by hand is a deliberate choice. By the time I’ve written a clue and thought of a related word, I’ve already practised the spelling once. The old edition made it easy to collect a lot of words in one sitting. These days, I’d rather finish reading with five cards I’ve thought about and can practise tomorrow.

## Most importantly

In the original project, I used web scraping. For the rebuild, I want to use translation services through their official APIs and respect the work of the people who maintain them. Anyone who enables automatic translation will use their own API key and be responsible for any charges. Eng-Track will show how many characters it expects to send. The key will stay out of JSON exports, so I can share my flashcards and the links between them without sharing my API key.

---

[Return to README](https://github.com/noa-jou/Eng-Track/blob/main/README.md) | [返回繁體中文首頁](https://github.com/noa-jou/Eng-Track/blob/main/README.zh-TW.md)