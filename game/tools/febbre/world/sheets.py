"""Puts the pictures of make_assets.py beside the reference photos, one sheet for each track:

    python3 tools/febbre/world/sheets.py <looks dir> <photos dir> <out dir> [track ids ...]"""
import os
import sys

from PIL import Image, ImageDraw, ImageOps

import catalog

CELL = (400, 300)


def cell(path):
    if not os.path.exists(path):
        return Image.new("RGB", CELL, "#444444")
    with Image.open(path) as picture:
        return ImageOps.fit(picture.convert("RGB"), CELL)


def main():
    looks, photos, out, *only = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    for tid, t in catalog.load().items():
        if only and tid not in only:
            continue
        sheet = Image.new("RGB", (CELL[0] * 6, (CELL[1] + 22) * 3), "#101014")
        draw = ImageDraw.Draw(sheet)
        for row, sec in enumerate(t["sectors"]):
            for k, item in enumerate(sec["items"]):
                x, y = k * CELL[0] * 2, row * (CELL[1] + 22)
                sheet.paste(cell(os.path.join(looks, item["key"] + ".png")), (x, y + 22))
                sheet.paste(cell(os.path.join(photos, item["key"] + "_0.jpg")), (x + CELL[0], y + 22))
                draw.text((x + 6, y + 5), "%s  %s: %s" % (item["key"], item["name"], item["note"][:80]), fill="white")
        sheet.resize((sheet.width * 5 // 6, sheet.height * 5 // 6)).save(os.path.join(out, tid + ".jpg"), quality=88)


if __name__ == "__main__":
    main()
