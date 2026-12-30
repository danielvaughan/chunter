"""The keys: wait, carry on, back, and have what it nearly said. And does it notice a quick tap?"""

import random

import pytest

from chunter import simulator, words

STARTS = ["Percy", "The moon", "I thought"]


def replay(chunter, pieces):
    """Python reads the same pieces from nothing. That's what the Spectrum's head should be, however it got there."""
    chunter.reset(1)
    for piece in pieces:
        chunter.step(piece)
        chunter.take(piece)
    return chunter.h.tolist()


@pytest.mark.parametrize("case", range(18))
def test_keys_at_random(chunter, machine, case):
    """Fourteen things at random. After each one its head and its words have to be what they'd be from the start."""
    pick = random.Random(case)
    start = STARTS[case % 3]
    machine.go(start, 900 + case)
    so_far = [0] + words.cut(words.write_down(start), chunter.pieces)
    done = []
    machine.to("picked")
    so_far.append(machine.piece())
    for _ in range(14):
        what = pick.choice(["go", "go", "1", "2", "space", "back"])
        if so_far[-1] == 0:
            break
        done.append(what)
        if what in "12":
            if int(what) > machine.byte("nalt"):
                continue
            machine.to("nx2")
            instead = machine.word("alts", 2 * (int(what) - 1))
            machine.press(what, "nx1")
            so_far[-1] = instead
            assert machine.piece() == instead, done
            if instead == 0:
                break
        elif what in ("space", "back"):
            machine.to("nx2")
            machine.press("space", "wt1")
            machine.settle()
            if what == "back":
                if machine.byte("hcount") > 1:
                    machine.press("o", "wt1")
                    so_far.pop()
                assert machine.piece() == so_far[-1], done
                machine.settle()
            machine.press("space", "carry")
        machine.to("likely")
        assert machine.head() == replay(chunter, so_far), done
        assert machine.text() == "".join(chunter.pieces[p] for p in so_far if p), done
        machine.to("picked")
        so_far.append(machine.piece())
    assert done


@pytest.mark.parametrize("case", range(40))
def test_a_quick_tap_of_space(machine, case):
    """SPACE for sixty thousandths of a second, whenever. It waits, unless that go had just ended by itself."""
    machine.go(STARTS[case % 3], 100 + case)
    for _ in range(3):
        machine.to("nx2", 8)
    machine.run(random.Random(case).random() * 0.2)
    machine.tap("space", 0.06)
    machine.run(0.35)
    assert machine.byte("held") == 1 or (machine.byte("held") == 2 and machine.piece() == 0)


@pytest.mark.slow
def test_a_tap_in_a_slow_piece():
    """Some pieces take over 0.3 seconds, when the word list keeps turning things down. It has to notice then as well."""
    tapped = 0
    for case in range(40):
        start = [*STARTS, "Somebody"][[1, 0, 2, 3][case % 4]]
        machine = simulator.Machine()
        machine.go(start, 700 + case)
        times = []
        try:
            for _ in range(45):
                times.append(machine.to("picked", 8))
        except TimeoutError:
            pass  # that go ended
        slow = [i for i in range(1, len(times)) if times[i] - times[i - 1] > 0.3 * simulator.SECOND]
        if not slow:
            continue
        machine = simulator.Machine()
        machine.go(start, 700 + case)
        for _ in range(slow[0]):
            machine.to("picked", 8)
        machine.run((times[slow[0]] - times[slow[0] - 1]) / simulator.SECOND / 2 - 0.03)
        machine.tap("space", 0.06)
        machine.run(0.5)
        assert machine.byte("held") == 1, (start, case)
        tapped += 1
    assert tapped


SPACE_STARTS = ["The moon", "Percy", "I thought it was wonderf", "we went to the beach and", "Somebody", "At Christmas"]


def first_piece(machine, taps=()):
    """How long till it's said something, with SPACE tapped at these times on the way."""
    taps = list(taps)
    waited = 0
    while machine.byte("hcount") == 0 and waited < 30:
        if taps and waited >= taps[0]:
            taps.pop(0)
            machine.tap("space")
            waited += 0.11
        else:
            machine.run(0.01)
            waited += 0.01
    return waited


@pytest.mark.parametrize("case", range(12))
def test_space_while_its_still_reading(case):
    """It keeps the SPACE, says its first piece no later than it would have, and then waits."""

    def new():
        machine = simulator.Machine()
        machine.go(SPACE_STARTS[case % 6], 300 + case)
        return machine

    without = first_piece(new())
    pick = random.Random(case)
    taps = sorted(pick.uniform(0.02, max(0.05, without - 0.15)) for _ in range(1 + case % 3))
    machine = new()
    assert first_piece(machine, taps) <= without + 0.02
    machine.run(0.4)
    assert machine.byte("held") == 1


@pytest.mark.parametrize("case", range(12))
def test_space_just_as_it_ends(case):
    """It may wait or it may end, but it mustn't write on past the end."""

    def new():
        machine = simulator.Machine()
        machine.go(SPACE_STARTS[case % 6], 300 + case)
        return machine

    machine = new()
    ended = 0
    while machine.byte("held") != 2:
        machine.run(0.02)
        ended += 0.02
        assert ended < 60
    machine = new()
    machine.run(max(0, ended - random.Random(case).uniform(-0.3, 0.3)))
    machine.tap("space")
    machine.run(0.6)
    assert machine.byte("held") != 0
