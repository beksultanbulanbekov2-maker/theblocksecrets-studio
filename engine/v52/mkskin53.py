"""v5.3 CHARACTER SKINS - our own original Minecraft-style player skins for Pip and Rocky (NOT Steve/Alex).
assets/skin53/<kind>_atlas.png : 64x64 skin in the classic player-skin layout (head + hat layer, body, arms, legs) +
                                 extra regions for the cap brim / helmet brim / lamp (rows 32-47, unused by limbs here).
assets/skin53/<kind>_<A|B>_<expr>.png : face sheets (A = 8x8 classic, B = 16x16 grid: 2x2 eyes with iris + highlight),
assets/skin53/<kind>_<A|B>_blink.png  : closed-eye overlay. All crisp pixel art, designed shading (no random noise).
Run: python3 mkskin53.py"""
import os
try:
    from PIL import Image          # only needed to (re)build the skins; Blender (kit) imports this module for the layout tables
except ImportError:
    Image = None

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "skin53")
os.makedirs(OUT, exist_ok=True)
CLEAR = (0, 0, 0, 0)

C = {
    "pip": dict(skin=((255, 218, 180), (248, 200, 158), (222, 170, 128)), hair=((150, 92, 44), (122, 72, 32), (92, 52, 22)),
                cloth=((86, 166, 255), (44, 132, 240), (28, 96, 200)), pants=((76, 96, 200), (48, 66, 172), (32, 44, 128)),
                shoe=((250, 250, 252), (214, 218, 226), (120, 124, 136)), cap=((120, 228, 96), (70, 200, 60), (44, 150, 44)),
                eye=((90, 150, 255), (40, 96, 220)), mouth=(120, 40, 40), tongue=(230, 96, 100), brow=(92, 52, 22)),
    "rocky": dict(skin=((206, 128, 74), (186, 106, 56), (152, 82, 40)), hair=((60, 42, 30), (40, 26, 16), (24, 14, 8)),
                  cloth=((104, 146, 206), (72, 112, 172), (50, 82, 132)), pants=((82, 92, 116), (60, 70, 92), (42, 48, 64)),
                  shoe=((120, 80, 46), (92, 58, 30), (60, 36, 18)), cap=((255, 176, 70), (255, 136, 20), (206, 96, 8)),
                  eye=((120, 76, 44), (70, 40, 20)), mouth=(84, 30, 20), tongue=(220, 90, 90), brow=(28, 16, 10)),
    "grandpa": dict(skin=((250, 218, 190), (238, 200, 168), (210, 168, 136)), hair=((246, 246, 242), (222, 222, 214), (186, 186, 178)),
                    cloth=((104, 178, 80), (74, 146, 56), (50, 108, 38)), pants=((138, 110, 82), (112, 88, 64), (82, 62, 44)),
                    shoe=((96, 66, 40), (74, 50, 30), (50, 32, 18)), cap=None,
                    eye=((110, 150, 90), (60, 96, 50)), mouth=(120, 50, 44), tongue=(220, 100, 100), brow=(206, 206, 198)),
    "kai": dict(skin=((236, 184, 138), (224, 168, 118), (192, 136, 90)), hair=((255, 164, 70), (236, 122, 30), (190, 88, 18)),
                cloth=((255, 226, 96), (250, 198, 40), (206, 154, 18)), pants=((158, 102, 56), (130, 80, 42), (98, 58, 28)),
                shoe=((96, 66, 44), (72, 48, 30), (48, 30, 18)), cap=None,
                eye=((80, 170, 120), (40, 120, 80)), mouth=(120, 40, 36), tongue=(230, 96, 100), brow=(190, 88, 18)),
    # STEVE (our own pixel art in the classic scheme) and his brother HEROBRINE (same family look: paler/greyer skin,
    # darker shirt, solid glowing white eyes). Own fringe/face layouts, own shading, darker collar + sleeve hems.
    "steve": dict(skin=((210, 156, 116), (192, 138, 98), (158, 108, 74)), hair=((76, 50, 30), (58, 38, 22), (38, 24, 13)),
                  cloth=((52, 198, 204), (28, 168, 176), (14, 124, 132)), pants=((72, 68, 180), (52, 48, 150), (36, 33, 112)),
                  shoe=((84, 84, 90), (62, 62, 68), (42, 42, 46)), cap=None,
                  eye=((128, 116, 236), (84, 70, 204)), mouth=(112, 62, 44), tongue=(210, 96, 96), brow=(46, 30, 17)),
    "herobrine": dict(skin=((182, 146, 124), (164, 128, 106), (132, 100, 82)), hair=((64, 44, 28), (48, 32, 19), (32, 21, 12)),
                      cloth=((22, 136, 142), (12, 110, 116), (6, 80, 86)), pants=((60, 56, 150), (42, 39, 122), (28, 26, 90)),
                      shoe=((70, 70, 74), (52, 52, 56), (36, 36, 40)), cap=None,
                      eye=((255, 255, 255), (255, 255, 255)), mouth=(96, 64, 50), tongue=(96, 64, 50), brow=(40, 26, 15)),
}
YEL = ((255, 236, 110), (255, 212, 30), (214, 168, 10))


