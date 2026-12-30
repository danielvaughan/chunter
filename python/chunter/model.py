"""Chunter in Python: every sum the Spectrum does, in whole numbers and in the same order. The tape has to say exactly what this says.

It's a gated recurrent net with 192 units and one gate. The weights are -1, 0 or 1. It chooses a drawer, and then a piece out of the
drawer. Every sum's one byte, and goes round the clock if it's too big.

The names are the ones in the Z80, in spectrum/src/sums.asm, choose.asm and nearly.asm.
"""

import re

import numpy as np

from chunter import paths, words

CAREFUL, ORDINARY, DAFT = 0, 1, 2
TEMPERATURES = (0.4, 0.6, 0.85)


def byte(x):
    """What's left when a sum's kept in one byte: -128 to 127, round the clock."""
    return ((np.asarray(x) + 128) & 255) - 128


def dice(x):
    """The next number the dice give. It's a 16-bit xorshift, with shifts of 7, 9 and 8."""
    x ^= x << 7 & 0xFFFF
    x ^= x >> 9
    x ^= x << 8 & 0xFFFF
    return x & 0xFFFF


class Chunter:
    """The model, and where it's up to.

    Out of the file of numbers:
      C, G    signs, 192 rows of 240: where each number goes, and how far
      Q, O    signs, 32 rows and 768: how much it wants each drawer, and each piece
      E       what each piece looks like: 48 numbers from -7 to 7
      bc, bg, bq, bo   what each of those rows starts from
      CT, GT  what a sum comes to, for C and for G
      gl      how many steps there are in how far
      A       how coarse the numbers going in to a sum are
      gk      how many signs that aren't nought there's room for in half a row
      tau     what a score of one's worth
      drawers for each one, its first piece and how many
      pieces, words   what the pieces say, and the packed word list

    Where it's up to: h is its head, the 192 numbers. word is the word it's in the middle of. free says that word needn't be a real one,
    because you started it. seed is where the dice are.
    """

    def __init__(self, numbers):
        self.__dict__.update(numbers)
        self.lists = words.unpack_word_list(self.words)
        self.V = len(self.O)
        self.n = len(self.C)
        self.K = len(self.Q)
        self.ACT = np.array([round(h * self.A / 63) for h in range(-63, 64)])
        self.exp = np.array([[int(255 * np.exp(-i * self.tau / t) + 0.5) for i in range(256)] for t in TEMPERATURES])
        self.first = np.array([words.starts_a_word(p) for p in self.pieces])
        self.letters = [p.lstrip(" ") if re.fullmatch(r" ?[a-z']+", p) else "" for p in self.pieces]
        self.reset(1)

    def reset(self, seed):
        """Nothing in its head, and the dice at seed."""
        self.h = np.zeros(self.n, int)
        self.seed = seed
        self.word = ""
        self.free = False

    # ---- the sums

    def going_in(self, piece):
        """What goes in to a sum: all it remembers, and what the piece looks like."""
        return np.concatenate([self.ACT[self.h + 63], self.E[piece]])

    def step(self, piece):
        """It's told a piece. What it remembers changes, and then it works out how much it wants each drawer (zq)."""
        u = self.going_in(piece)
        cell_sum = self.C @ u + self.bc
        gate_sum = self.G @ u + self.bg
        where = self.CT[cell_sum & 255]
        how_far = self.GT[gate_sum & 255]
        self.h = self.h + np.round((where - self.h) * how_far / self.gl).astype(int)
        self.u = self.going_in(piece)
        drawer_sum = self.Q @ self.u + self.bq
        self.zq = byte(drawer_sum)
        self.sums = (cell_sum, gate_sum, drawer_sum)  # before they went round, for measuring

    def drawer(self, d):
        """How much it wants each piece in drawer d."""
        first, count = self.drawers[d]
        return byte(self.O[first : first + count] @ self.u + self.bo[first : first + count])

    # ---- choosing

    def chances(self, scores, temperature):
        """Scores to chances. The best's 255."""
        return self.exp[temperature][scores.max() - scores].copy()

    def throw(self, chances):
        """The dice land on one of them."""
        self.seed = dice(self.seed)
        return int(np.argmax(np.cumsum(chances) > (self.seed * int(chances.sum()) >> 16)))

    def pick(self, temperature):
        """The next piece: a drawer, then a piece out of it, and again if it isn't allowed that one."""
        q = self.chances(self.zq, temperature)
        self.q0 = int(q.sum())
        while q.any():
            d = self.throw(q)
            p = self.chances(self.drawer(d), temperature)
            self.d = d
            self.p0 = int(p.sum())
            self.pq = int(q[d])
            first = self.drawers[d][0]
            while p.any():
                i = self.throw(p)
                self.pi = int(p[i])
                p[i] = 0
                if self.allowed(first + i):
                    self.left = p
                    return first + i
            q[d] = 0
        return self.fall()

    def fall(self):
        """Nothing it's allowed in any drawer. So anything it is allowed, and if there's nothing it can stop the word there."""
        self.seed = dice(self.seed)
        start = self.seed * self.V >> 16
        self.d = -1
        for _ in range(2):
            for i in range(self.V):
                piece = (start + i) % self.V
                if self.allowed(piece):
                    return piece
            self.free = True
        return 0

    def nearly(self, most=3):
        """How sure it was of the last piece, in a hundred, and the likeliest others in the same drawer: [(piece, in a hundred)]."""
        if self.d < 0:
            return 0, []
        first = self.drawers[self.d][0]

        def in_a_hundred(chance):
            return (self.pq * 100 // self.q0) * (int(chance) * 100 // self.p0) // 100

        left = self.left.copy()
        others = []
        for _ in range(8):  # it looks at eight at most
            i = int(np.argmax(left))
            chance = left[i]
            if not chance:
                break
            left[i] = 0
            if self.allowed(first + i):
                others.append((first + i, in_a_hundred(chance)))
            if len(others) == most:
                break
        return in_a_hundred(self.pi), others

    # ---- words

    def on_the_list(self, word, whole=False):
        """Is it a word I've used, or part of the way to one?"""
        which, known_by = words.squash(word)
        found = self.lists[which].get(known_by)
        return found is not None and (not whole or found == 1)

    def allowed(self, piece):
        """May it say this next?"""
        if self.first[piece]:
            if self.word and not self.free and not self.on_the_list(self.word, whole=True):
                return False
            return not self.letters[piece] or self.on_the_list(self.letters[piece])
        return self.on_the_list(self.word + self.pieces[piece])

    def take(self, piece):
        """Keep count of the word it's in the middle of."""
        if self.first[piece]:
            self.word = self.letters[piece]
            self.free = False
        else:
            self.word += self.pieces[piece]

    # ---- a whole go

    def begin(self, start, seed):
        """It reads the start of a sentence. Gives back the pieces of it, with the nought every go begins with."""
        self.reset(seed)
        read = [0] + (words.cut(words.write_down(start), self.pieces) if start else [])
        for piece in read:
            self.step(piece)
            self.take(piece)
        self.free = bool(self.word) and not self.on_the_list(self.word)
        return read

    def go(self, start, seed, temperature=ORDINARY, most=110):
        """A whole go. Gives back the pieces of the start, the pieces it said, and what it nearly said each time."""
        read = self.begin(start, seed)
        said = []
        almost = []
        while len(said) < most:
            piece = self.pick(temperature)
            said.append(piece)
            almost.append(self.nearly())
            if piece == 0:
                break
            self.take(piece)
            self.step(piece)
        return read, said, almost

    def text(self, pieces):
        """What some pieces say, in ordinary writing."""
        return words.read_back("".join(self.pieces[p] for p in pieces if p))


def load(path=paths.MODEL):
    """A Chunter, out of its file of numbers. The file's a numpy one with Python lists of words in it, so only load one you trust."""
    with np.load(path, allow_pickle=True) as data:
        numbers = {}
        for name in data.files:
            value = data[name]
            if value.dtype.kind == "i":
                value = value.astype(int)
            numbers[name] = value if value.shape else value.item()
    numbers["pieces"] = list(numbers["pieces"])
    return Chunter(numbers)
