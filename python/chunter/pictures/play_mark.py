"""A still from the film with a play mark on it, so it looks like something you can press.

python -m chunter.pictures.play_mark STILL OUT.jpg
"""

import argparse

from PIL import Image, ImageDraw

SIZE = (1280, 720)
FINER = 4  # it's drawn four times as big and shrunk, so the edges are smooth


def main():
    parser = argparse.ArgumentParser(prog="chunter.pictures.play_mark", description="Put a play mark on a still.")
    parser.add_argument("still")
    parser.add_argument("out")
    args = parser.parse_args()
    image = Image.open(args.still).convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
    middle_x, middle_y = SIZE[0] // 2, SIZE[1] // 2

    def stencil(draw_it):
        mask = Image.new("L", (SIZE[0] * FINER, SIZE[1] * FINER))
        draw_it(ImageDraw.Draw(mask))
        return mask.resize(SIZE, Image.Resampling.LANCZOS)

    def at(x, y):
        return (middle_x + x) * FINER, (middle_y + y) * FINER

    button = stencil(lambda d: d.rounded_rectangle((*at(-84, -58), *at(84, 58)), 26 * FINER, fill=215))
    arrow = stencil(lambda d: d.polygon([at(-24, -32), at(-24, 32), at(36, 0)], fill=255))
    image.paste((20, 20, 24), (0, 0), button)
    image.paste((255, 255, 255), (0, 0), arrow)
    image.save(args.out, quality=88)


if __name__ == "__main__":
    main()
