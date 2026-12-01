"""One Word for Monday: a deterministic naming engine.

The bounty asks for one word to stand in for Monday. This program
scores a fixed shortlist of candidate names against the five points of
the published naming brief, in the brief's own order of importance, and
writes the winner to ``entry.txt`` in the output directory.

The brief, most important first:

1. One word, no spaces, offered as a new name for Monday.
2. Reads as a name, not a description, a mood, or a joke.
3. Easy to say out loud and to remember after hearing it once.
4. Fits the feel of the first day of a working week: brisk, not gloomy.
5. Slides into ordinary sentences wherever the word Monday would go.

The program takes no clock, no randomness, no network and no input
beyond the output directory, so two runs always write the same word.
"""

from __future__ import annotations

import os
import sys

# Criterion weights, in the brief's order of importance.
WEIGHT_NAME = 4   # reads as a name rather than a description
WEIGHT_SAY = 3    # easy to say and to remember after one hearing
WEIGHT_BRISK = 2  # brisk first-day feel, not gloomy
WEIGHT_FIT = 2    # slides into sentences where Monday would go

MAX_CHARS = 20

# Each candidate: (word, name, say, brisk, fit), every score 1 to 5.
# Scores are my own judgements against the brief, written here by hand.
CANDIDATES = [
    ("Launchday", 5, 5, 5, 5),
    ("Moonday", 5, 5, 3, 5),
    ("Riseday", 5, 4, 4, 4),
    ("Starday", 5, 4, 4, 4),
    ("Newday", 4, 5, 3, 4),
    ("Firstday", 4, 5, 3, 4),
    ("Dawnbreak", 3, 4, 4, 3),
]


def is_one_word(word: str) -> bool:
    """True when word is a single ASCII word within the gate's length."""
    if not word or len(word) > MAX_CHARS:
        return False
    if any(ch.isspace() for ch in word):
        return False
    return word.isascii() and word.isalpha()


def score(candidate: tuple) -> int:
    """Weighted total for one candidate, following the brief's order."""
    _, name, say, brisk, fit = candidate
    return (
        WEIGHT_NAME * name
        + WEIGHT_SAY * say
        + WEIGHT_BRISK * brisk
        + WEIGHT_FIT * fit
    )


def pick(candidates: list) -> tuple:
    """Pick the best valid candidate.

    Highest weighted score wins. Ties break towards the shorter word,
    then alphabetically, so the choice is fully deterministic.
    """
    valid = [c for c in candidates if is_one_word(c[0])]
    if not valid:
        raise ValueError("no candidate passes the one-word gate")
    return sorted(valid, key=lambda c: (-score(c), len(c[0]), c[0]))[0]


def output_dir() -> str:
    """Where entry.txt goes: the harness directory, else a local one."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    return "output"


def main() -> int:
    winner, name, say, brisk, fit = pick(CANDIDATES)
    for word, n, s, b, f in sorted(CANDIDATES, key=lambda c: -score(c)):
        print(f"{word:<10} name={n} say={s} brisk={b} fit={f} total={score((word, n, s, b, f))}")
    print(f"winner: {winner} (total {score((winner, name, say, brisk, fit))})")
    # Re-check the winner itself before writing: pick() only returns
    # valid words, but the gate must hold on the exact bytes written.
    if not is_one_word(winner):
        raise ValueError(f"winner {winner!r} fails the one-word gate")
    # Show the winner sliding into Monday's sentences (brief point 5).
    for sentence in (
        f"See you on {winner}.",
        f"{winner} morning.",
        f"Next {winner}, we launch.",
    ):
        print(sentence)
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(winner)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
