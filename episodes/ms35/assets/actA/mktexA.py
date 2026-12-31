"""textures for MS35 acts A1-A3 (our own pixel art): Kai's camera screen frames, Grandpa's book page"""
from PIL import Image, ImageDraw
import random, os
OUT = "/tmp/claude-0/s/085304137031/scratchpad/ms35/assets/actA"
W, H = 64, 48
def up(im, k=6): return im.resize((im.width * k, im.height * k), Image.NEAREST)
def forest_bg(seed=1, dark=1.0):
    r = random.Random(seed); im = Image.new("RGB", (W, H), (int(14*dark), int(22*dark), int(24*dark))); d = ImageDraw.Draw(im)
    for y in range(H):                                           # fog gradient
        c = int((10 + 22 * (y / H)) * dark); d.line([(0, y), (W, y)], fill=(c, c + 8, c + 10))
    for k in range(9):                                           # tree trunks
        x = r.randint(0, W - 4); w = r.choice((2, 3, 4)); g = int((6 + r.randint(0, 8)) * dark)
        d.rectangle([x, 0, x + w, H], fill=(g, g + 3, g + 4))
    d.rectangle([0, H - 8, W, H], fill=(int(18*dark), int(28*dark), int(22*dark)))
    return im
def rec_dot(im):
    d = ImageDraw.Draw(im); d.rectangle([2, 2, 4, 4], fill=(230, 30, 30)); return im
# 1) amber light in the fog (2 frames: the light swings)
for i, (x, y) in enumerate(((30, 20), (33, 21))):
    im = forest_bg(3); d = ImageDraw.Draw(im)
    for rr, c in ((7, (60, 34, 12)), (5, (110, 60, 18)), (3, (200, 110, 30))):
        d.rectangle([x - rr, y - rr, x + rr, y + rr], fill=c)
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 210, 120)); up(rec_dot(im)).save(f"{OUT}/scr_amber{i}.png")
# 2) white eyes rushing at the lens (3 sizes)
for i, s in enumerate((1, 2, 4)):
    im = forest_bg(3, 0.8); d = ImageDraw.Draw(im); cx, cy = 32, 22
    d.rectangle([cx - 5 * s, cy - 6 * s, cx + 5 * s, cy + 9 * s], fill=(8, 9, 12))        # dark head/shoulders
    for sx in (-1, 1):
        ex = cx + sx * 3 * s; d.rectangle([ex - s, cy - s // 2 - (0 if s > 1 else 0), ex + s - (1 if s == 1 else 0), cy + max(0, s // 2)], fill=(250, 252, 255))
    up(rec_dot(im)).save(f"{OUT}/scr_eyes{i}.png")
# 3) static
for i in range(3):
    r = random.Random(40 + i); im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        for x in range(W):
            v = r.randint(20, 235); px[x, y] = (v, v, v)
    up(im).save(f"{OUT}/scr_static{i}.png")
# 4) frozen frame: the dark reaching hand, an iron compass swinging on a cord at its wrist
im = forest_bg(3, 0.8); d = ImageDraw.Draw(im)
d.rectangle([18, 10, 50, 48], fill=(10, 11, 14))                  # sleeve/arm coming at the lens
d.rectangle([22, 4, 46, 22], fill=(16, 16, 20))                    # hand (blocky)
for k in range(4): d.rectangle([23 + k * 6, 0, 27 + k * 6, 6], fill=(16, 16, 20))   # fingers
d.line([(40, 24), (44, 31)], fill=(70, 56, 40), width=1)           # cord
d.rectangle([40, 31, 50, 41], fill=(132, 134, 142)); d.rectangle([42, 33, 48, 39], fill=(214, 210, 192))   # compass
d.line([(45, 36), (45, 33)], fill=(200, 30, 30)); d.point((45, 36), fill=(40, 40, 40))
d.rectangle([2, 2, 3, 4], fill=(240, 240, 240)); d.rectangle([5, 2, 6, 4], fill=(240, 240, 240))   # pause icon
up(im).save(f"{OUT}/scr_hand.png")
# 5) Grandpa's book: an old open double page (128x80): left = legend drawing, right = text lines + HEROBRINE header
BW, BH = 128, 80
im = Image.new("RGB", (BW, BH), (214, 196, 150)); d = ImageDraw.Draw(im); r = random.Random(7)
for k in range(260): x, y = r.randint(0, BW - 1), r.randint(0, BH - 1); v = r.randint(-14, 6); c = im.getpixel((x, y)); im.putpixel((x, y), tuple(max(0, min(255, a + v)) for a in c))
d.rectangle([63, 0, 64, BH], fill=(150, 130, 92))                                      # spine
d.rectangle([6, 8, 58, 72], fill=(40, 44, 50))                                         # drawing: night forest panel
for x in (8, 14, 21, 44, 51, 55): d.rectangle([x, 8, x + 2, 72], fill=(22, 26, 30))
d.rectangle([28, 22, 38, 58], fill=(8, 8, 10)); d.rectangle([27, 14, 39, 24], fill=(8, 8, 10))   # tall dark figure
d.rectangle([29, 18, 31, 19], fill=(255, 255, 255)); d.rectangle([35, 18, 37, 19], fill=(255, 255, 255))   # WHITE EYES
for i, x in enumerate((44, 49, 54)):                                                   # tiny kids walking away (into the dark)
    d.rectangle([x, 56 - i, x + 2, 62 - i], fill=(190, 170, 120)); d.rectangle([x, 53 - i, x + 2, 55 - i], fill=(220, 190, 150))
d.rectangle([6, 66, 58, 72], fill=(30, 36, 30))
FONT = {"H": ["1001", "1001", "1111", "1001", "1001"], "E": ["1111", "1000", "1110", "1000", "1111"], "R": ["1110", "1001", "1110", "1010", "1001"],
        "O": ["0110", "1001", "1001", "1001", "0110"], "B": ["1110", "1001", "1110", "1001", "1110"], "I": ["111", "010", "010", "010", "111"],
        "N": ["1001", "1101", "1011", "1001", "1001"]}
x = 68
for ch in "HEROBRINE":
    g = FONT[ch]
    for yy, row in enumerate(g):
        for xx, v in enumerate(row):
            if v == "1": d.rectangle([x + xx, 9 + yy * 1, x + xx, 9 + yy], fill=(120, 20, 16))
    x += len(g[0]) + 2
for k in range(9):                                                                     # handwritten lines
    y = 22 + k * 5; w = r.randint(36, 52); d.line([(68, y), (68 + w, y)], fill=(90, 74, 52))
d.rectangle([98, 62, 104, 66], fill=(250, 250, 250)); d.rectangle([108, 62, 114, 66], fill=(250, 250, 250))   # eyes doodle
up(im, 4).save(f"{OUT}/book_page.png")
print("ok", os.listdir(OUT))
