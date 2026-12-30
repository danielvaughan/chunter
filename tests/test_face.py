"""The robot's eyes say what the board says, even after you've gone back or had something else instead."""

import pytest

AHEAD, LOOKING_DOWN, WIDE = 0, 3, 5
EYE = (2, 26)  # row and column of its left eye


def eyes(machine):
    """Which of the seven looks it's got, off the screen."""
    row, column = EYE
    at = (row & 24) << 8 | (row & 7) << 5 | column
    screen = machine.screen()
    cell = bytes(screen[at + 256 * i] for i in range(8))
    looks = [bytes(machine.byte("EYES", look * 8 + i) for i in range(8)) for look in range(7)]
    return looks.index(cell)


def should_be(machine):
    """Wide at 50 in 100 or more, straight out from 20, and looking down at what it nearly said below that."""
    sure = machine.byte("bd", 9)  # what the board's just printed
    return WIDE if sure >= 50 else AHEAD if sure >= 20 else LOOKING_DOWN


@pytest.mark.parametrize("start, seed", [("The moon", 555), ("Percy", 101), ("I thought", 3), ("Somebody", 44), ("At Christmas", 9)])
def test_eyes(machine, start, seed):
    machine.go(start, seed)
    try:
        for _ in range(18):
            machine.to("nx2", 8)
            assert eyes(machine) == should_be(machine)
    except TimeoutError:
        return  # that go ended first
    machine.press("space", "wt1")
    machine.settle()
    assert eyes(machine) == should_be(machine)
    for back in range(8):
        machine.press("o", "wt1")
        machine.settle()
        assert eyes(machine) == should_be(machine), f"back {back + 1}"
    if machine.byte("nalt"):
        machine.press("1", "nx1")
        machine.to("nx2", 8)
        assert eyes(machine) == should_be(machine), "swapped"
