"""The screen's drawn with a few shortcuts, to save time. Is it the same as drawing all of it, every time?

The plain machine is the same tape with the shortcuts taken out of it, a byte or
two at a time. It mustn't trust anything a shortcut works out, or a fault would be on both screens and they'd match.
"""

import pytest

from chunter import simulator

JR, JR_NZ, JR_Z, NOP, LD_FROM_A = 0x18, 0x20, 0x28, 0, 0x32


def plain():
    """A Chunter that lays the text out from the top and prints every letter, every time."""
    machine = simulator.Machine()

    def jump(label, wanted, new):
        """Change the first jump of that sort after a label."""
        at = machine.address(label)
        at = next(a for a in range(at, at + 30) if machine.byte(a) == wanted)
        machine.poke(at, new)

    jump("draw", JR_Z, [NOP, NOP])  # is it all right to start from the last line?
    jump("dd1", JR_NZ, [JR])  # is that letter there already?
    last_row = machine.address("ddr") + 1  # draw writes in here how far down to look. Always look at all of it
    store = [LD_FROM_A, last_row & 255, last_row >> 8]
    start = machine.address("dr9a")
    at = next(a for a in range(start, start + 40) if [machine.byte(a + i) for i in range(3)] == store)
    machine.poke(at, [NOP] * 3)
    machine.poke(last_row, [18])
    at = machine.address("pr7") - 13  # and is it, on the board?
    at = next(a for a in range(at, at + 8) if machine.byte(a) == JR_NZ)
    machine.poke(at, [JR])
    return machine


@pytest.fixture
def both(machine):
    return machine, plain()


@pytest.mark.parametrize(
    "start, seed, temperature, keys",
    [
        ("Percy", 101, 0, {}),
        ("The moon", 555, 2, {9: "1", 12: "1", 20: "2", 30: "2"}),
        ("I thought", 3, 1, {5: "1", 6: "1"}),
        ("", 12, 2, {}),
    ],
)
def test_after_every_piece(both, start, seed, temperature, keys):
    for machine in both:
        machine.go(start, seed, temperature)
    seen = 0
    for i in range(60):
        try:
            for machine in both:
                machine.to("nx2", 8)
        except TimeoutError:
            break  # it ended
        seen += 1
        assert both[0].screen() == both[1].screen(), f"piece {i}"
        if i in keys:
            for machine in both:
                machine.press(keys[i], "nx1")
    assert seen > 10


@pytest.mark.parametrize(
    "start, seed, temperature, after",
    [("The moon", 555, 1, 30), ("Percy", 101, 1, 24), ("I thought", 3, 2, 40), ("At Christmas", 7, 0, 35), ("", 12, 1, 28)],
)
def test_after_going_back_again_and_again(both, start, seed, temperature, after):
    """Going back has to rub things out, and that's where a shortcut would leave something behind."""
    for machine in both:
        machine.go(start, seed, temperature)
        try:
            for _ in range(after):
                machine.to("nx2", 8)
        except TimeoutError:
            pass
        else:
            machine.press("space", "wt1")
        machine.settle()
    for back in range(16):
        for machine in both:
            machine.press("o", "wt1")
            machine.settle()
        assert both[0].screen() == both[1].screen(), f"back {back + 1}"