class Atlas:
    def __init__(self): self.im = Image.new("RGBA", (64, 64), CLEAR)
    def p(self, x, y, c):
        if c is not None: self.im.putpixel((x, y), tuple(c) + ((255,) if len(c) == 3 else ()))
    def rect(self, x, y, w, h, fn):
        for j in range(h):
            for i in range(w): self.p(x + i, y + j, fn(i, j, w, h))


def shade3(t, i, j, w, h):
    """designed shading: top-left edge highlight, bottom/right edge shadow, base inside"""
    hi, base, sh = t
    if j == h - 1 or i == w - 1: return sh
    if j == 0 or i == 0: return hi
    return base


# ------------------------------------------------------------------ body parts (classic 64x64 layout)
PARTS = {  # part: (x, y, w, d, h) -> top at (x+d, y), front at (x+d, y+d)
    "head": (0, 0, 8, 8, 8), "hat": (32, 0, 8, 8, 8), "body": (16, 16, 8, 4, 12),
    "armR": (40, 16, 4, 4, 12), "armL": (32, 48, 4, 4, 12), "legR": (0, 16, 4, 4, 12), "legL": (16, 48, 4, 4, 12),
}


def faces_of(part):
    x, y, w, d, h = PARTS[part]
    return {"top": (x + d, y, w, d), "bottom": (x + d + w, y, w, d), "right": (x, y + d, d, h), "front": (x + d, y + d, w, h),
            "left": (x + d + w, y + d, d, h), "back": (x + d + w + d, y + d, w, h)}


