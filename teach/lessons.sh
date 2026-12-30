#!/bin/bash
# lessons.sh: how the two Chunters learned, from nothing, in order. Needs PyTorch and a graphics card, and it's what I ran, with the same numbers.
# It won't come out with exactly my signs: a graphics card doesn't add up in the same order twice. To start from mine instead, use d24.pt and export2.py.
set -e; cd "$(dirname "$0")"
# the pieces are in ../words/tok768.json already. To cut a site up again:  python3 corpus.py corpus-raw.json SITE;  python3 prep.py 768 tok768.json
python3 train.py teacher 1,2,3,4,5 V=768 steps=1600                     # five teachers, each from nothing, on my words only
python3 train.py dream V=768 len=1200                                   # they make up more in the same style: dream768.pt
python3 drawers.py 32 40 dr32-again.json                                # sort the pieces into drawers. Mine's dr32.json, and that's what's used below
python3 train.py student u1 V=768 p=0 kd=1 mix=.85 steps=14000 wd=0     # the first Chunter
python3 train4.py steps=10000 mine-again:m=48,gs=120,gk=24                     # Chunter 2: at most 24 signs that aren't nought in each half-row of 120
python3 export.py u1.pt first-again.npz; python3 export2.py mine-again.pt chunter2-again.npz
