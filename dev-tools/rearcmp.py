import sys
from PIL import Image, ImageDraw
T = "/userdata/system/febbre-farina-tools"
cars = [("fiat_coupe","coupe/5"),("alfa_gtv","gtv916/0"),("fiat_bravo","bravo/3"),("lancia_kappa","kappa/4"),
        ("fiat_marea","marea/0"),("alfa_156","a156/7"),("fiat_dino","dinor/18"),("maserati_merak","merak/2"),
        ("alfa_gtv6","gtv6/6"),("maserati_racing","racing/1"),("alfa_sz","sz/2")]
o = Image.new("RGB", (1600, 6 * 300), "white")
for k, (cid, ref) in enumerate(cars):
    x, y = k % 2 * 800, k // 2 * 300
    for n, p in enumerate((f"{T}/renders/{cid}_rear.png", f"{T}/refs_rear/{ref}.jpg")):
        im = Image.open(p).convert("RGBA")
        bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im); im = bg.convert("RGB")
        if n == 0:
            box = Image.open(p).convert("RGBA").getbbox()
            im = im.crop(box) if box else im
        im.thumbnail((400, 296)); o.paste(im, (x + n * 400, y))
    ImageDraw.Draw(o).text((x + 4, y + 2), cid, fill="black")
o.save(f"{T}/renders/rearcmp.jpg", quality=92)
