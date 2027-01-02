"""MS36 extra Ender face 'brave' (hook 003): fearful-determined hero look, NOT angry.
Built offline with PIL from mkskin_ms36's palette/pixel helpers (that file is not modified);
writes assets/skin36/ender_brave.png + _emask.png. At scene time lib36.register_faces() adds the name to
mkskin_ms36.E_EXPRS before the cast so the face plane is created (no PIL needed in Blender)."""
import os
from PIL import Image
import mkskin_ms36 as M

BRAVE = ("brave", "brave", "flat", 0)
WHITE = (255, 255, 255)


def brave_face():
    hi, base, sh, deep = M.EB
    im = Image.new("RGBA", (16, 16), base + (255,)); mk = Image.new("RGB", (16, 16), (0, 0, 0))
    P = lambda x, y, c: im.putpixel((x, y), tuple(c) + (255,))
    for x in range(16): P(x, 0, hi); P(x, 1, hi if x % 4 else base); P(x, 15, sh)
    for y in range(2, 15): P(0, y, sh); P(15, y, sh)
    # brows: level, only the two inner pixels one row lower (gentle resolve, not an angry V)
    for (x, y) in ((1, 5), (2, 5), (3, 5), (4, 5), (5, 6), (6, 6)):
        P(x, y, M.BR); P(15 - x, y, M.BR)
    # eyes: open (3 rows at the outer side, 2 at the inner), hot core, a white wet glint
    eye = []
    def row(y, xs):
        xs = list(xs); n = len(xs)
        for k, x in enumerate(xs): eye.append((x, y, M.EM if k in (0, n - 1) else M.PK))
    row(7, range(1, 5)); row(8, range(1, 7)); row(9, range(1, 7))
    eye += [(3, 8, M.HOT), (4, 8, M.HOT), (3, 9, M.HOT), (4, 9, M.HOT), (2, 8, WHITE)]
    for (x, y, c) in eye:
        g = 255 if c in (M.HOT, WHITE) else (210 if c == M.PK else 150)
        P(x, y, c); mk.putpixel((x, y), (g, g, g))
        if c == WHITE:                                          # glint on the same (upper-left) side of both eyes
            P(15 - x, y, M.PK); P(x + 8, y, WHITE); mk.putpixel((15 - x, y), (210, 210, 210)); mk.putpixel((x + 8, y), (255, 255, 255))
        else:
            P(15 - x, y, c); mk.putpixel((15 - x, y), (g, g, g))
    for (x, y, c) in M._mouth_px("flat"): P(x, y, c)
    return im, mk


if __name__ == "__main__":
    im, mk = brave_face()
    im.resize((256, 256), Image.NEAREST).save(os.path.join(M.OUT, "ender_brave.png"))
    mk.resize((256, 256), Image.NEAREST).save(os.path.join(M.OUT, "ender_brave_emask.png"))
    # preview next to determined / fear
    sheet = Image.new("RGB", (3 * 136, 136), (90, 110, 130))
    for i, e in enumerate(("fear", "determined", "brave")):
        sheet.paste(Image.open(os.path.join(M.OUT, "ender_%s.png" % e)).convert("RGB").resize((128, 128), Image.NEAREST), (i * 136 + 4, 4))
    sheet.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "brave_preview.png"))
    print("ok")
