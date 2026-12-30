"""v5.3 block textures (assets/blk4): our OWN hand-coded 16x16 pixel art in the classic Minecraft look.
No game files are used - every pixel is generated here from small palettes + seeded randomness.
Run: python3 mktex53.py"""
import os, random
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "blk4")
os.makedirs(OUT, exist_ok=True)


def new(c=(0, 0, 0, 0)): return Image.new("RGBA", (16, 16), c)
def save(im, name): im.save(os.path.join(OUT, name + ".png"))
def pick(r, pal, w=None): return r.choices(pal, weights=w)[0]


GRASS = [(95, 159, 53), (108, 175, 60), (84, 145, 46), (121, 188, 70), (100, 166, 56)]
GW = [4, 4, 3, 2, 4]
DIRT = [(134, 96, 67), (121, 85, 58), (150, 108, 74), (104, 74, 50), (139, 103, 72)]
DW = [5, 4, 3, 2, 4]


def grass_top():
    r = random.Random(1); im = new()
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, GRASS, GW), 255))
    save(im, "grass_top")


def dirt(name="dirt", seed=2):
    r = random.Random(seed); im = new()
    for y in range(16):
        for x in range(16):
            c = pick(r, DIRT, DW)
            if r.random() < 0.03: c = (128, 128, 122)          # tiny pebble
            im.putpixel((x, y), (*c, 255))
    save(im, name); return im


def grass_side():
    r = random.Random(3); im = dirt("_tmp", 4)
    for x in range(16):
        d = 4 + (r.random() < 0.6) + (r.random() < 0.35) + (2 if x % 5 == 2 else 0)
        for y in range(d): im.putpixel((x, y), (*pick(r, GRASS, GW), 255))
        if r.random() < 0.3: im.putpixel((x, d), (*GRASS[2], 255))
    save(im, "grass_side"); os.remove(os.path.join(OUT, "_tmp.png"))


def path_top():
    r = random.Random(5); im = new()
    pal = [(148, 122, 65), (160, 133, 73), (134, 110, 58), (171, 145, 84)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [4, 3, 2, 1]), 255))
    save(im, "path")


def planks(name="planks", base=(162, 130, 78), seed=6):
    r = random.Random(seed); im = new()
    lt = tuple(min(255, int(v * 1.08)) for v in base); dk = tuple(int(v * 0.86) for v in base); ln = tuple(int(v * 0.62) for v in base)
    seams = {0: 3, 1: 11, 2: 6, 3: 14}
    for y in range(16):
        row = y // 4
        for x in range(16):
            if y % 4 == 3: c = ln
            elif x == seams[row] and y % 4 != 3: c = dk
            else: c = pick(r, [base, lt, dk], [6, 2, 2])
            im.putpixel((x, y), (*c, 255))
    save(im, name)


def log_side():
    r = random.Random(7); im = new()
    pal = [(109, 85, 50), (88, 68, 40), (64, 50, 29), (120, 95, 58)]
    cols = [pick(r, pal[:3], [3, 3, 2]) for _ in range(16)]
    for x in range(16):
        for y in range(16):
            c = cols[x]
            if r.random() < 0.18: c = pick(r, pal)
            im.putpixel((x, y), (*c, 255))
    save(im, "log")


def log_top():
    r = random.Random(8); im = new()
    bark = [(109, 85, 50), (88, 68, 40)]; ring = [(178, 144, 90), (156, 124, 74)]
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.6: c = pick(r, bark)
            else: c = ring[int(d) % 2]
            if d <= 6.6 and r.random() < 0.08: c = (140, 110, 66)
            im.putpixel((x, y), (*c, 255))
    save(im, "log_top")


