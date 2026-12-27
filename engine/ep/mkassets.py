"""Server-side: generate all pixel textures for the DOOMSDAY episode kit (PIL)."""
from PIL import Image, ImageDraw
import random, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
random.seed(4)

def save(im, em, name):
    im.resize((256, 256), Image.NEAREST).save(A + f"face_{name}.png")
    (em or Image.new("RGB", (16, 16))).resize((256, 256), Image.NEAREST).save(A + f"facee_{name}.png")

def face(name, skin, iris, brow, mouth, lens=None, band=None, beard=None):
    """16x16 face; mouth is a closed line (talking uses a separate 3D mouth)."""
    im = Image.new("RGBA", (16, 16), skin + (255,)); d = ImageDraw.Draw(im)
    for _ in range(25):
        x, y = random.randrange(16), random.randrange(16); d.point((x, y), fill=tuple(max(0, v - 12) for v in skin) + (255,))
    em = Image.new("RGB", (16, 16), (0, 0, 0)); ed = ImageDraw.Draw(em)
    d.rectangle([3, 6, 6, 6], fill=brow + (255,)); d.rectangle([9, 6, 12, 6], fill=brow + (255,))
    d.rectangle([3, 8, 6, 9], fill=(245, 245, 240, 255)); d.rectangle([9, 8, 12, 9], fill=(245, 245, 240, 255))
    d.rectangle([5, 8, 6, 9], fill=iris + (255,)); d.rectangle([9, 8, 10, 9], fill=iris + (255,))
    d.point([(6, 8), (10, 8)], fill=(255, 255, 255, 255))
    d.rectangle([5, 12, 10, 12], fill=mouth + (255,))
    if beard: d.rectangle([3, 11, 12, 15], fill=beard + (255,)); d.rectangle([5, 12, 10, 12], fill=mouth + (255,))
    if band:
        d.rectangle([0, 6, 15, 10], fill=band + (255,))
    if lens:
        for (x0, x1) in ((3, 6), (9, 12)):
            d.rectangle([x0, 8, x1, 9], fill=lens + (255,)); ed.rectangle([x0, 8, x1, 9], fill=lens)
    save(im, em, name)

def mask(name, col, crack_col, broken=False):
    im = Image.new("RGBA", (16, 16), col + (255,)); d = ImageDraw.Draw(im)
    for _ in range(30):
        x, y = random.randrange(16), random.randrange(16); d.point((x, y), fill=tuple(min(255, v + 12) for v in col) + (255,))
    em = Image.new("RGB", (16, 16), (0, 0, 0)); ed = ImageDraw.Draw(em)
    cracks = [(8, 1), (8, 2), (7, 3), (7, 4), (2, 12), (3, 13), (12, 12), (13, 13), (10, 3), (11, 4)]
    if broken: cracks += [(8, 5), (9, 6), (8, 10), (7, 11), (8, 12), (9, 13), (8, 14), (8, 15), (4, 3), (5, 4), (12, 9), (13, 10)]
    brows = [(2, 5), (3, 6), (4, 6), (5, 7), (6, 7), (13, 5), (12, 6), (11, 6), (10, 7), (9, 7)]
    for (x, y) in cracks + brows: d.point((x, y), fill=crack_col + (255,)); ed.point((x, y), fill=crack_col)
    for (x0, y0, x1, y1) in [(3, 8, 6, 9), (9, 8, 12, 9)]: d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
    im.resize((256, 256), Image.NEAREST).save(A + f"mask_{name}.png"); em.resize((256, 256), Image.NEAREST).save(A + f"maske_{name}.png")

face("grim", (196, 160, 128), (40, 160, 70), (40, 30, 25), (120, 70, 60))
face("vinn", (215, 30, 35), (255, 255, 255), (215, 30, 35), (150, 15, 20), lens=(255, 250, 225), band=(255, 200, 60))
face("oldvinn", (150, 30, 32), (255, 255, 255), (150, 30, 32), (100, 15, 20), lens=(255, 230, 170), band=(190, 160, 80))
face("blaze", (226, 170, 128), (130, 45, 10), (200, 90, 20), (150, 60, 45))
face("frost", (205, 165, 125), (40, 140, 220), (90, 60, 50), (150, 95, 85))
face("zephyr", (150, 105, 75), (90, 50, 120), (40, 30, 30), (90, 50, 40))
face("kid", (235, 190, 150), (70, 110, 50), (120, 80, 40), (170, 90, 80))
for i, (sk, ir, br) in enumerate([((225, 180, 140), (60, 90, 150), (80, 50, 30)), ((170, 120, 85), (60, 40, 30), (30, 20, 15)),
                                  ((120, 80, 55), (40, 30, 20), (20, 15, 10)), ((240, 200, 170), (70, 130, 70), (190, 150, 80))]):
    face(f"cit{i}", sk, ir, br, tuple(int(v * 0.7) for v in sk))
mask("grim", (14, 15, 15), (60, 230, 100))
mask("grimbroken", (14, 15, 15), (60, 230, 100), broken=True)

# wall plan in the lab: two planets with a red line between them
im = Image.new("RGB", (64, 40), (38, 34, 30)); d = ImageDraw.Draw(im)
d.rectangle([1, 1, 62, 38], outline=(70, 60, 50))
d.ellipse([6, 10, 24, 28], fill=(60, 150, 80)); d.ellipse([40, 10, 58, 28], fill=(70, 90, 190))
d.line([25, 19, 39, 19], fill=(230, 40, 30), width=2); d.line([30, 15, 34, 23], fill=(230, 40, 30)); d.line([34, 15, 30, 23], fill=(230, 40, 30))
for i in range(6): d.line([5 + i * 9, 32, 10 + i * 9, 32], fill=(150, 140, 120))
im.resize((640, 400), Image.NEAREST).save(A + "plan.png")
print("assets ok", len(os.listdir(A)))
