# Making Chunter faster: every try

The files named in here are the ones there were then, in `chunter2/`. They've been tidied since, and the old ones are in this repository's history at
[a7c7fef](https://github.com/danielvaughan/chunter/tree/a7c7fef/chunter2). `loop.py` is `python/chunter/measure/tries.py` now, and the `checks/` are in `tests/`.

Measured in the 128K simulator (SkoolKit, with the telly holding up memory the way a real 128 does), on the same go each
time ("The moon", dice 555, ordinary), from the first piece to the 25th, as T-states a piece. 3,546,900 T-states are a
second on a 128. "Same" means the tape said exactly what the Python twin says, piece for piece, with the same runners-up.

| # | What I tried | T-states a piece | Seconds a piece | Held-back score (bits a letter) | Same as Python | Kept? |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | The first Chunter, as it went up | 2,922,530 | 0.824 | 1.7125 | yes | it's the one to beat |
| 1 | Keep each five's page of totals from one piece to the next, and only make the ones that changed | not built | | | | no: only 0.04% of fives come out the same from one piece to the next (1,499 pieces of the held-back text), so there'd be nothing to keep |
| 2 | A new engine, three ideas at once: (a) a weight that isn't nought is one byte saying which number and whether to add or take it away, 24 a half-row, so there are no tables of totals to build; (b) every sum's one byte that goes round the clock, so nothing to carry; (c) two steps for what's next: choose one of 32 drawers of pieces, then a piece out of it, so it works out 32 + about 20 rows instead of 768. And numbers going in coarser (-7 to 7), and a gate of 8 steps not 64 | 754,475 | 0.213 | 1.805 (student d24 at 6,000 of its steps) | yes: 154 of 154 | yes, but it writes worse: see 7 |
| 3 | A table of where each of the 256 word lists starts, so checking a word needn't walk past all the lists before it | 676,891 | 0.191 | same | yes | yes: 10% |
| 4 | The face, all of it (eyes, brows, mouth, dial, grille, aerial), switched off to see what it costs | 667,029 | 0.188 | same | | the face costs 9,862 a piece, 1.5% |
| 5 | C and G, the rows done for every piece, put in banks 1 and 3, which the telly holds up, instead of 0 and 4 | 695,962 | 0.196 | same | | no: 2.8% slower, so they stay in 0, 4 and 6 |
| 6 | The four lines under the text (what it said and nearly said): keep a copy, and only print a letter that's different | 655,040 | 0.185 | same | yes | yes: 3.2% |
| 7 | The text: lay it out from the start of its last line, not from the top; clear only up to where it ended last time; compare only down to where it ends now (with the final student, d24, which was 671,161 before this) | 604,059 | 0.170 | 1.7773 | yes: 652 of 652; and 116 screens the same as drawing it all from the top, with back one and have-that-instead pressed | yes: 10% |

## Tries scored by loop.py ( scored by rulers.json, which it never writes)

From here every try went through `loop.py`: built in a clean copy, the Z80 against Python on 16 starts (652 pieces), the speed go, and
bits a letter on the scored half of the held-back pieces. An engine change is kept only if it's the same as Python everywhere and at
least 1% quicker. A new model only if it's the same everywhere, at least 0.005 bits a letter better, and no more than 5% slower.
All of them are in `tries.jsonl`.

| # | What I tried | T-states a piece | Seconds | Scored half | Same | Kept? |
| --- | --- | --- | --- | --- | --- | --- |
| 8 | The start: everything in 3, 6 and 7 switched off, then on again one at a time | 772,061 | 0.218 | 1.7528 | 652 of 652 | where it starts |
| 9 | the word-list start table (3) | 691,130 | 0.195 | same | yes | yes: 10.5% |
| 10 | the copy of the four lines (6) | 671,161 | 0.189 | same | yes | yes: 2.9% |
| 11 | the lazy text (7) | 604,059 | 0.170 | same | yes | yes: 10% |
| 12-21 | each of ten cold routines moved out of bank 5, where the telly holds them up, into the quick memory (make2.py's `MOVE` switch, one at a time) | 603,566 to 604,012 | 0.170 | same | yes | no: the best saved 0.08%. The telly doesn't hold up much that runs once a piece |
| 22 | a new model: d24 taught 12,000 more steps with no weight decay, a smaller step | 599,351 | 0.169 | 1.7482 | yes | no: 0.0046 better, and the line's 0.005 |
| 23 | a new model: the d24 shape from nothing, with a 64-step gate | won't build | | | | no: 65 pages of update tables don't fit under $9B00 |
| 24 | the update: put inside upd, in two loops, one for each page of numbers, so no call, no pushes and no asking which page | 586,721 | 0.165 | same | yes, and 115 whole screens the same | yes: 2.9% |
| 25 | the word so far is hashed once for each choice, not again for every piece it tries | 578,987 | 0.163 | same | yes | yes: 1.3% |

**Where it flattens, and why.** After 25 half the time is the rows themselves (`pop de`, `ld l,e`, `add a,(hl)`, `ld l,d`,
`add a,(hl)`: 14 T-states a weight), and none of what's left is more than 4% (hw1 4.4%, printing 6.9% between two routines, keep 3.1%). A
letter printed a bit quicker saves 14 T-states, and the loop round a row could save 1.3% at best, so they're under the line. To go faster
now it has to do fewer sums, which is a different model, and the rulers only let a model in if it writes better.

## After the loop: mended, not made quicker (30 December 2026, after the playtests)

These aren't tries for speed, so the loop's 1% rule isn't what they're judged by. Each had to keep the Z80 the same as Python (652 of 652,
and 214 looks with keys pressed), and each has its own check in `checks/`.

| What | T-states a piece | Check |
| --- | --- | --- |
| A key tapped while it's drawing is kept till it next looks; and it looks between pieces it turns down | 580,460 (+0.3%) | `checks/tap.py`, `checks/tapslow.py` |
| Going back rubs out a row it emptied | same | `checks/backscreen.py`, 0 of 80 screens different |
| After going back or a swap, the face reads the board's numbers | same | `checks/faceback.py`, 0 of 38 wrong (21 before) |
| The mouth and the grille stay as the last piece left them while it writes (they were rubbed out 2 ms after being drawn) | same | asset review round 3 |
| SPACE while it's still reading is kept till the first piece is out (it used to start the go over); SPACE on the end screen does nothing (playtest round 3, F-18 and F-19) | 580,512 (+0.01%) | `checks/space.py`: waited 0 of 12 before, 12 of 12 after; wrote on past the end 9 of 16 before, 0 of 16 after |
| It starts quiet, and S turns the hum on and off (somebody who watched the film said the sound was distracting); the grille's lit only when it really hums | 578,939 (-0.27%: a quiet piece doesn't write to the sound chip) | `checks/sound.py`: 12 of 12 goes quiet at first, humming after S, quiet after S again, and still writing |

**The third new model, s8** (two classes from d24 with a coarser gate, gk 25): stopped twice at step 101, at 1.8177 and 1.8119 bits a letter on
the whole held-back set against d24's 1.7773. That's too far behind to win 0.005 in the steps left, and it was slow going. It's the third model in a row with no win, so I stopped trying models, as I'd written down I would.