def paint_limb(A, part, k, arm):
    c = C[k]; F = faces_of(part)
    for side in ("right", "front", "left", "back"):
        fx, fy, fw, fh = F[side]
        for j in range(fh):
            for i in range(fw):
                edge_sh = (i == fw - 1 and side in ("front", "left")) or (i == 0 and side in ("back", "right"))
                if arm and k in ("herobrine", "steve"):                          # short sleeves
                    if j <= 3: col = c["cloth"][0] if j == 0 else (c["cloth"][2] if edge_sh else c["cloth"][1])
                    elif j == 4: col = c["cloth"][2]                                     # sleeve hem (darker)
                    else: col = c["skin"][2] if (edge_sh or j == 11) else (c["skin"][0] if j == 5 and side == "front" else c["skin"][1])
                elif arm:
                    if j >= 10: t = c["skin"]                                  # hand
                    elif j == 9: t = YEL if k == "rocky" else c["cloth"]          # cuff / reflective stripe
                    else: t = c["cloth"]
                    col = t[2] if (j == 9 and k != "rocky") else (t[0] if j == 0 else t[1])
                    if j == 11: col = t[2]
                    if k == "rocky" and j == 9: col = YEL[1] if i % 3 else YEL[0]
                    if j < 9 and edge_sh: col = t[2]
                else:
                    if j >= 10:                                                 # shoes / boots
                        col = c["shoe"][1] if j == 10 else (c["shoe"][2] if k == "rocky" else (c["shoe"][0] if i % 2 else c["shoe"][1]))
                        if k != "rocky" and j == 11: col = c["shoe"][2]
                    else:
                        col = c["pants"][1]
                        if edge_sh: col = c["pants"][2]
                        if j == 0: col = c["pants"][2]                            # waist shadow
                        if side == "front" and j in (5, 6) and i in (1, 2): col = c["pants"][0]   # knee highlight
                        if k == "rocky" and side == "front" and j in (5, 6) and i in (1, 2): col = (36, 40, 52)  # knee pad
                        if j == 9: col = c["pants"][2]                            # cuff
                A.p(fx + i, fy + j, col)
    tx, ty, tw, td = F["top"]; A.rect(tx, ty, tw, td, lambda i, j, w, h: (c["cloth"] if arm else c["pants"])[1])
    bx, by, bw, bd = F["bottom"]; A.rect(bx, by, bw, bd, lambda i, j, w, h: (c["skin"][2] if arm else c["shoe"][2]))


def paint_body(A, k):
    c = C[k]; F = faces_of("body")
    for side in ("right", "front", "left", "back"):
        fx, fy, fw, fh = F[side]
        for j in range(fh):
            for i in range(fw):
                col = c["cloth"][1]
                if j == 0: col = c["cloth"][0]
                if (side in ("right", "left")) and i in (0, fw - 1): col = c["cloth"][2]
                if k == "pip":
                    if side == "front":
                        if j == 0 and i in (2, 3, 4, 5): col = c["cloth"][2]                  # hood collar
                        if i in (2, 5) and 1 <= j <= 4: col = (250, 250, 252) if j < 4 else (214, 218, 226)   # strings
                        if 7 <= j <= 9 and 1 <= i <= 6:                                       # kangaroo pocket
                            col = c["cloth"][2] if (j == 7 or i in (1, 6)) else c["cloth"][1]
                            if j == 7 and i in (1, 6): col = c["cloth"][1]
                    if side == "back" and j <= 2 and 1 <= i <= 6: col = c["cloth"][2] if j == 2 else c["cloth"][0]   # hood
                    if j == 11: col = c["cloth"][2]                                           # hem
                elif k == "grandpa":
                    if side == "front" and j <= 1 and i in (3, 4): col = c["cloth"][2]        # v-neck
                    if side == "front" and i in (3, 4) and 2 <= j <= 9 and j % 3 == 2: col = (236, 226, 200)   # buttons
                    if j == 11: col = c["cloth"][2]
                elif k in ("herobrine", "steve"):
                    if j == 0: col = c["cloth"][2] if (side == "front" and 2 <= i <= 5) else c["cloth"][0]   # darker round collar
                    if side == "front" and j == 1 and i in (3, 4): col = c["cloth"][2]                   # collar dip
                    if side == "front" and j in (5, 6) and i in (1, 6): col = c["cloth"][2]              # fold shadow
                    if j == 11: col = c["cloth"][2]                                                       # hem
                elif k == "kai":
                    if side in ("front", "back") and i in (1, 6) and j <= 7: col = c["pants"][1]   # overall straps
                    if j >= 7: col = c["pants"][1] if not (j == 7 and side == "front" and 2 <= i <= 5) else c["pants"][2]
                    if j == 11: col = c["pants"][2]
                else:
                    if j in (4, 5): col = YEL[1] if (i + j) % 4 else YEL[0]                   # reflective stripe
                    if side == "front" and i in (3, 4) and j not in (4, 5): col = c["cloth"][2]  # zip line
                    if side == "front" and i == 4 and j == 1: col = (200, 200, 210)           # zip pull
                    if side == "front" and j in (7, 8) and i in (1, 6): col = c["cloth"][2]   # pocket flaps
                    if j == 0 and side == "front" and i in (2, 5): col = c["cloth"][2]        # collar
                    if j == 11: col = (44, 40, 36) if not (side == "front" and i in (3, 4)) else (220, 190, 60)   # belt + buckle
                A.p(fx + i, fy + j, col)
    tx, ty, tw, td = F["top"]; A.rect(tx, ty, tw, td, lambda i, j, w, h: c["cloth"][0])
    bx, by, bw, bd = F["bottom"]; A.rect(bx, by, bw, bd, lambda i, j, w, h: c["pants"][2])


