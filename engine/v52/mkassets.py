"""v5 asset generator: friendly 16x16 faces (split into base / pupils / blink / expression sheets) + softened block textures.
Run with any python3 that has PIL:  python3 mkassets.py"""
from PIL import Image, ImageDraw
import os
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets") + "/"
SRC_BLK = os.path.join(HERE, "..", "shb", "assets", "blk") + "/"

def up(im, name): im.resize((256, 256), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

CAST = {  # same identities as shb (16px friendly faces approved 2026-12-26)
    "pip":     dict(skin=(242, 200, 160), iris=(45, 110, 225), hair=(110, 66, 34), fringe=[5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5], blush=True),
    "rocky":   dict(skin=(170, 96, 52), iris=(80, 42, 20), hair=(34, 24, 18), fringe=[5, 4, 3, 3, 3, 3, 4, 4, 3, 3, 3, 3, 3, 3, 4, 5]),
    "grandpa": dict(skin=(240, 204, 172), iris=(70, 110, 170), hair=(236, 236, 230), fringe=[3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3], beard=(242, 242, 238)),
    "bolt":    dict(skin=(250, 236, 190), iris=(215, 60, 215), hair=(70, 40, 30), fringe=[5, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 5]),
    "kai":     dict(skin=(226, 170, 120), iris=(40, 160, 70), hair=(235, 120, 30), fringe=[5, 5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5, 5], blush=True),
}
WHITE = (252, 252, 250, 255)
EYES = ((3, 4, 5), (10, 11, 12))

def face(name, skin, iris, hair, fringe, beard=None, blush=False, **kw):
    im = Image.new("RGBA", (16, 16), skin + (255,)); d = ImageDraw.Draw(im)
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    for cols in EYES:
        for x in cols:
            for y in (7, 8, 9): d.point((x, y), fill=WHITE)
    d.point((7, 10), fill=dk(skin, 0.88) + (255,)); d.point((8, 10), fill=dk(skin, 0.88) + (255,))
    if blush:
        for (x, y) in ((2, 11), (13, 11)): d.point((x, y), fill=(240, 140, 125, 255))
    if beard:
        for y in range(11, 16):
            for x in range(16):
                if y >= 13 or x <= 2 or x >= 13: d.point((x, y), fill=beard + (255,))
        for x in range(4, 12): d.point((x, 11), fill=beard + (255,))
    up(im, f"face_{name}.png")
    # pupils: C = inner-bottom (friendly default), L / R = image-left / image-right, U = up
    POS = {"C": ((4, 5), (10, 11), (8, 9)), "L": ((3, 4), (10, 11), (8, 9)), "R": ((4, 5), (11, 12), (8, 9)), "U": ((4, 5), (10, 11), (7, 8))}
    for k, (lc, rc, rows) in POS.items():
        p = Image.new("RGBA", (16, 16)); pd = ImageDraw.Draw(p)
        for cols, inner in ((lc, lc[1]), (rc, rc[0])):
            for x in cols:
                for y in rows: pd.point((x, y), fill=iris + (255,))
            pd.point((inner, rows[1]), fill=dk(iris, 0.42) + (255,))
        up(p, f"pupil_{name}_{k}.png")
    b = Image.new("RGBA", (16, 16)); bd = ImageDraw.Draw(b)
    for cols in EYES:
        for x in cols:
            for y in (7, 8): bd.point((x, y), fill=skin + (255,))
            bd.point((x, 9), fill=dk(skin, 0.55) + (255,))
    up(b, f"blink_{name}.png")

MD, RED, TEETH, TONG = (80, 18, 20), (190, 35, 38), (252, 252, 246), (235, 105, 115)
def Rw(y, xs, c): return [(x, y, c) for x in xs]
MOUTHS = {
    "neutral": Rw(12, range(6, 10), MD) + [(5, 11, MD), (10, 11, MD)],
    "happy":   [(5, 11, MD), (10, 11, MD)] + Rw(12, range(5, 11), RED) + Rw(13, range(6, 10), RED) + Rw(13, (7, 8), TONG),
    "laugh":   [(4, 11, MD), (11, 11, MD)] + Rw(11, range(5, 11), TEETH) + Rw(12, range(5, 11), RED) + Rw(13, range(6, 10), RED) + Rw(13, (7, 8), TONG) + Rw(14, (7, 8), RED),
    "smirk":   Rw(12, range(6, 10), MD) + [(10, 11, MD)],
    "sad":     Rw(12, range(6, 10), MD) + [(5, 13, MD), (10, 13, MD)],
    "worried": [(5, 13, MD), (6, 12, MD), (7, 12, MD), (8, 12, MD), (9, 12, MD), (10, 13, MD)],
    "angry":   Rw(11, range(5, 11), MD) + Rw(12, range(5, 11), TEETH) + Rw(13, range(5, 11), MD),
    "shock":   Rw(11, range(6, 10), MD) + Rw(14, range(6, 10), MD) + [(6, 12, MD), (6, 13, MD), (9, 12, MD), (9, 13, MD)] + Rw(12, (7, 8), RED) + Rw(13, (7, 8), RED),
    "focus":   Rw(12, (7, 8), MD),
    "talk":    Rw(12, range(6, 10), RED) + Rw(13, (7, 8), RED),
    "oh":      Rw(11, (7, 8), MD) + Rw(13, (7, 8), MD) + [(6, 12, MD), (9, 12, MD), (7, 12, RED), (8, 12, RED)],
}
BROWS = {  # pixel brows (row 4-6), left eye cols 3-5, right eye cols 10-12
    "neutral": [(3, 5), (4, 5), (5, 5), (10, 5), (11, 5), (12, 5)],
    "up":      [(3, 4), (4, 4), (5, 4), (10, 4), (11, 4), (12, 4)],
    "sad":     [(3, 5), (4, 5), (5, 4), (10, 4), (11, 5), (12, 5)],
    "angry":   [(3, 5), (4, 5), (5, 6), (10, 6), (11, 5), (12, 5)],
    "focus":   [(3, 6), (4, 6), (5, 6), (10, 6), (11, 6), (12, 6)],
}
EXPR_BROW = {"neutral": "neutral", "happy": "up", "laugh": "up", "smirk": "neutral", "sad": "sad", "worried": "sad",
             "angry": "angry", "shock": "up", "focus": "focus", "talk": "neutral", "oh": "up"}
def exprs(name):
    c = CAST[name]
    bc = (200, 200, 195) if name == "grandpa" else dk(c["hair"], 0.9)
    if name == "rocky": bc = (28, 18, 14)
    for k, px in MOUTHS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
        for (x, y) in BROWS[EXPR_BROW[k]]:
            if y >= c["fringe"][x]: d.point((x, y), fill=bc + (255,))
        for (x, y, col) in px: d.point((x, y), fill=col + (255,))
        up(im, f"expr_{name}_{k}.png")

def soften(name, k, tint=None, out=None):
    im = Image.open(SRC_BLK + name + ".png").convert("RGBA"); px = im.load(); W, H = im.size
    cols = [px[x, y] for x in range(W) for y in range(H) if px[x, y][3] > 0]
    mean = [sum(c[i] for c in cols) / len(cols) for i in range(3)]
    for x in range(W):
        for y in range(H):
            c = px[x, y]
            n = [mean[i] + (c[i] - mean[i]) * k for i in range(3)]
            if tint: n = [n[i] * tint[i] for i in range(3)]
            px[x, y] = tuple(max(0, min(255, int(v))) for v in n) + (c[3],)
    im.save(A + "blk/" + (out or name) + ".png")

if __name__ == "__main__":
    for k, c in CAST.items():
        face(k, **c); exprs(k)
    soften("grass_top", 0.45, (0.92, 1.04, 0.86))
    soften("grass_side", 0.55)
    soften("dirt", 0.5)
    soften("leaves", 0.5, (0.95, 1.02, 0.9))
    soften("log", 0.8); soften("log_top", 0.8)
    soften("planks", 0.85); soften("cobble", 0.6); soften("stone", 0.5)
    soften("path", 0.5); soften("gravel", 0.5); soften("sand", 0.5)
    soften("water", 0.55)
    print("v5 assets ok")
