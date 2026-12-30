"""The model in Python: does it still score what it did, and do the small parts of it add up?"""

import numpy as np
import pytest

from chunter import model, pack, words
from chunter.measure import score

DATA = words.load_pieces()


@pytest.mark.parametrize("half, bits", [(score.FIRST_HALF, 1.7528), (score.OTHER_HALF, 1.8001), (score.BOTH, 1.7773)])
def test_it_scores_what_it_did(chunter, half, bits):
    """results/score.txt"""
    paragraphs, letters = score.halves(DATA)[half]
    assert round(score.bits_a_letter(chunter, paragraphs, letters, DATA["pieces"])[0], 4) == bits


def test_the_dice_go_all_the_way_round():
    """They land on every number there is but nought before they start again."""
    x = 1
    seen = set()
    while x not in seen:
        seen.add(x)
        x = model.dice(x)
    assert x == 1
    assert len(seen) == 65535


@pytest.mark.parametrize("text", ["The moon", "It's only", "Percy", "At Christmas", "So I thought"])
def test_writing_goes_in_and_comes_out_the_same(chunter, text):
    assert chunter.text(words.cut(words.write_down(text), chunter.pieces)).strip() == text


def test_a_row_of_signs():
    signs = [0] * 240
    signs[3], signs[5], signs[239] = 1, -1, -1
    row = pack.pack_row(np.array(signs), -2, 24)
    assert len(row) == 50
    assert row[:4] == bytes([254, 3, 5 | 128, pack.NOTHING])
    assert row[25:27] == bytes([119 | 128, pack.NOTHING])


def test_too_many_signs_wont_go_in():
    with pytest.raises(ValueError, match="room for 24"):
        pack.pack_row(np.ones(240, int), 0, 24)