def leaves():
    """opaque, calm: 3 greens in soft clusters (lighter top-left of each cluster), no holes"""
    r = random.Random(9); im = new((70, 140, 44, 255))
    base, lt, dk = (70, 140, 44), (96, 166, 58), (54, 116, 34)
    for (cx, cy) in ((2, 2), (9, 1), (5, 7), (12, 7), (1, 11), (8, 12), (14, 13), (13, 1)):
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                x, y = (cx + dx) % 16, (cy + dy) % 16
                if abs(dx - 0.5) + abs(dy - 0.5) > 2.2: continue
                im.putpixel((x, y), (*(lt if dx + dy <= 0 else (dk if dx + dy >= 3 else base)), 255))
    for _ in range(10):
        im.putpixel((r.randrange(16), r.randrange(16)), (*dk, 255))
    save(im, "leaves")


def cobble():
    r = random.Random(10); im = new((86, 86, 86, 255))
    stones = [(0, 0, 5, 4), (5, 0, 11, 3), (11, 0, 16, 5), (0, 4, 4, 9), (4, 3, 10, 8), (10, 5, 16, 9),
              (0, 9, 6, 13), (6, 8, 12, 12), (12, 9, 16, 14), (0, 13, 5, 16), (5, 12, 11, 16), (11, 14, 16, 16)]
    pal = [(140, 140, 140), (122, 122, 122), (156, 156, 156), (110, 110, 110)]
    for (x0, y0, x1, y1) in stones:
        base = pick(r, pal)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if x in (x0,) or y in (y0,): continue             # mortar line
                c = base
                if x == x1 - 1 or y == y1 - 1: c = tuple(int(v * 0.8) for v in base)
                elif x == x0 + 1 and y == y0 + 1: c = tuple(min(255, int(v * 1.15)) for v in base)
                elif r.random() < 0.12: c = tuple(int(v * 0.9) for v in base)
                im.putpixel((x, y), (*c, 255))
    save(im, "cobble")


def stone():
    r = random.Random(11); im = new()
    pal = [(125, 125, 125), (116, 116, 116), (134, 134, 134), (104, 104, 104)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [5, 3, 3, 1]), 255))
    for _ in range(5):                                           # short dark strokes
        x, y = r.randrange(14), r.randrange(16)
        for k in range(r.randint(2, 3)): im.putpixel(((x + k) % 16, y), (98, 98, 98, 255))
    save(im, "stone")


def gravel():
    r = random.Random(12); im = new()
    pal = [(136, 126, 126), (112, 104, 104), (160, 152, 150), (92, 86, 86), (124, 118, 112)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal), 255))
    save(im, "gravel")


def sand():
    r = random.Random(13); im = new()
    pal = [(219, 207, 163), (210, 197, 152), (226, 216, 174), (200, 186, 140)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [5, 3, 2, 1]), 255))
    save(im, "sand")


def water():
    r = random.Random(14); im = new()
    pal = [(52, 96, 220), (62, 110, 232), (44, 84, 204), (78, 128, 240)]
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, [4, 3, 2, 1]), 190))
    save(im, "water")


def glass():
    im = new()
    fr = (220, 236, 240, 255); sh = (170, 196, 204, 255)
    for i in range(16):
        im.putpixel((i, 0), fr); im.putpixel((0, i), fr); im.putpixel((i, 15), sh); im.putpixel((15, i), sh)
    for (x, y) in ((3, 4), (4, 3), (5, 2), (4, 5), (5, 4), (6, 3), (10, 11), (11, 10), (12, 9)):
        im.putpixel((x, y), (240, 250, 252, 200))
    save(im, "glass")


def door(part):
    r = random.Random(15); im = new()
    base = (150, 116, 66); dk = (112, 86, 48); lt = (170, 136, 82)
    for y in range(16):
        for x in range(16):
            c = pick(r, [base, lt], [5, 1])
            if x in (0, 15) or (part == "hi" and y == 0) or (part == "lo" and y == 15): c = dk
            im.putpixel((x, y), (*c, 255))
    if part == "hi":                                             # two little windows
        for (x0, x1) in ((3, 7), (9, 13)):
            for y in range(3, 8):
                for x in range(x0, x1): im.putpixel((x, y), (0, 0, 0, 0))
    else:
        for (x0, y0, x1, y1) in ((3, 2, 13, 7), (3, 9, 13, 14)):  # panels
            for x in range(x0, x1): im.putpixel((x, y0), (*dk, 255)); im.putpixel((x, y1 - 1), (*dk, 255))
            for y in range(y0, y1): im.putpixel((x0, y), (*dk, 255)); im.putpixel((x1 - 1, y), (*dk, 255))
        im.putpixel((12, 8), (60, 60, 60, 255)); im.putpixel((12, 7), (60, 60, 60, 255))   # handle
    save(im, "door_" + part)


