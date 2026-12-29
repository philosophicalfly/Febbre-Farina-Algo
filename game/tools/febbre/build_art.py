"""Logo and Batocera art, all drawn here (own lettering, 90s arcade look).
    python3 tools/febbre/build_art.py [SCREENSHOT.png]
Writes assets/ui/logo.png and the port's images; its cover is cut from the title scene's layers.
"""
import json
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SPLASH = "assets/ui/splash/"
IMAGES = "/userdata/roms/ports/images"
PURPLE, DEEP, INK = (150, 18, 26), (70, 6, 12), (14, 2, 4) # red block shadow: nothing pink or purple

# ---------------------------------------------------------------- lettering
# every glyph is 10 units tall: (outline, holes), corners cut like a racing stencil
GLYPHS = {
    "F": (7.4, [(0, 1.5), (1.5, 0), (7.4, 0), (7.4, 2.6), (3, 2.6), (3, 3.8), (6.4, 3.8), (6.4, 6.2), (3, 6.2), (3, 10), (0, 10)], []),
    "B": (8, [(0, 0), (6, 0), (8, 2), (8, 3.8), (6.8, 5), (8, 6.2), (8, 8), (6, 10), (0, 10)],
          [[(3, 2.2), (5, 2.2), (5, 3.9), (3, 3.9)], [(3, 6.1), (5, 6.1), (5, 7.8), (3, 7.8)]]),
    "I": (3, [(0, 0), (3, 0), (3, 10), (0, 10)], []),
    "S": (8, [(2, 0), (8, 0), (8, 2.6), (3, 2.6), (3, 3.7), (6.5, 3.7), (8, 5.2), (8, 8.5), (6, 10), (0, 10), (0, 7.4),
              (5, 7.4), (5, 6.3), (1.5, 6.3), (0, 4.8), (0, 1.5)], []),
    "U": (8, [(0, 0), (3, 0), (3, 7.3), (5, 7.3), (5, 0), (8, 0), (8, 8), (6, 10), (2, 10), (0, 8)], []),
    "P": (8, [(0, 0), (6, 0), (8, 2), (8, 5), (6, 7), (3, 7), (3, 10), (0, 10)], [[(3, 2.4), (5, 2.4), (5, 4.6), (3, 4.6)]]),
    "E": (7.4, [(0, 1.5), (1.5, 0), (7.4, 0), (7.4, 2.6), (3, 2.6), (3, 3.8), (6.4, 3.8), (6.4, 6.2), (3, 6.2), (3, 7.4),
                (7.4, 7.4), (7.4, 10), (1.5, 10), (0, 8.5)], []),
    "R": (8, [(0, 0), (6, 0), (8, 2), (8, 4.6), (6.6, 6), (8.2, 10), (5, 10), (3.8, 6.6), (3, 6.6), (3, 10), (0, 10)],
          [[(3, 2.4), (5, 2.4), (5, 4.2), (3, 4.2)]]),
    "C": (7.6, [(2, 0), (7.6, 0), (7.6, 2.6), (3, 2.6), (3, 7.4), (7.6, 7.4), (7.6, 10), (2, 10), (0, 8), (0, 2)], []),
    "O": (8, [(2, 0), (6, 0), (8, 2), (8, 8), (6, 10), (2, 10), (0, 8), (0, 2)], [[(3, 2.6), (5, 2.6), (5, 7.4), (3, 7.4)]]),
    "A": (8.4, [(2.4, 0), (6, 0), (8.4, 2.4), (8.4, 10), (5.4, 10), (5.4, 7.6), (3, 7.6), (3, 10), (0, 10), (0, 2.4)],
          [[(3, 2.5), (5.4, 2.5), (5.4, 5.2), (3, 5.2)]]),
    "D": (8, [(0, 0), (5.6, 0), (8, 2.4), (8, 7.6), (5.6, 10), (0, 10)], [[(3, 2.6), (5, 2.6), (5, 7.4), (3, 7.4)]]),
    "V": (8.6, [(0, 0), (3, 0), (4.3, 6), (5.6, 0), (8.6, 0), (6, 10), (2.6, 10)], []),
    "N": (8.4, [(0, 0), (3.2, 0), (5.4, 4.6), (5.4, 0), (8.4, 0), (8.4, 10), (5.2, 10), (3, 5.4), (3, 10), (0, 10)], []),
    "T": (7.6, [(0, 0), (7.6, 0), (7.6, 2.6), (5.3, 2.6), (5.3, 10), (2.3, 10), (2.3, 2.6), (0, 2.6)], []),
}
SHEAR = 0.32  # lean, per unit of height


