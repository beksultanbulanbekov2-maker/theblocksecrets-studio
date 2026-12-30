"""v5.1 CARTOON assets (v5 assets stay untouched).
 - faces: big 4x4 eyes with 3x3 iris + white highlight, separate layers:
     face51_<k>  base (skin, fringe, eye whites, nose, blush)
     pupil51_<k>_<C|L|R|U>   iris (moves with look)
     blink51_<k>, happy51_<k> (^ ^ closed laughing eyes)   overlays
     mouth51_<k>_<shape>     big readable mouth shapes
     brow51_<k>_<shape>      brows (own plane -> animated up/down continuously)
 - blk2/: toy-like simplified block textures: 8x8 big pixels, 2-3 tones, saturated warm palette (no noise)
Run: python3 mkassets51.py
"""
from PIL import Image, ImageDraw
import os, random
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets") + "/"
os.makedirs(A + "blk2", exist_ok=True)


def up(im, name, size=256): im.resize((size, size), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)


CAST = {
    "pip":     dict(skin=(250, 206, 164), iris=(40, 120, 240), hair=(120, 70, 34), fringe=[5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5], blush=(250, 140, 130)),
    "rocky":   dict(skin=(184, 104, 56), iris=(96, 52, 22), hair=(40, 26, 18), fringe=[5, 4, 3, 3, 3, 3, 4, 4, 3, 3, 3, 3, 3, 3, 4, 5], blush=(205, 100, 70)),
    "grandpa": dict(skin=(246, 208, 174), iris=(70, 120, 190), hair=(240, 240, 234), fringe=[3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3], blush=(245, 150, 140)),
    "bolt":    dict(skin=(252, 236, 190), iris=(215, 60, 215), hair=(80, 46, 30), fringe=[5, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 5], blush=None),
    "kai":     dict(skin=(232, 172, 120), iris=(40, 170, 70), hair=(240, 124, 30), fringe=[5, 5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5, 5], blush=(240, 130, 110)),
}
WHITE = (255, 255, 252, 255)
EYE_COLS = ((2, 3, 4, 5), (10, 11, 12, 13))
EYE_ROWS = (6, 7, 8, 9)


def face(name, skin, iris, hair, fringe, blush=None, **kw):
    im = Image.new("RGBA", (16, 16), skin + (255,)); d = ImageDraw.Draw(im)
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    for cols in EYE_COLS:
        for x in cols:
            for y in EYE_ROWS: d.point((x, y), fill=WHITE)
    for x in (7, 8): d.point((x, 10), fill=dk(skin, 0.86) + (255,))
    if blush:
        for (x, y) in ((1, 11), (2, 11), (13, 11), (14, 11)): d.point((x, y), fill=blush + (255,))
    up(im, f"face51_{name}.png")
    # iris 3x3, highlight top-left white, pupil centre dark
    POS = {"C": ((3, 10), 7), "L": ((2, 10), 7), "R": ((3, 11), 7), "U": ((3, 10), 6)}
    for k, ((lx, rx), ry) in POS.items():
        p = Image.new("RGBA", (16, 16)); pd = ImageDraw.Draw(p)
        for x0 in (lx, rx):
            for dx in range(3):
                for dy in range(3):
                    c = iris
                    if dy == 2: c = dk(iris, 0.8)
                    pd.point((x0 + dx, ry + dy), fill=c + (255,))
            pd.point((x0 + 1, ry + 1), fill=(22, 18, 30, 255))
            pd.point((x0 + 1, ry + 2), fill=dk(iris, 0.45) + (255,))
            pd.point((x0, ry), fill=WHITE)
        up(p, f"pupil51_{name}_{k}.png")
    lash = dk(hair, 0.6) if sum(hair) < 600 else (90, 70, 60)
    b = Image.new("RGBA", (16, 16)); bd = ImageDraw.Draw(b)
    for cols in EYE_COLS:
        for x in cols:
            for y in (6, 7, 8): bd.point((x, y), fill=skin + (255,))
            bd.point((x, 9), fill=skin + (255,))
        for x in cols[1:3]: bd.point((x, 9), fill=lash + (255,))
        bd.point((cols[0], 8), fill=lash + (255,)); bd.point((cols[3], 8), fill=lash + (255,))
    up(b, f"blink51_{name}.png")
    h = Image.new("RGBA", (16, 16)); hd = ImageDraw.Draw(h)
    for cols in EYE_COLS:
        for x in cols:
            for y in EYE_ROWS: hd.point((x, y), fill=skin + (255,))
        a, b1, c, e = cols
        for (x, y) in ((a, 8), (b1, 7), (c, 7), (e, 8)): hd.point((x, y), fill=lash + (255,))
    up(h, f"happy51_{name}.png")


