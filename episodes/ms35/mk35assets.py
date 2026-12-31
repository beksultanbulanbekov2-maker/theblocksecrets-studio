"""MS35 extra pixel assets (own pixel art, no game files): extra 16x16 blocks + decals + posters/photos.
usage: python3 mk35assets.py   -> ms35/assets/blk35/*.png"""
import os, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "blk35"); os.makedirs(OUT, exist_ok=True)
FONT = None
for f in ("/tmp/claude-0/s/085304137031/scratchpad/shb/assets/LuckiestGuy.ttf", os.path.join(HERE, "assets", "LuckiestGuy.ttf")):
    if os.path.exists(f): FONT = f; break


def save(im, name): im.save(os.path.join(OUT, name + ".png"))
def new(w=16, h=16, c=(0, 0, 0, 0)): return Image.new("RGBA", (w, h), c)


def noise(name, pal, w=None, seed=0):
    r = random.Random(seed); im = new()
    for x in range(16):
        for y in range(16): im.putpixel((x, y), r.choices(pal, weights=w)[0])
    save(im, name); return im


# ---------------------------------------------------------------- blocks
def amber_crystal():
    r = random.Random(5); im = new()
    pal = [(255, 170, 60, 255), (240, 130, 30, 255), (200, 90, 20, 255), (255, 210, 120, 255)]
    for x in range(16):
        for y in range(16): im.putpixel((x, y), r.choices(pal, weights=[4, 4, 2, 1])[0])
    for k in range(5):                          # diagonal facets
        x0, y0 = r.randint(0, 12), r.randint(0, 12)
        for i in range(r.randint(2, 4)):
            if x0 + i < 16 and y0 + i < 16: im.putpixel((x0 + i, y0 + i), (255, 236, 180, 255))
    save(im, "amber_crystal")


def amber_shard():
    im = new(); d = ImageDraw.Draw(im)
    for (x, h, c) in ((3, 9, (240, 140, 40)), (6, 13, (255, 180, 70)), (9, 7, (220, 110, 30)), (11, 11, (255, 200, 110))):
        d.rectangle([x, 16 - h, x + 1, 15], fill=c + (255,)); d.point((x, 16 - h), fill=(255, 240, 200, 255))
    save(im, "amber_shard")


def bookshelf():
    r = random.Random(3); im = new(c=(162, 130, 78, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 1], fill=(120, 92, 52, 255)); d.rectangle([0, 7, 15, 8], fill=(120, 92, 52, 255)); d.rectangle([0, 14, 15, 15], fill=(120, 92, 52, 255))
    cols = [(120, 40, 40), (50, 70, 120), (60, 110, 60), (150, 120, 60), (90, 50, 100)]
    for row in (2, 9):
        x = 1
        while x < 15:
            w = r.choice((1, 2)); c = r.choice(cols); hgt = r.choice((4, 5))
            d.rectangle([x, row + 5 - hgt, min(14, x + w - 1), row + 4], fill=c + (255,)); x += w + (1 if r.random() < 0.2 else 0)
    save(im, "bookshelf")


def furnace():
    r = random.Random(8); im = new()
    for x in range(16):
        for y in range(16):
            v = r.choice((110, 118, 126, 100)); im.putpixel((x, y), (v, v, v, 255))
    d = ImageDraw.Draw(im); d.rectangle([3, 8, 12, 13], fill=(24, 22, 20, 255)); d.rectangle([4, 11, 11, 13], fill=(255, 140, 40, 255))
    d.rectangle([5, 12, 10, 13], fill=(255, 210, 90, 255)); d.rectangle([3, 2, 12, 3], fill=(70, 70, 70, 255))
    save(im, "furnace")


def rail():
    """flat floor decal: 2 sleepers-per-block + 2 iron rails (alpha elsewhere)"""
    im = new(); d = ImageDraw.Draw(im)
    for y in (1, 5, 9, 13): d.rectangle([1, y, 14, y + 1], fill=(92, 66, 40, 255))
    for x in (3, 12): d.rectangle([x, 0, x, 15], fill=(150, 150, 156, 255))
    for x in (4, 11): d.rectangle([x, 0, x, 15], fill=(96, 96, 104, 255))
    save(im, "rail")


