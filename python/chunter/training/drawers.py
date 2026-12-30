"""Sort the pieces into drawers, by what the teachers think goes in the same sort of place: python -m chunter.training.drawers

It writes build/lessons/drawers.json. Mine's model/drawers.json, and that's the one the lessons use.
"""

import json

import torch

from chunter import words
from chunter.training.common import DATA, DEVICE, PIECES, lesson_file
from chunter.training.teachers import load_all

DRAWERS, MOST = 32, 40  # how many drawers, and the most that fit in one
WORD_STARTS = 0.5  # how much it matters whether a piece starts a word


def share_out(distance):
    """Each piece to its nearest drawer with room in it. The ones that mind most go first."""
    count, drawers = distance.shape
    where = torch.full((count,), -1, device=DEVICE)
    inside = [0] * drawers
    nearest = distance.topk(2, 1, largest=False).values
    order = (nearest[:, 1] - nearest[:, 0]).argsort(descending=True).tolist()
    liked = distance.argsort(1).tolist()
    for i in order:
        for d in liked[i]:
            if inside[d] < MOST:
                where[i] = d
                inside[d] += 1
                break
    return where, inside


def sort_pieces(teachers):
    """Eight goes at it, and the tidiest one wins. Gives back the drawers, the most used first."""
    count = len(PIECES)
    looks = torch.cat([torch.nn.functional.normalize(t.e.weight, dim=1) for t in teachers], 1) / len(teachers) ** 0.5
    stream = torch.tensor([piece for paragraph in DATA["train"] for piece in paragraph + [0]], device=DEVICE)
    used = torch.bincount(stream, minlength=count).float()
    starts = torch.tensor([words.starts_a_word(p) for p in PIECES], device=DEVICE)
    looks = torch.cat([looks, starts[:, None] * WORD_STARTS], 1).detach()
    matters = used.clamp(1) ** 0.5
    best = None
    for seed in range(8):
        torch.manual_seed(seed)
        chosen = [int(torch.multinomial(matters, 1))]
        for _ in range(DRAWERS - 1):
            far = torch.cdist(looks, looks[chosen]).min(1).values ** 2 * matters
            chosen.append(int(torch.multinomial(far, 1)))
        middle = looks[chosen].clone()
        for _ in range(40):
            where, inside = share_out(torch.cdist(looks, middle) ** 2)
            for d in range(DRAWERS):
                if inside[d]:
                    mine = where == d
                    middle[d] = (looks[mine] * matters[mine, None]).sum(0) / matters[mine].sum()
        spread = (((looks - middle[where]) ** 2).sum(1) * matters).sum().item()
        if best is None or spread < best[0]:
            best = (spread, where.clone())
    where = best[1].tolist()
    drawers = [[i for i in range(count) if where[i] == d] for d in range(DRAWERS)]
    drawers = [sorted(drawer, key=lambda i: -used[i].item()) for drawer in drawers if drawer]
    drawers.sort(key=lambda drawer: -sum(used[i].item() for i in drawer))
    return drawers


def main():
    drawers = sort_pieces(load_all())
    lesson_file("drawers.json").write_text(json.dumps(drawers))
    for drawer in drawers:
        print(len(drawer), " ".join(repr(PIECES[i]) for i in drawer[:8]))


if __name__ == "__main__":
    main()