def paint_head(A, k):
    c = C[k]; F = faces_of("head"); hr, sk = c["hair"], c["skin"]
    for side in ("right", "left", "back", "front"):
        fx, fy, fw, fh = F[side]
        for j in range(fh):
            for i in range(fw):
                col = sk[1]
                if side == "back": col = hr[1] if j <= 5 else (hr[2] if j == 6 else sk[2])
                elif side in ("right", "left"):
                    back_i = 0 if side == "right" else fw - 1                    # column next to the back face
                    b2 = 1 if side == "right" else fw - 2
                    if j <= 1: col = hr[1] if j == 1 else hr[0]
                    elif (i == back_i and j <= 6) or (i == b2 and j <= 4): col = hr[1]
                    elif j == 4 and i == fw // 2: col = sk[2]                     # ear
                    elif j == 7: col = sk[2]
                elif side == "front":
                    col = hr[1] if j <= 1 else sk[1]
                A.p(fx + i, fy + j, col)
    tx, ty, tw, td = F["top"]
    A.rect(tx, ty, tw, td, lambda i, j, w, h: hr[0] if (i + 2 * j) % 5 == 0 else hr[1])
    bx, by, bw, bd = F["bottom"]; A.rect(bx, by, bw, bd, lambda i, j, w, h: sk[2])


def paint_hat(A, k):
    """hat layer: Pip = green cap crown (rows 0-3 of the sides), Rocky = orange miner helmet (rows 0-4) + lamp housing"""
    c = C[k]; F = faces_of("hat"); cp = c["cap"]
    rows = 3 if k == "pip" else 4
    for side in ("right", "front", "left", "back"):
        fx, fy, fw, fh = F[side]
        for j in range(rows):
            for i in range(fw):
                col = cp[1]
                if j == 0: col = cp[0]
                if j == rows - 1: col = cp[2]
                if k == "pip" and side == "front" and j == 1 and i in (3, 4): col = (250, 250, 252)   # little logo
                if k == "rocky" and j == rows - 2 and i % 3 == 1: col = cp[0]                       # rivets
                A.p(fx + i, fy + j, col)
    tx, ty, tw, td = F["top"]
    A.rect(tx, ty, tw, td, lambda i, j, w, h: cp[0] if (i in (0,) or j in (0,)) else (cp[2] if (i == w - 1 or j == h - 1) else
                                                                                       (cp[0] if (k == "rocky" and i in (3, 4)) else cp[1])))
    # extra regions (rows 32-47): brim (0,32) 16x8, lamp (16,32) 8x8
    A.rect(0, 32, 16, 8, lambda i, j, w, h: cp[2] if j >= 6 else (cp[0] if j == 0 else cp[1]))
    A.rect(16, 32, 8, 8, lambda i, j, w, h: (70, 70, 76) if (i in (0, 7) or j in (0, 7)) else ((255, 255, 230) if 2 <= i <= 5 and 2 <= j <= 5 else (255, 230, 120)))


def atlas(k):
    A = Atlas(); paint_head(A, k); paint_body(A, k)
    if C[k]["cap"]: paint_hat(A, k)
    paint_limb(A, "armR", k, True); paint_limb(A, "armL", k, True); paint_limb(A, "legR", k, False); paint_limb(A, "legL", k, False)
    A.im.save(os.path.join(OUT, f"{k}_atlas.png")); return A.im


