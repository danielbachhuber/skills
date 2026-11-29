#!/usr/bin/env python3
"""Check that every timestamped quote in a snapshot is in the transcript, under that time.

Usage: python3 check_quotes.py [--timed-only] [--nearest] <transcript.md> <snapshot.md>

A timestamped quote is double-quoted text followed by a citation in parentheses that ends
in a timestamp: "the words" (~00:14:10) or "the words" (Dana, ~00:14:10). The memorable
quote's form also counts: a "> " quote line followed by "> Speaker, ~00:14:10".

Time markers in the transcript are lines holding only a time, such as "### 00:14:10" or
"00:14". A quote passes when its words appear in the transcript text that follows the
cited marker, up to the next marker. A citation may shorten the marker: ~00:14 matches the
marker 00:14:10. Comparison ignores case, punctuation, and line breaks. Text in [square
brackets] and ... or an ellipsis inside a quote stand for words that may differ, so only
the pieces around them must match, in order. A transcript with no time markers is checked
as one block.

Prints each problem and exits 1, or prints a count and exits 0. A quote of four or more
words with no timestamp is a problem, outside headings and story titles after "From".
Shorter ones, usually names of buttons or lists, are listed for a look. --timed-only skips
untimed quotes entirely, for text such as an issue draft that quotes app UI copy.

--nearest is for transcripts with a marker on every phrase, such as one converted from a
screencast's transcript.txt. A quote cited at a time with no marker of its own passes when
it starts under the last marker at or before that time and runs on through the next ones.
"""

import re
import sys

MARKER = re.compile(r"^\s*#*\s*(?:Transcription ended after\s+)?(\d{1,2}:\d{2}(?::\d{2})?)\s*$")
QUOTE = r"[\"“]([^\"“”]+)[\"”]"
CITED = re.compile(QUOTE + r"\s*\(([^()]*?)~\s*(\d{1,2}:\d{2}(?::\d{2})?)\)")
MEMORABLE = re.compile(r"^>\s*" + QUOTE + r"\s*\n>\s*[^\n]*~\s*(\d{1,2}:\d{2}(?::\d{2})?)", re.M)
ANY = re.compile(QUOTE)


def words(text):
    text = text.lower().replace("’", "'").replace("‘", "'")
    return " ".join(re.sub(r"[^\w' ]+", " ", text).split())


def pieces(quote):
    parts = re.split(r"\[[^\]]*\]|\.\.\.|…", quote)
    return [w for w in (words(p) for p in parts) if w]


def contains(haystack, quote):
    pos = 0
    for piece in pieces(quote):
        found = haystack.find(piece, pos)
        if found < 0:
            return False
        pos = found + len(piece)
    return True


def seconds(stamp):
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def starts_near(blocks, stamp, quote, ahead=8):
    """The quote starts in the last block at or before stamp and may run into later ones."""
    at = seconds(stamp)
    earlier = [i for i, (m, _) in enumerate(blocks) if m and seconds(m) <= at]
    if not earlier:
        return False
    i = earlier[-1]
    joined = " ".join(t for _, t in blocks[i : i + ahead] if t)
    start = joined.find(pieces(quote)[0])
    return 0 <= start < len(blocks[i][1]) and contains(joined[start:], quote)


def main():
    args = sys.argv[1:]
    timed_only = "--timed-only" in args
    nearest = "--nearest" in args
    args = [a for a in args if a not in ("--timed-only", "--nearest")]
    if len(args) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8") as f:
        transcript = f.read().splitlines()
    with open(args[1], encoding="utf-8") as f:
        snapshot = f.read()

    blocks, marker, text = [], "", []
    for line in transcript:
        match = MARKER.match(line)
        if match:
            blocks.append((marker, words(" ".join(text))))
            marker, text = match[1], []
        else:
            text.append(line)
    blocks.append((marker, words(" ".join(text))))
    whole = " ".join(text for _, text in blocks)

    flat = re.sub(r"[ \t]*\n[ \t]*(?!>)", " ", snapshot)
    cited = [(m[1], m[3]) for m in CITED.finditer(flat)]
    cited += [(m[1], m[2]) for m in MEMORABLE.finditer(snapshot)]
    seen = {q for q, _ in cited}

    problems = []
    for quote, stamp in cited:
        if not pieces(quote):
            continue
        under = [b for b in blocks if b[0] and (b[0] == stamp or b[0].startswith(stamp + ":"))]
        if not any(b[0] for b in blocks):
            under = blocks
        if any(contains(text, quote) for _, text in under):
            continue
        if nearest and starts_near(blocks, stamp, quote):
            continue
        elsewhere = [m or "the start" for m, text in blocks if contains(text, quote)]
        short = quote if len(quote) <= 70 else quote[:67] + "..."
        if elsewhere:
            problems.append(f'"{short}" (~{stamp}) is under {", ".join(elsewhere)} instead.')
        elif contains(whole, quote):
            problems.append(f'"{short}" (~{stamp}) runs across a time marker; cite the marker it starts under.')
        else:
            problems.append(f'"{short}" (~{stamp}) is not in the transcript.')

    rest = CITED.sub(" ", MEMORABLE.sub(" ", flat))
    rest = "\n".join(l for l in rest.splitlines() if not l.lstrip().startswith("#"))
    rest = re.sub(r"\bFrom\s+" + QUOTE, " ", rest)
    untimed = [] if timed_only else sorted({m[1] for m in ANY.finditer(rest)} - seen)
    names = [q for q in untimed if len(q.split()) < 4]
    for quote in untimed:
        if len(quote.split()) >= 4:
            problems.append(f'"{quote[:70]}" has no timestamp. Add one, or drop the quote marks if it is not speech.')

    if names:
        print("Short quotes with no timestamp (fine for names of buttons, lists, or stores):")
        for quote in names:
            print(f'  "{quote}"')
    if problems:
        print("\n".join(problems))
        return 1
    print(f"OK: {len(cited)} timestamped quotes match the transcript.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
