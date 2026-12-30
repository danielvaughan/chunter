"""The README's drawings, every one worked out from the files in this repository: python -m chunter.pictures.drawings [NAME ...]"""

import argparse
import re

import matplotlib
import numpy as np

from chunter import model, paths, tape

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

BLUE, GREY, INK, RED, PALE = "#257de0", "#666666", "#191919", "#c8452d", "#e4e9f0"
STYLE = {"font.size": 13, "text.color": INK, "axes.edgecolor": "#cccccc", "axes.labelcolor": INK}
STYLE |= {"xtick.color": GREY, "ytick.color": INK, "savefig.facecolor": "white"}
START = "The moon"


def save(figure, name):
    """Put a drawing in docs/pictures."""
    figure.savefig(paths.PICTURES / f"{name}.png", dpi=110, bbox_inches="tight", pad_inches=0.2)
    plt.close(figure)
    print("drew", name)


def after_the_moon():
    """A Chunter that's just read The moon."""
    chunter = model.load()
    chunter.begin(START, 1)
    return chunter


def shown(chunter, piece):
    """A piece without its mark for a capital or its space."""
    return chunter.pieces[piece].replace("^", "").replace("\0", "(the end)").strip() or "(space)"


def bare(axes):
    """No lines round it and no ticks."""
    axes.spines[:].set_visible(False)
    axes.tick_params(length=0)


