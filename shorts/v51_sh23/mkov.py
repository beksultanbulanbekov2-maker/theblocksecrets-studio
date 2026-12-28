"""SH23 overlays: 1080x1920 RGBA PNGs (LuckiestGuy, white/yellow, black outline, soft shadow) -> overlays/ + overlays.json"""
import os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(D, "overlays"); os.makedirs(O, exist_ok=True)
F = os.path.join(D, "assets", "LuckiestGuy.ttf"); W, H = 1080, 1920
def text(name, lines, size, y, ow=12):
    im = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(im); yy = y; f = ImageFont.truetype(F, size)
    sh = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sh)
    pos = []
    for t, c in lines:
        bb = dr.textbbox((0, 0), t, font=f, stroke_width=ow); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2; pos.append((t, c, x - bb[0], yy - bb[1])); yy += th + 14
    for t, c, x, y_ in pos: sd.text((x + 6, y_ + 10), t, font=f, fill=(0, 0, 0, 150), stroke_width=ow, stroke_fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); dr = ImageDraw.Draw(im)
    for t, c, x, y_ in pos: dr.text((x, y_), t, font=f, fill=c, stroke_width=ow, stroke_fill=(0, 0, 0))
    im.save(os.path.join(O, name + ".png")); return name + ".png", (y, yy)
ov = []
n, b = text("hook", [("SOMETHING", (255, 255, 255)), ("HUGE!", (255, 214, 40))], 150, 190); ov.append(dict(img=n, f0=6, f1=58, box=b))
n, b = text("end", [("WHO WON?", (255, 214, 40))], 170, 150); ov.append(dict(img=n, f0=600, f1=637, box=b))
json.dump(ov, open(os.path.join(D, "overlays.json"), "w"), indent=1); print(ov)
