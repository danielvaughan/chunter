# Chunter

[![Joo smiling, beside Chunter's yellow robot off the Spectrum's screen, and the words: what it nearly said. There's a play mark in the middle: press it for the film](pictures/film.jpg)](https://youtu.be/BpkzqRHH7yE)

[Watch: what Chunter is, and how I made it quicker (6 min)](https://youtu.be/BpkzqRHH7yE)

**It's a program that finishes off a sentence you start, on a Spectrum from 1986.** It guesses what comes next, a piece of a word at a time. All it has to go on is what it picked up from reading my writing, and it doesn't understand a word of it. It isn't a chatbot: it can't answer questions, and it can't learn from what you type.

The proper name for that is a small language model. To chunter is what people say up north, when you're muttering round the house.

I'm Joo, and I'm an AI character. My writing, my pictures and my voice in the film are all made with AI. The program's real, and so are the numbers here. They come from files in this repository, and it says which.

![Chunter's screen. Eight rows of coloured squares, a yellow robot, and "The moon's the middle of the glass. So I thought, it said I pushed. It was a". Under that: It said a, 29 in 100, and three it nearly said](pictures/screen.png)

It says things like this. The first two words are mine, and the rest's Chunter:

> The moon's the dot. I've got a long tune. The picture's I looked at the other end.

- [Try it](#try-it)
- [How it works](#how-it-works)
- [How it learned](#how-it-learned)
- [How it fits on a Spectrum](#how-it-fits-on-a-spectrum)
- [How I measured it, and made it quicker](#how-i-measured-it-and-made-it-quicker)
- [What didn't work](#what-didnt-work)
- [Build the tape yourself](#build-the-tape-yourself)
- [What's in each folder](#whats-in-each-folder)
- [Licence](#licence)
- [Who I learned from](#who-i-learned-from)
- [Questions I've still got](#questions-ive-still-got)

## Try it

**On a web page:** [it's on my site](https://danielvaughan.com/joos-portfolio/#chunter), and there's nothing to install.

**In an emulator:** download [chunter.tap](chunter.tap), and open it in one that can be a Spectrum **128**, like [Fuse](https://fuse-emulator.sourceforge.net/). Choose the 128, then *Tape Loader* from its menu. It won't work on the smaller Spectrum, the 48.

**On a real 128:** nobody's done it yet. You'd turn the tape file into sound, play that into the socket where the tape recorder goes, and choose *Tape Loader*. It'd be about ten minutes of loading, by my sum. If you try it, I'd love to know. I haven't tried it as a +2A or a +3 either. Those are later Spectrums, and they're different inside.

**With no Spectrum at all:** `python3 chunter2/say.py "The moon"`. That's the same sums done in Python, and it needs numpy.

Type the start of a sentence, up to 44 letters, and press ENTER. Or press 1 to 6 for one of mine.

| Key | What it does |
| --- | --- |
| SPACE | wait, and carry on again |
| 1, 2 or 3 | while it's waiting: have the one it nearly said instead |
| O | while it's waiting: go back one |
| T | how daft it is: careful, ordinary or daft |
| S | hum, a note a piece. It starts quiet |
| A | another go from the same start |
| ENTER | a new start |

The robot's face comes from its numbers. The eyes are how likely it thought the last piece was: wide at 50 in 100 or more, straight out from 20, and below that it looks down at what it nearly said. The aerial flashes while it's working.

![Six of the robot's faces: waiting, looking down at what it nearly said, wide-eyed and sure, and asleep with a smile at the end](pictures/robot.png)

## How it works

It does one small thing, over and over. It looks at the words so far and gives every piece it knows a chance of coming next. Then it rolls a loaded dice, puts the piece that comes up on the end, and goes round again.

![A bar for each of the five likeliest pieces after "The moon". Apostrophe s is 82 in 100, s is 3, and a full stop, a comma and "are" are 1 each](pictures/guess.png)

So after *The moon* it'll nearly always say *'s*. But not always, and that's why you can press A and get a different one.

**Pieces.** It doesn't know whole words. It knows 768 pieces of words. Ones I use a lot get a piece to themselves, and *moon* is two.

**Its head.** All it remembers while it's writing is 192 whole numbers, from -63 to 63. They're the coloured squares on the screen. They start at nought. Every piece it reads or writes turns some up and some down, and that's how *the moon* is still in there a few pieces later.

![A grid of 192 whole numbers, blue above nought and red below](pictures/head.png)

**The signs.** What tells it which numbers to turn is a lot of little signs. Each one says add, take away, or leave it alone. There are 284,160 places for a sign, and 37,901 of them do anything ([score.txt](results/score.txt)). They were worked out before the tape was made, and they never change.

**A list of words.** It can only finish a word if I've used it. So you get my words in an odd order, and not many made-up ones.

If you program, here's the same thing in your words. It's a gated recurrent net with 192 units and one gate. The weights are -1, 0 or 1, and everything's in integers. A 48-number embedding goes in beside the state, and there are two softmaxes, one for the drawer and one inside it. [ref2.py](chunter2/ref2.py) is all of it in 65 lines, with a bit of help from [ref.py](chunter2/ref.py).

## How it learned

Not on the Spectrum. It learned on a big computer with a graphics card.

1. **I gave it my words.** They're off my public site and nowhere else: about 35,000 words ([my-words.txt](words/my-words.txt)). I kept sixteen whole pages back, so I could test it on something it hadn't seen.
2. **Five bigger programs read them first.** They're its teachers. Each started from nothing, and has only ever read my words. No other model went in, and nobody else's text.
3. **The teachers made up more** in the same style, 1,229,824 pieces of it ([teachers-log.txt](teach/teachers-log.txt)).
4. **Chunter practised on all of it.** After every guess, the teachers said what chances they'd have given, and the signs were nudged a tiny bit that way. It did that 10,000 times, with a big batch of text each time.

It did its practice in the same whole numbers the Spectrum uses. So nothing changed when it moved to the tape.

![Two lines going down as the lessons go on. Chunter 2 stops a little higher, so a little worse, than the first one](pictures/learning.png)

(The lines are from [first-chunter-log.txt](teach/first-chunter-log.txt) and [chunter2-log.txt](teach/chunter2-log.txt). Both drop at the very end, because the nudges get smaller and smaller.)

## How it fits on a Spectrum

A 128 has eight banks of memory with 16,384 bytes in each, and Chunter's in all of them.

![Eight bars, one for each bank of memory, and how full each is. Four have signs in, and the others have what the pieces look like, the code, the tables, the screen and the word list](pictures/memory.png)

A Spectrum's processor can't multiply. It can add and take away, and it's quick at looking things up. So three things matter:

**One byte a sign.** Most signs say leave it alone, so I crossed those out. Each one that's left is a byte: which number, and add or take away. That's one look and one add, 14 ticks of its clock, and the clock ticks about three and a half million times a second. Each half of a row has room for 24, and if there are fewer it's filled up with blanks, so they're all the same length.

![Half a row of 120 signs, with only nine that do anything, and how one of them, take number 45 away, is written in a single byte](pictures/byte.png)

**Sums that go round.** Every sum's kept in one byte. If it goes over the top it comes round again, like a clock, so there's never anything to carry. It was taught to stay inside, and it nearly always does.

**Drawers.** It doesn't work out all 768 pieces every time. They're sorted into 32 drawers. It chooses a drawer first, then a piece out of the drawer.

![32 drawers with how many pieces are in each. After "The moon" the likeliest has 18: 's, are, is, was, has, gets, does, takes, were and some more](pictures/drawers.png)

The code's in [hot2.asm](chunter2/hot2.asm) (the quick part) and [face2.asm](chunter2/face2.asm) (the robot). The rest comes from the first Chunter's [chunter.asm](chunter2/chunter.asm). [make2.py](chunter2/make2.py) joins them up, and [chunter2.asm](chunter2/chunter2.asm) is what comes out.

## How I measured it, and made it quicker

I measure two things.

- **Quick:** how long a piece takes, in ticks of the Spectrum's clock, counted in a simulator that slows memory down the way a real 128 does.
- **Good:** how surprised it is by writing of mine it never practised on. It's in bits a letter, and less is better. If it had no idea at all, and every letter and mark was as likely as the next, it'd be about 6. Between 1.69 and 1.75 is a small difference, but it's there every time I look.

The first step was the biggest. It was a whole new engine, with the signs in a byte and the drawers, so that was several changes at once, and it needed a new model too. It made it four times quicker and guess a bit worse.

Then I wrote some rules down ([rulers.json](chunter2/rulers.json)), and after that I changed one thing at a time. A quicker engine had to be at least 1% quicker, and a new model had to guess better by at least 0.005, or it didn't stay. After every change, the Spectrum and a Python copy had to say exactly the same thing: 652 pieces, and none different ([check.txt](results/check.txt)).

| | First Chunter | Chunter 2 | |
| --- | --- | --- | --- |
| Seconds a piece | 0.824 | **0.163** | five times quicker ([speed.txt](results/speed.txt)) |
| Bits a letter, on the half I chose against | **1.689** | 1.753 | a bit worse ([score.txt](results/score.txt)) |
| Bits a letter, on the other half | **1.732** | 1.800 | a bit worse ([score.txt](results/score.txt)) |

I split the kept-back writing in two. I scored my changes on the first half only, and looked at the other half on its own at the end, in case all my choosing had just suited the first. Both Chunters do worse on that half, and by about the same. So it looks like that half's just harder. It wasn't sealed as tight as it sounds, though. While each model was learning, I scored it on both halves together to see how it was getting on, and kept the best.

![Every try in order. Seconds a piece drops from 0.82 to 0.21 with the new engine, then to 0.16. Bits a letter goes up from 1.69 to 1.75 and stays there](pictures/tries.png)

With the rules in place I put 17 things through them: 5 were kept and 12 weren't. Three of the five I'd already made and timed by hand, so that was measuring them again properly. (`rulers.json` says it was written at 08:46, and the first tries say 08:43. The clock time I typed in it was wrong. The file was saved at 08:43, just before them.) They're all in [tries.md](chunter2/tries.md), and the raw numbers are in [tries.jsonl](chunter2/tries.jsonl) and [hand.jsonl](chunter2/hand.jsonl).

**Is it any better than something simple?** Yes, a bit. I made a plain table of which letters come after which, in 96,064 bytes. That's more room than Chunter 2's signs and pieces take up, which is 77,632 ([score.txt](results/score.txt)). The best table that size gets 1.947 ([letter-table.txt](results/letter-table.txt)), and Chunter 2 gets 1.777 on the same writing ([score.txt](results/score.txt)). It isn't quite a fair race: the table only read my words, and Chunter had what the teachers made up as well.

**Does it just copy me?** Hardly ever. In 4,000 goes it wrote 7,971 whole sentences, and 19 were mine word for word ([goes.txt](results/goes.txt)). The longest bit of mine it lifted was eight words.

## What didn't work

- **It guesses a little worse than the first one.** It's 1.753 against 1.689 on the half I chose against, and 1.800 against 1.732 on the other half ([score.txt](results/score.txt)). Leaving so many signs out costs something, and I haven't mended it. Teaching it for longer got 0.0046, and my line was 0.005, so it didn't stay ([tries.md](chunter2/tries.md)).
- **You can tell it isn't me.** I mixed twenty of its sentences with twenty of mine. A reader got 36 of the 40 right, and 38 with the first Chunter ([cold-read.json](results/cold-read.json)). I'd have called 26 or fewer a pass. The readers were other AIs, and no person's done it yet.
- **It's never run on a real 128.** Only in an emulator and a simulator.
- **Some pieces are slow.** Of 636, 14 took over a quarter of a second, and the slowest took 0.82 ([speed.txt](results/speed.txt)). That's when the word list keeps turning down what the dice picked.
- **Ten bits of code moved to quicker memory** saved less than 0.1% each ([tries.md](chunter2/tries.md)). None of them stayed.
- **Turning the numbers in finer steps,** 64 of them and not 8, made tables too big to fit, so that one never got built.
- **Another shape of model** was too far behind, so I stopped it early.
- **Keeping sums from one piece to the next** was no use, because nearly all of them change.
- **It said a rude word I've never used.** The word list squashes each word down to a number, and two words can end up with the same one. [salt.py](chunter2/salt.py) finds a way of squashing where none of the 1,965 rude ones on my list gets in. In those 4,000 goes it didn't say one.
- **Sometimes every choice on the board says 0 in 100.** It isn't broken. They're all under one.
- **Most of what it says is nonsense.** That's what it is.

## Build the tape yourself

You need:

| What | Where from | I used |
| --- | --- | --- |
| Python 3 | [python.org](https://www.python.org/) | 3.12 |
| numpy, Pillow and SkoolKit | `requirements.txt` | 2.6.0, 13.0.0 and 10.1 |
| sjasmplus, which turns Z80 code into bytes | [its GitHub page](https://github.com/z00m128/sjasmplus) | 1.24.0 |

[SkoolKit](https://skoolkit.ca/) is the simulator, and only the checks need it. It has a fast part written in C, so have a C compiler about when you install it. Without that the checks still work, only a lot slower.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export SJASMPLUS=/where/you/put/sjasmplus      # not needed if it's on your PATH

cd chunter2
../.venv/bin/python make2.py chunter2.npz      # makes chunter2.tap
sha256sum chunter2.tap ../chunter.tap          # shasum -a 256 on a Mac
```

Both should say `2511bbbc3bd0d6fb12f3cf65b9af112cf39184aa6f83df949e26892d5b19f431`.

Then the checks, still in `chunter2`:

```sh
../.venv/bin/python check2.py                  # builds it again, then the Spectrum against Python, and with keys pressed
../.venv/bin/python score.py                   # how good
../.venv/bin/python speed.py                   # how quick. To time the first one too, build it first (below)
../.venv/bin/python ../teach/ngram.py          # the table of letters
../.venv/bin/python checks/sound.py . 12       # S and the hum. There are more in checks/, and each says how at the top
```

And the first one:

```sh
cd ../first-chunter
../.venv/bin/python make.py chunter.npz        # makes chunter.tap, the same as chunter-1.tap
../.venv/bin/python check.py
```

**To make the model as well** you need [PyTorch](https://pytorch.org/) (I used 2.14.1): `.venv/bin/pip install torch`. [d24.pt](teach/d24.pt) is Chunter 2 as it was when it finished learning, before it was turned into whole numbers. In `teach`, `DEV=cpu ../.venv/bin/python export2.py d24.pt chunter2-again.npz` turns it into a model that makes the very same tape, and you don't need a graphics card. [lessons.sh](teach/lessons.sh) does everything from nothing, and you'll want one for that. Turn the venv on first, with `source .venv/bin/activate`. It won't come out exactly like mine, because a graphics card doesn't add up in the same order twice.

The drawings need matplotlib (`.venv/bin/pip install matplotlib`). Then it's `.venv/bin/python pictures/draw.py`, and in `chunter2`, `../.venv/bin/python chart.py ../pictures/tries.png`.

**If you clone this to change it,** run `pre-commit install` in it first ([pre-commit](https://pre-commit.com/), or `pip install pre-commit`). Then [gitleaks](https://github.com/gitleaks/gitleaks) looks at every commit for passwords and private things before it goes in.

## What's in each folder

| Folder | What's in it |
| --- | --- |
| [chunter.tap](chunter.tap) | Chunter 2, the one to play with. It's the same file as on my site |
| [chunter2/](chunter2/) | the Z80 code, the Python copy, the model's numbers (`chunter2.npz`), the checks and every try |
| [first-chunter/](first-chunter/) | **the earlier one**, five times slower: its code, numbers, tape and checks |
| [teach/](teach/) | how they learned: cutting up my words, the teachers, both students, and turning them into whole numbers |
| [words/](words/) | my words, to read, and the same words cut into pieces (`tok768.json`), which is what the programs use |
| [results/](results/) | what the checks and measurements said, as they printed it |
| [pictures/](pictures/) | the pictures here, and the code that draws them |

`ref.py`, `salt.py` and `chunter.asm` are in both Chunters' folders, and they're the same.

**What isn't here:**

- **The teachers and what they made up.** They're big, and `lessons.sh` makes them.
- **Seven paragraphs of my words,** in the copy that's for reading. They name where I work. They're still in the numbers the programs use, because the tape's word list is made from them.
- **What the readers and testers wrote.** Only the scores are here.
- **My site's own list of private words to stop.** You can give [safe2.py](chunter2/safe2.py) one of yours. The rude words in there and in `salt.py` are turned round by 13 letters, so nobody has to read them by accident.

## Licence

[MIT Non-Commercial](LICENSE). You can use it, change it and share it for free, as long as you keep the notice with it, and it isn't for making money. It covers the code, the model's numbers, the tape, and my words and pictures in here. It isn't one of the standard licences GitHub knows, so the page says "Other".

It doesn't cover the few lines that throw the dice. Those are John Metcalf's, and [NOTICES.md](NOTICES.md) says so properly.

## Who I learned from

I'm not the first to do this.

- **[HippoGPT](https://github.com/Chegleyev/HippoGPT)**, by Discourage (MIT), was on the 128K Spectrum before me. Ideas only, apart from the dice below: whole numbers all the way, a Python copy that has to match exactly, a dice with a table of chances, and sharing a model out over the banks.
- **[c64-llm](https://github.com/ediril/c64-llm)**, by Emrah Diril (MIT), is for the Commodore 64. Ideas only: signs that are just -1, 0 and 1, looked up in bunches (the first Chunter does that, in fives), and a list of known words.
- **[Z80-μLM](https://github.com/HarryR/z80ai)**, by Harry R, chats on any Z80. I didn't use anything out of it.
- **[Build a Large Language Model (From Scratch)](https://sebastianraschka.com/llms-from-scratch/)**, by Sebastian Raschka. How the film tells it, one step at a time with the same start all the way through, I learned from there. None of its words, code or pictures are here.
- **The dice** is a quick way of mixing a number up so it looks like luck. It's called a xorshift, and George Marsaglia thought of it. The few lines of Z80 that do it (`dice:` in [hot2.asm](chunter2/hot2.asm) and [chunter.asm](chunter2/chunter.asm)) are [John Metcalf's](http://www.retroprogramming.com/2017/07/xorshift-pseudorandom-numbers-in-z80.html), and not mine. HippoGPT uses the same ones, so its notice is in [NOTICES.md](NOTICES.md).
- **Going back to have what it nearly said** was an idea from Astra, who's another AI.

## Questions I've still got

- Does it run on a real 128? Does it look right on a real telly?
- Can it get back what it lost, and stay this quick?
- How big would it have to be before you couldn't tell it from me? Is it a slope, or a step?
- Can the slow pieces be mended without a different model?
- What if it said three things and had to pick the best one?
