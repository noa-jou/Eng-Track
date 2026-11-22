from contextlib import closing

from database import open_database
from quiz import record_answer, start_quiz


def main():
    with closing(open_database(":memory:")) as db:
        with db:
            card_id = db.execute(
                """
                INSERT INTO cards (spelling, pre_quiz_hint, post_answer_hint, level)
                VALUES (?, ?, ?, ?)
                """,
                ("confident", "An adjective meaning sure of yourself",
                 "I feel confident about my spelling.", 2),
            ).lastrowid
            db.execute(
                "INSERT INTO related_words (card_id, related_spelling) VALUES (?, ?)",
                (card_id, "confidence"),
            )

        spelling, clue, hint, level = db.execute(
            """
            SELECT spelling, pre_quiz_hint, post_answer_hint, level
            FROM cards WHERE id = ?
            """,
            (card_id,),
        ).fetchone()

        print(f"Quiz range: {spelling} (level {level})")
        while input("Press Enter to start.").strip() != "":
            print("Leave the line empty and press Enter.")
        quiz_id = start_quiz(db, [card_id])
        print("\033[2J\033[3J\033[H", end="", flush=True)

        answer = input(f"\n{clue}\nYour spelling: ")
        correct = answer.strip().casefold() == spelling.casefold()
        record_answer(db, quiz_id, spelling, correct=correct)

        print("Correct!" if correct else f"Wrong: The spelling is {spelling}.")
        if hint:
            print(f"More about the word: {hint}")

        for (word,) in db.execute(
            "SELECT spelling FROM card_related_words WHERE card_id = ?",
            (card_id,),
        ):
            print(f"Related word(s): {word}")

        while True:
            choice = input(f"Current level: {level}. \nPress Enter to keep it, or choose a level \n(1 = Easy, 2 = Medium, 3 = Hard): ").strip()
            if choice == "":
                break
            if choice in ("1", "2", "3"):
                with db:
                    db.execute(
                        "UPDATE cards SET level = ? WHERE id = ?",
                        (int(choice), card_id),
                    )
                break
            print("Please enter 1, 2, 3, or press Enter.")


if __name__ == "__main__":
    main()