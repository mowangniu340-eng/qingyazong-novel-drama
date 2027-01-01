#!/usr/bin/env python3
"""Count characters in novel chapter files.

Usage: count_chars.py FILE [FILE ...]
Reports total characters, non-whitespace characters, and CJK characters.
"""

import re
import sys
from pathlib import Path


def count(path: Path) -> tuple[int, int, int]:
    text = path.read_text(encoding="utf-8")
    total = len(text)
    non_space = len(re.sub(r"\s", "", text))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    return total, non_space, cjk


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: count_chars.py FILE [FILE ...]", file=sys.stderr)
        return 2
    for name in argv:
        path = Path(name)
        if not path.is_file():
            print(f"{name}: not found", file=sys.stderr)
            return 1
        total, non_space, cjk = count(path)
        print(f"{name}: total={total} non_space={non_space} cjk={cjk}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
