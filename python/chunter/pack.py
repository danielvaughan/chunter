"""The model's numbers, turned into what the Z80 looks things up in. It writes numbers and no code.

What it makes, all in build/:
  *.bin        the tables that go in at $8000 (spectrum/src/chunter.asm says where each one is and what it's for)
  sizes.inc    how big things are
  where.inc    where each block of rows is, where each drawer starts, and where the pieces' looks are
  banks.inc    the list the loader reads: which bank, where, how long
  letters.inc  the letters it knows, and where every eighth piece's letters start
"""

from dataclasses import dataclass, field

import numpy as np

from chunter import words

BANK = 16384
TOP = 0xC000  # where a bank shows
QUICK = (0, 4, 6)  # banks the screen doesn't hold up
SLOW = (1, 3)  # and ones it does. 5's the screen, 2's the quick code and 7's the word list
HALF = 120  # how many numbers there are in half a row
NOTHING = 120  # the number that's always nought, for rows with fewer signs
LETTERS = 0x9C00  # LETTERS, WORD_START and the screen's squares, as they are in chunter.asm
WORD_LIST = 0xC000
SQUARES = 0x5800


@dataclass
class Packed:
    """Everything the assembler needs, and what goes in each bank."""

    files: dict = field(default_factory=dict)  # name: bytes or words
    banks: dict = field(default_factory=dict)  # bank: bytes, in the order they go on the tape
    places: dict = field(default_factory=dict)  # block: (bank, address)


def pack_row(signs, start, room):
    """One row of signs: what it starts from, then the signs that aren't nought from each half, and one more to make it even.

    A sign's a byte: which number, and the top bit says take it away. There's always room for the same number, so every row's as long.
    """
    out = [start & 255]
    for half in range(2):
        part = signs[half * HALF : (half + 1) * HALF]
        used = [i | (128 if part[i] < 0 else 0) for i in np.flatnonzero(part)]
        if len(used) > room:
            raise ValueError(f"{len(used)} signs in half a row, and there's room for {room}")
        out += used + [NOTHING] * (room - len(used))
    if len(out) % 2:
        out.append(NOTHING)
    return bytes(out)


def pack_looks(looks):
    """What the pieces look like, two numbers to a byte."""
    return b"".join(bytes(row[0::2] | row[1::2] << 4) for row in (looks + 7).astype(np.uint8))


def pack_letters(pieces):
    """The letters of every piece, one after another, with the top bit on each one's last letter. And where every eighth one starts."""
    letters = b""
    eighths = []
    for i, piece in enumerate(pieces):
        if i % 8 == 0:
            eighths.append(LETTERS + len(letters))
        plain = piece.encode("latin1")
        letters += plain[:-1] + bytes([plain[-1] | 128])
    return letters, eighths


def colour(h):
    """A number's colour on the screen: blues and greens below nought, reds and yellows above, brighter for bigger."""
    steps = sum(abs(h) >= x for x in (4, 9, 16, 26))
    return ((0, 0x08, 0x48, 0x28, 0x68) if h < 0 else (0, 0x10, 0x50, 0x30, 0x70))[steps]


