"""What all the lessons share: the graphics card, my words in a row, and how the nudges get smaller."""

import math
import os
import random

import torch
from torch.nn import functional as F

from chunter import paths, words

# DEV=cpu with no graphics card. It's only quick enough for turning a student into numbers.
DEVICE = torch.device(os.environ.get("DEV", "cuda"))
torch.backends.cuda.matmul.allow_tf32 = True
torch.set_float32_matmul_precision("high")

DATA = words.load_pieces()
PIECES = DATA["pieces"]


def stream(paragraphs, seed=None):
    """Paragraphs in a row with a nought after each, shuffled if there's a seed."""
    paragraphs = list(paragraphs)
    if seed is not None:
        random.Random(seed).shuffle(paragraphs)
    return torch.tensor([0] + [piece for paragraph in paragraphs for piece in paragraph + [0]], device=DEVICE)


KEPT_BACK = stream(DATA["held"])
KEPT_BACK_LETTERS = sum(map(len, DATA["held_text"])) + len(DATA["held"])  # and one for the end of each


def bits_a_letter(net):
    """How surprised a net is by the kept-back writing, both halves together. net gives back scores, and anything it likes after them."""
    net.eval()
    with torch.no_grad():
        scores = net(KEPT_BACK[None, :-1])[0][0].float()
        surprise = F.cross_entropy(scores, KEPT_BACK[1:], reduction="sum").item()
    net.train()
    return surprise / math.log(2) / KEPT_BACK_LETTERS


def nudge(step, steps, warm=200):
    """How big a nudge is now, out of one: quickly up, and then slowly down to nothing."""
    return min(1, (step + 1) / warm) * (0.5 + 0.5 * math.cos(math.pi * step / steps))


def lesson_file(name):
    """Where a lesson puts what it makes, in build/lessons."""
    paths.LESSONS.mkdir(parents=True, exist_ok=True)
    return paths.LESSONS / name
