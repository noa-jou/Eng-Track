from cards import create_card

def enter_card(db):
    """Prompt for one flashcard, save it, and return its ID."""
    print("\nCreate a flashcard")

    while True:
        spelling = input("Which word would you like to practise spelling? ").strip()
        if not spelling:
            print("Type a word to start your card.")
            continue

        existing = db.execute(
            "SELECT id FROM cards WHERE spelling = ? COLLATE NOCASE",
            (spelling,),
        ).fetchone()
        if existing is None:
            break
        print(f"You already have a card for '{spelling}'. Try another word.")

    clue = input("What clue should the quiz show before you spell the word? ").strip()
    while not clue:
        clue = input("Enter a clue, such as a meaning or translation: ").strip()

    hint = input(
        "What would you like to see after you answer?\n"
        "Enter an example sentence or a note, or press Enter to skip: "
    ).strip() or None

    level = input("How hard is this word for you to spell? (1 = Easy, 2 = Medium, 3 = Hard): ").strip()
    while level not in ("1", "2", "3"):
        level = input("Please type 1, 2, or 3: ").strip()

    print(f"\nYou can link '{spelling}' to another form or a word you often confuse it with.")
    print("Type one related word and press Enter to add it. It can have its own card later.")
    print("When you're done, leave the line empty and press Enter to save the card.")
    related_words = []
    while True:
        word = input("Related word: ").strip()
        if not word:
            break
        if word.casefold() == spelling.casefold():
            print("Choose a different word. A card cannot link to itself.")
            continue
        related_words.append(word)

    card_id = create_card(
        db, spelling, clue, int(level), post_answer_hint=hint,
        related_words=related_words,
    )
    print(f"Saved your flashcard for '{spelling}'.")
    return card_id