def leafcover():
    r = random.Random(4); im = new()
    pal = [(96, 78, 40, 255), (120, 96, 50, 255), (70, 88, 40, 255), (140, 110, 60, 255), (60, 50, 30, 255)]
    for x in range(16):
        for y in range(16): im.putpixel((x, y), r.choice(pal))
    save(im, "leafcover")


def mud():
    noise("mud", [(62, 46, 32, 255), (54, 40, 28, 255), (72, 54, 36, 255), (46, 34, 24, 255)], seed=9)


def wool(name, base, seed):
    r = random.Random(seed); im = new()
    for x in range(16):
        for y in range(16):
            k = r.choice((0.92, 1.0, 1.0, 0.85)); im.putpixel((x, y), tuple(int(c * k) for c in base) + (255,))
    save(im, name)


# ---------------------------------------------------------------- decals (alpha)
def scratch_mark():
    """carved mark: two eyes + a lantern with an X (light scratches on bark)"""
    im = new(32, 32); d = ImageDraw.Draw(im); c = (226, 214, 190, 255)
    for x0 in (8, 19): d.rectangle([x0, 4, x0 + 4, 7], outline=c); d.point((x0 + 2, 5), fill=c)
    d.rectangle([12, 13, 19, 24], outline=c); d.line([15, 10, 16, 10], fill=c); d.line([14, 11, 17, 12], fill=c)
    d.line([7, 11, 25, 28], fill=(210, 60, 50, 255), width=2); d.line([25, 11, 7, 28], fill=(210, 60, 50, 255), width=2)
    save(im, "mark_scratch")


def arrow_mark():
    im = new(32, 32); d = ImageDraw.Draw(im); c = (226, 214, 190, 255)
    d.rectangle([4, 14, 22, 17], fill=c); d.polygon([(21, 8), (29, 15), (21, 23)], fill=c)
    for x0 in (6, 13): d.rectangle([x0, 3, x0 + 3, 5], outline=c)
    save(im, "mark_arrow")


def footprints():
    im = new(32, 32); d = ImageDraw.Draw(im); c = (30, 22, 16, 220)
    for (x, y) in ((9, 2), (19, 9), (9, 16), (19, 23)): d.rectangle([x, y, x + 4, y + 6], fill=c)
    save(im, "footprints")


def burn_ring():
    im = new(32, 32); d = ImageDraw.Draw(im)
    d.ellipse([3, 3, 28, 28], outline=(20, 18, 16, 235), width=4); d.ellipse([8, 8, 23, 23], outline=(60, 50, 40, 160), width=1)
    save(im, "burn_ring")


# ---------------------------------------------------------------- paper / posters / photos
def _font(sz): return ImageFont.truetype(FONT, sz) if FONT else ImageFont.load_default()


def paper(w, h, base=(226, 214, 184), seed=1, faded=0.0):
    r = random.Random(seed); im = new(w, h)
    for x in range(w):
        for y in range(h):
            k = r.choice((1.0, 0.97, 0.94, 1.0)); c = tuple(int(min(255, v * k * (1 - faded) + 200 * faded)) for v in base)
            im.putpixel((x, y), c + (255,))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=tuple(int(v * 0.75) for v in base) + (255,))
    return im, d


def face(d, x0, y0, s, skin, hair, shirt, eyes=(60, 120, 200)):
    """tiny blocky portrait (head + shoulders), own pixel art"""
    d.rectangle([x0 - s, y0 + 8 * s, x0 + 9 * s, y0 + 13 * s], fill=shirt)
    d.rectangle([x0, y0, x0 + 8 * s - 1, y0 + 8 * s - 1], fill=skin)
    d.rectangle([x0, y0, x0 + 8 * s - 1, y0 + 2 * s - 1], fill=hair)
    for ex in (1, 5): d.rectangle([x0 + ex * s, y0 + 4 * s, x0 + (ex + 2) * s - 1, y0 + 5 * s - 1], fill=(250, 250, 250)); d.rectangle([x0 + (ex + 1) * s, y0 + 4 * s, x0 + (ex + 2) * s - 1, y0 + 5 * s - 1], fill=eyes)
    d.rectangle([x0 + 3 * s, y0 + 6 * s, x0 + 5 * s - 1, y0 + 7 * s - 1], fill=tuple(int(v * 0.7) for v in skin))


