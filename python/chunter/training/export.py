"""Out of floating point and into whole numbers: python -m chunter.training.export model/d24.pt build/again.npz

With DEV=cpu it doesn't need a graphics card. It scores it again at the end, to show nothing changed. python/chunter/model.py says what's in
the file it makes.
"""

import argparse
import json

import numpy as np
import torch

from chunter import model, paths, words
from chunter.measure import score
from chunter.training import student as students
from chunter.training.common import DATA, PIECES


def whole(x):
    """To whole numbers, and off the graphics card."""
    return x.detach().round().int().cpu().numpy()


def in_order(drawers):
    """The pieces in the order they're in on the tape: drawer by drawer, and the end-of-go piece first of all."""
    drawers = [list(drawer) for drawer in drawers]
    first = next(drawer for drawer in drawers if 0 in drawer)
    drawers.remove(first)
    first.remove(0)
    return [[0] + first] + drawers


def export(path, out):
    """Turn a student into the model's numbers. Gives back what it scored while it was learning."""
    student, learned = students.load(path)
    C, G, O, E, Q = student.whole()
    drawers = in_order(json.loads(paths.DRAWERS.read_text()))
    order = sum(drawers, [])
    which = [int(student.g[drawer[0]]) for drawer in drawers]
    firsts = np.cumsum([0] + [len(drawer) for drawer in drawers])
    kc = 63 / (32 * float(student.sc.exp()))
    kg = student.gl / (64 * float(student.sg.exp()))
    sums = [(i + 128) % 256 - 128 for i in range(256)]  # 0 to 127, and then -128 to -1, the way a byte has them
    numbers = {
        "C": whole(C),
        "G": whole(G),
        "O": whole(O)[order],
        "Q": whole(Q)[which],
        "E": whole(E)[order],
        "bc": whole(student.bc * 32),
        "bg": whole(student.bg * 32),
        "bo": whole(student.bo * 16)[order],
        "bq": whole(student.bq * 16)[which],
        "CT": np.array([int(np.clip(np.round(x * kc), -63, 63)) for x in sums]),
        "GT": np.array([int(np.clip(np.round(x * kg + student.gl / 2), 0, student.gl)) for x in sums]),
        "gl": student.gl,
        "A": student.a,
        "gk": student.gk,
        "tau": float(student.t.exp()),
        "drawers": np.array([(int(first), len(drawer)) for first, drawer in zip(firsts, drawers)]),
        "pieces": np.array([PIECES[i] for i in order], dtype=object),
        "words": words.pack_word_list(words.allowed_words(DATA)),
    }
    for name in "CGOQE":
        numbers[name] = numbers[name].astype(np.int8)
    np.savez_compressed(out, **numbers)
    return learned


def main():
    parser = argparse.ArgumentParser(prog="chunter.training.export", description="Turn a student into the model's numbers.")
    parser.add_argument("student")
    parser.add_argument("out")
    args = parser.parse_args()
    with torch.no_grad():
        learned = export(args.student, args.out)
    paragraphs, letters = score.halves(DATA)[score.BOTH]
    bits, over, biggest = score.bits_a_letter(model.load(args.out), paragraphs, letters, PIECES)
    print("held", round(bits, 4), "| while learning", round(learned, 4), "| round the clock", over, "biggest", biggest)


if __name__ == "__main__":
    main()
