"""Where does the time go? python -m chunter.measure.hotspots, after make tape

It stops the simulator thousands of times in the middle of a go and looks which routine it's in.
"""

import bisect
import collections

from chunter import simulator

LOOKS = 40000


def main():
    machine = simulator.Machine()
    machine.go("The moon", 555)
    machine.to("picked")

    def is_code(name, address):
        return not name.isupper() and not name.startswith(("m_", "row")) and (0x5E00 <= address < 0x7000 or 0x8000 <= address < 0xC000)

    labels = sorted((address, name) for name, address in machine.symbols.items() if name == "row" or is_code(name, address))
    addresses = [address for address, _ in labels]
    spent = collections.Counter()
    last = machine.clock
    for look in range(LOOKS):
        where = machine.registers[simulator.PC]
        machine.cpu.run(where)
        spent[labels[bisect.bisect_right(addresses, where) - 1][1]] += machine.clock - last
        last = machine.clock
        if look % 25 == 24:
            machine.run((2500 + look % 373) / simulator.SECOND)
            last = machine.clock
    total = sum(spent.values())
    print("where a piece's time goes, by the nearest label:")
    for name, states in spent.most_common(22):
        print(f"{name:10} {100 * states / total:5.1f}%")


if __name__ == "__main__":
    main()
