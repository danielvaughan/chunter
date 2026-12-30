"""Six of the robot's faces, out of the dots on the tape: python -m chunter.pictures.robot, after make tape"""

from PIL import Image

from chunter import paths, simulator

ACROSS, DOWN = 8, 9  # squares
AHEAD, RIGHT, DOWN_LEFT, WIDE, SLEEPY = 0, 2, 3, 5, 6
CAREFUL, ORDINARY, DAFT = 0, 1, 2
SHUT, SMILE, SMALL, ROUND, MOUTH_WIDE = range(5)
# eyes, brows, mouth, humming, working, how sure from nought to 8
FACES = [
    (AHEAD, CAREFUL, SHUT, 0, 1, 0),
    (DOWN_LEFT, CAREFUL, SMALL, 1, 1, 2),
    (WIDE, ORDINARY, ROUND, 1, 1, 8),
    (RIGHT, DAFT, MOUTH_WIDE, 1, 1, 5),
    (SLEEPY, CAREFUL, SMILE, 0, 0, 4),
    (SLEEPY, ORDINARY, SMILE, 0, 0, 1),
]
COLOURS = [(0, 0, 0), (0, 0, 215), (215, 0, 0), (215, 0, 215), (0, 215, 0), (0, 215, 215), (215, 215, 0), (215, 215, 215)]
BLUE, RED = 1, 2


def face(machine, eyes, brows, mouth, humming, working, sure, larger=4):
    """One face, put together the way face.asm does it."""

    def dots(label, number):
        return [machine.byte(label, number * 8 + i) for i in range(8)]

    cells = {(x, y): dots("ROBOT", y * ACROSS + x) for y in range(DOWN) for x in range(ACROSS)}
    ink = {(x, y): machine.byte("RATTR", y * ACROSS + x) for y in range(DOWN) for x in range(ACROSS)}
    cells[2, 2] = cells[5, 2] = dots("EYES", eyes)
    cells[3, 5] = cells[4, 5] = dots("GRILLE", humming)
    for i, x in enumerate((2, 5)):
        cells[x, 1] = dots("BROWS", brows * 2 + i)
    for i, x in enumerate((3, 4)):
        cells[x, 3] = dots("MOUTHS", mouth * 2 + i)
        cells[x, 6] = dots("DIALS", sure * 2 + i)
        ink[x, 0] = RED if working else BLUE
    image = Image.new("RGB", (ACROSS * 8, DOWN * 8))
    for (x, y), cell in cells.items():
        for row, value in enumerate(cell):
            for bit in range(8):
                if value >> (7 - bit) & 1:
                    image.putpixel((x * 8 + bit, y * 8 + row), COLOURS[ink[x, y]])
    return image.resize((image.width * larger, image.height * larger), Image.Resampling.NEAREST)


def main():
    machine = simulator.Machine()
    faces = [face(machine, *what) for what in FACES]
    wide, high = faces[0].size
    sheet = Image.new("RGB", (len(faces) * (wide + 16), high + 16), (40, 40, 40))
    for i, one in enumerate(faces):
        sheet.paste(one, (8 + i * (wide + 16), 8))
    sheet.save(paths.PICTURES / "robot.png")
    print("drew robot")


if __name__ == "__main__":
    main()
