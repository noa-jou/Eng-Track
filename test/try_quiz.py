from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from data.open import open_database
from data.quiz_history import quiz_results
from quiz.session import run_quiz


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "practice.sqlite"
        with closing(open_database(path)) as db:
            with db:
                card_ids = []
                for spelling, clue in (("study", "學習"), ("pencil", "鉛筆")):
                    cursor = db.execute(
                        """
                        INSERT INTO cards (spelling, pre_quiz_hint, level)
                        VALUES (?, ?, 1)
                        """,
                        (spelling, clue),
                    )
                    card_ids.append(cursor.lastrowid)

            quiz_id = run_quiz(db, card_ids)
            if quiz_id is None:
                return

        with closing(open_database(path)) as db:
            print("\nSaved results after reopening the database:")
            for spelling, result in quiz_results(db, quiz_id):
                label = {None: "unanswered", 0: "incorrect", 1: "correct"}[result]
                print(f"  {spelling}: {label}")


if __name__ == "__main__":
    main()
