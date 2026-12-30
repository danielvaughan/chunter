"""Letters, pieces and the word list: how writing's cut up, and which words it's allowed to say.

Inside, a capital's a ^ in front of a small letter, and a word brings its space with it. So "The moon" is "^ the moon".
"""

import json
import re

from chunter import paths

# Where squashing a word starts from. chunter.measure.salt found it: with this one, no rude word squashes down to the same number as
# one of mine.
SALT = 292

# I've used them all, about birds and carols and a pub. By itself it might not mean birds.
NOT_ALONE = "tits god god's kiss beer dead".split()

LISTS = 256  # how many lists the word list's in


def write_down(text):
    """Ordinary writing, turned into the way it's written down in here."""
    text = " " + text.strip()
    text = re.sub(r"(?<![A-Za-z'])i(?![A-Za-z])", "I", text)
    text = text[:1] + text[1:2].upper() + text[2:]
    return mark_capitals(text)


def mark_capitals(text):
    """Capitals become a mark in front of the word, so The and the share a piece."""
    return re.sub(r"( ?)([A-Z])", lambda m: "^" + m[1] + m[2].lower(), text)


def read_back(text):
    """The other way: marks turned back into capitals."""
    return re.sub(r"\^( ?)(.)", lambda m: m[1] + m[2].upper(), text).replace("^", "")


def cut(text, pieces):
    """Cut writing into pieces, the longest that fits each time. A letter it doesn't know is left out."""
    number = {piece: i for i, piece in enumerate(pieces)}
    longest = max(map(len, pieces))
    out = []
    i = 0
    while i < len(text):
        for length in range(min(longest, len(text) - i), 0, -1):
            if text[i : i + length] in number:
                out.append(number[text[i : i + length]])
                i += length
                break
        else:
            i += 1
    return out


def load_pieces():
    """model/pieces.json: the pieces, and my words cut into them.

    train is what it practised on and held is what I kept back. The writing itself is read back out of the pieces, so it's only kept
    once.
    """
    data = json.loads(paths.PIECES.read_text())
    for part in ("train", "held"):
        data[part + "_text"] = [read_back("".join(data["pieces"][i] for i in ids))[1:] for ids in data[part]]
    return data


def starts_a_word(piece):
    """Does this piece end the word before it? A space does, and so does anything that isn't a letter."""
    return piece[:1] == " " or not re.match(r"[a-z']", piece)


def allowed_words(data):
    """Every word I've used, with a $ on the end, and without one the bits of it you go through on the way."""
    pieces = data["pieces"]
    allowed = set()
    for paragraph in data["train"]:
        word = ""
        on_the_way = []
        for i in paragraph + [0]:
            piece = pieces[i]
            if starts_a_word(piece):
                if word and word not in NOT_ALONE:
                    allowed.update(on_the_way + [word + "$"])
                on_the_way = []
                letters = piece.lstrip(" ")
                word = letters if re.fullmatch(r"[a-z']+", letters) and piece != " " else ""
            else:
                word += piece
            if word:
                on_the_way.append(word)
    return allowed


def squash(word, salt=SALT):
    """A word down to 23 bits: which of the 256 lists it's on, and 15 bits to know it by."""
    a = salt
    b = 0
    for letter in word.encode():
        a = (a * 33 + letter) & 0xFFFF
        b = ((b << 1 | b >> 7) & 0xFF) ^ letter
    return b ^ a >> 8, a & 0x7FFF


def pack_word_list(allowed, salt=SALT):
    """The word list as the tape has it: for each list, how many, and then two bytes each. The top bit says it's a whole word."""
    lists = [{} for _ in range(LISTS)]
    for word in allowed:
        if not word.endswith("$"):
            which, known_by = squash(word, salt)
            lists[which][known_by] = lists[which].get(known_by, 0) | (word + "$" in allowed)
    out = b""
    for one in lists:
        out += bytes([len(one)])
        out += b"".join((known_by | whole << 15).to_bytes(2, "little") for known_by, whole in sorted(one.items()))
    return out


def unpack_word_list(packed):
    """The tape's word list, back into a dictionary for each list: what a word's known by, and whether it's a whole one."""
    lists = []
    i = 0
    for _ in range(LISTS):
        count = packed[i]
        entries = [packed[i + 1 + 2 * j] | packed[i + 2 + 2 * j] << 8 for j in range(count)]
        lists.append({entry & 0x7FFF: entry >> 15 for entry in entries})
        i += 1 + 2 * count
    return lists