MD, RED, TEETH, TONG = (70, 16, 20), (196, 36, 44), (255, 255, 248), (240, 110, 120)
def Rw(y, xs, c): return [(x, y, c) for x in xs]
MOUTHS = {
    "neutral": [(5, 11, MD), (10, 11, MD)] + Rw(12, range(6, 10), MD),
    "smile":   [(4, 11, MD), (11, 11, MD)] + Rw(12, range(5, 11), MD),
    "happy":   [(4, 11, MD), (11, 11, MD)] + Rw(12, range(5, 11), TEETH) + Rw(13, range(5, 11), RED) + Rw(14, range(6, 10), RED) + Rw(14, (7, 8), TONG),
    "grin":    [(3, 11, MD), (12, 11, MD)] + Rw(12, range(4, 12), TEETH) + Rw(13, range(4, 12), RED) + Rw(14, range(5, 11), RED) + Rw(14, range(6, 10), TONG),
    "laugh":   [(3, 10, MD), (12, 10, MD)] + Rw(11, range(4, 12), TEETH) + Rw(12, range(4, 12), RED) + Rw(13, range(4, 12), RED) + Rw(14, range(5, 11), RED) + Rw(14, range(6, 10), TONG),
    "laugh2":  [(3, 11, MD), (12, 11, MD)] + Rw(12, range(4, 12), TEETH) + Rw(13, range(5, 11), RED) + Rw(13, range(6, 10), TONG),
    "oh":      Rw(11, (7, 8), MD) + Rw(14, (7, 8), MD) + [(6, 12, MD), (6, 13, MD), (9, 12, MD), (9, 13, MD)] + Rw(12, (7, 8), RED) + Rw(13, (7, 8), RED),
    "shock":   Rw(11, range(6, 10), MD) + Rw(15, range(6, 10), MD) + [(5, y, MD) for y in (12, 13, 14)] + [(10, y, MD) for y in (12, 13, 14)]
               + Rw(12, range(6, 10), RED) + Rw(13, range(6, 10), RED) + Rw(14, range(6, 10), RED) + Rw(14, (7, 8), TONG),
    "worried": [(4, 13, MD), (5, 12, MD), (6, 12, MD), (7, 13, MD), (8, 13, MD), (9, 12, MD), (10, 12, MD), (11, 13, MD)],
    "sad":     Rw(12, range(6, 10), MD) + [(5, 13, MD), (10, 13, MD)],
    "smirk":   Rw(12, range(6, 10), MD) + [(10, 11, MD), (11, 11, MD)],
    "talk":    [(5, 11, MD), (10, 11, MD)] + Rw(12, range(6, 10), RED) + Rw(13, (7, 8), TONG),
    "focus":   Rw(12, range(6, 10), MD),
    "angry":   Rw(11, range(5, 11), MD) + Rw(12, range(5, 11), TEETH) + Rw(13, range(5, 11), MD),
}
BROWS = {  # 4-wide brows above the 4x4 eyes (row 5 = neutral)
    "neutral": Rw(5, range(2, 6), 0) + Rw(5, range(10, 14), 0),
    "up":      Rw(4, range(2, 6), 0) + Rw(4, range(10, 14), 0),
    "sad":     [(2, 5, 0), (3, 5, 0), (4, 4, 0), (5, 4, 0), (10, 4, 0), (11, 4, 0), (12, 5, 0), (13, 5, 0)],
    "angry":   [(2, 4, 0), (3, 4, 0), (4, 5, 0), (5, 5, 0), (10, 5, 0), (11, 5, 0), (12, 4, 0), (13, 4, 0)],
    "arch":    [(2, 5, 0), (3, 4, 0), (4, 4, 0), (5, 5, 0), (10, 5, 0), (11, 4, 0), (12, 4, 0), (13, 5, 0)],
}


