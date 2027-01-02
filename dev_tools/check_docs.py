"""Check Eng-Track's local Markdown links, images and heading anchors."""

import re
from functools import cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"

LINK = re.compile(
    r"""(?:\]\(\s*|^ {0,3}\[[^\]]+\]:\s*)(?:<([^>]+)>|([^\s)>]+))"""
    r"""|\b(?:src|href)\s*=\s*["']([^"']+)""",
    re.I,
)


@cache
def lines(path):
    """Ignore fenced examples and inline code."""

    result = {}
    fence = None

    for n, line in enumerate(
        path.read_text(encoding="utf-8-sig").splitlines(), 1
    ):
        if marker := re.match(r"^\s*(`{3,}|~{3,})", line):
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence):
                fence = None

        elif not fence:
            replace = r"\1" if line.startswith("#") else ""
            result[n] = re.sub(r"`([^`]+)`", replace, line)

    return result


@cache
def anchors(path):
    """Match the ordinary GitHub-style headings used here."""

    ids = set()

    for line in lines(path).values():
        if m := re.match(r"^#{1,6}\s+(.+)", line):
            base = re.sub(
                r"[^\w -]", "", m[1].strip().lower()
            ).replace(" ", "-")

            name, i = base, 0

            while name in ids:
                i += 1
                name = f"{base}-{i}"

            ids.add(name)

    return ids


def valid(source, link):
    """Check a local link with case-sensitive filenames."""

    url = urlsplit(link)

    if url.scheme or url.netloc:
        return True

    target = source if not url.path else source.parent

    for part in Path(unquote(url.path)).parts:
        if part == "..":
            target = target.parent

        elif target.is_dir() and any(
            p.name == part for p in target.iterdir()
        ):
            target = target / part

        else:
            return False

        if not target.resolve().is_relative_to(ROOT):
            return False

    if target.suffix.lower() == ".md" and url.fragment:
        return target.is_file() and unquote(url.fragment) in anchors(target)

    return target.exists()


def tree_errors():
    """Check the project tree in FileStructure.md."""

    path = DOC / "dev" / "FileStructure.md"
    label = path.relative_to(ROOT)

    try:
        rows = path.read_text(encoding="utf-8-sig").splitlines()
        start = rows.index("Eng-Track/") + 1
        end = rows.index("```", start)

    except (OSError, ValueError):
        yield f"{label}: Cannot read the project tree."
        return

    stack = []

    for number, line in enumerate(rows[start:end], start + 1):

        if not line.strip(" │"):
            continue

        match = re.match(
            r"^((?:│   |    )*)[├└]── (\S+)",
            line,
        )

        if not match or len(match[1]) // 4 > len(stack):
            yield f"{label}:{number}: Invalid tree entry."
            continue

        depth = len(match[1]) // 4
        name = match[2]

        stack[depth:] = [name.rstrip("/")]
        target = ROOT.joinpath(*stack)

        found = (
            target.is_dir()
            if name.endswith("/")
            else target.is_file()
        )

        if not found:
            yield f"{label}:{number}: Missing {'/'.join(stack)}"


def main():
    """Check paired guides and their local links."""

    names = [
        {f.name for f in (DOC / "use" / lang).glob("*.md")}
        for lang in ("en", "zh")
    ]

    if not any(names):
        raise SystemExit("No guides found in docs/use/en or docs/use/zh.")

    errors = [
        f"Unpaired guide: {n}"
        for n in sorted(names[0] ^ names[1])
    ]
    
    errors.extend(tree_errors())

    docs = [*ROOT.glob("README*.md"), *DOC.rglob("*.md")]

    for path in docs:
        for number, line in lines(path).items():
            for angle, md, html in LINK.findall(line):
                link = angle or md or html
                if not valid(path, link):
                    errors.append(f"{path.relative_to(ROOT)}:{number}: {link}")

    if errors:
        raise SystemExit("\n".join(errors))

    print(f"OK: {len(docs)} Markdown files.")


if __name__ == "__main__":
    main()
