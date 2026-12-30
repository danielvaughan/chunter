"""Chunter as it learns: the same sums as chunter.model, but in a form that can be nudged.

Everything's rounded the way the Spectrum rounds it, and the nudges pretend it wasn't. The names are the ones in chunter.model.
"""

import json
import math

import torch
from torch import nn
from torch.nn import functional as F

from chunter import paths
from chunter.training.common import DEVICE, KEPT_BACK, KEPT_BACK_LETTERS, PIECES

HALF = 120  # numbers in half a row


def rounded(x):
    """To a whole number. A nudge goes straight through."""
    return x + (x.round() - x).detach()


def sign(x):
    """To -1, 0 or 1. A nudge goes through as long as it isn't too far out."""
    near = x.clamp(-1.5, 1.5)
    return near + (near.round().clamp(-1, 1) - near).detach()


def too_big(x):
    """A telling-off for a sum that's near the edge of a byte."""
    return F.relu(x.abs() - 112).mean()


class Student(nn.Module):
    """n numbers remembered, m for what a piece looks like, a how coarse they go in, gl gate steps, gk signs to half a row."""

    def __init__(self, drawers, n=192, m=48, a=7, gl=8, gk=24):
        super().__init__()
        self.n, self.m, self.a, self.gl, self.gk = n, m, a, gl, gk
        self.K = len(drawers)
        count = len(PIECES)
        across = n + m

        def signs(rows):
            return nn.Parameter(torch.randn(rows, across) * 0.5)

        self.E = nn.Parameter(torch.randn(count, m) * a * 0.3)
        self.C = signs(n)
        self.G = signs(n)
        self.O = signs(count)
        self.Q = signs(self.K)
        self.bc = nn.Parameter(torch.zeros(n))
        self.bg = nn.Parameter(torch.linspace(-1.0, 0.5, n))
        self.bo = nn.Parameter(torch.zeros(count))
        self.bq = nn.Parameter(torch.zeros(self.K))
        self.t = nn.Parameter(torch.tensor(-2.4))
        self.sc = nn.Parameter(torch.tensor(0.0))
        self.sg = nn.Parameter(torch.tensor(0.0))
        which = torch.zeros(count, dtype=torch.long)
        for d, drawer in enumerate(drawers):
            which[drawer] = d
        self.register_buffer("g", which)  # which drawer each piece is in
        self.telling_off = 0

    def few_signs(self, w):
        """Only so many in each half-row that aren't nought, so there's room for a byte each."""
        v = w.detach().abs().view(w.shape[0], -1, HALF)
        keep = v.topk(self.gk, 2).indices
        return sign(w) * torch.zeros_like(v).scatter(2, keep, 1.0).view(w.shape)

    def whole(self):
        """The numbers as the tape will have them: C, G, O, E, Q."""
        looks = rounded(self.E.clamp(-self.a, self.a))
        return self.few_signs(self.C), self.few_signs(self.G), self.few_signs(self.O), looks, self.few_signs(self.Q)

    def scales(self):
        """How much a sum's worth, for where a number goes and for how far."""
        return 63 / (32 * self.sc.exp()), self.gl / (64 * self.sg.exp())

    def fit(self, z):
        """In one byte. While it's learning it's told off for going over, and when it's marked it really does go round the clock."""
        if self.training:
            self.telling_off = self.telling_off + too_big(z)
            return z.clamp(-128, 127)
        self.over = self.over + ((z > 127) | (z < -128)).float().sum()
        self.sums = self.sums + z.numel()
        return (z + 128) % 256 - 128

    def step(self, h, x, whole):
        """One piece, exactly. It's how it's marked."""
        u = torch.cat([rounded(h * (self.a / 63)), x], 1)
        kc, kg = self.scales()
        c = rounded((self.fit(u @ whole[0].t() + rounded(self.bc * 32)) * kc).clamp(-63, 63))
        g = rounded((self.fit(u @ whole[1].t() + rounded(self.bg * 32)) * kg + self.gl / 2).clamp(0, self.gl))
        return h + rounded((c - h) * g / self.gl)

    @staticmethod
    def eight_steps(h, e, C, G, bc, bg, kc, kg, a, gl):
        """Eight pieces at once, for the learning only, because it's quicker. The same as step."""
        out = []
        telling_off = 0
        for x in e.unbind(1):
            u = torch.cat([rounded(h * (a / 63)), x], 1)
            c = u @ C + bc
            g = u @ G + bg
            telling_off = telling_off + too_big(c) + too_big(g)
            further = rounded((c.clamp(-128, 127) * kc).clamp(-63, 63)) - h
            how_far = rounded((g.clamp(-128, 127) * kg + gl / 2).clamp(0, gl))
            h = h + rounded(further * how_far / gl)
            out.append(h)
        return torch.stack(out, 1), h, telling_off

    def forward(self, x, h=None):
        """Pieces in, and for each one the log of the chance of every piece coming next."""
        whole = self.whole()
        rows, long = x.shape
        e = whole[3][x]
        h = torch.zeros(rows, self.n, device=DEVICE) if h is None else h
        self.telling_off = 0
        self.over = self.sums = 0
        heads = []
        if self.training:
            C, G = whole[0].t().contiguous(), whole[1].t().contiguous()
            bc, bg = rounded(self.bc * 32), rounded(self.bg * 32)
            kc, kg = self.scales()
            for i in range(0, long, 8):
                some, h, telling_off = self.eight_steps(h, e[:, i : i + 8], C, G, bc, bg, kc, kg, self.a, self.gl)
                heads.append(some)
                self.telling_off = self.telling_off + telling_off
            y = torch.cat(heads, 1)
        else:
            for i in range(long):
                h = self.step(h, e[:, i], whole)
                heads.append(h)
            y = torch.stack(heads, 1)
        u = torch.cat([rounded(y * (self.a / 63)), e], 2)
        z = self.fit(u @ whole[2].t() + rounded(self.bo * 16)) * self.t.exp()
        q = (self.fit(u @ whole[4].t() + rounded(self.bq * 16)) * self.t.exp()).log_softmax(-1)
        # a piece's chance is its drawer's, times its own in the drawer
        drawer = self.g.expand(z.shape)
        best = torch.full((*z.shape[:2], self.K), -1e9, device=DEVICE).scatter_reduce(2, drawer, z.detach(), "amax", include_self=False)
        total = torch.zeros_like(best).scatter_add(2, drawer, (z - best.gather(2, drawer)).exp())
        return z - (total.log() + best)[..., self.g] + q[..., self.g], h


def new(**sizes):
    """A student that knows nothing, with my drawers."""
    return Student(json.loads(paths.DRAWERS.read_text()), **sizes).to(DEVICE)


def load(path):
    """One that's learned, and what it scored."""
    saved = torch.load(path, map_location=DEVICE, weights_only=True)
    sizes = {name: int(value) for name, value in saved["A"].items() if name in ("n", "m", "gl", "gk")}
    student = new(**sizes)
    student.load_state_dict({name: value for name, value in saved["m"].items() if name != "M"})  # M: a mask I tried, all ones
    return student, saved["held"]


def score(student):
    """Bits a letter on the kept-back writing, both halves, and how much of the time a sum went round the clock."""
    student.eval()
    with torch.no_grad():
        logs = student(KEPT_BACK[None, :-1])[0][0].float()
        surprise = F.nll_loss(logs, KEPT_BACK[1:], reduction="sum").item()
    student.train()
    return surprise / math.log(2) / KEPT_BACK_LETTERS, (student.over / student.sums).item()
