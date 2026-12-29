import sys
from PIL import Image, ImageDraw
T = "/userdata/system/febbre-farina-tools"
cars = [("fido_cupola","coupe/5"),("elfa_gvt","gtv916/0"),("fido_bravata","bravo/3"),("lanza_cappa","kappa/4"),
        ("fido_maretta","marea/0"),("elfa_561","a156/7"),("rino_ginevra","dinor/18"),("mascherati_merat","merak/2"),
        ("elfa_gvt6","gtv6/6"),("mascherati_racer","racing/1"),("elfa_zs","sz/2")]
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
