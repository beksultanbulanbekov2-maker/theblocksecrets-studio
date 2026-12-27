"""Cast textures in the OLD TheBlockSecrets (MS15-MS34) style: 8x8 chunky pixel faces (2-px eyes with coloured iris,
hair fringe, nose shade) + separate 8x8 RGBA mouth sheets per expression, plaid shirts."""
from PIL import Image, ImageDraw
import random, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"

def up(im, name): im.resize((256, 256), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, int(v * k)) for v in c)

CAST = {  # skin, iris, hair, fringe heights (16 cols), extras
    "pip":     dict(skin=(242, 200, 160), iris=(45, 110, 225), hair=(110, 66, 34), fringe=[5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5], blush=True),
    "rocky":   dict(skin=(170, 96, 52), iris=(80, 42, 20), hair=(34, 24, 18), fringe=[5, 4, 3, 3, 3, 3, 4, 4, 3, 3, 3, 3, 3, 3, 4, 5]),
    "grandpa": dict(skin=(240, 204, 172), iris=(70, 110, 170), hair=(236, 236, 230), fringe=[3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3], beard=(242, 242, 238)),
    "bolt":    dict(skin=(250, 236, 190), iris=(215, 60, 215), hair=(70, 40, 30), fringe=[5, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 5]),
    "kai":     dict(skin=(226, 170, 120), iris=(40, 160, 70), hair=(235, 120, 30), fringe=[5, 5, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 5, 5], blush=True),
}
WHITE = (252, 252, 250, 255)
EYES = ((3, 4, 5), (10, 11, 12))   # columns of left/right eye; rows 7..9

def face(name, skin, iris, hair, fringe, beard=None, blush=False, seed=1, **kw):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (16, 16), skin + (255,)); d = ImageDraw.Draw(im)
    for _ in range(10): d.point((rnd.randrange(16), rnd.randrange(16)), fill=dk(skin, 0.975) + (255,))
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    for cols in EYES:   # big friendly eye: 3x3 white, 2x2 iris at inner-bottom, dark pupil pixel, tiny lash on top
        inner = cols[2] if cols[0] < 8 else cols[0]
        icol = (cols[1], cols[2]) if cols[0] < 8 else (cols[0], cols[1])
        for x in cols:
            for y in (7, 8, 9): d.point((x, y), fill=WHITE)
        for x in icol:
            for y in (8, 9): d.point((x, y), fill=iris + (255,))
        d.point((inner, 9), fill=dk(iris, 0.45) + (255,))
    d.point((7, 10), fill=dk(skin, 0.88) + (255,)); d.point((8, 10), fill=dk(skin, 0.88) + (255,))   # nose
    if blush:
        for (x, y) in ((2, 11), (13, 11)): d.point((x, y), fill=(240, 130, 120, 255))
    if beard:
        for y in range(11, 16):
            for x in range(16):
                if y >= 13 or x <= 2 or x >= 13: d.point((x, y), fill=beard + (255,))
        for x in range(4, 12): d.point((x, 11), fill=beard + (255,))   # moustache
    up(im, f"face_{name}.png"); up(Image.new("RGB", (16, 16)), f"facee_{name}.png")
    b = Image.new("RGBA", (16, 16)); bd = ImageDraw.Draw(b)
    for cols in EYES:
        for x in cols:
            for y in (7, 8): bd.point((x, y), fill=skin + (255,))
            bd.point((x, 9), fill=dk(skin, 0.55) + (255,))
    up(b, f"blink_{name}.png")

MD, RED, TEETH, TONG = (80, 18, 20), (190, 35, 38), (252, 252, 246), (235, 105, 115)
def R(y, xs, c): return [(x, y, c) for x in xs]
MOUTHS = {   # 16x16 grid, rows 11..14 (friendly, rounded)
    "neutral": R(12, range(6, 10), MD) + [(5, 11, MD), (10, 11, MD)],
    "happy":   [(5, 11, MD), (10, 11, MD)] + R(12, range(5, 11), RED) + R(13, range(6, 10), RED) + R(13, (7, 8), TONG),
    "laugh":   [(4, 11, MD), (11, 11, MD)] + R(11, range(5, 11), TEETH) + R(12, range(5, 11), RED) + R(13, range(6, 10), RED) + R(13, (7, 8), TONG) + R(14, (7, 8), RED),
    "smirk":   R(12, range(6, 10), MD) + [(10, 11, MD)],
    "sad":     R(12, range(6, 10), MD) + [(5, 13, MD), (10, 13, MD)],
    "worried": [(5, 13, MD), (6, 12, MD), (7, 12, MD), (8, 12, MD), (9, 12, MD), (10, 13, MD)],
    "angry":   R(11, range(5, 11), MD) + R(12, range(5, 11), TEETH) + R(13, range(5, 11), MD),
    "shock":   R(11, range(6, 10), MD) + R(14, range(6, 10), MD) + [(6, 12, MD), (6, 13, MD), (9, 12, MD), (9, 13, MD)] + R(12, (7, 8), RED) + R(13, (7, 8), RED),
    "focus":   R(12, (7, 8), MD),
    "talk":    R(12, range(6, 10), RED) + R(13, (7, 8), RED),
}
def mouths(name, beard=None):
    for k, px in MOUTHS.items():
        im = Image.new("RGBA", (16, 16)); d = ImageDraw.Draw(im)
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
    face(k, c["skin"], c["iris"], c["hair"], c["fringe"], c.get("beard"), c.get("blush", False), seed=3 + i); mouths(k)
plaid("rocky", (210, 36, 30), (150, 20, 18), (95, 10, 10))
plaid("grandpa", (84, 168, 60), (52, 116, 40), (30, 72, 24))
print("cast textures ok (old style)")