def poster(name, who, title="MISSING", faded=0.0, seed=1, gold=False):
    W, H = 48, 64; im, d = paper(W, H, seed=seed, faded=faded)
    f = _font(11); tw = d.textlength(title, font=f); col = (170, 30, 25) if not gold else (60, 40, 20)
    d.text(((W - tw) / 2, 2), title, font=f, fill=col + (255,))
    if who == "mo": face(d, 16, 18, 2, (214, 160, 120), (240, 200, 40), (240, 200, 40), (60, 40, 20))
    elif who == "kai": face(d, 16, 18, 2, (200, 150, 110), (60, 40, 25), (240, 210, 60), (40, 40, 40))
    elif who == "brother": face(d, 16, 18, 2, (192, 138, 98), (58, 38, 22), (30, 160, 170), (60, 90, 200))
    elif who == "herobrine":
        d.rectangle([14, 16, 33, 41], fill=(36, 36, 44)); d.rectangle([18, 24, 21, 25], fill=(255, 255, 255)); d.rectangle([26, 24, 29, 25], fill=(255, 255, 255))
        d.rectangle([18, 44, 29, 51], fill=(230, 180, 30)); d.text((19, 44), "$", font=_font(8), fill=(120, 80, 10))
    for k in range(3): d.line([8, 50 + k * 4, 40 - k * 5, 50 + k * 4], fill=(110, 100, 90, 255))
    if faded:                                                          # faded / torn corner
        d.polygon([(W - 1, H - 1), (W - 9, H - 1), (W - 1, H - 10)], fill=(0, 0, 0, 0))
    save(im, name)


def photo_brothers():
    W, H = 48, 36; im, d = paper(W, H, base=(240, 236, 226), seed=7)
    d.rectangle([3, 3, W - 4, H - 4], fill=(120, 140, 110))                 # outdoor photo background
    d.rectangle([3, 22, W - 4, H - 4], fill=(80, 110, 60))
    face(d, 8, 6, 2, (192, 138, 98), (58, 38, 22), (30, 160, 170))           # older brother (taller)
    face(d, 28, 10, 2, (192, 138, 98), (58, 38, 22), (30, 160, 170))         # Steve (younger)
    for (x, y) in ((15, 25), (35, 29)): d.rectangle([x, y, x + 2, y + 2], fill=(190, 190, 196)); d.point((x + 1, y + 1), fill=(200, 40, 40))   # matching compasses
    save(im, "photo_brothers")


def drawing_amber(seed=3):
    W, H = 32, 32; im, d = paper(W, H, base=(236, 232, 220), seed=seed)
    r = random.Random(seed)
    for k in range(4): x = r.randint(2, 28); d.rectangle([x, 8, x + 1, 30], fill=(40, 70, 40))
    d.rectangle([13, 10, 18, 16], fill=(255, 150, 30)); d.line([15, 4, 15, 10], fill=(40, 40, 40))
    for k in range(5): d.point((r.randint(10, 21), r.randint(8, 18)), fill=(255, 200, 80))
    save(im, "drawing_amber%d" % seed)


def sign_net():
    W, H = 32, 24; im, d = paper(W, H, base=(150, 118, 72), seed=5)
    for x in range(4, 29, 4): d.line([x, 3, x, 20], fill=(60, 44, 26))
    for y in range(3, 21, 4): d.line([4, y, 28, y], fill=(60, 44, 26))
    d.rectangle([10, 9, 13, 11], fill=(255, 255, 255)); d.rectangle([19, 9, 22, 11], fill=(255, 255, 255))
    save(im, "sign_net")