# ------------------------------------------------------------------ faces
EXPRS = ["neutral", "smile", "happy", "grin", "excited", "laugh", "laugh2", "talk", "oh", "shock", "surprised", "worried",
         "scared", "eek", "sad", "angry", "focus", "smirk", "sleepy", "phew", "relief"]


def face_hb(n):
    """Herobrine face (n = 8 classic / 16 split grid): own side-parted fringe, straight heavy brows, SOLID WHITE eyes
    (no pupils, 2x1 MC px each), nose + mouth shadow. Same face for every expression (he never emotes)."""
    c = C["herobrine"]; sk, hr = c["skin"], c["hair"]; q = n // 8
    im = Image.new("RGBA", (n, n), sk[1] + (255,))
    def BIG(x, y, col):
        for dx in range(q):
            for dy in range(q): im.putpixel((q * x + dx, q * y + dy), tuple(col) + (255,))
    for x in range(8): BIG(x, 0, hr[1] if x % 3 else hr[2])
    for x in range(8):
        if x not in (5, 6): BIG(x, 1, hr[1])
    BIG(5, 1, sk[0]); BIG(6, 1, sk[0]); BIG(4, 1, hr[2])
    BIG(0, 2, hr[1]); BIG(7, 2, hr[2]); BIG(0, 3, hr[2])
    for x in (1, 2, 5, 6): BIG(x, 3, c["brow"])
    BIG(3, 3, sk[2])
    for x in (1, 2, 5, 6): BIG(x, 4, (255, 255, 255))
    BIG(0, 4, sk[2]); BIG(7, 4, sk[2])
    BIG(3, 5, sk[2]); BIG(4, 5, sk[2])
    BIG(2, 6, sk[2]); BIG(5, 6, sk[2])
    BIG(3, 6, c["mouth"]); BIG(4, 6, c["mouth"])
    BIG(3, 7, sk[2]); BIG(4, 7, sk[2])
    return im


def eye_mask_hb(n):
    im = Image.new("RGB", (n, n), (0, 0, 0)); q = n // 8
    for x in (1, 2, 5, 6):
        for dx in range(q):
            for dy in range(q): im.putpixel((q * x + dx, q * 4 + dy), (255, 255, 255))
    return im


