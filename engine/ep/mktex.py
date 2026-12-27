"""Original 16x16 voxel-style block textures (procedural, made for this project)."""
import os, random
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "blk"); os.makedirs(OUT, exist_ok=True)

def clamp(c): return tuple(max(0, min(255, int(v))) for v in c)
def jit(c, r, a): k = r.uniform(-a, a); return clamp((c[0] + k, c[1] + k, c[2] + k))
def new(): return Image.new("RGBA", (16, 16))
def save(im, name, scale=1): im.save(os.path.join(OUT, name + ".png"))

def noise(base, amt, seed, spots=None):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16): p[x, y] = (*jit(base, r, amt), 255)
    if spots:
        for col, n in spots:
            for _ in range(n): p[r.randrange(16), r.randrange(16)] = (*jit(col, r, 8), 255)
    return im

def grass_top(seed=1):
    return noise((96, 160, 60), 22, seed, [((70, 130, 45), 40), ((120, 185, 75), 30)])

def dirt(seed=2):
    return noise((125, 88, 58), 16, seed, [((95, 65, 42), 40), ((150, 110, 75), 20), ((110, 110, 110), 6)])

def grass_side(seed=3):
    im = dirt(seed); p = im.load(); r = random.Random(seed); g = grass_top(seed + 9).load()
    for x in range(16):
        d = 3 + r.choice([0, 0, 1, 1, 2])
        for y in range(d): p[x, y] = g[x, y]
    return im

def stone(seed=4): return noise((128, 128, 128), 14, seed, [((105, 105, 105), 50), ((150, 150, 150), 25)])
def gravel(seed=5): return noise((120, 115, 112), 30, seed, [((80, 78, 76), 40), ((160, 155, 150), 30), ((140, 120, 110), 10)])
def sand(seed=6): return noise((220, 205, 150), 12, seed, [((200, 185, 130), 40)])

def bricks_pattern(c, mortar, bw=8, bh=4, seed=7, amt=14, off=True):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        row = y // bh; o = (bw // 2) if (off and row % 2) else 0
        for x in range(16):
            if y % bh == bh - 1 or (x + o) % bw == bw - 1: p[x, y] = (*jit(mortar, r, 6), 255)
            else:
                k = ((x + o) // bw + row * 3) % 4
                p[x, y] = (*jit(clamp([v * (0.9 + 0.06 * k) for v in c]), r, amt), 255)
    return im

def cobble(seed=8):
    r = random.Random(seed); im = stone(seed); p = im.load()
    for _ in range(9):
        cx, cy = r.randrange(16), r.randrange(16); rad = r.choice([2, 3])
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                if abs(x - cx) + abs(y - cy) == rad: p[x % 16, y % 16] = (*jit((80, 80, 80), r, 8), 255)
                elif abs(x - cx) + abs(y - cy) < rad: p[x % 16, y % 16] = (*jit((140, 140, 140), r, 14), 255)
    return im

def planks(c=(165, 125, 75), seed=9):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16):
            row = y // 4; o = 8 if row % 2 else 0
            if y % 4 == 3: p[x, y] = (*clamp([v * 0.62 for v in c]), 255)
            elif (x + o) % 16 == 15 and row % 2 == 0: p[x, y] = (*clamp([v * 0.7 for v in c]), 255)
            else:
                g = 0.92 + 0.08 * ((x * 7 + y * 3 + row * 5) % 5 == 0) - 0.06 * (r.random() < 0.15)
                p[x, y] = (*jit(clamp([v * g for v in c]), r, 7), 255)
    return im

def log_side(c=(105, 78, 48), seed=10):
    r = random.Random(seed); im = new(); p = im.load()
    for x in range(16):
        f = 0.85 + 0.25 * ((x * 5) % 3 == 0) - 0.15 * (x % 4 == 1)
        for y in range(16): p[x, y] = (*jit(clamp([v * f for v in c]), r, 8), 255)
    return im

def log_top(c=(165, 125, 75), bark=(105, 78, 48), seed=11):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if d > 6.5: p[x, y] = (*jit(bark, r, 8), 255)
            else: p[x, y] = (*jit(clamp([v * (0.85 if int(d) % 2 else 1.0) for v in c]), r, 6), 255)
    return im

def leaves(seed=12):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16):
            v = r.random()
            if v < 0.16: p[x, y] = (28, 60, 22, 255)
            else: p[x, y] = (*jit((60 + 40 * (v > 0.7), 130 + 40 * (v > 0.7), 45), r, 14), 255)
    return im

def glass(seed=13, frame=(205, 225, 230), pane=(150, 200, 225)):
    im = new(); p = im.load(); r = random.Random(seed)
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15): p[x, y] = (*frame, 255)
            elif (x - y) in (3, 4) and 3 < x < 12 or (x - y) in (-5,) and 6 < x < 11: p[x, y] = (235, 245, 250, 255)
            else: p[x, y] = (*jit(pane, r, 4), 255)
    return im

