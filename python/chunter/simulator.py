"""Chunter on a simulated 128, off the tape's own blocks.

SkoolKit does the processor, and slows memory down the way the screen does on a real one, so its count of T-states is the time a piece
takes. It starts at main, where the loader leaves off, so it never tries loading a tape. SkoolKit brings the Spectrum's ROM with it.
"""

from chunter import build, paths, tape

try:
    from skoolkit import CCMIOSimulator
    from skoolkit.pagingtracer import Memory
except ImportError:
    CCMIOSimulator = None

SECOND = 3546900  # T-states in a second, on a 128
FRAME = 70908  # and in one picture on the telly
STACK = 0xAFFE  # TOP, in chunter.asm
PC, SP, CLOCK = 24, 12, 25  # where SkoolKit keeps these

# Each key: which half-row it's in, and its bit.
KEYS = {"space": (7, 1), "1": (3, 1), "2": (3, 2), "3": (3, 4), "o": (5, 2), "a": (1, 1), "s": (1, 2), "t": (2, 16), "enter": (6, 1)}


class Ports:
    """What the processor hears and says: the keys, the memory banks and the sound chip."""

    def __init__(self):
        self.memory = None
        self.keys = [0] * 8
        self.sound = []  # (when, register, value), for everything that's gone to the sound chip
        self.border = 0
        self.outfe = 0
        self.out7ffd = 0x17
        self.outfffd = 0
        self.ay = [0] * 16
        self.register = 0

    def read_port(self, registers, port, *_):
        if port & 1:
            return 255
        down = 0
        for i in range(8):
            if not port >> (8 + i) & 1:
                down |= self.keys[i]
        return 255 ^ down & 31 ^ 64

    def write_port(self, registers, port, value, *_):
        if port & 0x8002 == 0:
            self.memory.out7ffd(value)
            self.out7ffd = value
        elif port & 0xC002 == 0xC000:
            self.register = value
        elif port & 0xC002 == 0x8000:
            self.sound.append((registers[CLOCK], self.register, value))


class Machine:
    """A 128 with Chunter in it. A place can be an address, or a label out of the Z80."""

    def __init__(self, folder=paths.BUILD):
        if CCMIOSimulator is None:
            raise RuntimeError(
                "SkoolKit's here without the part of it that's written in C, or it isn't here at all. With a C compiler: "
                "pip install --force-reinstall --no-cache-dir --no-binary skoolkit skoolkit==10.1"
            )
        self.symbols = build.read_symbols(folder / "chunter.sym")
        banks = self._banks(tape.blocks((folder / "chunter.tap").read_bytes()))
        self.ports = Ports()
        self.cpu = CCMIOSimulator(
            Memory(tuple(banks), 0x17),
            {"PC": self.symbols["main"], "SP": STACK, "IY": 0x5C3A},
            {"iff": 0, "im": 1},
            config={"frame_duration": FRAME, "int_active": 36},
        )
        self.memory = self.ports.memory = self.cpu.memory
        self.cpu.set_tracer(self.ports)
        self.registers = self.cpu.registers

    def _banks(self, blocks):
        """The tape's blocks, put where the loader would, by reading the loader's own list."""
        banks = [[0] * 16384 for _ in range(8)]
        quick = blocks[3]
        banks[2][: len(quick)] = quick
        at = self.symbols["blocks"] - 0x8000
        for data in blocks[4:]:
            bank = quick[at]
            start = int.from_bytes(quick[at + 1 : at + 3], "little") & 0x3FFF
            banks[bank][start : start + len(data)] = data
            at += 5
        return banks

    def address(self, place):
        return self.symbols.get(place, place)

    def byte(self, place, further=0):
        return self.memory[self.address(place) + further]

    def word(self, place, further=0):
        return self.byte(place, further) | self.byte(place, further + 1) << 8

    def poke(self, place, data):
        for i, value in enumerate(data, self.address(place)):
            self.memory[i] = value

    @property
    def clock(self):
        """T-states since it was switched on."""
        return self.registers[CLOCK]

    def to(self, place, most=40):
        """On to a label. It gives up after so many seconds of the Spectrum's time."""
        stop = self.address(place)
        end = self.clock + most * SECOND
        self.cpu.run(self.registers[PC])  # off the one it's on
        while self.registers[PC] != stop:
            self._trace(stop, min(end, self.clock + 10**7))
            if self.clock >= end:
                raise TimeoutError(f"never got to {place}: it's at {self.registers[PC]:04x}")
        return self.clock

    def run(self, seconds):
        """On for so long, wherever it gets to."""
        self._trace(0x10000, self.clock + int(seconds * SECOND))

    def _trace(self, stop, until):
        self.cpu.trace(self.registers[PC], stop, 0, until, True, None, None, None, None, None)

    def go(self, start, seed, temperature=1):
        """As if somebody'd typed a start and pressed ENTER, with the dice where you say."""
        self.to("ty1")
        self.poke("tb", start.encode() + b"\0")
        self.poke("tbl", [len(start)])
        self.poke("seed", seed.to_bytes(2, "little"))
        self.poke("temp", [temperature])
        self.registers[PC] = self.symbols["runit"]
        self.registers[SP] = STACK

    # ---- keys

    def hold(self, key):
        row, bit = KEYS[key]
        self.ports.keys[row] = bit

    def let_go(self):
        self.ports.keys = [0] * 8

    def press(self, key, until):
        """Hold a key down till it gets to a label. Then it's as if you'd let go long enough ago for it to notice."""
        self.hold(key)
        self.to(until)
        self.let_go()
        self.poke("lastk", [0])

    def tap(self, key, seconds=0.11):
        """A key down for so long, and up again."""
        self.hold(key)
        self.run(seconds)
        self.let_go()

    def settle(self):
        """It's waiting for you: twice round, so it's looking at the keys."""
        self.to("keys")
        self.to("keys")

    # ---- what it's got

    def piece(self):
        return self.word("tok")

    def head(self):
        """Its 192 numbers."""
        return [(self.byte("HD", i) + 128 & 255) - 128 for i in range(192)]

    def text(self):
        """What it's said so far, the way it's written down in there."""
        return bytes(self.byte("TX", i) for i in range(self.word("txl"))).decode()

    def nearly(self):
        """What's on the board: how sure it was, and [(piece, in a hundred)] for what it nearly said."""
        others = [(self.word("alts", 2 * i), self.byte("pcts", 1 + i)) for i in range(self.byte("nalt"))]
        return self.byte("pcts"), others

    def screen(self):
        """The whole screen, dots and then colours."""
        return bytes(self.memory.banks[5][:0x1B00])

    def picture(self, larger=3):
        """The screen as a picture (Pillow)."""
        from PIL import Image

        screen = self.screen()
        image = Image.new("RGB", (256, 192))
        for y in range(192):
            row = (y & 192) << 5 | (y & 7) << 8 | (y & 56) << 2
            for x in range(256):
                dot = screen[row + x // 8] >> (7 - x % 8) & 1
                colours = screen[6144 + y // 8 * 32 + x // 8]
                ink = colours & 7 if dot else colours >> 3 & 7
                light = 255 if colours & 64 else 205
                image.putpixel((x, y), (light * (ink >> 1 & 1), light * (ink >> 2 & 1), light * (ink & 1)))
        return image.resize((256 * larger, 192 * larger), Image.Resampling.NEAREST)