def guess(chunter):
    """The five likeliest pieces."""
    q = chunter.chances(chunter.zq, model.ORDINARY)
    chance = np.zeros(chunter.V)
    for d, (first, count) in enumerate(chunter.drawers):
        p = chunter.chances(chunter.drawer(d), model.ORDINARY)
        for i in range(count):
            chance[first + i] = (int(q[d]) * 100 // int(q.sum())) * (int(p[i]) * 100 // int(p.sum())) // 100
    top = np.argsort(-chance, kind="stable")[:5]
    figure, axes = plt.subplots(figsize=(9, 3.4))
    rows = list(range(len(top)))[::-1]
    axes.barh(rows, [chance[i] for i in top], color=BLUE, height=0.62)
    axes.set_yticks(rows, [shown(chunter, i) for i in top], fontsize=16)
    axes.set_xlim(0, 100)
    axes.set_xticks([])
    bare(axes)
    for row, i in zip(rows, top):
        axes.text(chance[i] + 1.5, row, f"{int(chance[i])} in 100", va="center")
    axes.set_title("After “The moon”: the five likeliest pieces to come next", loc="left", fontsize=15)
    save(figure, "guess")


def head(chunter):
    """All it remembers, as a grid of numbers."""
    figure, axes = plt.subplots(figsize=(11, 4.6))
    grid = chunter.h.reshape(8, 24)
    axes.imshow(grid, cmap="RdBu", vmin=-63, vmax=63, aspect="auto")
    for y in range(8):
        for x in range(24):
            colour = "white" if abs(grid[y, x]) > 38 else INK
            axes.text(x, y, str(grid[y, x]), ha="center", va="center", fontsize=9.5, color=colour)
    axes.set_xticks([])
    axes.set_yticks([])
    axes.spines[:].set_visible(False)
    title = "All that's in its head after “The moon”: 192 whole numbers. Blue's above nought, red's below"
    axes.set_title(title, loc="left", fontsize=14)
    save(figure, "head")


def byte(chunter):
    """Half a row of signs, and how one of them's a byte."""
    row = chunter.C[0, :120]
    used = np.flatnonzero(row)
    figure, axes = plt.subplots(figsize=(11, 4.8))
    axes.set_xlim(-0.5, 40)
    axes.set_ylim(9.6, -1.2)
    axes.axis("off")
    axes.text(-0.3, -0.7, "Half of one row: 120 places for a sign", fontsize=14)
    for i, sign in enumerate(row):
        x, y = i % 40, i // 40
        if sign:
            axes.add_patch(Rectangle((x - 0.45, y - 0.42 + 0.3), 0.9, 0.84, color=BLUE if sign > 0 else RED))
            axes.text(x, y + 0.3, "+" if sign > 0 else "−", ha="center", va="center", color="white", fontsize=13, weight="bold")
        else:
            axes.text(x, y + 0.3, "·", ha="center", va="center", color="#999999", fontsize=13)
    line = f"Only {len(used)} do anything. So the tape keeps just those, a byte each: which number, and add (+) or take away (−)"
    axes.text(-0.3, 4.2, line, fontsize=13)
    for j, i in enumerate(used):
        words = ("+" if row[i] > 0 else "−") + str(i)
        axes.text(1.6 + j * 4.2, 5.3, words, ha="center", fontsize=14, color=BLUE if row[i] > 0 else RED, weight="bold")
    number = int(next(i for i in used if row[i] < 0 and i > 31))
    for j, bit in enumerate(f"{number | 128:08b}"):
        axes.add_patch(Rectangle((1 + j * 2, 6.7), 1.8, 1.4, fill=False, lw=2, ec=RED if j == 0 else BLUE))
        axes.text(1.9 + j * 2, 7.42, bit, ha="center", va="center", fontsize=17)
    axes.text(1.9, 8.75, "1: take away", ha="center", fontsize=11, color=RED)
    axes.text(10, 8.75, f"the other seven: number {number}", ha="center", fontsize=11, color=BLUE)
    axes.text(18.2, 7.45, f"= the sign for “take number {number} away”", va="center", fontsize=14)
    save(figure, "byte")


def drawers(chunter):
    """How many pieces are in each drawer, and what's in the likeliest."""
    likeliest = int(np.argmax(chunter.zq))
    first, count = chunter.drawers[likeliest]
    figure, axes = plt.subplots(figsize=(11, 4.4))
    axes.set_xlim(0, 16.1)
    axes.set_ylim(5.5, -0.6)
    axes.axis("off")
    axes.text(0, -0.25, f"{chunter.V} pieces in {chunter.K} drawers. The number's how many are in each", fontsize=14)
    for d, (_, inside) in enumerate(chunter.drawers):
        x, y = d % 16, d // 16 * 1.25
        on = d == likeliest
        axes.add_patch(Rectangle((x + 0.05, y + 0.1), 0.9, 1.0, fc=BLUE if on else PALE, ec="white"))
        style = {"color": "white" if on else INK, "weight": "bold" if on else "normal"}
        axes.text(x + 0.5, y + 0.6, str(inside), ha="center", va="center", fontsize=13, **style)
    best = [shown(chunter, first + i) for i in np.argsort(-chunter.drawer(likeliest), kind="stable")[:9]]
    axes.text(0, 3.25, f"After “The moon” the likeliest drawer's the blue one, with {count} pieces in it:", fontsize=14)
    axes.text(0, 3.95, "   ".join(best), fontsize=15, color=BLUE)
    axes.text(0, 4.85, f"So it works out {chunter.K} drawers and then {count} pieces, not all {chunter.V}.", fontsize=14)
    save(figure, "drawers")


def memory(_):
    """The eight banks, and how full each block on the tape makes them."""
    quick, slow, *banks = map(len, tape.blocks(paths.TAPE.read_bytes())[3:])
    bank = dict(zip((0, 4, 6, 1, 3, 7), banks))
    rows = [
        (bank[0], "signs"),
        (bank[1], "signs, and what some of the pieces look like"),
        (quick, "tables, the letters, and the quick code"),
        (bank[3], "what the rest of the pieces look like"),
        (bank[4], "signs"),
        (6912 + slow, "the screen, and the slower code"),
        (bank[6], "signs"),
        (bank[7], "the list of words it's allowed"),
    ]
    figure, axes = plt.subplots(figsize=(11, 4.8))
    for k, (size, what) in enumerate(rows):
        axes.barh(k, 16384, color=PALE, height=0.7)
        axes.barh(k, size, color=BLUE, height=0.7)
        axes.text(300, k, what, va="center", color="white", fontsize=12)
        axes.text(16600, k, f"{size:,}", va="center")
    axes.set_yticks(range(8), [f"bank {k}" for k in range(8)])
    axes.invert_yaxis()
    axes.set_xticks([])
    bare(axes)
    axes.set_xlim(0, 18600)
    title = "Where it all goes: the 128's eight banks of 16,384 bytes, and how much the tape fills"
    axes.set_title(title, loc="left", fontsize=14)
    save(figure, "memory")


def learning(_):
    """Both Chunters getting better, out of what they printed while they learned."""
    figure, axes = plt.subplots(figsize=(10, 4.4))
    first, second = paths.RESULTS / "first-chunter" / "training-log.txt", paths.RESULTS / "training-log.txt"
    for path, name, colour, mark, where in (
        (first, "the first Chunter", GREY, "s", {"xytext": (0, -15), "ha": "right"}),
        (second, "Chunter 2", BLUE, "o", {"xytext": (10, 0), "ha": "left"}),
    ):
        found = re.finditer(r"^\w+ (\d+) .*?held ([\d.]+)", path.read_text(), re.M)
        lessons, bits = zip(*[(int(m[1]), float(m[2])) for m in found if int(m[1]) >= 500])
        axes.plot(lessons, bits, color=colour, lw=2.2, marker=mark, ms=5)
        axes.annotate(name, (lessons[-1], bits[-1]), textcoords="offset points", va="center", color=colour, weight="bold", **where)
    axes.set_ylim(1.65, 2.0)
    axes.set_xlim(0, 14600)
    axes.set_xlabel("lessons")
    axes.set_ylabel("bits a letter\n(less is better)")
    axes.grid(axis="y", color="#eeeeee")
    axes.spines[["top", "right"]].set_visible(False)
    axes.set_title("How surprised it is by writing of mine it never practised on, as it learns", loc="left", fontsize=14)
    save(figure, "learning")


DRAWINGS = {draw.__name__: draw for draw in (guess, head, byte, drawers, memory, learning)}


def main():
    parser = argparse.ArgumentParser(prog="chunter.pictures.drawings", description="The README's drawings.")
    parser.add_argument("names", nargs="*", metavar="NAME", help=f"which ones: {', '.join(DRAWINGS)}. All of them if you don't say")
    names = parser.parse_args().names or DRAWINGS
    plt.rcParams.update(STYLE)
    chunter = after_the_moon()
    for name in names:
        DRAWINGS[name](chunter)


if __name__ == "__main__":
    main()
