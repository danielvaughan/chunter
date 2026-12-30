"""Spectrum tape files: blocks, headers, and the one line of BASIC that starts it all off."""

HEADER, DATA = 0, 255
PROGRAM, CODE = 0, 3

CLEAR, LOAD, CODE_WORD, RANDOMIZE, USR = b"\xfd", b"\xef", b"\xaf", b"\xf9", b"\xc0"


def block(kind, data):
    """One block: how long, what kind, the bytes, and a byte that's all of them xored together so a bad load shows."""
    body = bytes([kind]) + data
    check = 0
    for value in body:
        check ^= value
    return (len(body) + 1).to_bytes(2, "little") + body + bytes([check])


def header(kind, name, length, address, extra):
    """What comes before a file, so the Spectrum knows what it is."""
    numbers = b"".join(n.to_bytes(2, "little") for n in (length, address, extra))
    return block(HEADER, bytes([kind]) + name.ljust(10).encode() + numbers)


def basic_number(n):
    """A number in BASIC: what you see, and then the five bytes the Spectrum really uses."""
    return str(n).encode() + b"\x0e\0\0" + n.to_bytes(2, "little") + b"\0"


def loader_line(start):
    """10 CLEAR 24063: LOAD ""CODE: RANDOMIZE USR start"""
    line = CLEAR + basic_number(24063) + b":" + LOAD + b'""' + CODE_WORD + b":" + RANDOMIZE + USR + basic_number(start) + b"\r"
    return (10).to_bytes(2, "big") + len(line).to_bytes(2, "little") + line


def make(name, quick, slow, banks, start):
    """The whole tape. BASIC loads the quick part at $8000 and jumps to start, and that loads the rest, in the order of its list."""
    basic = loader_line(start)
    out = header(PROGRAM, name, len(basic), 10, len(basic)) + block(DATA, basic)
    out += header(CODE, name, len(quick), 0x8000, 0x8000) + block(DATA, quick)
    return out + block(DATA, slow) + b"".join(block(DATA, data) for data in banks.values())


def blocks(tape):
    """The other way: what's in each block of a tape."""
    out = []
    at = 0
    while at < len(tape):
        length = int.from_bytes(tape[at : at + 2], "little")
        out.append(tape[at + 3 : at + 1 + length])
        at += 2 + length
    return out