def word_mask(text, height, ss=3):
    """The word as an antialiased mask."""
    k = height / 10.0 * ss
    gap = 0.9
    width = sum(GLYPHS[c][0] for c in text) + gap * (len(text) - 1) + 10 * SHEAR
    size = (int(width * k) + 2, int(10 * k) + 2)
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    x = 0.0
    for c in text:
        w, outline, holes = GLYPHS[c]
        def at(p, x=x):
            return ((x + p[0] + (10 - p[1]) * SHEAR) * k, p[1] * k)
        d.polygon([at(p) for p in outline], fill=255)
        for hole in holes:
            d.polygon([at(p) for p in hole], fill=0)
        x += w + gap
    return mask.resize((size[0] // ss, size[1] // ss), Image.LANCZOS)


def ramp(size, stops):
    ys = np.linspace(0, 1, size[1])
    cols = np.stack([np.interp(ys, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(cols[:, None, :], size[0], 1).astype(np.uint8), "RGB").convert("RGBA")


def solid(mask, colour):
    img = Image.new("RGBA", mask.size, colour + (0,))
    img.putalpha(mask)
    return img


def word(text, height, face):
    """A word with its gradient face, bright rim and red block shadow."""
    m = word_mask(text, height)
    depth, pad = max(4, height // 7), max(6, height // 12)
    size = (m.width + depth + 2 * pad, m.height + depth + 2 * pad)
    full = Image.new("L", size, 0)
    full.paste(m, (pad, pad))
    fat = full.filter(ImageFilter.MaxFilter(2 * max(2, height // 34) + 1))
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    for i in range(depth, -1, -1):
        out.alpha_composite(solid(ImageChops.offset(fat.filter(ImageFilter.MaxFilter(5)), i, i), INK))
    for i in range(depth, 0, -1):
        mix = i / depth
        col = tuple(int(PURPLE[c] * (1 - mix) + DEEP[c] * mix) for c in range(3))
        out.alpha_composite(solid(ImageChops.offset(fat, i, i), col))
    out.alpha_composite(solid(fat, (255, 236, 190)))
    grad = Image.new("RGBA", size, (0, 0, 0, 0))
    grad.paste(ramp((size[0], m.height), face), (0, pad))
    grad.putalpha(full)
    # speed cuts through the lower half
    cut = ImageDraw.Draw(grad)
    for k, f in enumerate((0.62, 0.73, 0.84)):
        y = pad + int(m.height * f)
        cut.rectangle((0, y, size[0], y + max(1, height // 60) + k), fill=(96, 8, 40, 0))
    out.alpha_composite(Image.composite(grad, Image.new("RGBA", size, (0, 0, 0, 0)), full))
    return out


def logo(w=1180, h=500):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hot = [(0, (255, 214, 40)), (0.45, (255, 140, 0)), (0.52, (226, 30, 20)), (1, (255, 78, 30))]
    gold = [(0, (255, 255, 190)), (0.45, (255, 214, 20)), (0.52, (240, 110, 0)), (1, (255, 190, 20))]
    top = word("FEBBRE", 176, gold)
    low = word("FARINA", 176, hot)
    img.alpha_composite(top, ((w - top.width) // 2 - 30, 40))
    img.alpha_composite(low, ((w - low.width) // 2 + 40, 250))
    return img


def fit(img, width):
    return img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)


def cover(w=720, h=1000):
    """The title scene (tools/build/splash_art.gd) cut upright around the red car, the logo made to fit."""
    with open(SPLASH + "layers.json", encoding="utf-8") as f:
        places = json.load(f)
    page = Image.open(SPLASH + "sky.png").convert("RGBA")
    for part, at in places.items():
        if part not in ("sky", "logo"):
            page.alpha_composite(Image.open(SPLASH + part + ".png").convert("RGBA"), tuple(at))
    wide = page.height * w // h
    img = page.crop((1390 - wide // 2, 0, 1390 - wide // 2 + wide, page.height)).resize((w, h), Image.LANCZOS)
    img.alpha_composite(fit(logo(), w - 30), (15, 40))
    return img


def main():
    logo().save("assets/ui/logo.png")
    cover().convert("RGB").save(IMAGES + "/febbre-farina-cover.png")
    fit(logo(), 600).save(IMAGES + "/febbre-farina-logo.png")
    if len(sys.argv) > 1:
        Image.open(sys.argv[1]).convert("RGB").save(IMAGES + "/febbre-farina-screenshot.png")


if __name__ == "__main__":
    main()
