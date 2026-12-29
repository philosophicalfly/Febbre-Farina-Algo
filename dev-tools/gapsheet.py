from PIL import Image, ImageDraw
import sys
T = "/userdata/system/febbre-farina-tools/renders"
ids = sys.argv[2:]
out = Image.new("RGB", (1800, 380 * len(ids)), (255, 0, 255))
for i, c in enumerate(ids):
    for k, v in enumerate("abc"):
        im = Image.open(f"{T}/gap_{c}_{v}.png").convert("RGBA").crop((150, 60, 1050, 630)).resize((600, 380))
        bg = Image.new("RGBA", im.size, (255, 0, 255, 255))
        out.paste(Image.alpha_composite(bg, im), (k * 600, i * 380))
    ImageDraw.Draw(out).text((4, i * 380 + 4), c, fill="black")
out.save(f"{T}/{sys.argv[1]}.png")
