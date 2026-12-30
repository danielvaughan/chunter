"""The tape itself: is it the one that's out, and is the word list on it right?"""

import hashlib

from chunter import build, paths, words
from chunter import tape as tapes
from chunter.measure import salt


def test_it_is_the_one_thats_out(tape):
    assert hashlib.sha256(tape.read_bytes()).hexdigest() == build.SHA256
    assert tape.read_bytes() == paths.TAPE.read_bytes()


def test_every_block_loads(tape):
    """Every block's bytes xor to nothing, which is what the Spectrum looks for."""
    data = tape.read_bytes()
    at = 0
    while at < len(data):
        length = int.from_bytes(data[at : at + 2], "little")
        check = 0
        for value in data[at + 2 : at + 2 + length]:
            check ^= value
        assert check == 0
        at += 2 + length
    assert at == len(data)
    assert len(tapes.blocks(data)) == 11


def test_the_word_list_is_the_one_my_words_make(chunter):
    assert words.pack_word_list(words.allowed_words(words.load_pieces())) == chunter.words


def test_no_rude_word_gets_in():
    """Two words can squash down to the same number. None of the rude ones on my list does that to one of mine."""
    mine = words.allowed_words(words.load_pieces())
    assert salt.gets_in(mine, words.SALT) == []
    assert salt.find(mine) == words.SALT
