"""How I try each change: python -m chunter.measure.tries engine NAME "why"

It builds the change, scores it with rulers it can't move (results/tries/rulers.json), says keep it only if it wins by the margin I wrote
down before I started, and writes it in results/tries/tries.jsonl whether it won or not. I think of the changes. It only keeps score.

  start                         what to beat: the model and the Z80 as they are now
  engine NAME "why"             the Z80 as it is now, with the kept model. Change spectrum/src first, and put it back if it doesn't win
  model NAME "why" STUDENT.pt   a new model out of the lessons, with the Z80 as it is now. TORCH_PYTHON can be a Python with PyTorch in

The first tries used switches in the old build tool, one for each change, so they could be turned on one at a time. Those went when the Z80
became files of its own. They're in the history of this repository at a7c7fef, in chunter2/.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

from chunter import build, compare, model, paths, simulator
from chunter.measure import score, speed

LOG = paths.TRIES / "tries.jsonl"
KEPT = paths.BUILD / "tries" / "kept.json"
KEPT_MODEL = paths.BUILD / "tries" / "kept.npz"


def rulers():
    """The rules I wrote down before I started. Nothing in here changes them."""
    return json.loads((paths.TRIES / "rulers.json").read_text())


def measure(name, numbers):
    """Build it by itself, then: the same as Python? how quick? how good? how big?"""
    folder = paths.BUILD / "tries" / name
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(numbers, folder / "model.npz")
    try:
        tape = build.build(folder / "model.npz", folder)
    except (ValueError, subprocess.CalledProcessError) as problem:
        return {"built": False, "why": str(problem)[-300:]}
    same, different = compare.compare(compare.SIXTEEN, folder)
    states = speed.a_piece(simulator.Machine(folder))
    return {
        "built": True,
        "same": same,
        "different": len(different),
        "T": round(states),
        "s": round(states / simulator.SECOND, 4),
        "held": round(score.score(model.load(folder / "model.npz")), 4),
        "tape": tape.stat().st_size,
    }


def wins(kind, before, after):
    """Is it better by enough?"""
    rules = rulers()
    if not after["built"] or after["different"] or not after["same"]:
        return False
    if kind == "engine":
        return after["T"] <= before["T"] * (1 - rules["engine_margin"])
    better = after["held"] <= before["held"] - rules["model_margin_bits"]
    return better and after["T"] <= before["T"] * (1 + rules["model_slower_allowed"])


def log(entry):
    """Write a try on the end of the list, whether it won or not."""
    entry["at"] = time.strftime("%H:%M")
    line = json.dumps(entry)
    with LOG.open("a") as file:
        file.write(line + "\n")
    print(line)


def keep(numbers, after):
    """This one won, so it's what the next one has to beat."""
    KEPT.write_text(json.dumps(after, indent=1))
    if numbers != KEPT_MODEL:
        shutil.copy(numbers, KEPT_MODEL)


def main():
    parser = argparse.ArgumentParser(prog="chunter.measure.tries", description="Try a change, and keep score.")
    kinds = parser.add_subparsers(dest="kind", required=True)
    kinds.add_parser("start")
    for kind in ("engine", "model"):
        one = kinds.add_parser(kind)
        one.add_argument("name")
        one.add_argument("why")
        if kind == "model":
            one.add_argument("student", type=os.path.abspath)
    args = parser.parse_args()

    if args.kind == "start":
        after = measure("start", paths.MODEL)
        if not after["built"] or after["different"]:
            sys.exit(f"it isn't right as it is: {after}")
        keep(paths.MODEL, after)
        print(json.dumps(after))
        return
    if not KEPT.exists():
        sys.exit("nothing to beat yet: python -m chunter.measure.tries start")
    before = json.loads(KEPT.read_text())
    numbers = KEPT_MODEL
    if args.kind == "model":
        numbers = paths.BUILD / "tries" / f"{args.name}.npz"
        python = os.environ.get("TORCH_PYTHON", sys.executable)
        export = [python, "-m", "chunter.training.export", args.student, str(numbers)]
        subprocess.run(export, check=True, env={**os.environ, "PYTHONPATH": str(paths.ROOT / "python")})
    after = measure(args.name, numbers)
    kept = wins(args.kind, before, after)
    log({"kind": args.kind, "name": args.name, "why": args.why, "before": before, "after": after, "kept": kept})
    if kept:
        keep(numbers, after)


if __name__ == "__main__":
    main()