def tables(model):
    """The tables: {file name: bytes}."""
    act = bytearray(256)
    for h in range(-63, 64):
        act[h & 255] = int(model.ACT[h + 63]) & 255
        act[(h & 255) ^ 128] = colour(h)
    move = b""
    for steps in range(model.gl + 1):
        move += bytes(int(np.round((((i + 128) % 256 - 128) * steps) / model.gl)) & 255 for i in range(256))
    squares = [SQUARES + 32 * (1 + i // 24) + i % 24 for i in range(model.n)]  # 24 across, from the second row down
    low = bytes(a & 255 for a in squares).ljust(256, b"\0")
    high = bytes(a >> 8 for a in squares).ljust(256, b"\0")
    starts = []
    at = 0
    for _ in range(words.LISTS):
        starts.append(WORD_LIST + at)
        at += 1 + 2 * model.words[at]
    return {
        "cell.bin": bytes(int(x) & 255 for x in model.CT),
        "gate.bin": bytes(int(x) & 255 for x in model.GT),
        "same.bin": bytes(range(256)),
        "act.bin": bytes(act),
        "chance.bin": model.exp.astype(np.uint8).tobytes(),
        "move.bin": move,
        "square.bin": low + high,
        "wordstart.bin": bytes(a & 255 for a in starts) + bytes(a >> 8 for a in starts),
    }


def rows_and_looks(model):
    """Every block that has to go in a bank, in the order they get to choose. The drawers used most go first."""
    room = int(model.gk)

    def rows(signs, starts):
        return b"".join(pack_row(row, int(start), room) for row, start in zip(signs, starts))

    blocks = [("C", rows(model.C, model.bc)), ("G", rows(model.G, model.bg)), ("Q", rows(model.Q, model.bq))]
    for d, (first, count) in enumerate(model.drawers):
        some = slice(first, first + count)
        blocks.append((f"D{d}", rows(model.O[some], model.bo[some])))
    looks = pack_looks(model.E)
    size = 128 * (model.E.shape[1] // 2)  # 128 pieces to a block
    looks = [(f"E{i}", looks[i * size : (i + 1) * size]) for i in range(6)]
    return blocks, looks


def fill_banks(rows, looks):
    """Put each block in the first bank it fits in: the rows where they're quickest, and the looks where it doesn't matter."""
    banks = {bank: b"" for bank in QUICK + SLOW}
    places = {}
    for blocks, order in ((rows, QUICK + SLOW), (looks, SLOW + QUICK)):
        for name, data in blocks:
            bank = next((b for b in order if len(banks[b]) + len(data) <= BANK), None)
            if bank is None:
                raise ValueError(f"no room for {name} ({len(data)} bytes)")
            places[name] = (bank, TOP + len(banks[bank]))
            banks[bank] += data
    return banks, places


def pack(model):
    """All of it, for a chunter.model.Chunter."""
    across = model.E.shape[1]
    if (model.n + across, across % 2, model.V) != (2 * HALF, 0, 768):
        raise ValueError("the Z80's made for 240 numbers going in and 768 pieces")
    packed = Packed()
    rows, looks = rows_and_looks(model)
    packed.banks, packed.places = fill_banks(rows, looks)
    packed.banks[7] = bytes(model.words)
    packed.files = tables(model)
    letters, eighths = pack_letters(model.pieces)
    packed.files["pieces.bin"] = letters

    history = (TOP >> 8) + (len(model.words) + 255) // 256  # the first page of bank 7 after the word list
    sizes = {"N": model.n, "M": across, "V": model.V, "KD": model.K, "GK": int(model.gk), "GL": model.gl}
    sizes |= {"HISTP": history, "HN": 256 - history, "SALT": words.SALT}
    packed.files["sizes.inc"] = "".join(f"{name:7} equ {value}\n" for name, value in sizes.items())

    counts = {"C": model.n, "G": model.n, "Q": model.K} | {f"D{d}": n for d, (_, n) in enumerate(model.drawers)}
    where = "blks:                                   ; bank, how many rows, where: C, G, Q and then the drawers\n"
    for name, count in counts.items():
        bank, address = packed.places[name]
        where += f"        db {bank},{count}\n        dw {address}\n"
    where += "dfirst: dw " + ",".join(str(first) for first, _ in model.drawers) + "\n"
    where += "echunk:                                 ; what the pieces look like, 128 at a time: bank, where\n"
    for name, _ in looks:
        bank, address = packed.places[name]
        where += f"        db {bank}\n        dw {address}\n"
    packed.files["where.inc"] = where

    banks = "blocks: db 5\n        dw cold,coldend-cold\n"
    banks += "".join(f"        db {bank}\n        dw $C000,{len(data)}\n" for bank, data in packed.banks.items())
    packed.files["banks.inc"] = banks + "        db 255\n"

    single = sorted(p for p in model.pieces if len(p) == 1 and p not in "\0^")
    packed.files["letters.inc"] = f"lets:   db {','.join(str(ord(c)) for c in single)},255\neighths: dw {','.join(map(str, eighths))}\n"
    return packed
