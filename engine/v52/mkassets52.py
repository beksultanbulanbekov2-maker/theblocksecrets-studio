"""v5.2 CARTOON assets (v5 / v5.1 assets stay untouched).
 faces (16x16, nearest-upscaled): face52_<k> base (skin, short fringe, BIG 4x5 eye whites, blush, no nose),
   pupil52_<k>_<C|L|R|U> 3x4 iris + 2px pupil + highlight, blink52_<k>, happy52_<k> (^ ^), mouth52_<k>_<shape>,
   brow52_<k>_<shape> (brows one row above the eyes, own plane -> animated lift)
 blk3/: CALM block textures (user: "узор жок"): 8x8, max 2 subtle tones, large soft areas, no pixel noise.
Run: python3 mkassets52.py
"""
from PIL import Image, ImageDraw
import os
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets") + "/"
os.makedirs(A + "blk3", exist_ok=True)


def up(im, name, size=256): im.resize((size, size), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)


CAST = {
    "pip":     dict(skin=(255, 210, 166), iris=(30, 130, 255), hair=(124, 70, 30), fringe=[4, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 4], blush=(255, 136, 128)),
    "rocky":   dict(skin=(190, 106, 56), iris=(110, 58, 20), hair=(42, 26, 16), fringe=[4, 3, 2, 2, 2, 2, 3, 3, 2, 2, 2, 2, 2, 2, 3, 4], blush=(214, 96, 66)),
    "grandpa": dict(skin=(250, 212, 176), iris=(60, 124, 210), hair=(244, 244, 238), fringe=[3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3], blush=(250, 150, 140)),
    "bolt":    dict(skin=(255, 238, 192), iris=(220, 60, 225), hair=(84, 46, 28), fringe=[4, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 4], blush=None),
    "kai":     dict(skin=(238, 174, 120), iris=(30, 180, 70), hair=(250, 126, 24), fringe=[4, 4, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 4, 4], blush=(246, 128, 106)),
}
WHITE = (255, 255, 255, 255)
EYE_COLS = ((2, 3, 4, 5), (10, 11, 12, 13))
EYE_ROWS = (5, 6, 7, 8, 9)


def face(name, skin, iris, hair, fringe, blush=None, **kw):
    im = Image.new("RGBA", (16, 16), skin + (255,)); d = ImageDraw.Draw(im)
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    for cols in EYE_COLS:
        for x in cols:
            for y in EYE_ROWS: d.point((x, y), fill=WHITE)
    if blush:
        for (x, y) in ((1, 10), (2, 10), (13, 10), (14, 10)): d.point((x, y), fill=blush + (255,))
    up(im, f"face52_{name}.png")
    # iris 3 wide x 4 tall; pupil 1x2 dark; white highlight top-left; lower row slightly darker
    POS = {"C": ((3, 10), 6), "L": ((2, 10), 6), "R": ((3, 11), 6), "U": ((3, 10), 5)}
    for k, ((lx, rx), ry) in POS.items():
        p = Image.new("RGBA", (16, 16)); pd = ImageDraw.Draw(p)
        for x0 in (lx, rx):
            for dx in range(3):
                for dy in range(4):
                    pd.point((x0 + dx, ry + dy), fill=(dk(iris, 0.82) if dy == 3 else iris) + (255,))
            pd.point((x0 + 1, ry + 1), fill=(20, 16, 28, 255)); pd.point((x0 + 1, ry + 2), fill=(20, 16, 28, 255))
            pd.point((x0, ry), fill=WHITE)
        up(p, f"pupil52_{name}_{k}.png")
    lash = dk(hair, 0.6) if sum(hair) < 600 else (90, 70, 60)
    b = Image.new("RGBA", (16, 16)); bd = ImageDraw.Draw(b)
    for cols in EYE_COLS:
        for x in cols:
            for y in EYE_ROWS: bd.point((x, y), fill=skin + (255,))
        for x in cols[1:3]: bd.point((x, 9), fill=lash + (255,))
        bd.point((cols[0], 8), fill=lash + (255,)); bd.point((cols[3], 8), fill=lash + (255,))
    up(b, f"blink52_{name}.png")
    h = Image.new("RGBA", (16, 16)); hd = ImageDraw.Draw(h)
    for cols in EYE_COLS:
        for x in cols:
            for y in EYE_ROWS: hd.point((x, y), fill=skin + (255,))
        a, b1, c, e = cols
        for (x, y) in ((a, 8), (b1, 7), (c, 7), (e, 8), (a, 9), (e, 9)): hd.point((x, y), fill=lash + (255,))
    up(h, f"happy52_{name}.png")


