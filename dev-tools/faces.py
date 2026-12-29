from PIL import Image, ImageDraw
import sys
sys.path.insert(0, "/userdata/roms/ports/FebbreFarina/game/tools/febbre")
from italian_specs import CARS
T = "/userdata/system/febbre-farina-tools/renders"
out = Image.new("RGB", (1600, 250 * 6))
for i, c in enumerate(CARS):
    row = Image.new("RGB", (800, 250))
    for k, v in enumerate(("front", "rear")):
        im = Image.open(f"{T}/{c}_{v}.png").crop((300, 180, 1300, 820)).resize((400, 256))
        row.paste(im, (k * 400, 0))
    ImageDraw.Draw(row).text((5, 4), c, fill="black")
    out.paste(row, (i % 2 * 800, i // 2 * 250))
out.save(f"{T}/faces.jpg", quality=92)
