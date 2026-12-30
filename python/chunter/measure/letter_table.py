"""The thing to beat: python -m chunter.measure.letter_table

It's a plain table of which letters follow which, cut down to about as many bytes as Chunter's signs, and scored on the same kept-back
writing. (Interpolated Witten-Bell, bits a letter.)
"""

import collections
import math

from chunter import words

SIZES = (80000, 96064)


def count(texts, back):
    """For every run of letters up to so long, what came after it and how often."""
    table = collections.defaultdict(collections.Counter)
    for text in texts:
        for i in range(1, len(text)):
            for length in range(min(back, i) + 1):
                table[text[i - length : i]][text[i]] += 1
    return table


def size_of(after):
    """Two bytes for each letter that can come next, and two for the run itself."""
    return 2 + 2 * len(after)


def cut_down(table, most):
    """Keep the runs that came up most, till it's full. A run's only any use if the one a letter shorter's there."""
    kept = {}
    size = 0
    for run in sorted(table, key=lambda run: (-sum(table[run].values()), len(run))):
        if run and run[1:] not in kept or size + size_of(table[run]) > most:
            continue
        size += size_of(table[run])
        kept[run] = table[run]
    return kept, size


def score(table, texts, back, letters):
    """Bits a letter."""

    def chance(run, letter):
        shorter = 1 / letters if run == "" else chance(run[1:], letter)
        if run not in table:
            return shorter
        after = table[run]
        different = len(after)
        return (after[letter] + different * shorter) / (sum(after.values()) + different)

    total = seen = 0
    for text in texts:
        for i in range(1, len(text)):
            total -= math.log2(chance(text[max(0, i - back) : i], text[i]))
            seen += 1
    return total / seen


def main():
    data = words.load_pieces()
    read = ["\0" + text + "\0" for text in data["train_text"]]
    kept_back = ["\0" + text + "\0" for text in data["held_text"]]
    letters = len(set("".join(read + kept_back)))
    for back in (3, 4, 5, 6, 7):
        table = count(read, back)
        whole = sum(map(size_of, table.values()))
        line = f"{back} letters back: {score(table, kept_back, back, letters):.4f} bits a letter, {whole} bytes"
        for most in SIZES:
            small, size = cut_down(table, most)
            line += f" | cut to {most:,}: {score(small, kept_back, back, letters):.4f}, {size}"
        print(line, flush=True)


if __name__ == "__main__":
    main()