# ----------------------------------------------------------------- crossed-plane sprites (alpha)
def flower(name, petal, centre, petal_dk, seed):
    r = random.Random(seed); im = new()
    stem = (64, 140, 40); lf = (84, 164, 52)
    for y in range(7, 16): im.putpixel((8, y), (*stem, 255))
    for (x, y) in ((7, 11), (6, 10), (9, 12), (10, 11)): im.putpixel((x, y), (*lf, 255))
    for (x, y) in ((7, 3), (8, 3), (6, 4), (7, 4), (8, 4), (9, 4), (6, 5), (7, 5), (8, 5), (9, 5), (7, 6), (8, 6)):
        im.putpixel((x, y), (*(petal if r.random() > 0.25 else petal_dk), 255))
    if centre: im.putpixel((7, 4), (*centre, 255)); im.putpixel((8, 5), (*centre, 255))
    save(im, name)


def tallgrass():
    r = random.Random(20); im = new()
    pal = [(96, 166, 52), (80, 148, 42), (116, 186, 64)]
    for x in (1, 3, 4, 6, 8, 9, 11, 12, 14):
        h = r.randint(6, 13)
        for y in range(16 - h, 16): im.putpixel((x + (1 if y < 16 - h + 2 and r.random() < 0.4 else 0) if x < 15 else x, y), (*pick(r, pal), 255))
    save(im, "tallgrass")


if __name__ == "__main__":
    grass_top(); dirt(); grass_side(); path_top(); planks(); planks("spruce", (112, 82, 48), 16)
    log_side(); log_top(); leaves(); cobble(); stone(); gravel(); sand(); water(); glass(); door("lo"); door("hi")
    flower("poppy", (214, 34, 30), (60, 20, 16), (170, 20, 20), 30)
    flower("dandelion", (250, 220, 40), None, (230, 180, 20), 31)
    flower("cornflower", (80, 120, 240), (40, 60, 160), (60, 96, 210), 32)
    flower("oxeye", (240, 240, 236), (240, 200, 40), (210, 214, 210), 33)
    tallgrass()
    # preview strip (x8 nearest)
    names = ["grass_top", "grass_side", "dirt", "path", "planks", "spruce", "log", "log_top", "leaves", "cobble", "stone",
             "gravel", "sand", "water", "glass", "door_hi", "door_lo", "poppy", "dandelion", "cornflower", "oxeye", "tallgrass"]
    strip = Image.new("RGBA", (len(names) * 136, 136), (140, 190, 250, 255))
    for i, n in enumerate(names):
        t = Image.open(os.path.join(OUT, n + ".png")).resize((128, 128), Image.NEAREST)
        strip.alpha_composite(t, (i * 136 + 4, 4))
    strip.convert("RGB").save(os.path.join(OUT, "_preview.png"))
    print("ok", len(names))


# ================================================================ v5.3 HORROR set (MS35) - all our own pixel art
def _noise_tex(name, pal, w=None, seed=0, alpha=255):
    r = random.Random(seed); im = new()
    for y in range(16):
        for x in range(16): im.putpixel((x, y), (*pick(r, pal, w), alpha))
    save(im, name); return im