def face_A(k, e):
    """classic 8x8 MC-skin face: 2x1 eyes (white + iris), brow pixel rows, mouth pixels, hair fringe"""
    if k == "herobrine": return face_hb(8)
    c = C[k]; im = Image.new("RGBA", (8, 8), c["skin"][1] + (255,)); P = lambda x, y, col: im.putpixel((x, y), tuple(col) + (255,))
    hr = c["hair"]
    for x in range(8): P(x, 0, hr[1]); P(x, 1, hr[1] if (k == "rocky" or x not in (3, 4)) else c["skin"][0])
    if k == "pip": P(2, 1, hr[0]); P(0, 2, hr[1]); P(7, 2, hr[1])
    else: P(0, 2, hr[1]); P(7, 2, hr[1]); P(0, 3, hr[2]); P(7, 3, hr[2])
    br = c["brow"]
    # brows (rows 2-3)
    B = {"neutral": [(1, 3), (2, 3), (5, 3), (6, 3)], "up": [(1, 2), (2, 2), (5, 2), (6, 2)],
         "worried": [(1, 3), (2, 2), (5, 2), (6, 3)], "angry": [(1, 2), (2, 3), (5, 3), (6, 2)]}
    bk = {"excited": "up", "grin": "up", "laugh": "up", "laugh2": "up", "oh": "up", "shock": "up", "surprised": "up", "happy": "up",
          "worried": "worried", "scared": "worried", "eek": "worried", "sad": "worried", "angry": "angry", "focus": "angry", "phew": "up"}.get(e, "neutral")
    for (x, y) in B[bk]: P(x, y, br)
    # eyes (row 4): white outside, iris inside
    closed = e in ("laugh", "laugh2", "phew", "relief", "happy")
    if closed:
        for (x, y) in ((1, 4), (2, 4), (5, 4), (6, 4)): P(x, y, (60, 34, 22))
    elif e == "sleepy":
        for (x, y) in ((1, 4), (2, 4), (5, 4), (6, 4)): P(x, y, c["skin"][2])
        P(2, 4, (60, 34, 22)); P(5, 4, (60, 34, 22))
    else:
        P(1, 4, (255, 255, 255)); P(2, 4, c["eye"][1]); P(5, 4, c["eye"][1]); P(6, 4, (255, 255, 255))
        if e in ("shock", "surprised", "scared", "eek"): P(2, 4, c["eye"][0]); P(5, 4, c["eye"][0])
    P(3, 5, c["skin"][2]); P(4, 5, c["skin"][2])                                         # nose shadow
    m, t, w = c["mouth"], c["tongue"], (255, 255, 255)
    M = {"neutral": [(3, 6, m), (4, 6, m)], "talk": [(3, 6, m), (4, 6, m), (3, 7, m), (4, 7, m)],
         "smile": [(2, 6, m), (5, 6, m), (3, 7, m), (4, 7, m)], "relief": [(2, 6, m), (5, 6, m), (3, 7, m), (4, 7, m)],
         "happy": [(2, 6, m), (3, 6, w), (4, 6, w), (5, 6, m), (3, 7, m), (4, 7, m)],
         "grin": [(2, 6, m), (3, 6, w), (4, 6, w), (5, 6, m), (3, 7, m), (4, 7, m)],
         "excited": [(2, 6, w), (3, 6, w), (4, 6, w), (5, 6, w), (2, 7, m), (3, 7, t), (4, 7, t), (5, 7, m)],
         "laugh": [(2, 6, w), (3, 6, w), (4, 6, w), (5, 6, w), (2, 7, m), (3, 7, t), (4, 7, t), (5, 7, m)],
         "laugh2": [(2, 6, m), (3, 6, w), (4, 6, w), (5, 6, m), (3, 7, t), (4, 7, t)],
         "phew": [(3, 6, m), (4, 6, m), (3, 7, m)],
         "oh": [(3, 6, m), (4, 6, m), (3, 7, m), (4, 7, m)], "shock": [(3, 6, m), (4, 6, m), (3, 7, m), (4, 7, m)],
         "surprised": [(3, 6, m), (4, 6, m), (3, 7, m), (4, 7, m)], "scared": [(2, 7, m), (3, 6, m), (4, 6, m), (5, 7, m)],
         "eek": [(2, 6, m), (3, 6, w), (4, 6, w), (5, 6, m)],
         "worried": [(3, 6, m), (4, 6, m), (2, 7, m), (5, 7, m)], "sad": [(3, 6, m), (4, 6, m), (2, 7, m), (5, 7, m)],
         "angry": [(2, 6, m), (3, 6, m), (4, 6, m), (5, 6, m)], "focus": [(3, 6, m), (4, 6, m), (5, 6, m)],
         "smirk": [(3, 6, m), (4, 6, m), (5, 5, m)], "sleepy": [(3, 6, m)]}
    if k == "grandpa":
        for (x, y) in ((1, 6), (6, 6), (1, 7), (2, 7), (5, 7), (6, 7), (0, 6), (7, 6), (0, 7), (7, 7)): P(x, y, hr[1])
    for (x, y, col) in M.get(e, M["neutral"]): P(x, y, col)
    return im