MD, RED, TEETH, TONG = (70, 16, 20), (205, 34, 46), (255, 255, 250), (250, 112, 124)
def Rw(y, xs, c): return [(x, y, c) for x in xs]
MOUTHS = {
    "neutral": [(5, 11, MD), (10, 11, MD)] + Rw(12, range(6, 10), MD),
    "smile":   [(4, 11, MD), (11, 11, MD)] + Rw(12, range(5, 11), MD),
    "happy":   [(4, 11, MD), (11, 11, MD)] + Rw(12, range(5, 11), TEETH) + Rw(13, range(5, 11), RED) + Rw(14, range(6, 10), RED) + Rw(14, (7, 8), TONG),
    "grin":    [(3, 11, MD), (12, 11, MD)] + Rw(12, range(4, 12), TEETH) + Rw(13, range(4, 12), RED) + Rw(14, range(5, 11), RED) + Rw(14, range(6, 10), TONG),
    "laugh":   [(3, 11, MD), (12, 11, MD)] + Rw(12, range(4, 12), TEETH) + Rw(13, range(4, 12), RED) + Rw(14, range(4, 12), RED) + Rw(15, range(5, 11), RED) + Rw(15, range(6, 10), TONG),
    "laugh2":  [(3, 11, MD), (12, 11, MD)] + Rw(12, range(4, 12), TEETH) + Rw(13, range(5, 11), RED) + Rw(14, range(6, 10), RED) + Rw(14, (7, 8), TONG),
    "oh":      Rw(11, (7, 8), MD) + Rw(14, (7, 8), MD) + [(6, 12, MD), (6, 13, MD), (9, 12, MD), (9, 13, MD)] + Rw(12, (7, 8), RED) + Rw(13, (7, 8), RED),
    "shock":   Rw(11, range(6, 10), MD) + Rw(15, range(6, 10), MD) + [(5, y, MD) for y in (12, 13, 14)] + [(10, y, MD) for y in (12, 13, 14)]
               + Rw(12, range(6, 10), RED) + Rw(13, range(6, 10), RED) + Rw(14, range(6, 10), RED) + Rw(14, (7, 8), TONG),
    "worried": [(4, 13, MD), (5, 12, MD), (6, 12, MD), (7, 13, MD), (8, 13, MD), (9, 12, MD), (10, 12, MD), (11, 13, MD)],
    "eek":     Rw(12, range(4, 12), MD) + Rw(13, range(4, 12), TEETH) + Rw(14, range(4, 12), MD),
    "sad":     Rw(12, range(6, 10), MD) + [(5, 13, MD), (10, 13, MD)],
    "smirk":   Rw(12, range(6, 10), MD) + [(10, 11, MD), (11, 11, MD)],
    "talk":    [(5, 11, MD), (10, 11, MD)] + Rw(12, range(6, 10), RED) + Rw(13, (7, 8), TONG),
    "focus":   Rw(12, range(6, 10), MD),
    "angry":   Rw(11, range(5, 11), MD) + Rw(12, range(5, 11), TEETH) + Rw(13, range(5, 11), MD),
    "phew":    Rw(12, (6, 7, 8, 9), MD) + [(5, 11, MD), (10, 11, MD)] + Rw(13, (7, 8), MD),
}
BROWS = {  # 4-wide brows directly above the 4x5 eyes (row 4 = neutral)
    "neutral": Rw(4, range(2, 6), 0) + Rw(4, range(10, 14), 0),
    "up":      Rw(3, range(2, 6), 0) + Rw(3, range(10, 14), 0),
    "sad":     [(2, 4, 0), (3, 4, 0), (4, 3, 0), (5, 3, 0), (10, 3, 0), (11, 3, 0), (12, 4, 0), (13, 4, 0)],
    "angry":   [(2, 3, 0), (3, 3, 0), (4, 4, 0), (5, 4, 0), (10, 4, 0), (11, 4, 0), (12, 3, 0), (13, 3, 0)],
    "arch":    [(2, 4, 0), (3, 3, 0), (4, 3, 0), (5, 4, 0), (10, 4, 0), (11, 3, 0), (12, 3, 0), (13, 4, 0)],
}


