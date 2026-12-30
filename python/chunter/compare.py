"""Does the Spectrum say exactly what Python says? The same pieces, the same it nearly said, and the same so many in a hundred."""

import random

from chunter import model, simulator

# Sixteen goes: (start, how daft, dice). They're the ones the tries are scored with, so they don't change.
SIXTEEN = [
    ("Percy", 0, 101),
    ("Percy", 1, 7),
    ("Percy", 2, 40000),
    ("I thought", 0, 3),
    ("I thought", 1, 65535),
    ("It's only", 1, 9),
    ("Somebody", 2, 1234),
    ("The moon", 1, 555),
    ("At Christmas", 0, 31),
    ("At Christmas", 2, 32),
    ("", 1, 12),
    ("", 2, 13),
    ("i can't, so i'm Off to see xqz", 1, 77),
    ("AI", 1, 5),
    ("What if 1987 was a cat? No", 2, 99),
    ("zzyb", 1, 8),
]
MOST = 60  # pieces in a go, at most


def sixty_four():
    """And sixty-four more, with odd starts."""
    pick = random.Random(5)
    starts = ["", "Percy", "The moon", "A", "She", "crat", "zz", "My mum", "1987", "I wo"]
    return [(pick.choice(starts), pick.randrange(3), pick.randrange(1, 65536)) for _ in range(64)]


def compare(goes, folder=None):
    """Some goes, on both. Gives back how many pieces were the same, and a line for each go that wasn't."""
    chunter = model.load() if folder is None else model.load(folder / "model.npz")
    same = 0
    different = []
    for start, temperature, seed in goes:
        _, said, almost = chunter.go(start, seed, temperature, MOST)
        machine = simulator.Machine() if folder is None else simulator.Machine(folder)
        machine.go(start, seed, temperature)
        for count, (piece, (sure, others)) in enumerate(zip(said, almost), 1):
            machine.to("picked")
            spectrum = (machine.piece(), *machine.nearly())
            if spectrum != (piece, sure, others):
                different.append(f"{start!r}, dice {seed}, piece {count}: the Spectrum {spectrum}, Python {(piece, sure, others)}")
                break
            same += 1
    return same, different
