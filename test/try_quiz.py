from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from card.add.card_manual_entry import enter_card
from data.open import open_database
from quiz.quiz import record_answer, start_quiz


def ask_question(db, quiz_id, card):
    card_id, spelling, clue, hint, level = card

    answer = input(f"{clue}\nYour spelling: ")
    correct = answer.strip().casefold() == spelling.casefold()
    record_answer(db, quiz_id, spelling, correct=correct)

    print("Correct!" if correct else f"Wrong: The spelling is {spelling}.")
    if hint:
        print(f"More about the word: {hint}")

    rows = db.execute(
        "SELECT spelling FROM card_related_words WHERE card_id = ? ORDER BY spelling",
        (card_id,),
    )
    related_words = [word for (word,) in rows]

    if related_words:
        print("Related word(s): " + ", ".join(related_words))

    while True:
        choice = input(
            f"Current level: {level}. Press Enter to keep it, \n"
            "or choose a level (1 = Easy, 2 = Medium, 3 = Hard): "
        ).strip()

        if choice == "":
            return
        if choice in ("1", "2", "3"):
            with db:
                db.execute(
                    "UPDATE cards SET level = ? WHERE id = ?",
                    (int(choice), card_id),
                )
            return
        print("Please enter 1, 2, 3, or press Enter.")


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "practice.sqlite"

        with closing(open_database(path)) as db:
            print("Create two flashcards for this practice quiz.")
            card_ids = [enter_card(db), enter_card(db)]

            # This fresh demo database contains exactly the two cards just entered.
            cards = db.execute(
                """
                SELECT id, spelling, pre_quiz_hint, post_answer_hint, level
                FROM cards ORDER BY id
                """
            ).fetchall()

            print("\nWords in this quiz:")
            for card_id, spelling, clue, hint, level in cards:
                print(f"  {spelling} (level {level})")

            while input("Press Enter to start. ").strip():
                print("Leave the line empty and press Enter.")

            quiz_id = start_quiz(db, card_ids)
            print("\033[2J\033[3J\033[H", end="", flush=True)

            try:
                for number, card in enumerate(cards, start=1):
                    print(f"\nQuestion {number} of {len(cards)}")
                    ask_question(db, quiz_id, card)
            except KeyboardInterrupt:
                print("\nQuiz stopped.")
            else:
                print("\nQuiz complete.")
                return

        # For this demo, reopen the file to check what survived the interruption.
        with closing(open_database(path)) as db:
            print("Saved quiz record:")
            for spelling, result in db.execute(
                """
                SELECT spelling_at_start, result FROM quiz_items
                WHERE quiz_id = ? ORDER BY spelling_at_start
                """,
                (quiz_id,),
            ):
                label = {None: "unanswered", 0: "incorrect", 1: "correct"}[result]
                print(f"  {spelling}: {label}")


if __name__ == "__main__":
    main()