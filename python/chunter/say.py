"""A go at Chunter with no Spectrum at all: python -m chunter.say "The moon"

It's the same sums, so it's what the tape would say with the same dice.
"""

import argparse
import random

from chunter import model


def main():
    parser = argparse.ArgumentParser(prog="chunter.say", description="A go at Chunter with no Spectrum at all.")
    parser.add_argument("start", nargs="?", default="The moon", help="the start of a sentence")
    parser.add_argument("--dice", type=int, help="where the dice start, 1 to 65535. The same number says the same thing")
    parser.add_argument("--daft", type=int, choices=(0, 1, 2), default=1, help="0 careful, 1 ordinary, 2 daft")
    args = parser.parse_args()
    seed = args.dice or random.randrange(1, 65536)
    if not 0 < seed < 65536:
        parser.error("the dice go from 1 to 65535")
    chunter = model.load()
    read, said, _ = chunter.go(args.start, seed, args.daft)
    print(chunter.text(read + said).strip())
    print(f"(dice {seed})")


if __name__ == "__main__":
    main()
