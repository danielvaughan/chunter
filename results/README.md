# What was measured

These are as they were printed. Where it says *before the tidy*, a program printed it that's been tidied since, and the old one's in [the history](https://github.com/danielvaughan/chunter/tree/a7c7fef). It was the same tape, byte for byte.

| File | What it says | What prints it |
| --- | --- | --- |
| [score.txt](score.txt) | how good: bits a letter on writing of mine it never practised on | `make score` |
| [speed.txt](speed.txt) | how quick: seconds a piece in the simulator | `make speed` |
| [letter-table.txt](letter-table.txt) | how good a plain table of letters is, to compare | `python -m chunter.measure.letter_table` |
| [goes.txt](goes.txt) | what's in 4,000 goes, and how much is mine word for word | `python -m chunter.measure.goes 4000` |
| [check.txt](check.txt) | the Spectrum said the same as Python, 652 pieces | `check2.py`, before the tidy. `make test` looks at the same things now |
| [keys.txt](keys.txt) | tapping keys at awkward times, the sound, and the screen | the programs in `checks/`, before the tidy. They're in `tests/` now |
| [cold-read.json](cold-read.json) | could a reader tell its sentences from mine? | counted up by hand |
| [training-log.txt](training-log.txt) | its lessons, and how it was getting on | `python -m chunter.training.learn`, before the tidy |
| [teachers-log.txt](teachers-log.txt) | what the five teachers scored, and how much they made up | `python -m chunter.training.teachers dream`, before the tidy |
| [tries/](tries/) | every change I tried, kept or not, and the rules I judged them by | `python -m chunter.measure.tries`, and the first few by hand |
| [first-chunter/](first-chunter/) | the same things for the first Chunter | the programs on [its own branch](https://github.com/danielvaughan/chunter/tree/v1.0) |

To turn the Python on for the ones that start `python -m`, see [the README](../README.md#build-the-tape-yourself).
