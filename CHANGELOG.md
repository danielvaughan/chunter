# What changed

The newest is at the top. The numbers are from `results/`, and [its page](results/README.md) says what printed them.

## 2.0, 30 December 2026

Chunter 2, the one on `main`. It's a new engine and a new model.

| | 1.0 | 2.0 |
| --- | --- | --- |
| Seconds a piece | 0.824 | 0.163 |
| Ticks of the clock a piece | 2,921,188 | 578,940 |
| Bits a letter, on the half I chose against (less is better) | 1.689 | 1.753 |
| Bits a letter, on the other half | 1.732 | 1.800 |

- **Five times quicker.** Each sign that does anything is one byte, and the sums go round like a clock, so there's nothing to carry. It chooses a drawer and then a piece out of it, so it doesn't work out all 768.
- **It guesses a bit worse.** Most of the signs were left out to get the speed.
- **It's got a face,** and its 192 numbers are coloured squares.
- **New keys:** SPACE waits, then 1, 2 or 3 has what it nearly said, and O goes back one. S turns the hum on, and it starts quiet.
- **None of the 1,965 rude words on my list gets past its word list by accident.**
- **The repository's been tidied.** The Z80 is kept by hand in `spectrum/src/`, the Python's in `python/`, and the checks are in `tests/`. The tape didn't change by a single byte.

## 1.0, 30 December 2026

The first Chunter: 192 numbers and 276,480 signs, five to a byte. It's on [a branch of its own](https://github.com/danielvaughan/chunter/tree/v1.0).
