"""The teachers: five bigger programs that read my words first, each from nothing, and nobody else's words.

python -m chunter.training.teachers read 1 2 3 4 5    teach them
python -m chunter.training.teachers dream             they make up more in the same style, for Chunter to practise on
"""

import argparse
import math
import time

import torch
from torch import nn
from torch.nn import functional as F

from chunter import paths
from chunter.training.common import DATA, DEVICE, KEPT_BACK, KEPT_BACK_LETTERS, PIECES, bits_a_letter, lesson_file, nudge, stream


def leave_out(x, chance, training=True):
    """Dropout with the same ones left out all the way along a row."""
    return x * F.dropout(torch.ones(x.shape[0], 1, x.shape[2], device=DEVICE), chance, training)


class Teacher(nn.Module):
    """Two LSTMs of 640, on pieces of 256 numbers each."""

    def __init__(self, size=640, looks=256, chance=0.5):
        super().__init__()
        count = len(PIECES)
        self.e = nn.Embedding(count, looks)
        self.l = nn.LSTM(looks, size, 2, batch_first=True, dropout=chance)
        self.o = nn.Linear(size, looks)
        self.b = nn.Parameter(torch.zeros(count))
        self.p = chance
        nn.init.normal_(self.e.weight, 0, 0.1)

    def forward(self, x, state=None):
        e = self.e(x)
        if self.training:
            e = e * (torch.rand(x.shape, device=DEVICE) > 0.15)[..., None] / 0.85
            e = leave_out(e, 0.4)
        y, state = self.l(e, state)
        y = leave_out(y, self.p, self.training)
        z = leave_out(self.o(y), 0.3, self.training)
        return z @ self.e.weight.t() + self.b, state


def read(number, steps=1600, rows=32, long=70):
    """Teach one. It's saved whenever it does better on the kept-back writing."""
    torch.manual_seed(number)
    teacher = Teacher().to(DEVICE)
    optimiser = torch.optim.AdamW(teacher.parameters(), 2e-3, weight_decay=0.05)
    best = 9
    step = 0
    began = time.time()
    while step < steps:
        s = stream(DATA["train"], 1000 * number + step)
        n = (len(s) - 1) // rows
        x = s[: n * rows].view(rows, n)
        y = s[1 : n * rows + 1].view(rows, n)
        state = None
        for j in range(0, n - 1, long):
            for group in optimiser.param_groups:
                group["lr"] = 2e-3 * nudge(step, steps)
            with torch.autocast(DEVICE.type, torch.bfloat16, enabled=DEVICE.type == "cuda"):
                z, state = teacher(x[:, j : j + long], state)
            loss = F.cross_entropy(z.float().flatten(0, 1), y[:, j : j + long].flatten())
            optimiser.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(teacher.parameters(), 1.0)
            optimiser.step()
            state = tuple(a.detach() for a in state)
            step += 1
            if step % 250 == 0:
                score = bits_a_letter(teacher)
                print(number, step, round(loss.item(), 3), "held", round(score, 4), round(time.time() - began), "s", flush=True)
                if score < best:
                    best = score
                    torch.save(teacher.state_dict(), lesson_file(f"teacher-{number}.pt"))
            if step >= steps:
                break
    return teacher


def load_all():
    """All the teachers there are."""
    out = []
    for path in sorted(paths.LESSONS.glob("teacher-*.pt")):
        teacher = Teacher().to(DEVICE)
        teacher.load_state_dict(torch.load(path, map_location=DEVICE, weights_only=True))
        teacher.eval()
        out.append(teacher)
    if not out:
        raise SystemExit("There aren't any teachers yet. lessons.sh has it all in order.")
    return out


def together(teachers, x, states=None):
    """What chances they'd give, all of them added up and shared out."""
    states = states or [None] * len(teachers)
    chances = 0
    after = []
    for teacher, state in zip(teachers, states):
        z, state = teacher(x, state)
        chances = chances + z.float().softmax(-1)
        after.append(state)
    return chances / len(teachers), after


@torch.no_grad()
def dream(teachers, rows=1024, long=1200, seed=5):
    """They make up more to practise on. They've only read my words as well."""
    chances, _ = together(teachers, KEPT_BACK[None, :-1])
    surprise = -(chances[0].gather(1, KEPT_BACK[1:, None]).log().sum().item())
    print("all the teachers together, held bits a letter", round(surprise / math.log(2) / KEPT_BACK_LETTERS, 4))
    torch.manual_seed(seed)
    x = torch.zeros(rows, 1, dtype=torch.long, device=DEVICE)
    states = None
    out = [x]
    for _ in range(long):
        chances, states = together(teachers, x, states)
        x = torch.multinomial(chances[:, -1] ** (1 / 0.95), 1)
        out.append(x)
    out = torch.cat(out, 1)
    print("dreamt", out.numel(), "pieces")
    return out.short().cpu()


def main():
    parser = argparse.ArgumentParser(prog="chunter.training.teachers", description="The teachers.")
    what = parser.add_subparsers(dest="what", required=True)
    what.add_parser("read", help="teach them").add_argument("numbers", nargs="+", type=int)
    what.add_parser("dream", help="they make up more to practise on")
    args = parser.parse_args()
    if args.what == "read":
        for number in args.numbers:
            read(number)
    else:
        torch.save(dream(load_all()), lesson_file("dream.pt"))


if __name__ == "__main__":
    main()
