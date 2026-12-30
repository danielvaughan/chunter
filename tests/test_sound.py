"""It starts quiet, and S turns the hum on and off without stopping it writing."""

import pytest

VOLUME = 8  # the sound chip's register for how loud. 16 is a note dying away, and nought is quiet


def volumes(machine, seconds):
    """What went to the volume in that time."""
    before = len(machine.ports.sound)
    machine.run(seconds)
    return {value for _, register, value in machine.ports.sound[before:] if register == VOLUME}


@pytest.mark.parametrize("case", range(12))
def test_s_turns_the_hum_on_and_off(chunter, machine, case):
    start = ["The moon", "Percy", "I thought", "Somebody", "At Christmas", "It's only"][case % 6]
    seed = next(s for s in range(500 + case, 65536, 12) if len(chunter.go(start, s)[1]) > 50)  # one that won't end while I'm listening
    machine.go(start, seed)
    for _ in range(2):
        machine.to("nx2", 8)
    assert volumes(machine, 1.5) <= {0}
    machine.tap("s")
    assert machine.byte("snd") == 1
    assert 16 in volumes(machine, 1.5)
    machine.tap("s")
    assert machine.byte("snd") == 0
    machine.run(0.2)
    assert 16 not in volumes(machine, 1.5)
    assert machine.byte("held") == 0, "it stopped writing"
