"""MS36 extra pixel art (our own, 16x16, classic-MC-like palette, STYLE53 look). No game files.
Writes ms36/assets/blk36/*.png (+ _preview.png). Run: python3 mk36assets.py"""
import os, random
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "blk36")
os.makedirs(OUT, exist_ok=True)


def new(c=(0, 0, 0, 0)): return Image.new("RGBA", (16, 16), c)
def save(im, name): im.save(os.path.join(OUT, name + ".png"))
def pick(r, pal, w=None): return r.choices(pal, weights=w)[0]


def water_flow(name, pal, hi, alpha, seed, streak_len=(3, 6), n_streaks=7):
    """tiling water with short light streaks ALONG +x (flow direction = +u). Scrolled in the shader."""
    r = random.Random(seed); im = new()
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [4, 3, 2, 1]), alpha))
    for k in range(n_streaks):
        y = (k * 16 // n_streaks + r.randint(0, 1)) % 16; x0 = r.randrange(16); L = r.randint(*streak_len)
        for i in range(L):
            c = hi[0] if 0 < i < L - 1 else hi[1]
            im.putpixel(((x0 + i) % 16, y), (*c, min(255, alpha + 30)))
    save(im, name)


def foam(name="foam", seed=3, dens=0.55):
    """white foam clumps with alpha holes (tiles)"""
    r = random.Random(seed); im = new()
    for (cx, cy) in [(r.randrange(16), r.randrange(16)) for _ in range(9)]:
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if abs(dx) / 3.2 + abs(dy) / 2.2 > 1.0 + r.uniform(-0.2, 0.2): continue
                c = (250, 252, 255) if dy < 1 else (214, 228, 240)
                im.putpixel(((cx + dx) % 16, (cy + dy) % 16), (*c, 235))
    for _ in range(int(40 * dens)):
        im.putpixel((r.randrange(16), r.randrange(16)), (236, 244, 252, 200))
    save(im, name)


def fall(name="fall", seed=5, pal=None, streaks=6):
    """waterfall sheet: vertical streaks (flow = +v, scrolled down in the shader)"""
    r = random.Random(seed); im = new()
    pal = pal or [(70, 118, 228), (88, 138, 240), (60, 104, 214), (130, 176, 248)]
    cols = [pick(r, pal, [4, 3, 2, 2]) for _ in range(16)]
    for x in range(16):
        for y in range(16):
            c = cols[x]
            if r.random() < 0.12: c = pick(r, pal)
            im.putpixel((x, y), (*c, 225))
    for k in range(streaks):
        x = r.randrange(16); y0 = r.randrange(16)
        for i in range(r.randint(4, 8)): im.putpixel((x, (y0 + i) % 16), (214, 234, 252, 245))
    save(im, name)


def bigleaf():
    """big tropical-ish leaf (alpha cut-out), stem at the bottom centre, vein up the middle"""
    im = new(); r = random.Random(7)
    base, lt, dk, vein = (70, 150, 48), (98, 178, 62), (52, 118, 36), (150, 206, 92)
    half = [1, 3, 4, 5, 6, 6, 7, 7, 7, 7, 6, 6, 5, 4, 2, 0]           # half-width per row (top -> bottom)
    for y in range(16):
        w = half[y]
        for x in range(8 - w, 8 + w):
            c = base
            if x < 8 and (x + y) % 5 == 0: c = lt
            if x >= 8 and (x - y) % 5 == 0: c = dk
            if x in (8 - w, 8 + w - 1): c = dk
            im.putpixel((x, y), (*c, 255))
    for y in range(1, 16): im.putpixel((7, y), (*vein, 255)); im.putpixel((8, y), (*vein, 255)) if y > 13 else None
    save(im, "bigleaf")


def dark_log():
    r = random.Random(11); im = new()
    pal = [(62, 46, 28), (50, 36, 22), (40, 29, 17), (74, 56, 34)]
    cols = [pick(r, pal[:3], [3, 3, 2]) for _ in range(16)]
    for x in range(16):
        for y in range(16):
            c = cols[x]
            if r.random() < 0.16: c = pick(r, pal)
            im.putpixel((x, y), (*c, 255))
    save(im, "dark_log")
    im = new((60, 44, 26, 255)); ring = [(112, 84, 50), (92, 68, 40)]
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.6: c = (50, 36, 22)
            else: c = ring[int(d) % 2]
            im.putpixel((x, y), (*c, 255))
    save(im, "dark_log_top")


def mossy_stone():
    """smooth wet-looking stone with moss on top (the slippery bank stones)"""
    r = random.Random(13); im = new()
    pal = [(118, 122, 118), (106, 110, 106), (130, 134, 128), (96, 100, 96)]
    mos = [(72, 122, 44), (88, 140, 52), (60, 104, 36)]
    for y in range(16):
        for x in range(16):
            c = pick(r, pal, [5, 3, 3, 1])
            if r.random() < (0.75 if y < 5 else (0.25 if y < 8 else 0.06)): c = pick(r, mos)
            im.putpixel((x, y), (*c, 255))
    save(im, "mossy_stone")
    im = new()
    for y in range(16):
        for x in range(16):
            c = pick(r, mos + [pal[0]], [4, 3, 2, 1]); im.putpixel((x, y), (*c, 255))
    save(im, "mossy_stone_top")


def bucket():
    r = random.Random(17); im = new()
    iron, lt, dk = (168, 170, 176), (204, 206, 212), (110, 112, 118)
    for y in range(16):
        for x in range(16):
            c = iron
            if y in (1, 2, 13, 14): c = dk                              # bands
            elif x in (2, 3): c = lt
            elif r.random() < 0.1: c = lt
            im.putpixel((x, y), (*c, 255))
    save(im, "bucket")


def wet_dirt():
    """muddy dirt for the puddle dip"""
    r = random.Random(19); im = new()
    pal = [(98, 70, 46), (86, 60, 40), (110, 80, 54), (76, 54, 36)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [4, 3, 2, 2]), 255))
    save(im, "wet_dirt")


