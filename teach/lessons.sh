#!/bin/bash
# lessons.sh: how the first Chunter learned, from nothing, in order. Needs PyTorch and a graphics card, and it's what I ran, with the same numbers.
# It won't come out with exactly my signs: a graphics card doesn't add up in the same order twice.
set -e; cd "$(dirname "$0")"
# the pieces are in ../words/tok768.json already. To cut a site up again:  python3 corpus.py corpus-raw.json SITE;  python3 prep.py 768 tok768.json
python3 train.py teacher 1,2,3,4,5 V=768 steps=1600                     # five teachers, each from nothing, on my words only
python3 train.py dream V=768 len=1200                                   # they make up more in the same style: dream768.pt
python3 train.py student u1 V=768 p=0 kd=1 mix=.85 steps=14000 wd=0     # the first Chunter
python3 export.py u1.pt first-again.npz
