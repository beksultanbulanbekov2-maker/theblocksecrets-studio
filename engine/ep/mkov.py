import os, sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); O = D + "/kitov/"
sys.path.insert(0, D); from lines import LINES
F = D + "/assets/LuckiestGuy.ttf"
def outlined(text, size, fill, out=(0, 0, 0), ow=6, W=1920, H=1080, y=None, glow=None):
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im); f = ImageFont.truetype(F, size)
    bb = dr.textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) // 2; y = y if y is not None else (H - th) // 2
    if glow:
        g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).text((x, y), text, font=f, fill=glow); g = g.filter(ImageFilter.GaussianBlur(18)); im = Image.alpha_composite(im, g); im = Image.alpha_composite(im, g)
        dr = ImageDraw.Draw(im)
    dr.text((x, y), text, font=f, fill=fill, stroke_width=ow, stroke_fill=out)
    return im
NAMES = {"grim": "GRIMVAULT", "vinn": "VINN", "old": "OLD VINN", "blaze": "BLAZE", "frost": "FROST", "zephyr": "ZEPHYR", "kid": "KID", "cit": "CITIZEN"}
for lid, who, text in LINES:
    im = outlined(text, 58, (255, 255, 255), y=905)
    im.save(O + f"sub_{lid}.png")
outlined("DOOMSDAY", 230, (255, 205, 70), (60, 15, 0), 12, glow=(255, 170, 40, 255), y=360).save(O + "title.png")
t = outlined("TO BE CONTINUED...", 110, (255, 255, 255), (0, 0, 0), 9, y=880); t.save(O + "tbc.png")
# vignette (black, alpha rises to the corners)
W, H = 1920, 1080; yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
a = (np.clip((d - 0.6) / 0.85, 0, 1) ** 1.7 * 0.55 * 255).astype(np.uint8)
v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a; Image.fromarray(v, "RGBA").save(O + "vignette.png")
print(len(os.listdir(O)))
