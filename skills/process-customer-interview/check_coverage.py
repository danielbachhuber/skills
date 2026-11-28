#!/usr/bin/env python3
"""Check that a coverage view's stretches cover a transcript end to end.

Usage: python3 check_coverage.py <transcript.md> <coverage-view.json>

Each stretch item's id is `stretch-<first line>-<last line>`, 1-based line numbers
in the transcript file, inclusive. The check passes when:

- the stretches start at the transcript's first non-blank line and end at its last,
- each stretch starts on the line after the previous one ends, with no gaps or overlaps,
- every non-blank transcript line in a stretch appears verbatim in that item's summary,
- every summary fits the 20,000-character limit.

Prints each problem and exits 1, or prints a one-line count and exits 0.
"""

import json
import re
import sys

LIMIT = 20000
ID = re.compile(r"^stretch-(\d+)-(\d+)$")


def norm(text):
    # Ignore bold markers, so a summary can bold speaker names.
    return " ".join(text.replace("**", "").split())


def main():
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        lines = f.read().splitlines()
    with open(sys.argv[2], encoding="utf-8") as f:
        view = json.load(f)

    nonblank = [i + 1 for i, line in enumerate(lines) if line.strip()]
    if not nonblank:
        print("The transcript file is empty.")
        return 1
    first, last = nonblank[0], nonblank[-1]

    stretches = []
    for section in view.get("sections", []):
        for item in section.get("items", []):
            match = ID.match(item.get("id", ""))
            if match:
                stretches.append((int(match[1]), int(match[2]), item))
    stretches.sort(key=lambda s: s[0])

    problems = []
    if not stretches:
        problems.append("No items with ids like stretch-<first>-<last>.")
    expected = first
    for start, end, item in stretches:
        if start > expected:
            gap = [n for n in nonblank if expected <= n < start]
            if gap:
                problems.append(f"Lines {gap[0]}-{gap[-1]} are in no stretch.")
        elif start < expected and expected > first:
            problems.append(f"{item['id']} overlaps the stretch before it.")
        if end < start:
            problems.append(f"{item['id']} ends before it starts.")
        summary = item.get("summary", "")
        if len(summary) > LIMIT:
            problems.append(f"{item['id']} summary is {len(summary)} characters; split it.")
        flat = norm(summary)
        for n in range(start, end + 1):
            if n - 1 < len(lines) and lines[n - 1].strip() and norm(lines[n - 1]) not in flat:
                problems.append(f"{item['id']} summary is missing line {n}: {lines[n - 1].strip()[:80]}")
        expected = max(expected, end + 1)
    if stretches and expected <= last:
        problems.append(f"Lines {expected}-{last} after the last stretch are in no stretch.")

    if problems:
        print("\n".join(problems))
        return 1
    print(f"OK: {len(stretches)} stretches cover lines {first}-{last}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
