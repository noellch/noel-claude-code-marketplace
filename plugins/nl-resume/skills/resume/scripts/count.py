#!/usr/bin/env python3
"""Length gate for a standup answer.

Usage: count.py [file]     (reads stdin when no file is given)

Counts non-whitespace characters, because models cannot count CJK characters
by eye. Exits 1 when the draft is over the ceiling or has more than one next step.
"""
import re
import sys

CEILING = 300


def main() -> int:
    text = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    n = len(re.sub(r"\s", "", text))
    problems = []
    if n > CEILING:
        problems.append(f"OVER: {n} chars, ceiling {CEILING}. Cut detail; do not drop the blocker or the next step.")
    after = re.split(r"下一步", text, maxsplit=1)
    if len(after) < 2:
        problems.append("MISSING: no 「下一步」 part.")
    else:
        steps = re.findall(r"^\s*(?:\d+[.、)]|[-*•])\s+", after[1], re.M)
        if len(steps) > 1:
            problems.append(f"LIST: {len(steps)} list items after 「下一步」. Name one action; count the rest in one line.")
    if not re.search(r"卡在|等", text):
        problems.append("MISSING: nothing says who or what it waits on (write 「卡在：沒有」 if nothing).")
    for p in problems:
        print(p)
    if not problems:
        print(f"OK: {n} chars, ceiling {CEILING}.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