def book_page():
    W, H = 48, 32; im, d = paper(W, H, base=(220, 200, 160), seed=9)
    for x in (4, 9, 38, 43): d.rectangle([x, 6, x + 2, 28], fill=(50, 60, 45))
    d.rectangle([20, 6, 27, 28], fill=(30, 30, 36)); d.rectangle([21, 9, 22, 10], fill=(255, 255, 255)); d.rectangle([25, 9, 26, 10], fill=(255, 255, 255))
    for x in (31, 34): d.rectangle([x, 22, x + 1, 27], fill=(200, 170, 60))
    save(im, "book_page")


def compass_face():
    """compass dial 16x16: iron rim, cream face, red/white needle drawn separately (needle is its own object)"""
    im = new(); d = ImageDraw.Draw(im)
    d.rectangle([2, 0, 13, 15], fill=(120, 122, 130, 255)); d.rectangle([0, 2, 15, 13], fill=(120, 122, 130, 255))
    d.rectangle([1, 1, 14, 14], fill=(120, 122, 130, 255))
    d.rectangle([3, 1, 12, 14], fill=(170, 172, 180, 255)); d.rectangle([1, 3, 14, 12], fill=(170, 172, 180, 255))
    d.rectangle([3, 3, 12, 12], fill=(232, 222, 196, 255)); d.rectangle([4, 2, 11, 13], fill=(232, 222, 196, 255)); d.rectangle([2, 4, 13, 11], fill=(232, 222, 196, 255))
    for (x, y) in ((7, 3), (8, 3), (7, 12), (8, 12), (3, 7), (3, 8), (12, 7), (12, 8)): d.point((x, y), fill=(70, 66, 60, 255))
    save(im, "compass_face")


def compass_lid():
    im = new(); d = ImageDraw.Draw(im)
    d.rectangle([2, 0, 13, 15], fill=(150, 152, 160, 255)); d.rectangle([0, 2, 15, 13], fill=(150, 152, 160, 255)); d.rectangle([1, 1, 14, 14], fill=(150, 152, 160, 255))
    d.rectangle([3, 3, 12, 12], fill=(225, 215, 190, 255))
    for (x0, h) in ((4, 6), (9, 5)):                                       # tiny drawing: two brothers
        d.rectangle([x0, 12 - h, x0 + 2, 12 - h + 1], fill=(120, 80, 40, 255)); d.rectangle([x0, 12 - h + 2, x0 + 2, 11], fill=(30, 150, 160, 255))
    save(im, "compass_lid")


def hb_eyes_drawing():
    W, H = 32, 32; im, d = paper(W, H, base=(236, 232, 220), seed=11)
    d.rectangle([7, 9, 12, 12], fill=(30, 30, 36)); d.rectangle([19, 9, 24, 12], fill=(30, 30, 36))
    d.polygon([(16, 27), (8, 19), (10, 16), (16, 20), (22, 16), (24, 19)], fill=(220, 40, 60))
    save(im, "drawing_eyes_heart")


if __name__ == "__main__":
    amber_crystal(); amber_shard(); bookshelf(); furnace(); rail(); leafcover(); mud()
    wool("wool_red", (170, 44, 40), 1); wool("wool_yellow", (230, 190, 50), 2); wool("wool_grey", (110, 110, 116), 3)
    scratch_mark(); arrow_mark(); footprints(); burn_ring()
    poster("poster_mo", "mo", seed=1); poster("poster_kai", "kai", seed=2); poster("poster_brother", "brother", faded=0.35, seed=3)
    poster("poster_reward", "herobrine", title="REWARD", seed=4, gold=True)
    photo_brothers(); drawing_amber(3); drawing_amber(4); drawing_amber(5); sign_net(); book_page(); compass_face(); compass_lid(); hb_eyes_drawing()
    fs = sorted(f for f in os.listdir(OUT) if f.endswith(".png"))
    sheet = Image.new("RGBA", (len(fs) * 100, 110), (60, 70, 90, 255)); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        t = Image.open(os.path.join(OUT, f)).convert("RGBA"); s = 90 / max(t.size); t = t.resize((max(1, int(t.width * s)), max(1, int(t.height * s))), Image.NEAREST)
        sheet.paste(t, (i * 100 + 5, 5), t); d.text((i * 100 + 3, 98), f[:-4][:15], fill=(255, 255, 255))
    sheet.save(os.path.join(HERE, "_assets35.png")); print(len(fs), "assets")