def mouths_brows(name):
    c = CAST[name]
    for k, px in MOUTHS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
        for (x, y, col) in px: d.point((x, y), fill=col + (255,))
        up(im, f"mouth52_{name}_{k}.png")
    bc = (205, 205, 200) if name == "grandpa" else dk(c["hair"], 0.8)
    if name == "rocky": bc = (28, 18, 12)
    if name == "kai": bc = (200, 96, 20)
    if name == "pip": bc = (96, 52, 22)
    for k, px in BROWS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
        for (x, y, _) in px: d.point((x, y), fill=bc + (255,))
        up(im, f"brow52_{name}_{k}.png")


# ------------------------------------------------------------------ CALM block textures: base + ONE subtle tone in big soft areas
def calm(name, base, alt, rects=(), fn=None):
    im = Image.new("RGBA", (8, 8), base + (255,)); px = im.load()
    for (x0, y0, w, h) in rects:
        for x in range(x0, x0 + w):
            for y in range(y0, y0 + h): px[x % 8, y % 8] = alt + (255,)
    if fn: fn(px)
    im.resize((128, 128), Image.NEAREST).save(A + "blk3/" + name + ".png")


G, G2 = (110, 204, 64), (118, 212, 70)          # grass top (+4% tone)
D, D2 = (164, 112, 66), (172, 119, 71)          # dirt


def grass_side(px):
    for x in range(8):
        for y in range(8): px[x, y] = (D + (255,))
    for x in range(8):
        for y in range(2): px[x, y] = G + (255,)
    for x in (1, 2, 5): px[x, 2] = G + (255,)   # soft drip line
    for (x, y) in ((3, 5), (4, 5), (3, 6), (4, 6), (5, 6)): px[x, y] = D2 + (255,)


def log_top(px):
    for x in range(8):
        for y in range(8):
            d = max(abs(x - 3.5), abs(y - 3.5))
            px[x, y] = ((136, 94, 56) if d > 3 else ((194, 154, 100) if d < 2 else (182, 142, 90))) + (255,)


def planks(px):
    for x in range(8):
        px[x, 3] = (200, 148, 90, 255); px[x, 7] = (200, 148, 90, 255)
    px[2, 0] = px[2, 1] = px[2, 2] = (200, 148, 90, 255); px[6, 4] = px[6, 5] = px[6, 6] = (200, 148, 90, 255)


def roof(px):
    for x in range(8):
        px[x, 3] = (164, 70, 52, 255); px[x, 7] = (164, 70, 52, 255)


def glass(px):
    for i in range(8):
        for (x, y) in ((i, 0), (i, 7), (0, i), (7, i)): px[x, y] = (238, 246, 252, 255)
    px[2, 2] = px[3, 2] = px[2, 3] = (170, 214, 245, 255)


def door(px):
    for y in range(8): px[0, y] = px[7, y] = (128, 84, 46, 255)
    for x in range(8): px[x, 0] = px[x, 7] = (128, 84, 46, 255)


def build_blk3():
    calm("grass_top", G, G2, [(1, 1, 3, 2), (5, 5, 2, 2)])
    calm("grass_side", G, G, fn=grass_side)
    calm("dirt", D, D2, [(1, 2, 3, 2), (5, 5, 2, 2)])
    calm("path", (214, 180, 116), (222, 188, 124), [(1, 1, 3, 3)])
    calm("leaves", (78, 180, 60), (86, 190, 66), [(0, 0, 4, 3), (4, 4, 3, 3)])
    calm("log", (132, 90, 54), (122, 83, 49), [(2, 0, 1, 8), (6, 0, 1, 8)])
    calm("log_top", (136, 94, 56), (136, 94, 56), fn=log_top)
    calm("planks", (222, 168, 104), (222, 168, 104), fn=planks)
    calm("roof", (196, 84, 62), (196, 84, 62), fn=roof)
    calm("sand", (246, 228, 164), (252, 236, 178), [(2, 2, 3, 2)])
    calm("stone", (156, 158, 166), (166, 168, 176), [(1, 1, 3, 2), (4, 5, 3, 2)])
    calm("cobble", (150, 152, 160), (164, 166, 174), [(0, 0, 4, 4), (4, 4, 4, 4)])
    calm("gravel", (164, 154, 150), (174, 164, 160), [(1, 1, 3, 3)])
    calm("water", (64, 156, 245), (90, 176, 250), [(1, 2, 4, 1), (3, 5, 3, 1)])
    calm("glass", (120, 182, 236), (120, 182, 236), fn=glass)
    calm("door", (150, 100, 58), (150, 100, 58), fn=door)


if __name__ == "__main__":
    for k, c in CAST.items():
        face(k, **c); mouths_brows(k)
    build_blk3()
    print("v5.2 assets ok")
