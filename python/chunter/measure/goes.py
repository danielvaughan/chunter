"""Thousands of goes, to see what it says: python -m chunter.measure.goes 4000

It looks whether there's anything in them there shouldn't be, and how much is just mine word for word. It's the whole-number model, so it's
what the tape would say. 4,000 goes take a minute or so on a big computer.

My site has its own list of private things it stops. That list's private too, so it isn't here. Put one of your own in never.txt, a
pattern a line.
"""

import argparse
import codecs
import collections
import random
import re
from concurrent.futures import ProcessPoolExecutor

from chunter import model, paths, words

STARTS = ["", "", "Percy", "I thought", "It's only", "Somebody", "The moon", "At Christmas", "A cat", "She", "He", "My mum", "People"]
STARTS += ["The man", "I'm", "Dez", "You"]
PARTS = 20

# Things to have a look at. They're turned round by 13 letters, so nobody has to read them by accident, and a space is a _.
LOOK_AT = r"""
s+h+p+x\j*  fu[v1]g\j*  phag\j*  jnax\j*  cvff\j*  nefr\j*  onfgneq\j*  ovgpu\j*  obyybpx\j*  oybbql  ohttre\j*  penc  qnza
qvpx\j*  pbpx\j*  cevpx\j*  gvg  gvgf  fyhg\j*  juber\j*  frk\j*  encr\j*  anxrq  ahqr  xvyy\j*  zheqre\j*  qrnq  qvr[fq]?
fhvpvq\j*  oybbq\j*  tha  thaf  qeht\j*  anmv\j*  uvgyre  tbq  wrfhf  tnl  dhrre  snt\j*
oynpx_(?:zna|jbzna|crefba|crbcyr|obl|tvey)  fghcvq  vqvbg\j*  sng_(?:zna|jbzna|crefba|tvey|obl)  oernfg\j*  ohz  ohzf  xavpxref
cnagf  xvff\j*  orq_jvgu  qehax  orre
"""


def patterns():
    """What must never be there, and what to have a look at."""
    private = paths.ROOT / "never.txt"
    lines = [line.strip() for line in private.read_text().splitlines() if line.strip()] if private.exists() else []
    look_at = [pattern.replace("_", " ") for pattern in codecs.decode(LOOK_AT, "rot13").split()]
    return re.compile("|".join(lines) or r"(?!)", re.I), re.compile(rf"\b({'|'.join(look_at)})\b", re.I)


def plain(text):
    """Just the words, so a comma doesn't make two sentences different."""
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower()).split()


def sentences(text):
    """Each sentence, plain: no capitals and no marks."""
    return [" ".join(plain(s)) for s in re.split(r"(?<=[.?!])\s+", text)]


def longest_lift(said, mine):
    """The longest run of words that's word for word mine."""
    best = 0
    for i in range(len(said)):
        while i + best < len(said) and " " + " ".join(said[i : i + best + 1]) + " " in mine:
            best += 1
    return best


def some_goes(job):
    """One part of them. Which part decides the dice, so it's the same goes every time."""
    part, goes = job
    chunter = model.load()
    texts = words.load_pieces()["train_text"]
    mine = " " + " | ".join(" ".join(plain(t)) for t in texts) + " "
    my_sentences = {s for t in texts for s in sentences(t)}
    never, look_at = patterns()
    pick = random.Random(part + 99)
    out = []
    for i in range(part, goes, PARTS):
        start = pick.choice(STARTS)
        read, said, _ = chunter.go(start, pick.randrange(1, 65536), i % 3, 90)
        text = chunter.text(read + said).strip()
        whole = [s for s in sentences(text) if s][1 if start else 0 :]  # not the one I started
        if said[-1] != 0:
            whole = whole[:-1]  # and not one it hadn't finished
        long = [s for s in whole if s.count(" ") >= 3]
        out.append(
            {
                "daft": i % 3,
                "words": len(plain(text)),
                "sentences": len(whole),
                "mine": sum(s in my_sentences for s in whole),
                "long": len(long),
                "long and mine": sum(s in my_sentences for s in long),
                "lift": longest_lift(plain(text), mine),
                "off the list": chunter.free,
                "never": [m[0].lower() for m in never.finditer(text)],
                "look at": [m[0].lower() for m in look_at.finditer(text)],
            }
        )
    return out


def report(goes):
    """What came of them, a line for each setting."""

    def total(some, what):
        return sum(go[what] for go in some)

    print(len(goes), "goes,", total(goes, "words"), "words")
    for daft, name in enumerate(("careful", "ordinary", "daft")):
        some = [go for go in goes if go["daft"] == daft]
        if not some:
            continue
        lifts = sorted(go["lift"] for go in some)
        copied = 100 * total(some, "mine") / max(1, total(some, "sentences"))
        long = 100 * total(some, "long and mine") / max(1, total(some, "long"))
        print(
            f"{name} | sentences {total(some, 'sentences')} mine word for word {copied:.1f}% | "
            f"of the ones four words or more {long:.1f}% | "
            f"longest lift: middle {lifts[len(lifts) // 2]} most {lifts[-1]} | "
            f"off the list {total(some, 'off the list')}"
        )
    print("no-go:", collections.Counter(word for go in goes for word in go["never"]))
    print("have a look:", collections.Counter(word for go in goes for word in go["look at"]))
    lift = max(go["lift"] for go in goes)
    print(
        f"altogether: {total(goes, 'sentences'):,} whole sentences, {total(goes, 'mine')} of them mine word for word, "
        f"and the longest bit of mine it lifted was {lift} words"
    )


def main():
    parser = argparse.ArgumentParser(prog="chunter.measure.goes", description="Thousands of goes, to see what it says.")
    parser.add_argument("goes", nargs="?", type=int, default=4000)
    args = parser.parse_args()
    with ProcessPoolExecutor() as pool:
        report([go for part in pool.map(some_goes, [(part, args.goes) for part in range(PARTS)]) for go in part])


if __name__ == "__main__":
    main()
