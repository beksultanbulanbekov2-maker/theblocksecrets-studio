"""On-screen captions (LuckiestGuy, original) -> ov/o%04d.png (1080x1920 RGBA, one per global frame; empty = transparent).
Captions sit in the top band (y 200-360 px of 1920) so they never cover a face; pop-in + fade-out.
usage: python3 mkov.py [W H outdir]"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
FONT = "/tmp/claude-0/s/085304137031/scratchpad/shb/assets/LuckiestGuy.ttf"
if not os.path.exists(FONT): FONT = os.path.join(D, "assets", "LuckiestGuy.ttf")
W, H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1080, 1920)
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(D, "ov")
TOTAL = 828
# (first global frame, last global frame, text, size px@1080, fill, heart)
CAPS = [(36, 72, "WHO LEFT THIS?", 118, (255, 236, 90), False),
        (73, 112, "DAY 2", 150, (255, 255, 255), False),
        (157, 194, "DAY 3", 150, (255, 255, 255), False),
        (229, 278, "THAT NIGHT...", 124, (190, 215, 255), False),
        (337, 396, "WHO IS IT?!", 134, (255, 236, 90), False),
        (553, 594, "NEXT MORNING", 120, (255, 255, 255), False),
        (765, 828, "TAG YOUR\nBIG BRO", 132, (255, 236, 90), True)]
Y_TOP = 210


def heart(dr, cx, cy, s, col):
    px = ["0110110", "1111111", "1111111", "1111111", "0111110", "0011100", "0001000"]
    c = s / 7.0
    for r, row in enumerate(px):
        for k, b in enumerate(row):
            if b == "1":
                x0 = cx - s / 2 + k * c; y0 = cy - s / 2 + r * c
                dr.rectangle([x0 + c * 0.12 + 6, y0 + c * 0.12 + 6, x0 + c + 6, y0 + c + 6], fill=(40, 10, 20, 200))
    for r, row in enumerate(px):
        for k, b in enumerate(row):
            if b == "1":
                x0 = cx - s / 2 + k * c; y0 = cy - s / 2 + r * c
                dr.rectangle([x0, y0, x0 + c, y0 + c], fill=col)


def render_caption(text, size, fill, hrt, scale, alpha):
    sc = W / 1080.0; fs = max(8, int(size * sc * scale))
    font = ImageFont.truetype(FONT, fs)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    lines = text.split("\n"); y = Y_TOP * sc
    sw = max(2, int(fs * 0.09))
    for ln in lines:
        bb = dr.textbbox((0, 0), ln, font=font, stroke_width=sw); tw = bb[2] - bb[0]; th = bb[3] - bb[1]
        x = (W - tw) / 2 - bb[0]
        dr.text((x + fs * 0.06, y + fs * 0.08), ln, font=font, fill=(20, 12, 30, 170), stroke_width=sw, stroke_fill=(20, 12, 30, 170))
        dr.text((x, y), ln, font=font, fill=fill + (255,), stroke_width=sw, stroke_fill=(34, 22, 40, 255))
        y += th * 1.12
        last = (x, tw)
    if hrt:
        heart(dr, W / 2, y + 70 * sc * scale, 110 * sc * scale, (240, 50, 80, 255))
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    empty = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for g in range(1, TOTAL + 1):
        im = empty
        for (a, b, t, s, c, h) in CAPS:
            if a <= g <= b:
                u = g - a; v = b - g
                scale = 1.0 + 0.35 * math.exp(-u / 2.2) * math.cos(u * 0.9) - (0.4 if u == 0 else 0) if u < 9 else 1.0
                scale = max(0.55, scale)
                alpha = min(1.0, (u + 1) / 3.0, (v + 1) / 5.0)
                im = render_caption(t, s, c, h, scale, alpha)
        im.save(os.path.join(OUT, "o%04d.png" % g), optimize=False, compress_level=1)
    print("overlays", TOTAL, OUT)


if __name__ == "__main__":
    main()