def face_B(k, e):
    """16x16 grid = MC pixels split in 2: hair stays chunky (2x2 blocks); eyes 2x2 MC px (white | iris + 1 sub-px highlight),
    tilted brows, bigger mouth shapes - still pixel art, still a Minecraft-skin face."""
    if k == "herobrine": return face_hb(16)
    c = C[k]; sk, hr = c["skin"], c["hair"]
    im = Image.new("RGBA", (16, 16), sk[1] + (255,))
    def P(x, y, col):
        if 0 <= x < 16 and 0 <= y < 16: im.putpixel((x, y), tuple(col) + (255,))
    def BIG(x, y, col):                       # one MC pixel = 2x2
        for dx in (0, 1):
            for dy in (0, 1): P(2 * x + dx, 2 * y + dy, col)
    for x in range(8): BIG(x, 0, hr[1])
    for x in range(8):
        if k == "rocky" or x not in (3, 4): BIG(x, 1, hr[1] if x % 3 else hr[2])
    if k == "pip": BIG(3, 1, sk[0]); BIG(4, 1, sk[0]); P(6, 2, hr[1]); P(7, 2, hr[1]); P(6, 3, hr[1])
    if k == "steve":
        BIG(3, 1, hr[1]); BIG(4, 1, hr[2]); BIG(2, 1, sk[0]); P(10, 2, hr[1]); P(11, 2, hr[1]); P(10, 3, hr[1])
    BIG(0, 2, hr[1]); BIG(7, 2, hr[1])
    if k == "rocky": BIG(0, 3, hr[2]); BIG(7, 3, hr[2])
    # eyes: rows 7-10 (MC rows 3.5-5), left eye cols 2-5, right eye cols 10-13
    closed = e in ("laugh", "laugh2", "phew", "relief", "happy")
    ir0, ir1 = c["eye"]; dk = (40, 22, 14)
    for (x0, inner_right) in ((2, True), (10, False)):
        if closed:
            for x in range(x0, x0 + 4): P(x, 9 if x in (x0, x0 + 3) else 8, dk)   # ^ arcs
            continue
        if e == "sleepy":
            for x in range(x0, x0 + 4): P(x, 9, dk); P(x, 10, (255, 255, 255) if x % 2 else ir1)
            continue
        big = e in ("shock", "surprised", "scared", "eek", "oh")
        for y in range(7 if not big else 6, 11):
            for x in range(x0, x0 + 4): P(x, y, (255, 255, 255))
        ix = x0 + 2 if inner_right else x0                 # iris toward the nose
        if big: ix = x0 + 1
        for y in range(8, 11):
            for x in (ix, ix + 1): P(x, y, ir1 if y == 10 else ir0)
        P(ix, 8, (255, 255, 255)); P(ix + 1, 9, dk)          # highlight + pupil
    # brows (rows 4-6), 4 sub-px wide, tilt by sub-pixel steps
    br = c["brow"]
    bk = {"excited": "up", "grin": "up", "laugh": "up", "laugh2": "up", "oh": "up", "shock": "up", "surprised": "up", "happy": "up",
          "worried": "worried", "scared": "worried", "eek": "worried", "sad": "worried", "angry": "angry", "focus": "angry", "phew": "up"}.get(e, "neutral")
    for (x0, mir) in ((2, False), (10, True)):
        for i in range(4):
            inner = i if mir else (3 - i)                   # 0 = inner end (next to the nose)
            y = {"neutral": [5, 5, 5, 5], "up": [4, 4, 4, 4], "worried": [4, 4, 5, 6], "angry": [6, 5, 5, 4]}[bk][inner]
            P(x0 + i, y, br)
    P(7, 11, sk[2]); P(8, 11, sk[2])                         # nose
    m, t, w = c["mouth"], c["tongue"], (255, 255, 255)
    def R(x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): P(x, y, col)
    if e in ("excited", "laugh"):
        R(5, 12, 10, 15, m); R(6, 12, 9, 12, w); R(6, 14, 9, 15, t); P(5, 15, sk[1]); P(10, 15, sk[1])
    elif e in ("grin", "happy", "laugh2", "eek"):
        R(5, 12, 10, 13, m); R(6, 12, 9, 12, w); P(4, 12, m) if e != "eek" else None; P(11, 12, m) if e != "eek" else None
        if e == "eek": R(5, 12, 10, 12, w); R(5, 13, 10, 13, m)
    elif e in ("smile", "relief"):
        P(4, 12, m); P(11, 12, m); R(5, 13, 10, 13, m)
    elif e in ("oh", "shock", "surprised", "scared"):
        R(6, 12, 9, 15, m); R(7, 13, 8, 14, t) if e != "scared" else R(6, 14, 9, 14, t)
    elif e in ("worried", "sad"):
        R(6, 12, 9, 12, m); P(5, 13, m); P(10, 13, m); P(4, 14, m) if e == "sad" else None; P(11, 14, m) if e == "sad" else None
    elif e == "angry": R(5, 13, 10, 13, m); P(5, 12, m); P(10, 12, m)
    elif e == "focus": R(6, 13, 10, 13, m)
    elif e == "smirk": R(6, 13, 9, 13, m); P(10, 12, m)
    elif e == "talk": R(6, 12, 9, 14, m); R(7, 14, 8, 14, t)
    elif e == "phew": R(7, 12, 8, 14, m)
    elif e == "sleepy": R(7, 13, 8, 13, m)
    else: R(6, 13, 9, 13, m)
    if k == "steve":                                           # light stubble shadow along the jaw
        for x in (3, 4, 11, 12): P(x, 15, sk[2])
    if k == "grandpa":                                         # white beard frame (chunky) + moustache
        for (x, y) in ((0, 6), (1, 6), (6, 6), (7, 6), (0, 7), (1, 7), (2, 7), (5, 7), (6, 7), (7, 7)): BIG(x, y, hr[1])
        for x in range(5, 11): P(x, 11, hr[0])
    return im


