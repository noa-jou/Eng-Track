"""Browse a list and pick a row by its number on the current page."""

from .app_limits import PAGE_SIZE
from .app_prompts import ask_choice


def render_card(number, row):
    """Show the spelling and pre-quiz clue in card search results."""

    _, word, clue = row

    return f"{number}. {word} — {clue}"


def pick_item(rows, messages, render, *, title, page=1, finish=None, line="---"):
    """Return (page, row), (page, None) to go back, or (page, 'Y') to finish."""

    if not rows:
        return 1, None

    pages = (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE
    page = max(1, min(page, pages))

    while True:
        start = (page - 1) * PAGE_SIZE
        items = rows[start:start + PAGE_SIZE]

        print(f"\n{line}")
        print(title)
        print(messages["common_page"].format(page=page, pages=pages))
        print()

        choices = {"0", ""}

        # Display the items on this page.
        for number, item in enumerate(items, 1):
            print(render(number, item))
            choices.add(str(number))

        print()

        # Display available navigation options.
        if page > 1:
            print(messages["common_previous_page"])
            choices.add("U")

        enter = messages["common_enter_option"]
        back = messages["common_back_to_search"]

        # Enter advances to the next page or returns to search.
        if page < pages:
            print(enter.format(option=messages["common_next_page"]))
            choices.add("N")
            default = "N"
        else:
            back = enter.format(option=back)
            default = "0"

        if finish:
            print(finish)
            choices.add("Y")

        print(back)
        print()

        key = ask_choice(
            messages["common_choose_option"], choices, messages
        ) or default

        if key == "U":
            page -= 1

        elif key == "N":
            page += 1

        elif key == "0":
            return page, None

        elif key == "Y":
            return page, "Y"

        else:
            return page, items[int(key) - 1]