def quartz(seed=14): return noise((232, 226, 216), 6, seed, [((215, 208, 198), 20)])
def smooth(seed=15):
    im = noise((168, 168, 168), 6, seed); p = im.load()
    for i in range(16): p[i, 0] = p[i, 15] = p[0, i] = p[15, i] = (130, 130, 130, 255)
    return im

def water(seed=16):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16):
            w = ((x + y * 2) // 3) % 4 == 0
            p[x, y] = (*jit((50, 95, 200) if not w else (80, 135, 230), r, 8), 255)
    return im

def glowblock(seed=17):
    r = random.Random(seed); im = new(); p = im.load()
    for y in range(16):
        for x in range(16):
            v = r.random(); p[x, y] = (*jit((255, 215, 120) if v > 0.3 else (200, 140, 60), r, 18), 255)
    return im

def ice(seed=18):
    r = random.Random(seed); im = noise((150, 200, 250), 10, seed); p = im.load()
    for _ in range(5):
        x, y = r.randrange(16), r.randrange(16)
        for k in range(r.randint(3, 7)): p[(x + k) % 16, (y + k // 2) % 16] = (215, 240, 255, 255)
    return im

def flower(col, seed):
    im = grass_top(seed); p = im.load()
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)): p[x, y] = (*col, 255)
    p[7, 6] = p[6, 7] = p[9, 8] = p[8, 9] = (*clamp([v * 0.8 for v in col]), 255)
    return im

def wool(c, seed): return noise(c, 8, seed)

T = {"grass_top": grass_top(), "grass_side": grass_side(), "dirt": dirt(), "stone": stone(), "gravel": gravel(), "sand": sand(),
     "cobble": cobble(), "stonebrick": bricks_pattern((125, 125, 125), (85, 85, 85), 8, 8, 21, 10),
     "bricks": bricks_pattern((160, 80, 60), (190, 180, 170), 8, 4, 22, 12),
     "darkbrick": bricks_pattern((55, 58, 66), (30, 32, 36), 8, 8, 23, 8),
     "sandbrick": bricks_pattern((220, 200, 150), (180, 160, 115), 8, 4, 24, 8),
     "planks": planks(), "planks_dark": planks((95, 65, 40), 25), "planks_birch": planks((215, 195, 140), 26),
     "log": log_side(), "log_top": log_top(), "leaves": leaves(), "glass": glass(), "glass_dark": glass(27, (60, 60, 70), (70, 95, 120)),
     "quartz": quartz(), "smooth": smooth(), "water": water(), "glow": glowblock(), "ice": ice(),
     "wool_red": wool((180, 45, 45), 30), "wool_blue": wool((50, 70, 170), 31), "wool_white": wool((230, 230, 230), 32),
     "flower_red": flower((220, 40, 40), 33), "flower_yel": flower((245, 215, 50), 34),
     "iron": noise((200, 200, 205), 5, 35), "path": noise((170, 140, 90), 14, 36, [((140, 110, 70), 40)])}
for k, im in T.items(): save(im, k)

# facade tiles: 4 blocks wide x 4 tall (64x64), wall + 2x2 window with log/frame accents
def facade(wall, glass_im, frame=None, name="", win_cols=(1, 2), win_rows=(1, 2)):
    im = Image.new("RGBA", (64, 64)); mask = Image.new("RGBA", (64, 64), (0, 0, 0, 255))
    for by in range(4):
        for bx in range(4):
            tile = wall
            if bx in win_cols and by in win_rows: tile = glass_im; mask.paste(Image.new("RGBA", (16, 16), (255, 255, 255, 255)), (bx * 16, by * 16))
            elif frame is not None and (by == 3 or (by in win_rows and bx in (0, 3) and False)): tile = frame
            im.paste(tile, (bx * 16, by * 16))
    im.save(os.path.join(OUT, f"fac_{name}.png")); mask.save(os.path.join(OUT, f"facm_{name}.png"))

facade(T["planks"], T["glass"], T["log"], "planks")
facade(T["stonebrick"], T["glass"], T["smooth"], "stonebrick")
facade(T["bricks"], T["glass"], T["stonebrick"], "bricks")
facade(T["quartz"], T["glass"], T["smooth"], "quartz")
facade(T["cobble"], T["glass"], T["planks_dark"], "cobble")
facade(T["sandbrick"], T["glass"], T["sand"], "sandbrick")
facade(T["planks_birch"], T["glass"], T["log"], "birch")
facade(T["darkbrick"], T["glass_dark"], T["stonebrick"], "dark")

# contact sheet for checking
names = list(T) + [f"fac_{n}" for n in ("planks", "stonebrick", "bricks", "quartz", "cobble", "sandbrick", "birch", "dark")]
sheet = Image.new("RGB", (len(names) * 68, 70), (30, 30, 30))
for i, n in enumerate(names):
    im = Image.open(os.path.join(OUT, n + ".png")).convert("RGB").resize((64, 64), Image.NEAREST); sheet.paste(im, (i * 68 + 2, 3))
sheet.save(os.path.join(OUT, "_sheet.png")); print(len(names), "textures")
