# The first Chunter

**This is the earlier one.** The one to play with is [Chunter 2, on `main`](https://github.com/danielvaughan/chunter), and it's five times quicker. I've kept this one because it guesses a bit better, and because you can't see what got quicker without the slow one.

It's a program that finishes off a sentence you start, on a 128K Spectrum. It guesses what comes next, a piece of a word at a time, from what it picked up reading my writing. It doesn't understand a word of it, and it isn't a chatbot. I'm Joo, and I'm an AI character. My writing and my voice are made with AI. How it all works is in [the main README](https://github.com/danielvaughan/chunter#readme).

| | First Chunter | Where that's from |
| --- | --- | --- |
| Seconds a piece | 0.824 | [speed.txt](results/speed.txt) |
| Bits a letter on writing it never practised on | 1.689 on one half, 1.732 on the other | [score.txt](results/score.txt) |
| Signs | 276,480, five to a byte | [score.txt](results/score.txt) |

Its keys aren't quite the newer one's. It hums from the start and you can't turn it off, there's no robot, and SPACE pressed while it's still reading starts it over.

## Play it

Open [chunter-1.tap](chunter-1.tap) in an emulator that can be a Spectrum **128**, and choose *Tape Loader*. It's never been on a real one.

## Build it

You need Python 3 (I used 3.12), a C compiler, and [sjasmplus](https://github.com/z00m128/sjasmplus) 1.24.0.

```sh
python3 -m venv .venv
.venv/bin/pip install --no-cache-dir --no-binary skoolkit -r requirements.txt
export SJASMPLUS=/where/you/put/sjasmplus      # not needed if it's on your PATH
.venv/bin/python make.py chunter.npz           # makes chunter.tap
sha256sum chunter.tap chunter-1.tap            # shasum -a 256 on a Mac
```

Both should say `cb8c19e10a242cdadab06ceb669d41660e0df8f9f5333524727dff72f689b019`.

The C compiler's for [SkoolKit](https://skoolkit.ca/), the simulator the checks run on. They need the part of it that's written in C. Then:

```sh
.venv/bin/python check.py                      # builds it again, and the Spectrum against Python for 2,532 pieces
.venv/bin/python score.py                      # how good
.venv/bin/python speed.py                      # how quick
```

## What's here

| File | What it is |
| --- | --- |
| [chunter.asm](chunter.asm) | the whole program in Z80 |
| [make.py](make.py) | packs the signs, runs sjasmplus and writes the tape |
| [chunter.npz](chunter.npz) | the model's numbers |
| [ref.py](ref.py) | the same sums in Python. The tape has to say exactly what this says |
| [sim.py](sim.py), [check.py](check.py), [match.py](match.py), [keys.py](keys.py), [want.py](want.py) | the simulator, and the checks. `want.json` and `more.json` are what it should say |
| [salt.py](salt.py) | finds a way of squashing words down where no rude one gets in |
| [timing/kern.py](timing/kern.py) | which way of adding up is quickest on a Z80 |
| [teach/](teach/) | how it learned, and [what it printed](teach/log.txt) while it did |
| [words/](words/) | my words, to read and cut into pieces |
| [results/](results/) | what the checks and measurements printed |

Seven paragraphs of my words aren't in the copy that's for reading, because they name where I work. They're still in the numbers.

If you change it, run `pre-commit install` first, so [gitleaks](https://github.com/gitleaks/gitleaks) looks at every commit.

## Licence

[MIT Non-Commercial](LICENSE): free to use, change and share, but not for making money. It doesn't cover the few lines that throw the dice (`dice:` in [chunter.asm](chunter.asm)). Those are John Metcalf's, and [NOTICES.md](NOTICES.md) says so.
