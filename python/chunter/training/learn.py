"""Chunter practises: python -m chunter.training.learn NAME

After every guess the teachers say what chances they'd have given, and the signs are nudged a tiny bit that way. It saves the best one as
build/lessons/NAME.pt.
"""

import argparse
import random
import time

import torch
from torch import nn

from chunter.training import student as students
from chunter.training.common import DATA, DEVICE, lesson_file, nudge, stream
from chunter.training.teachers import load_all, together

STEPS = 10000
ROWS, DREAMT = 64, 54  # rows of text at once, and how many of them the teachers made up
LONG, CHUNK = 48, 600  # pieces between nudges, and how far along before it starts on some new text
RATE = 3e-3
TELLING_OFF = 0.02  # how much a sum that's too big matters


def some_text(step, dreams):
    """Ten rows of mine and the rest dreamt."""
    mine = [stream(DATA["train"], 77 * step + row) for row in range(ROWS - DREAMT)]
    shortest = min(map(len, mine))
    mine = torch.stack([row[:shortest] for row in mine])
    start = random.randrange(0, max(1, shortest - CHUNK - 1))
    which = torch.randperm(len(dreams), device=DEVICE)[:DREAMT]
    dream_start = random.randrange(0, dreams.shape[1] - CHUNK)
    return torch.cat([mine[:, start : start + CHUNK], dreams[which, dream_start : dream_start + CHUNK]])


def learn(name, dreams, steps=STEPS, seed=1, faster=True):
    """All the lessons. faster has PyTorch compile the inside of it first."""
    torch.manual_seed(seed)
    student = students.new()
    teachers = load_all()  # after the student: making one uses the dice up a bit, and this is the order I did it in
    signs = [student.C, student.G, student.O, student.Q, student.E]
    others = [student.bc, student.bg, student.bo, student.bq, student.t, student.sc, student.sg]
    groups = [{"params": signs, "weight_decay": 0.02}, {"params": others, "weight_decay": 0}]
    optimiser = torch.optim.AdamW(groups, 1e-3, betas=(0.9, 0.98), fused=True)
    if faster:
        student.eight_steps = torch.compile(student.eight_steps)
    dreams = dreams.long().to(DEVICE)
    best = 9
    began = time.time()
    at = CHUNK
    random.seed(1)
    for step in range(steps):
        if at + LONG >= CHUNK:
            text = some_text(step, dreams)
            at = 0
            head = states = None
        x = text[:, at : at + LONG]
        at += LONG
        with torch.no_grad(), torch.autocast(DEVICE.type, torch.bfloat16, enabled=DEVICE.type == "cuda"):
            chances, states = together(teachers, x, states)
        for group in optimiser.param_groups:
            group["lr"] = RATE * nudge(step, steps)
        logs, head = student(x, head)
        head = head.detach()
        loss = -(chances * logs).sum(-1).mean()
        (loss + TELLING_OFF * student.telling_off).backward()
        nn.utils.clip_grad_norm_(student.parameters(), 1.0)
        optimiser.step()
        optimiser.zero_grad()
        if (step + 1) % 1000 == 0 or step == 100:
            score, over = students.score(student)
            seconds = round(time.time() - began)
            print(name, step + 1, round(loss.item(), 3), "held", round(score, 4), f"over {over:.1e}", seconds, "s", flush=True)
            if score < best:
                best = score
                sizes = {"m": student.m, "gk": student.gk}
                torch.save({"m": student.state_dict(), "A": sizes, "held": score}, lesson_file(f"{name}.pt"))
    print(name, "BEST", round(best, 4), flush=True)
    return student


def main():
    parser = argparse.ArgumentParser(prog="chunter.training.learn", description="Chunter practises.")
    parser.add_argument("name")
    parser.add_argument("--steps", type=int, default=STEPS)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    dreams = torch.load(lesson_file("dream.pt"), map_location="cpu", weights_only=True)
    learn(args.name, dreams, args.steps, args.seed)


if __name__ == "__main__":
    main()
