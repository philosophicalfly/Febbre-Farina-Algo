"""One comparison sheet per car: the reference photos on top, the renders below.

    python dev-tools/carcompare.py RENDER_DIR PHOTO_DIR OUT_DIR [ids]

PHOTO_DIR holds one folder of photos per car id. RENDER_DIR is what
`build_italians.py -- [ids] --render RENDER_DIR` wrote. Needs Pillow.
"""
import os
import sys

from PIL import Image, ImageDraw

VIEWS = ("front", "rear", "side", "front34", "rear34", "top", "front34_high", "rear34_high",
         "lamps_front", "lamps_rear")
CELL = (640, 400)


def tile(path):
    im = Image.open(path).convert("RGBA")
    white = Image.new("RGBA", im.size, "white")
    white.alpha_composite(im)
    scale = min(CELL[0] / im.width, CELL[1] / im.height)
    return white.convert("RGB").resize((int(im.width * scale), int(im.height * scale)))


renders, photos, out = sys.argv[1:4]
for cid in sys.argv[4:] or sorted(os.listdir(photos)):
    folder = os.path.join(photos, cid)
    paths = [os.path.join(folder, n) for n in sorted(os.listdir(folder))]
    paths += [None] * (-len(paths) % 3)
    paths += [os.path.join(renders, f"{cid}_{v}.png") for v in VIEWS]
    sheet = Image.new("RGB", (CELL[0] * 3, CELL[1] * -(-len(paths) // 3)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        x, y = i % 3 * CELL[0], i // 3 * CELL[1]
        if path:
            sheet.paste(tile(path), (x, y))
            draw.text((x + 4, y + 4), os.path.basename(path), fill="magenta")
    sheet.save(os.path.join(out, cid + ".jpg"), quality=90)
