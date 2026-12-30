"""My words cleaned, and cut into 768 pieces: python -m chunter.training.cut_up CORPUS.json OUT.json

Real people's names, brands and shouting come out: a line with a capital in the middle that isn't on the list below is left out.
(The name of where I work was on the list as well when I ran it. It isn't in this copy, so a line with that in would be left out
now.) model/pieces.json is what it made.
"""

import argparse
import collections
import json
import random
import re
from pathlib import Path

from chunter import words

HOW_MANY = 768
KEEP_BACK = 0.07  # how much of it to keep back, for testing on

CAPITALS_ALLOWED = set(
    """
Spectrum Spectrum's Christmas December January February March April May June July August September October November
Monday Tuesday Wednesday Thursday Friday Saturday Sunday Mondays Thursdays Sundays Saturdays Wednesdays Percy Percy's
Manchester Manchester's Macclesfield Macclesfield's Stockport London Leeds Sheffield Bolton Newcastle Paris Japan China
Korea Korean Germany German Sweden America American England English French France Dutch Italy Finland Canada Norfolk
Lyon Berlin Seoul Mexico India Britain Dez Dez's Joo Joo's Keith Colin Dot Norman Norman's Pauline Clifford Clifford's
Eve Venus Venus's Earth Plough Medlock Ardwick Ancoats Piccadilly Chorlton Winter Hill Easter Mum's Mum AI I I'm I've
I'd I'll A4 Hiya Percya River Street Lane Road Foot Star Oh Well Yes No Mersey Irwell Morning Evening Moon Sun Bank
Holiday Year New Northern Polytechnic
""".split()
)
SMALL_PRINT = re.compile(
    r"\b(github|licen[cs]e[ds]?|copyright|javascript|browser|wikipedia|wikimedia|youtube|bbc|google|gpl|jsspeccy|openstreetmap|database|"
    r"ordnance|noaa|suno|a34eac00x|tda3561a|quick|a minute or two)\b",
    re.I,
)


def what_is_wrong(sentence, seen_small):
    """Why a sentence is left out, or nothing if it's all right. seen_small counts words I've used with a small letter."""
    if re.search(r"[^A-Za-z0-9 .,'?!:()\"-]", sentence):
        return "odd letters"
    if SMALL_PRINT.search(sentence):
        return "brand or small print"
    if len(sentence) < 4 or " " not in sentence:
        return "too short"
    if not re.search(r"[.?!][\"')]*$", sentence):
        return "not a sentence"
    said = re.findall(r"[A-Za-z0-9][\w']*", sentence)
    if any(word.isupper() and len(word) > 1 and word not in ("AI", "A4") for word in said):
        return "shouting"
    if len(re.findall(r"\d", sentence)) > 6:
        return "numbers"
    for i, word in enumerate(said):
        small = word.lower()
        if word[0].isupper() and word not in CAPITALS_ALLOWED and seen_small[small] < 3:
            if i and not re.search(r"[\"(:]\s*" + re.escape(word), sentence):
                return "a name"
            if not seen_small[small] and not seen_small[re.sub(r"'.*", "", small)]:
                return "a name first"
    return ""


def clean(corpus):
    """{piece: [paragraph]}, with the sentences that aren't all right left out, and why they were."""
    every = [sentence for paragraphs in corpus.values() for paragraph in paragraphs for sentence in paragraph]
    seen_small = collections.Counter(word for s in every for word in re.findall(r"(?<![A-Za-z'])[a-z][a-z']*", s))
    why = collections.Counter()
    out = collections.OrderedDict()
    for piece, paragraphs in corpus.items():
        for paragraph in paragraphs:
            keep = []
            for sentence in paragraph:
                if sentence.endswith(".."):
                    sentence = sentence.replace("...", "..").replace("..", ".")
                else:
                    sentence = sentence.replace("...", " ").replace("  ", " ")
                wrong = what_is_wrong(sentence, seen_small)
                why[wrong or "kept"] += 1
                if not wrong:
                    keep.append(sentence)
            if keep:
                out.setdefault(piece, []).append(" ".join(keep))
    return out, why


def keep_some_back(texts):
    """Whole pieces off my wall that it never practises on."""
    names = list(texts)
    random.Random(12).shuffle(names)
    enough = sum(len(p) for paragraphs in texts.values() for p in paragraphs) * KEEP_BACK
    held = []
    size = 0
    for name in names:
        long = sum(map(len, texts[name]))
        if name == "front" or long > 9000:
            continue
        if size > enough:
            break
        held.append(name)
        size += long
    return held


def find_pieces(train, every):
    """Pairs of letters joined up, the commonest first, till there are enough. Never across a space or a mark."""
    pieces = ["\0", "^"] + sorted(set("".join(every)) - {"^"})
    counts = collections.Counter(w for text in train for w in re.findall(r"\^| ?[a-z']+| ?[0-9]+| ?[^a-z0-9' ^]+| ", text))
    in_bits = {word: list(word) for word in counts}
    while len(pieces) < HOW_MANY:
        pairs = collections.Counter()
        for word, count in counts.items():
            for a, b in zip(in_bits[word], in_bits[word][1:]):
                pairs[a + b] += count
        new = next(pair for pair, _ in pairs.most_common() if pair not in pieces)
        pieces.append(new)
        for word, bits in in_bits.items():
            joined = []
            i = 0
            while i < len(bits):
                if i + 1 < len(bits) and bits[i] + bits[i + 1] == new:
                    joined.append(new)
                    i += 2
                else:
                    joined.append(bits[i])
                    i += 1
            in_bits[word] = joined
    return pieces


def cut_up(corpus):
    """The lot: what goes in model/pieces.json, and why things were left out."""
    texts, why = clean(corpus)
    held = keep_some_back(texts)

    def written(paragraph):
        return words.mark_capitals(" " + paragraph)

    train = [written(p) for name, paragraphs in texts.items() if name not in held for p in paragraphs]
    kept_back = [written(p) for name in held for p in texts[name]]
    pieces = find_pieces(train, train + kept_back)
    return {
        "pieces": pieces,
        "train": [words.cut(text, pieces) for text in train],
        "held": [words.cut(text, pieces) for text in kept_back],
        "held_ids": held,
    }, why


def main():
    parser = argparse.ArgumentParser(prog="chunter.training.cut_up", description="Clean my words and cut them into pieces.")
    parser.add_argument("corpus", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    data, why = cut_up(json.loads(args.corpus.read_text(encoding="utf8")))
    args.out.write_text(json.dumps(data))
    print("sentences:", dict(why))
    print("pieces of my words to practise on:", sum(map(len, data["train"])), "| kept back:", sum(map(len, data["held"])), data["held_ids"])


if __name__ == "__main__":
    main()
