"""How quick is it? python -m chunter.measure.speed, after make tape

It counts the Spectrum's clock in the simulator, which slows memory down the way a real 128 does. The go it's timed on is the one in
results/tries/rulers.json: "The moon", dice 555, ordinary, from the first piece to the 25th. Then the sixteen goes in compare.py, for how
slow the slow ones are.
"""

import json
from concurrent.futures import ProcessPoolExecutor

from chunter import model, paths, simulator
from chunter.compare import MOST, SIXTEEN


def a_piece(machine):
    """T-states a piece, on the go everything's timed on."""
    start, seed, temperature, pieces = json.loads((paths.TRIES / "rulers.json").read_text())["speed_go"]
    machine.go(start, seed, temperature)
    times = [machine.to("picked") for _ in range(pieces)]
    return (times[-1] - times[0]) / (pieces - 1)


def each_piece(go):
    """How many seconds each piece of a go took."""
    start, temperature, seed = go
    _, said, _ = model.load().go(start, seed, temperature, MOST)
    machine = simulator.Machine()
    machine.go(start, seed, temperature)
    times = [machine.to("picked") for _ in said]
    return [(b - a) / simulator.SECOND for a, b in zip(times, times[1:])]


def main():
    states = a_piece(simulator.Machine())
    print(f"Chunter 2: {states:,.0f} T-states a piece, {states / simulator.SECOND:.3f} seconds")
    with ProcessPoolExecutor() as pool:
        times = sorted(seconds for go in pool.map(each_piece, SIXTEEN) for seconds in go)
    middle = times[len(times) // 2]
    over = {limit: sum(t > limit for t in times) for limit in (0.25, 0.4)}
    print(
        f"over sixteen starts: {len(times)} pieces, the middle one {middle:.3f} s, {over[0.25]} over 0.25 s, {over[0.4]} over 0.4 s, "
        f"the slowest {times[-1]:.2f} s"
    )


if __name__ == "__main__":
    main()
