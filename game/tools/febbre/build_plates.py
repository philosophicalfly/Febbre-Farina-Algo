"""The number plates: FEBBRE or FARINA in the logo's lettering and colours on dark grey.
    python3 tools/febbre/build_plates.py      (from game/)
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_art import word

SIZE = (512, 114)  # the plate is 0.50 x 0.11 m
GREY = (46, 47, 52, 255)
FACES = {
    "febbre": [(0, (255, 255, 190)), (0.45, (255, 214, 20)), (0.52, (240, 110, 0)), (1, (255, 190, 20))],
    "farina": [(0, (255, 214, 40)), (0.45, (255, 140, 0)), (0.52, (226, 30, 20)), (1, (255, 78, 30))],
}
os.makedirs("assets/textures/plates", exist_ok=True)
for name, face in FACES.items():
    art = word(name.upper(), 150, face)
    art = art.crop(art.getbbox())
    k = min((SIZE[0] - 44) / art.width, (SIZE[1] - 18) / art.height)
    art = art.resize((int(art.width * k), int(art.height * k)), Image.LANCZOS)
    plate = Image.new("RGBA", SIZE, GREY)
    plate.alpha_composite(art, ((SIZE[0] - art.width) // 2, (SIZE[1] - art.height) // 2))
    plate.convert("RGB").save(f"assets/textures/plates/{name}.png")
