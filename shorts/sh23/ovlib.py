"""Overlay helpers for vertical shorts (1080x1920 RGBA PNGs into kitov/). Use from a per-short mkov script."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); O = D + "/kitov/"; os.makedirs(O, exist_ok=True)
F = D + "/assets/LuckiestGuy.ttf"; W, H = 1080, 1920
def text(name, lines, size=110, fill=(255, 255, 255), out=(0, 0, 0), ow=9, y=300, glow=None, gap=12, box=None):
    """lines: str or list of (str, fill). y = top of block. saves kitov/<name>.png"""
    if isinstance(lines, str): lines = [(lines, fill)]
    im = Image.new("RGBA", (W, H)); f = ImageFont.truetype(F, size); dr = ImageDraw.Draw(im)
    yy = y
    for t, c in lines:
        bb = dr.textbbox((0, 0), t, font=f, stroke_width=ow); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        while tw > W - 60 and size > 30:
            size -= 4; f = ImageFont.truetype(F, size); bb = dr.textbbox((0, 0), t, font=f, stroke_width=ow); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        if box: dr.rounded_rectangle([x - 30, yy - 18, x + tw + 30, yy + th + 22], 26, fill=box)
        if glow:
            g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).text((x, yy), t, font=f, fill=glow, stroke_width=ow); g = g.filter(ImageFilter.GaussianBlur(16))
            im = Image.alpha_composite(im, g); dr = ImageDraw.Draw(im)
        dr.text((x - bb[0], yy - bb[1]), t, font=f, fill=c, stroke_width=ow, stroke_fill=out); yy += th + gap
    im.save(O + name + ".png"); return name + ".png"
def vignette():
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a = (np.clip((d - 0.65) / 0.8, 0, 1) ** 1.7 * 0.5 * 255).astype(np.uint8)
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a; Image.fromarray(v, "RGBA").save(O + "vignette.png")
vignette()