def wool_bed():
    r = random.Random(23); im = new()
    pal = [(178, 44, 40), (160, 36, 34), (196, 58, 52)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [4, 2, 1]), 255))
    save(im, "wool_red2")


if __name__ == "__main__":
    water_flow("water_calm", [(52, 100, 222), (62, 114, 234), (44, 88, 206), (78, 132, 242)], [(150, 196, 252), (108, 158, 246)], 200, 31, (2, 4), 5)
    water_flow("water_fast", [(58, 104, 214), (70, 120, 228), (48, 90, 196), (92, 140, 236)], [(228, 240, 255), (160, 200, 250)], 225, 32, (4, 8), 9)
    water_flow("water_flood", [(60, 98, 136), (72, 112, 148), (52, 86, 122), (86, 124, 156)], [(206, 214, 220), (150, 164, 176)], 245, 33, (4, 9), 10)
    foam(); foam("foam_dense", 4, 1.2); fall(); fall("fall_flood", 6, [(196, 216, 234), (222, 234, 246), (160, 188, 214), (244, 248, 252)], 14); bigleaf(); dark_log(); mossy_stone(); bucket(); wet_dirt(); wool_bed()
    names = ["water_calm", "water_fast", "water_flood", "foam", "foam_dense", "fall", "fall_flood", "bigleaf", "dark_log", "dark_log_top",
             "mossy_stone", "mossy_stone_top", "bucket", "wet_dirt", "wool_red2", "mud"]
    strip = Image.new("RGBA", (len(names) * 136, 136), (140, 190, 250, 255))
    for i, n in enumerate(names):
        t = Image.open(os.path.join(OUT, n + ".png")).convert("RGBA").resize((128, 128), Image.NEAREST)
        strip.alpha_composite(t, (i * 136 + 4, 4))
    strip.convert("RGB").save(os.path.join(OUT, "_preview.png"))
    print("ok", len(names))
