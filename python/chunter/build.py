"""Build the tape: python -m chunter.build

The model's numbers become tables, sjasmplus turns spectrum/src into bytes, and they all go on a tape in build/. With --check it only
looks whether the tape that's been built is the one that's out.
"""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

from chunter import model, pack, paths, tape

SHA256 = "2511bbbc3bd0d6fb12f3cf65b9af112cf39184aa6f83df949e26892d5b19f431"


def read_symbols(path):
    """Where every label in the Z80 ended up."""
    symbols = {}
    for line in Path(path).read_text().splitlines():
        if ": EQU" in line:
            name, value = line.split(": EQU")
            symbols[name] = int(value, 16)
    return symbols


def assemble(out, source=paths.SOURCE):
    """Run sjasmplus. It reads the tables out of the folder out, and leaves hot.bin, cold.bin and chunter.sym there."""
    program = os.environ.get("SJASMPLUS") or "sjasmplus"
    if not shutil.which(program):
        sys.exit(f"I can't find {program}. The README says where to get it. Then put it on your PATH, or its place in SJASMPLUS.")
    command = [program, "--nologo", "--msg=war", f"-I{out}", f"--outprefix={out}{os.sep}", f"--sym={out / 'chunter.sym'}"]
    subprocess.run(command + [str(source / "chunter.asm")], check=True)


def build(numbers=paths.MODEL, out=paths.BUILD, source=paths.SOURCE):
    """The whole thing. Gives back where the tape is."""
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    packed = pack.pack(model.load(numbers))
    for name, data in packed.files.items():
        (out / name).write_bytes(data if isinstance(data, bytes) else data.encode())
    assemble(out, source)
    quick, slow = (out / "hot.bin").read_bytes(), (out / "cold.bin").read_bytes()
    start = read_symbols(out / "chunter.sym")["start"]
    made = out / "chunter.tap"
    made.write_bytes(tape.make("chunter", quick, slow, packed.banks, start))
    return made


def check(made=paths.BUILD / "chunter.tap"):
    """Is it the tape that's out?"""
    if not made.exists():
        sys.exit("There's no tape yet: make tape")
    right = True
    for path in (made, paths.TAPE):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        right = right and digest == SHA256
        print(digest, path.relative_to(paths.ROOT))
    print("The same, and it's the one that's out." if right else f"NOT THE SAME. It should be {SHA256}")
    return right


def main():
    parser = argparse.ArgumentParser(prog="chunter.build", description="Build Chunter's tape.")
    parser.add_argument("--check", action="store_true", help="don't build, only compare the tape with the one that's out")
    if parser.parse_args().check:
        sys.exit(not check())
    made = build()
    print(f"made {made.relative_to(paths.ROOT)}, {made.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
