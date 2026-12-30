"""How good is it? python -m chunter.measure.score

It's how surprised it is by my writing that it never practised on, in bits a letter, with the same whole numbers the tape uses. Less is
better. I chose what to keep by the first half of the kept-back writing. The other half I only looked at by itself when I'd stopped,
though both together were scored while each model was learning.
"""

import numpy as np

from chunter import model, words

FIRST_HALF, OTHER_HALF, BOTH = "the half I chose against", "the other half", "both"


def halves(data):
    """The kept-back writing: {name: (its pieces, how many letters)}. The end of each paragraph counts as a letter."""
    middle = len(data["held"]) // 2
    out = {}
    for name, part in ((FIRST_HALF, slice(0, middle)), (OTHER_HALF, slice(middle, None)), (BOTH, slice(None))):
        text = data["held_text"][part]
        out[name] = data["held"][part], sum(map(len, text)) + len(text)
    return out


def bits_a_letter(chunter, paragraphs, letters, pieces):
    """The score, and how often each sort of sum went round the clock, and the biggest sum there was.

    pieces is the list the paragraphs are cut into. The model may have them in another order.
    """
    number = {piece: i for i, piece in enumerate(chunter.pieces)}
    stream = [0] + [number[pieces[i]] for paragraph in paragraphs for i in paragraph + [0]]
    which_drawer = np.zeros(chunter.V, int)
    for d, (first, count) in enumerate(chunter.drawers):
        which_drawer[first : first + count] = d

    def logs(scores):
        z = (scores - scores.max()) * chunter.tau
        return z - np.log(np.exp(z).sum())

    chunter.reset(1)
    total = 0
    round_the_clock = [0, 0, 0]
    biggest = 0
    for piece, after in zip(stream, stream[1:]):
        chunter.step(piece)
        d = which_drawer[after]
        total -= logs(chunter.zq)[d] + logs(chunter.drawer(d))[after - chunter.drawers[d][0]]
        for i, sums in enumerate(chunter.sums):
            round_the_clock[i] += int(((sums > 127) | (sums < -128)).sum())
            biggest = max(biggest, int(abs(sums).max()))
    return total / np.log(2) / letters, round_the_clock, biggest


def score(chunter, half=FIRST_HALF):
    """Bits a letter on one half."""
    data = words.load_pieces()
    return bits_a_letter(chunter, *halves(data)[half], data["pieces"])[0]


def main():
    chunter = model.load()
    data = words.load_pieces()
    print("bits a letter              Chunter 2")
    for name, (paragraphs, letters) in halves(data).items():
        print(f"{name:26} {bits_a_letter(chunter, paragraphs, letters, data['pieces'])[0]:9.4f}")
    signs = (chunter.C, chunter.G, chunter.O, chunter.Q)
    used = sum(int((x != 0).sum()) for x in signs)
    print(f"signs: {used:,} that aren't nought, out of {sum(x.size for x in signs):,}")
    rows = sum(map(len, signs))
    long = 2 + 2 * chunter.gk
    looks = chunter.E.size // 2
    print(f"bytes: {rows} rows of {long} for the signs, and {looks:,} for what the pieces look like: {rows * long + looks:,}")


if __name__ == "__main__":
    main()
