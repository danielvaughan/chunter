"""Every try in results/tries, in order: python -m chunter.pictures.tries

Top: seconds a piece on a Spectrum 128. Bottom: bits a letter on the half of the kept-back text I chose against. Lower's better for both.
Filled dots were kept and rings weren't. The first Chunter's the first dot.
"""

import json

import matplotlib

from chunter import paths

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, GREY, INK = "#257de0", "#666666", "#191919"
FIRST = {"s": 2922530 / 3546900, "held": 1.6889}
STYLE = {"font.size": 12, "axes.edgecolor": "#cccccc", "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY}
NAMES = {
    "new engine: one byte a weight, byte sums, drawers": ("new engine", (46, 30)),
    "word-table": ("word table", (0, -34)),
    "lazy-text": ("lazy text", (0, 30)),
    "upd-inline": ("update in two loops", (0, -34)),
    "word-hash-once": ("hash once", (0, 30)),
}
THIN = {"arrowstyle": "-", "color": GREY, "lw": 0.8}


def every_try():
    """The first few I did by hand, and then the rest, in order."""
    return [json.loads(line) for name in ("hand.jsonl", "tries.jsonl") for line in (paths.TRIES / name).read_text().splitlines()]


def draw_line(axes, tries, what, label):
    """A dot for each try, and a line for the best one so far."""
    best = None
    line = []
    for i, entry in enumerate(tries):
        value = entry.get("after", {}).get(what)
        if value is None:
            continue  # it wouldn't build, so there's nothing to draw
        kept = entry.get("kept")
        if kept:
            best = value
        line.append((i, best))
        axes.plot(i, value, "o", ms=9, mfc=BLUE if kept else "white", mec=BLUE if kept else GREY, mew=2, zorder=3)
    x, y = zip(*line, (len(tries) - 0.5, line[-1][1]))
    axes.step(x, y, where="post", color=BLUE, lw=2, zorder=2)
    axes.set_ylabel(label, color=INK)
    axes.grid(axis="y", color="#eeeeee")
    axes.spines[["top", "right"]].set_visible(False)


def main():
    tries = every_try()
    plt.rcParams.update(STYLE)
    layout = {"hspace": 0.12, "height_ratios": [3, 2]}
    figure, (quick, good) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True, gridspec_kw=layout)
    draw_line(quick, tries, "s", "Seconds a piece")
    draw_line(good, tries, "held", "Bits a letter\n(lower writes better)")
    quick.set_ylim(0, 0.9)
    good.set_ylim(1.67, 1.77)
    good.set_xlabel("Try, in the order they were made", color=INK)
    quick.text(1.0, FIRST["s"], "  the first Chunter, 0.82 s", va="center", color=INK)
    good.text(1.0, FIRST["held"], "  the first Chunter", va="center", color=INK)
    good.text(1.5, 1.735, "the new engine writes a bit worse, and nothing's mended that yet", va="bottom", color=INK, fontsize=11)
    pointing = {"textcoords": "offset points", "ha": "center", "fontsize": 10, "color": INK, "arrowprops": THIN}
    for i, entry in enumerate(tries):
        if entry["name"] in NAMES and entry.get("kept"):
            name, where = NAMES[entry["name"]]
            quick.annotate(name, (i, entry["after"]["s"]), xytext=where, **pointing)
    moves = [i for i, entry in enumerate(tries) if entry["name"].startswith("move-")]
    quick.annotate("ten moves, none worth 1%", ((moves[0] + moves[-1]) / 2, 0.17), xytext=(0, 50), **pointing)
    quick.set_title("Making Chunter better: every try. Filled were kept, rings weren't", loc="left", color=INK, fontsize=14)
    figure.savefig(paths.PICTURES / "tries.png", dpi=110, bbox_inches="tight")
    print("drew tries:", len(tries))


if __name__ == "__main__":
    main()