def bricks(name, pal, mortar, seed, moss=0.0):
    r = random.Random(seed); im = new((*mortar, 255)); mos = [(70, 110, 46), (86, 128, 54), (58, 92, 38)]
    for row in range(4):
        off = 0 if row % 2 == 0 else 4
        for b in range(3):
            x0 = (b * 8 + off) % 16
            base = pick(r, pal)
            for j in range(3):
                for i in range(7):
                    x, y = (x0 + i) % 16, row * 4 + j
                    c = base if not (j == 0 and i < 6) else tuple(min(255, int(v * 1.1)) for v in base)
                    if j == 2 or i == 6: c = tuple(int(v * 0.85) for v in base)
                    if moss and r.random() < moss * (1.4 if j == 0 else 0.6): c = pick(r, mos)
                    im.putpixel((x, y), (*c, 255))
    save(im, name)


def horror_set():
    planks("dark_oak", (70, 48, 26), 40)
    r = random.Random(41); im = new()
    pal = [(58, 40, 24), (44, 30, 18), (34, 22, 12), (66, 48, 30)]
    cols = [pick(r, pal[:3]) for _ in range(16)]
    for x in range(16):
        for y in range(16): im.putpixel((x, y), (*(cols[x] if r.random() > 0.15 else pick(r, pal)), 255))
    save(im, "spruce_log")
    # spruce leaves: opaque, calm dark teal-greens in clusters
    im = new((44, 78, 54, 255)); lt, dk = (60, 98, 66), (32, 60, 42)
    for (cx, cy) in ((2, 2), (9, 1), (5, 7), (12, 7), (1, 11), (8, 12), (14, 13), (13, 1)):
        for dy in range(0, 2):
            for dx in range(0, 3): im.putpixel(((cx + dx) % 16, (cy + dy) % 16), (*(lt if dy == 0 else dk), 255))
    save(im, "spruce_leaves")
    bricks("stone_bricks", [(122, 122, 124), (112, 112, 116), (130, 130, 132)], (82, 82, 86), 42)
    bricks("mossy_bricks", [(116, 118, 112), (104, 108, 102), (124, 126, 118)], (78, 80, 76), 43, moss=0.22)
    bricks("deepslate_bricks", [(70, 70, 78), (60, 60, 68), (80, 80, 88)], (40, 40, 46), 44)
    _noise_tex("deepslate", [(72, 72, 80), (62, 62, 70), (54, 54, 62), (82, 82, 90)], [4, 4, 2, 1], 45)
    # mossy cobble = cobble + moss pixels
    base = Image.open(os.path.join(OUT, "cobble.png")).copy(); r = random.Random(46)
    for _ in range(60):
        x, y = r.randrange(16), r.randrange(16)
        if y < 9 or r.random() < 0.4: base.putpixel((x, y), (*pick(r, [(70, 110, 46), (86, 128, 54), (58, 92, 38)]), 255))
    save(base, "mossy_cobble")
    _noise_tex("snow", [(246, 250, 255), (232, 240, 250), (222, 232, 246)], [5, 3, 1], 47)
    # crystal (violet) + crystal_cyan: facet pattern, emissive in the material
    for nm, pal in (("crystal", [(150, 96, 220), (124, 74, 196), (98, 54, 168), (196, 150, 250), (236, 210, 255)]),
                    ("crystal_cyan", [(80, 190, 228), (56, 156, 204), (40, 120, 176), (150, 230, 250), (220, 250, 255)])):
        r = random.Random(50 + len(nm)); im = new()
        for y in range(16):
            for x in range(16): im.putpixel((x, y), (*pick(r, pal[:3], [3, 4, 2]), 255))
        for _ in range(7):                                   # soft lighter facets (2-3 px) + a bright glint
            x, y = r.randrange(15), r.randrange(15)
            for (dx, dy) in ((0, 0), (1, 0), (0, 1)): im.putpixel(((x + dx) % 16, (y + dy) % 16), (*pal[3], 255))
            im.putpixel((x, y), (*pal[4], 255))
        save(im, nm)
        # cluster sprite: 3 pointed shards (alpha), MC-amethyst-like silhouette but our own drawing
        sp = new()
        for (cx, w0, h0) in ((4, 3, 9), (8, 4, 14), (12, 3, 10)):
            for j in range(h0):
                ww = max(1, int(round(w0 * (1 - j / h0) + 0.4)))
                for i in range(-ww // 2, ww - ww // 2):
                    x = cx + i; y = 15 - j
                    if 0 <= x < 16: sp.putpixel((x, y), (*(pal[4] if (i == 0 and j > 2) else (pal[3] if i < 0 else pal[1])), 255))
        save(sp, nm + "_shard")
    # campfire logs top
    # cobweb + vine sprites (alpha)
    im = new(); wc = (236, 236, 240, 230)
    for i in range(16):
        im.putpixel((i, i), wc); im.putpixel((15 - i, i), wc)
        if i % 2 == 0: im.putpixel((7, i), wc); im.putpixel((i, 8), wc)
    for (x, y) in ((4, 2), (11, 2), (2, 5), (13, 5), (2, 11), (13, 11), (5, 13), (10, 13), (5, 5), (10, 10), (10, 5), (5, 10)):
        im.putpixel((x, y), wc)
    save(im, "cobweb")
    im = new(); r = random.Random(48)
    for x in (1, 4, 6, 9, 12, 14):
        L = r.randint(8, 16)
        for y in range(L): im.putpixel((x + (1 if (y // 3) % 2 and x < 15 else 0), y), (*pick(r, [(54, 100, 40), (70, 122, 50), (44, 84, 32)]), 255))
    save(im, "vine")
    # sign: TURN BACK (own pixel lettering on dark-oak board)
    im = new(); im = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(32): im.putpixel((x, y), (120, 88, 50, 255) if y % 5 else (96, 68, 38, 255))
    G = {"T": ["111", "010", "010", "010", "010"], "U": ["101", "101", "101", "101", "111"], "R": ["110", "101", "110", "101", "101"],
         "N": ["101", "111", "111", "111", "101"], "B": ["110", "101", "110", "101", "110"], "A": ["010", "101", "111", "101", "101"],
         "C": ["011", "100", "100", "100", "011"], "K": ["101", "101", "110", "101", "101"]}
    def word(w, x0, y0):
        for k, ch in enumerate(w):
            for j, rowp in enumerate(G[ch]):
                for i, b in enumerate(rowp):
                    if b == "1": im.putpixel((x0 + k * 4 + i, y0 + j), (150, 20, 16, 255))
    word("TURN", 8, 2); word("BACK", 8, 9)
    im.save(os.path.join(OUT, "sign_turnback.png"))
    # mural: blocky villagers bowing to a tall hooded figure with white eyes (our own design)
    im = Image.new("RGBA", (48, 24), (0, 0, 0, 0)); r = random.Random(49)
    for y in range(24):
        for x in range(48): im.putpixel((x, y), (*pick(r, [(150, 132, 104), (140, 122, 96), (158, 140, 112)]), 255))
    def blk(x0, y0, w, h, c):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w): im.putpixel((x, y), (*c, 255))
    blk(20, 3, 8, 18, (48, 46, 54)); blk(21, 1, 6, 5, (48, 46, 54)); blk(22, 3, 4, 3, (110, 112, 120))
    im.putpixel((22, 4), (255, 255, 255, 255)); im.putpixel((25, 4), (255, 255, 255, 255))
    blk(20, 8, 1, 12, (120, 70, 170)); blk(27, 8, 1, 12, (120, 70, 170))
    for x0 in (4, 10, 34, 40):
        blk(x0, 13, 3, 3, (196, 150, 110)); blk(x0, 16, 3, 5, (60, 90, 150) if x0 < 20 else (150, 60, 60))
    for x in range(48): im.putpixel((x, 0), (90, 70, 50, 255)); im.putpixel((x, 23), (90, 70, 50, 255))
    im.save(os.path.join(OUT, "mural.png"))


if __name__ == "__main__":
    horror_set(); print("horror ok")