def mouths_brows(name):
    c = CAST[name]
    for k, px in MOUTHS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
        for (x, y, col) in px: d.point((x, y), fill=col + (255,))
        up(im, f"mouth51_{name}_{k}.png")
    bc = (205, 205, 200) if name == "grandpa" else dk(c["hair"], 0.85)
    if name == "rocky": bc = (30, 20, 14)
    if name == "kai": bc = (200, 96, 20)
    for k, px in BROWS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
        for (x, y, _) in px: d.point((x, y), fill=bc + (255,))
        up(im, f"brow51_{name}_{k}.png")


# ------------------------------------------------------------------ toy block textures (8x8 big pixels, 2-3 tones)
def toy(name, base, light, dark, pl=0.2, pd=0.14, seed=0, fn=None):
    r = random.Random(seed); im = Image.new("RGBA", (8, 8)); px = im.load()
    for y in range(8):
        for x in range(8):
            u = r.random(); c = light if u < pl else (dark if u < pl + pd else base)
            px[x, y] = c + (255,)
    if fn: fn(px, r)
    im.resize((128, 128), Image.NEAREST).save(A + "blk2/" + name + ".png")


GRASS = ((104, 200, 62), (134, 220, 82), (84, 176, 50))
DIRT = ((156, 104, 62), (178, 124, 76), (128, 84, 50))


def grass_side(px, r):
    for y in range(8):
        for x in range(8):
            u = r.random(); src = DIRT
            g = y < 2 or (y == 2 and r.random() < 0.55)
            src = GRASS if g else DIRT
            px[x, y] = (src[1] if u < 0.18 else (src[2] if u < 0.3 else src[0])) + (255,)


def log_side(px, r):
    for x in range(8):
        for y in range(8):
            px[x, y] = ((124, 86, 50) if x % 3 else (98, 66, 38)) + (255,)
            if r.random() < 0.08: px[x, y] = (146, 104, 62, 255)


def log_top(px, r):
    for x in range(8):
        for y in range(8):
            d = max(abs(x - 3.5), abs(y - 3.5))
            px[x, y] = ((124, 86, 50) if d > 3 else ((186, 146, 92) if int(d) % 2 == 0 else (164, 126, 76))) + (255,)


def planks(px, r):
    for y in range(8):
        for x in range(8):
            px[x, y] = ((214, 160, 98) if y % 4 else (170, 120, 70)) + (255,)
            if y % 4 and r.random() < 0.1: px[x, y] = (196, 144, 86, 255)
    for y, x in ((1, 2), (2, 2), (3, 2), (5, 6), (6, 6), (7, 6)): px[x, y] = (170, 120, 70, 255)


def build_blk2():
    toy("grass_top", *GRASS, 0.18, 0.12, seed=1)
    toy("grass_side", *GRASS, seed=2, fn=grass_side)
    toy("dirt", *DIRT, 0.18, 0.14, seed=3)
    toy("path", (210, 176, 112), (226, 194, 130), (186, 150, 94), 0.18, 0.14, seed=4)
    toy("leaves", (72, 170, 56), (104, 198, 72), (50, 136, 44), 0.22, 0.2, seed=5)
    toy("log", (124, 86, 50), (146, 104, 62), (98, 66, 38), seed=6, fn=log_side)
    toy("log_top", (124, 86, 50), (186, 146, 92), (98, 66, 38), seed=7, fn=log_top)
    toy("planks", (214, 160, 98), (230, 178, 114), (170, 120, 70), seed=8, fn=planks)
    toy("sand", (244, 226, 160), (252, 238, 182), (226, 204, 138), 0.18, 0.12, seed=9)
    toy("stone", (150, 152, 160), (170, 172, 180), (128, 130, 138), 0.18, 0.14, seed=10)
    toy("cobble", (140, 142, 150), (172, 174, 182), (104, 106, 114), 0.25, 0.25, seed=11)
    toy("gravel", (160, 150, 146), (184, 174, 170), (130, 120, 116), 0.25, 0.25, seed=12)
    toy("water", (60, 150, 240), (110, 190, 252), (46, 124, 220), 0.15, 0.12, seed=13)


if __name__ == "__main__":
    for k, c in CAST.items():
        face(k, **c); mouths_brows(k)
    build_blk2()
    print("v5.1 assets ok")
