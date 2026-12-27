"""Cast textures in the OLD TheBlockSecrets (MS15-MS34) style: 8x8 chunky pixel faces (2-px eyes with coloured iris,
hair fringe, nose shade) + separate 8x8 RGBA mouth sheets per expression, plaid shirts."""
from PIL import Image, ImageDraw
import random, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"

def up(im, name): im.resize((256, 256), Image.NEAREST).save(A + name)
def dk(c, k): return tuple(max(0, int(v * k)) for v in c)

CAST = {  # Minecraft player-skin style 8x8 faces (own original characters)
    "pip":     dict(skin=(238, 190, 150), iris=(50, 110, 220), hair=(110, 66, 34), fringe=[2, 1, 1, 1, 1, 1, 1, 2]),
    "rocky":   dict(skin=(165, 98, 58), iris=(70, 40, 22), hair=(34, 24, 18), fringe=[2, 1, 1, 1, 1, 1, 1, 2]),
    "grandpa": dict(skin=(226, 170, 128), iris=(70, 110, 170), hair=(232, 232, 226), fringe=[1, 0, 0, 0, 0, 0, 0, 1], beard=(240, 240, 236)),
    "bolt":    dict(skin=(246, 226, 186), iris=(190, 60, 200), hair=(60, 36, 26), fringe=[2, 1, 1, 1, 1, 1, 1, 2]),
    "kai":     dict(skin=(226, 172, 124), iris=(40, 150, 70), hair=(230, 115, 30), fringe=[2, 2, 1, 1, 1, 1, 2, 2]),
}
WHITE = (250, 250, 248, 255)
def face(name, skin, iris, hair, fringe, beard=None, seed=1, **kw):
    im = Image.new("RGBA", (8, 8), skin + (255,)); d = ImageDraw.Draw(im)
    for x, h in enumerate(fringe):
        for y in range(h): d.point((x, y), fill=hair + (255,))
    d.point((0, 2), fill=hair + (255,)); d.point((7, 2), fill=hair + (255,))   # sideburns
    d.point((1, 4), fill=WHITE); d.point((2, 4), fill=iris + (255,)); d.point((5, 4), fill=iris + (255,)); d.point((6, 4), fill=WHITE)
    d.point((3, 5), fill=dk(skin, 0.85) + (255,)); d.point((4, 5), fill=dk(skin, 0.85) + (255,))   # nose
    if beard:
        for (x, y) in [(0, 5), (7, 5), (0, 6), (1, 6), (6, 6), (7, 6)] + [(x, 7) for x in range(8)]: d.point((x, y), fill=beard + (255,))
    up(im, f"face_{name}.png"); up(Image.new("RGB", (8, 8)), f"facee_{name}.png")
    b = Image.new("RGBA", (8, 8)); bd = ImageDraw.Draw(b)
    for x in (1, 2, 5, 6): bd.point((x, 4), fill=dk(skin, 0.7) + (255,))
    up(b, f"blink_{name}.png")

MD, RED, TEETH = (95, 30, 28), (175, 45, 45), (245, 245, 240)
# expression sheet = brow pixels (row 3, hair colour) + mouth pixels (rows 6-7)
BROWS = {"flat": [(1, 3), (2, 3), (5, 3), (6, 3)], "up": [(1, 2), (2, 3), (5, 3), (6, 2)],
         "down": [(1, 3), (2, 3), (5, 3), (6, 3), (2, 4), (5, 4)], "none": []}
MOUTHS = {
    "neutral": ("none",  [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD)]),
    "happy":   ("none",  [(1, 6, MD), (2, 7, MD), (3, 7, MD), (4, 7, MD), (5, 7, MD), (6, 6, MD)]),
    "laugh":   ("none",  [(2, 6, TEETH), (3, 6, TEETH), (4, 6, TEETH), (5, 6, TEETH), (2, 7, RED), (3, 7, RED), (4, 7, RED), (5, 7, RED)]),
    "smirk":   ("none",  [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD), (6, 6, MD), (5, 7, MD)]),
    "sad":     ("up",    [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD), (1, 7, MD), (6, 7, MD)]),
    "worried": ("up",    [(2, 7, MD), (3, 6, MD), (4, 6, MD), (5, 7, MD)]),
    "angry":   ("down",  [(2, 6, MD), (3, 6, MD), (4, 6, MD), (5, 6, MD)]),
    "shock":   ("up",    [(3, 6, MD), (4, 6, MD), (3, 7, MD), (4, 7, MD)]),
    "focus":   ("flat",  [(3, 6, MD), (4, 6, MD)]),
    "talk":    ("none",  [(2, 6, MD), (3, 6, RED), (4, 6, RED), (5, 6, MD), (3, 7, MD), (4, 7, MD)]),
}
def mouths(name, beard=None):
    hair = CAST[name]["hair"] if name != "grandpa" else (200, 200, 195)
    for k, (bw, px) in MOUTHS.items():
        im = Image.new("RGBA", (8, 8)); d = ImageDraw.Draw(im)
        for (x, y) in BROWS[bw]: d.point((x, y), fill=dk(hair, 0.85) + (255,))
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
    face(k, c["skin"], c["iris"], c["hair"], c["fringe"], c.get("beard"), seed=3 + i); mouths(k)
plaid("rocky", (210, 36, 30), (150, 20, 18), (95, 10, 10))
plaid("grandpa", (84, 168, 60), (52, 116, 40), (30, 72, 24))
print("cast textures ok (old style)")
