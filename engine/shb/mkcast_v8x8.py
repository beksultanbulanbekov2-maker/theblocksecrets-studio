"""Cast textures in the OLD TheBlockSecrets (MS15-MS34) style: 8x8 chunky pixel faces (2-px eyes with coloured iris,
hair fringe, nose shade) + separate 8x8 RGBA mouth sheets per expression, plaid shirts."""
from PIL import Image, ImageDraw
import random, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"

def up(im, name): im.resize((256, 256), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, int(v * k)) for v in c)

CAST = {  # skin, iris, hair, fringe-shape, beard
    "pip":     dict(skin=(242, 200, 160), iris=(50, 110, 220), hair=(110, 66, 34), fringe=[2, 1, 1, 1, 1, 1, 1, 2]),
    "rocky":   dict(skin=(170, 96, 52), iris=(70, 34, 16), hair=(34, 24, 18), fringe=[2, 1, 1, 2, 1, 1, 1, 2], stubble=(120, 62, 30)),
    "grandpa": dict(skin=(240, 204, 172), iris=(70, 95, 140), hair=(236, 236, 230), fringe=[1, 0, 0, 0, 0, 0, 0, 1], beard=(240, 240, 236)),
    "bolt":    dict(skin=(250, 236, 190), iris=(220, 70, 220), hair=(70, 40, 30), fringe=[2, 1, 1, 1, 1, 1, 1, 2]),
    "kai":     dict(skin=(226, 170, 120), iris=(40, 150, 70), hair=(235, 120, 30), fringe=[2, 2, 1, 1, 1, 1, 2, 2]),
}

def face(name, skin, iris, hair, fringe, beard=None, seed=1, stubble=None):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (8, 8), skin + (255,)); d = ImageDraw.Draw(im)
    for _ in range(6):
        d.point((rnd.randrange(8), rnd.randrange(8)), fill=dk(skin, 0.94) + (255,))
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    # eyes on row 4: white outside, iris inside (old style)
    W_ = (250, 250, 248, 255)
    for (x, y) in ((1, 3), (1, 4), (2, 4), (6, 3), (6, 4), (5, 4)): d.point((x, y), fill=W_)
    d.point((2, 3), fill=iris + (255,)); d.point((5, 3), fill=iris + (255,))
    d.point((3, 5), fill=dk(skin, 0.86) + (255,)); d.point((4, 5), fill=dk(skin, 0.86) + (255,))   # nose
    if stubble:
        for (x, y) in [(0, 6), (1, 6), (6, 6), (7, 6)] + [(x, 7) for x in range(8)]: d.point((x, y), fill=stubble + (255,))
    if beard:
        for (x, y) in [(0, 6), (1, 6), (6, 6), (7, 6)] + [(x, 7) for x in range(8)] + [(0, 5), (7, 5)]: d.point((x, y), fill=beard + (255,))
    up(im, f"face_{name}.png"); up(Image.new("RGB", (8, 8)), f"facee_{name}.png")
    # blink sheet: eyes closed (skin with dark lash line)
    b = Image.new("RGBA", (8, 8)); bd = ImageDraw.Draw(b)
    for x in (1, 2, 5, 6):
        bd.point((x, 3), fill=skin + (255,)); bd.point((x, 4), fill=dk(skin, 0.62) + (255,))
    up(b, f"blink_{name}.png")

MD, RED, TEETH, TONG = (70, 14, 18), (170, 28, 34), (250, 250, 245), (220, 90, 100)
MOUTHS = {   # (x, y, colour) on the 8x8 grid, rows 5..7
    "neutral": [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD)],
    "happy":   [(1, 5, MD), (6, 5, MD), (2, 6, RED), (3, 6, RED), (4, 6, RED), (5, 6, RED)],
    "laugh":   [(1, 5, MD), (6, 5, MD)] + [(x, 6, TEETH) for x in (2, 3, 4, 5)] + [(x, 7, RED) for x in (2, 3, 4, 5)] + [(3, 7, TONG), (4, 7, TONG)],
    "smirk":   [(3, 6, MD), (4, 6, MD), (5, 6, MD), (6, 5, MD)],
    "sad":     [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD), (1, 7, MD), (6, 7, MD)],
    "worried": [(2, 7, MD), (3, 6, MD), (4, 6, MD), (5, 7, MD)],
    "angry":   [(x, 6, TEETH) for x in (2, 3, 4, 5)] + [(1, 6, MD), (6, 6, MD)] + [(x, 7, MD) for x in (2, 3, 4, 5)],
    "shock":   [(3, 6, RED), (4, 6, RED), (3, 7, RED), (4, 7, RED), (2, 6, MD), (5, 6, MD), (2, 7, MD), (5, 7, MD)],
    "focus":   [(3, 6, MD), (4, 6, MD)],
    "talk":    [(2, 6, RED), (3, 6, RED), (4, 6, RED), (5, 6, RED), (3, 7, TONG), (4, 7, TONG)],
}
def mouths(name, beard=None):
    for k, px in MOUTHS.items():
        im = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(im)
        for (x, y, c) in px: d.point((x, y), fill=c + (255,))
        up(im, f"mouth_{name}_{k}.png")

def plaid(name, base, line, line2, seed=2):
    rnd = random.Random(seed)
    im = Image.new("RGB", (16, 16), base); d = ImageDraw.Draw(im)
    for k in (2, 3, 10, 11): d.line([(k, 0), (k, 15)], fill=line)
    for k in (5, 6, 13): d.line([(0, k), (15, k)], fill=line)
    for k in (2, 3, 10, 11):
        for j in (5, 6, 13): d.point((k, j), fill=line2)
    for _ in range(30):
        x, y = rnd.randrange(16), rnd.randrange(16); c = im.getpixel((x, y)); d.point((x, y), fill=tuple(max(0, v - 14) for v in c))
    up(im, f"plaid_{name}.png")

for i, (k, c) in enumerate(CAST.items()):
    face(k, c["skin"], c["iris"], c["hair"], c["fringe"], c.get("beard"), seed=3 + i, stubble=c.get("stubble")); mouths(k)
plaid("rocky", (210, 36, 30), (150, 20, 18), (95, 10, 10))
plaid("grandpa", (84, 168, 60), (52, 116, 40), (30, 72, 24))
print("cast textures ok (old style)")
