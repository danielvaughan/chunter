"""Where everything is. It's worked out from where this file is, so it doesn't matter which folder you're in."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "spectrum" / "src"  # the Z80, kept by hand
BUILD = ROOT / "build"  # everything a build makes. It's never committed
TAPE = ROOT / "chunter.tap"  # the tape that's out: the same one as on my site

MODEL = ROOT / "model" / "chunter.npz"  # the model's numbers
PIECES = ROOT / "model" / "pieces.json"  # the 768 pieces, and my words cut into them
DRAWERS = ROOT / "model" / "drawers.json"  # which pieces are in which drawer, for the lessons
RESULTS = ROOT / "results"
TRIES = RESULTS / "tries"
PICTURES = ROOT / "docs" / "pictures"
LESSONS = BUILD / "lessons"  # where the lessons put what they make: it's big