def blink(k, var):
    c = C[k]; n = 8 if var == "A" else 16; im = Image.new("RGBA", (n, n), CLEAR)
    if k == "herobrine": return im                          # he never blinks
    P = lambda x, y, col: im.putpixel((x, y), tuple(col) + (255,))
    if var == "A":
        for x in (1, 2, 5, 6): P(x, 4, c["skin"][2])
    else:
        for x0 in (2, 10):
            for y in range(6, 11):
                for x in range(x0, x0 + 4): P(x, y, c["skin"][1])
            for x in range(x0, x0 + 4): P(x, 9, (40, 22, 14))
    return im


if __name__ == "__main__":
    sheet = Image.new("RGBA", (64 * 8 * 2 + 16, 64 * 8 + 8), (90, 160, 90, 255))
    for var, n in (("A", 8), ("B", 16)):
        eye_mask_hb(n).resize((256, 256), Image.NEAREST).save(os.path.join(OUT, f"herobrine_{var}_eyemask.png"))
    for i, k in enumerate(("pip", "rocky", "grandpa", "kai", "steve", "herobrine")):
        a = atlas(k)
        if i < 2: sheet.alpha_composite(a.resize((512, 512), Image.NEAREST), (i * 528, 4))
        for var, fn in (("A", face_A), ("B", face_B)):
            for e in EXPRS: fn(k, e).resize((256, 256), Image.NEAREST).save(os.path.join(OUT, f"{k}_{var}_{e}.png"))
            blink(k, var).resize((256, 256), Image.NEAREST).save(os.path.join(OUT, f"{k}_{var}_blink.png"))
    sheet.convert("RGB").save(os.path.join(OUT, "_atlas_preview.png"))
    show = ["neutral", "happy", "excited", "worried", "scared", "surprised", "laugh", "angry", "sleepy"]
    fs = Image.new("RGB", (len(show) * 132, 4 * 132), (90, 160, 90))
    for r, (k, var) in enumerate((("pip", "A"), ("pip", "B"), ("rocky", "A"), ("rocky", "B"))):
        for i, e in enumerate(show):
            fs.paste(Image.open(os.path.join(OUT, f"{k}_{var}_{e}.png")).convert("RGB").resize((128, 128), Image.NEAREST), (i * 132 + 2, r * 132 + 2))
    fs.save(os.path.join(OUT, "_faces_preview.png"))
    print("ok")
