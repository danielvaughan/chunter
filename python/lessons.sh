#!/bin/bash
# lessons.sh: how Chunter learned, from nothing, in order. Needs PyTorch and a graphics card, and they're the numbers I used.
# It won't come out with exactly my signs: a graphics card doesn't add up in the same order twice. To start from mine instead, export model/d24.pt.
# What it makes goes in build/lessons, and it's big. PYTHON can be the Python that's got PyTorch in.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$here"
python="${PYTHON:-python3}"
# My words are cut up already, in model/pieces.json. To cut up a site again:
#   $python -m chunter.training.corpus SITE corpus.json; $python -m chunter.training.cut_up corpus.json pieces.json
"$python" -m chunter.training.teachers read 1 2 3 4 5      # five teachers, each from nothing, on my words only
"$python" -m chunter.training.teachers dream               # they make up more in the same style
"$python" -m chunter.training.drawers                      # sort the pieces into drawers. Mine's model/drawers.json, and that's what's used below
"$python" -m chunter.training.learn again                  # Chunter
"$python" -m chunter.training.export "$here/../build/lessons/again.pt" "$here/../build/lessons/again.npz"
