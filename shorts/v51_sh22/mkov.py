"""SH22 overlay PNGs (1080x1920 RGBA, LuckiestGuy) -> ov/"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); O = D + "/ov/"; os.makedirs(O, exist_ok=True)
F = D + "/assets/LuckiestGuy.ttf"; W, H = 1080, 1920
def text(name, lines, size=130, ow=12, y=150, glow=None, gap=10):
    im = Image.new("RGBA", (W, H)); yy = y
    for t, c in lines:
        s = size; f = ImageFont.truetype(F, s); dr = ImageDraw.Draw(im)
        bb = dr.textbbox((0, 0), t, font=f, stroke_width=ow); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        while tw > W - 80:
            s -= 4; f = ImageFont.truetype(F, s); bb = dr.textbbox((0, 0), t, font=f, stroke_width=ow); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        x = (W - tw) // 2
        sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).text((x - bb[0] + 8, yy - bb[1] + 10), t, font=f, fill=(0, 0, 0, 150), stroke_width=ow, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
        if glow:
            g = Image.new("RGBA", (W, H)); ImageDraw.Draw(g).text((x - bb[0], yy - bb[1]), t, font=f, fill=glow, stroke_width=ow + 6); im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(18)))
        dr = ImageDraw.Draw(im); dr.text((x - bb[0], yy - bb[1]), t, font=f, fill=c, stroke_width=ow, stroke_fill=(20, 20, 30)); yy += th + gap
    im.save(O + name + ".png"); print(name, im.getbbox())
text("hook", [("GET THE", (255, 255, 255)), ("DIAMOND", (110, 235, 255))], size=150, y=120, glow=(60, 210, 255, 200))
text("iq5", [("IQ 5", (255, 80, 64))], size=220, y=110, glow=(255, 40, 30, 190))
text("iq160", [("IQ 160", (90, 170, 255))], size=210, y=110, glow=(40, 110, 255, 190))
text("iq9999", [("IQ 9999", (255, 210, 50))], size=200, y=110, glow=(255, 170, 30, 210))
text("end", [("WHICH IQ", (255, 255, 255)), ("ARE YOU?", (255, 215, 60))], size=150, y=120, glow=(0, 0, 0, 140))
