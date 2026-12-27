"""Run development checks without starting Eng-Track."""

import subprocess
import sys

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    """Run every check and return a nonzero exit status on failure."""

    failed = False
    files = [ROOT / "eng-start.py"]

    for folder in (
        "card",
        "data/helpers",
        "quiz",
        "set",
        "stats",
        "dev_tools",
    ):
        files.extend((ROOT / folder).rglob("*.py"))

    # Check Python syntax without running the application.
    for path in files:
        try:
            compile(path.read_bytes(), str(path), "exec")

        except (SyntaxError, OSError) as error:
            print(path, error)
            failed = True

    print("Syntax", "FAIL" if failed else "PASS", flush=True)

    if failed:
        return 1

    checks = [
        [f"dev_tools/{name}.py"]
        for name in ("check_lang", "check_docs", "dependencies")
    ]

    # Run automated tests when the test directory exists.
    if (ROOT / "dev_tools/tests").is_dir():
        checks.append(
            ["-m", "unittest", "discover", "-s", "dev_tools/tests"]
        )

    else:
        print("SKIP tests (dev_tools/tests not created)", flush=True)

    for args in checks:
        code = subprocess.run(
            [sys.executable, "-B", *args],
            cwd=ROOT,
        ).returncode

        print("FAIL" if code else "PASS", *args, flush=True)

        failed |= code != 0

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
