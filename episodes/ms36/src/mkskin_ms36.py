"""MS36 CAST SKINS + rig install — "The Enderman Who Was Afraid of Water".
Our own pixel art (no game texture files copied), v5.3 Minecraft-skin look: crisp pixels, designed flat shading, no noise.

  ender : Enderman-like humanoid. 2.9 blocks tall, near-black body, 2-px-wide long arms/legs, small torso, cube head,
          glowing purple slit eyes (emission from a per-expression eye mask) + grey brow / mouth pixel lines so he can act.
  puff  : grey-white wolf puppy (quadruped, see quad.py) — atlas + face sheets are built here too.

Outputs (ms36/assets/skin36/):
  ender_atlas.png                 64x64 skin atlas (own layout, see E_PARTS)
  ender_<expr>.png / _emask.png   16x16 face sheet (upscaled 256) + emission mask per expression (E_EXPRS)
  ender_blink.png                 closed-eye overlay
  puff_atlas.png                  128x128 atlas (boxes packed by quad.py layout table P_BOXES)
  puff_<expr>.png / puff_blink.png  12x12 face sheets (upscaled 240) for the head front

Build PNGs:   python3 mkskin_ms36.py            (needs PIL)
Blender:      import mkskin_ms36 as M36; M36.install(rig)   ->  rig.Char("ender", (x, y), yaw, style="v53")
              from perf36 import EnderPerf                  ->  EnderPerf(ch, n, (x, y), yaw, seed)   (Perf API)
"""
import os, math
try:
    from PIL import Image
except ImportError:
    Image = None

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "skin36")
os.makedirs(OUT, exist_ok=True)
CLEAR = (0, 0, 0, 0)

# ================================================================== ENDER
# joint table in ENDER px (1 px = ENDER_H / 50 m). Everything the rig and EnderPerf need.
ENDER_H = 2.9
EJ = dict(TOP=50.0, HEAD_C=46.0, NECK=42.0, CHEST=37.0, SPINE=33.5, HIP=30.0, KNEE=15.5, ANKLE=1.5,
          SHOULDER=41.0, ELBOW=27.0, WRIST=14.0, TIP=12.0, SH_X=5.0, HIP_X=2.0, LIMB=2.0, FOOT=1.0,
          TORSO_W=8.0, TORSO_D=4.0, HEAD=8.0, ARM_TOP=42.0)
# 64x64 atlas layout: part -> (x, y, w, d, h)   (same face order convention as mkskin53.faces_of)
E_PARTS = {"head": (0, 0, 8, 8, 8), "body": (0, 16, 8, 4, 12),
           "armR": (32, 0, 2, 2, 30), "armL": (40, 0, 2, 2, 30), "legR": (48, 0, 2, 2, 30), "legL": (56, 0, 2, 2, 30)}

# palette: near black, designed shading (hi / base / shadow / deep)
EB = ((38, 36, 44), (25, 24, 29), (16, 15, 19), (10, 10, 12))
EM, PK, HOT = (196, 24, 246), (224, 121, 250), (248, 196, 255)   # eye: outer magenta, pink-violet core, hot centre
BR_DIM, BR = (52, 50, 62), (104, 100, 120)                       # brow pixels
MO, MIN, TEETH = (104, 100, 120), (52, 12, 64), (172, 168, 184)  # mouth line, mouth interior, teeth
BLUSH = (92, 22, 112)
PURPLE = {EM, PK, HOT}


def faces_of(parts, part):
    x, y, w, d, h = parts[part]
    return {"top": (x + d, y, w, d), "bottom": (x + d + w, y, w, d), "right": (x, y + d, d, h), "front": (x + d, y + d, w, h),
            "left": (x + d + w, y + d, d, h), "back": (x + d + w + d, y + d, w, h)}


def ender_atlas():
    im = Image.new("RGBA", (64, 64), CLEAR)
    P = lambda x, y, c: im.putpixel((x, y), tuple(c) + (255,))
    hi, base, sh, deep = EB
    for part in E_PARTS:
        F = faces_of(E_PARTS, part)
        for side in ("right", "front", "left", "back", "top", "bottom"):
            fx, fy, fw, fh = F[side]
            for j in range(fh):
                for i in range(fw):
                    col = base
                    if side in ("right", "back"): col = sh                          # faces away from the key light
                    if side == "bottom": col = deep
                    if side == "top": col = hi if part != "head" else base
                    if part in ("armR", "armL", "legR", "legL") and side in ("front", "left", "right", "back"):
                        # 2-px limbs: lit column / shade column, darker joints band + darker tips (hands / feet)
                        lit = (i == 0) if side in ("front", "left") else False
                        col = (hi if lit else base) if side in ("front", "left") else (sh if i == 0 else deep)
                        if part.startswith("arm") and j >= 27: col = sh if col != deep else deep   # hands
                        if part.startswith("leg") and j >= 28: col = deep                           # feet
                        if j == 0: col = sh
                    if part == "body" and side in ("front", "back", "left", "right"):
                        if j == 0: col = hi if side == "front" else base            # shoulder line
                        if j == fh - 1: col = deep                                  # hem
                        if side == "front" and i in (0, fw - 1) and 0 < j < fh - 1: col = sh   # side shadow
                        if side == "front" and j in (5, 6) and i in (3, 4): col = sh            # sternum notch
                    if part == "head" and side in ("left", "right", "back"):
                        if j == 0: col = hi
                        if j == fh - 1: col = deep
                    P(fx + i, fy + j, col)
    im.save(os.path.join(OUT, "ender_atlas.png")); return im


# expressions: name -> (eyes, brows, mouth, blush)
E_EXPRS = {
    "neutral": ("slit", "dim", "flat", 0), "smile": ("slit", "dim", "smile", 0), "happy": ("happy", "up", "smile", 0),
    "grin": ("happy", "up", "open", 0), "excited": ("wide", "up", "open", 0), "laugh": ("happy", "up", "open", 0),
    "laugh2": ("happy", "up", "thick", 0), "talk": ("slit", "dim", "small", 0), "oh": ("wide", "up", "O", 0),
    "shock": ("wide", "up", "O", 0), "surprised": ("wide", "up", "small", 0), "worried": ("worried", "sad", "wavy", 0),
    "scared": ("wide", "sad", "wavy", 0), "eek": ("wide", "sad", "grit", 0), "sad": ("sad", "sad", "frown", 0),
    "angry": ("narrow", "angry", "grit", 0), "focus": ("narrow", "angry", "flat", 0), "smirk": ("slit", "dim", "smirk", 0),
    "sleepy": ("half", "dim", "small", 0), "phew": ("closed", "up", "small", 0), "relief": ("happy", "up", "smile", 0),
    # MS36 acting set
    "pain": ("squeeze", "angry", "grit", 0), "determined": ("narrow", "angry", "flat", 0), "lonely": ("low", "sad", "flat", 0),
    "embarrassed": ("low", "sad", "wavy", 1), "hopeful": ("worried", "up", "smile", 0), "nervous": ("worried", "sad", "grit", 0),
    "fear": ("wide", "sad", "frown", 0), "proud": ("happy", "up", "smirk", 0), "longing": ("low", "sad", "small", 0),
    "helpless": ("sad", "sad", "O", 0), "love": ("happy", "up", "smile", 1),
}


def _eye_px(kind):
    """left-eye pixel list [(x, y, colour)] in the 16x16 grid (cols 1..6 = 3 MC px). Right eye = mirror (x -> 15 - x)."""
    out = []
    def row(y, xs, pal=None):
        xs = list(xs); n = len(xs)
        for k, x in enumerate(xs):
            c = EM if (k == 0 or k == n - 1) else (pal or PK)
            out.append((x, y, c))
    if kind == "slit":
        row(8, range(1, 7)); row(9, range(1, 7))
        out += [(3, 8, HOT), (4, 8, HOT)]
    elif kind == "low":                                              # looking down
        row(9, range(1, 7)); row(10, range(1, 7)); out += [(3, 10, HOT), (4, 10, HOT)]
    elif kind == "narrow":                                           # determined: slanted top (inner end cut)
        row(9, range(1, 7)); row(8, range(1, 4)); out += [(3, 9, HOT), (4, 9, HOT)]
    elif kind == "half":
        row(9, range(1, 7))
    elif kind == "closed":
        out += [(x, 9, EM) for x in range(1, 7)]
    elif kind == "happy":                                            # closed happy arcs  ∩
        out += [(x, 8, PK) for x in range(2, 6)] + [(1, 9, EM), (6, 9, EM)] + [(3, 8, HOT), (4, 8, HOT)]
    elif kind == "sad":                                              # outer ends droop
        row(8, range(4, 7)); row(9, range(1, 7)); out += [(1, 10, EM), (2, 10, EM), (4, 9, HOT), (5, 9, HOT)]
    elif kind == "worried":                                          # rounder, 3 rows
        row(7, range(2, 6)); row(8, range(1, 7)); row(9, range(1, 7)); out += [(3, 8, HOT), (4, 8, HOT)]
    elif kind == "wide":                                             # shock: big square eye with hot centre
        for y in range(7, 11):
            for x in range(1, 7):
                edge = y in (7, 10) or x in (1, 6)
                out.append((x, y, EM if edge else PK))
        out += [(3, 8, HOT), (4, 8, HOT), (3, 9, HOT), (4, 9, HOT)]
    elif kind == "squeeze":                                          # pain  >  <
        out += [(1, 7, EM), (2, 7, PK), (3, 8, PK), (4, 8, HOT), (5, 8, PK), (6, 8, EM), (1, 9, EM), (2, 9, PK)]
    return out


def _brow_px(kind):
    if kind == "dim": return [(x, 6, BR_DIM) for x in range(2, 6)]
    if kind == "up": return [(x, 5, BR) for x in range(1, 7)]
    if kind == "sad": return [(1, 6, BR), (2, 6, BR), (3, 5, BR), (4, 5, BR), (5, 4, BR), (6, 4, BR)]
    if kind == "angry": return [(1, 5, BR), (2, 5, BR), (3, 6, BR), (4, 6, BR), (5, 7, BR), (6, 7, BR)]
    return []


def _mouth_px(kind):
    o = []
    R = lambda xs, y, c: o.extend((x, y, c) for x in xs)
    if kind == "flat": R(range(6, 10), 13, MO)
    elif kind == "smile": R(range(6, 10), 13, MO); o += [(5, 12, MO), (10, 12, MO)]
    elif kind == "frown": R(range(6, 10), 12, MO); o += [(5, 13, MO), (10, 13, MO)]
    elif kind == "open": R(range(5, 11), 12, MO); o += [(5, 13, MO), (10, 13, MO)]; R(range(6, 10), 13, MIN); R(range(6, 10), 14, MO)
    elif kind == "thick": R(range(5, 11), 12, MO); R(range(6, 10), 13, MO)
    elif kind == "O": R((7, 8), 12, MO); o += [(6, 13, MO), (9, 13, MO)]; R((7, 8), 13, MIN); R((7, 8), 14, MO)
    elif kind == "small": R((7, 8), 13, MO)
    elif kind == "grit": R(range(5, 11), 12, MO); R(range(5, 11), 14, MO); o += [(x, 13, TEETH if x % 2 else MO) for x in range(5, 11)]
    elif kind == "wavy": o += [(5, 13, MO), (6, 12, MO), (7, 13, MO), (8, 12, MO), (9, 13, MO), (10, 12, MO)]
    elif kind == "smirk": R(range(6, 9), 13, MO); o += [(9, 12, MO)]
    return o


def ender_face(e):
    eyes, brows, mouth, blush = E_EXPRS[e]
    hi, base, sh, deep = EB
    im = Image.new("RGBA", (16, 16), base + (255,)); mk = Image.new("RGB", (16, 16), (0, 0, 0))
    P = lambda x, y, c: im.putpixel((x, y), tuple(c) + (255,))
    for x in range(16): P(x, 0, hi); P(x, 1, hi if x % 4 else base); P(x, 15, sh)   # lit crown edge, chin shadow
    for y in range(2, 15): P(0, y, sh); P(15, y, sh)
    for (x, y, c) in _brow_px(brows): P(x, y, c); P(15 - x, y, c)
    for (x, y, c) in _eye_px(eyes):
        P(x, y, c); P(15 - x, y, c)
        g = 255 if c == HOT else (210 if c == PK else 150)
        mk.putpixel((x, y), (g, g, g)); mk.putpixel((15 - x, y), (g, g, g))
    for (x, y, c) in _mouth_px(mouth): P(x, y, c)
    if blush:
        for (x, y) in ((1, 11), (2, 11), (13, 11), (14, 11)): P(x, y, BLUSH)
    return im, mk


def ender_blink():
    im = Image.new("RGBA", (16, 16), CLEAR); base = EB[1]
    for x0 in (1, 9):
        for y in range(7, 11):
            for x in range(x0, x0 + 6): im.putpixel((x, y), base + (255,))
        for x in range(x0, x0 + 6): im.putpixel((x, 9), (96, 20, 122, 255))
    return im


# ================================================================== PUFF (wolf puppy) palette + face
PC = dict(white=((226, 218, 206), (218, 210, 198), (200, 191, 179)),            # warm off-white (chest/muzzle/paws); albedo kept < ~0.7
          grey=((194, 184, 172), (185, 175, 163), (167, 157, 146)),             # light warm grey body; warm bias offsets blue-sky/green-grass fill
          dark=((146, 138, 128), (136, 128, 118), (120, 112, 103)),             # darker saddle (renders ~#A8A49E)
          ear_in=((246, 178, 184), (226, 146, 156)),
          nose=(34, 30, 34), red=((236, 60, 52), (200, 34, 34), (150, 20, 24)), gold=((255, 220, 90), (214, 164, 40)),
          eye=(30, 26, 30), eye2=(70, 52, 40), tongue=((246, 120, 140), (214, 86, 110)), mouth=(74, 44, 48))
P_EXPRS = ("neutral", "happy", "excited", "sad", "scared", "worried", "shock", "proud", "sleepy", "love", "determined")


def puff_face(e):
    """12x12 grid over the 6x6 px head front: 1 MC px = 2x2. Rows 0-5 = forehead + eyes (snout covers rows 7-11 centre)."""
    w = PC["white"]; g = PC["grey"]
    im = Image.new("RGBA", (12, 12), w[1] + (255,))
    P = lambda x, y, c: im.putpixel((x, y), tuple(c) + (255,)) if 0 <= x < 12 and 0 <= y < 12 else None
    D = PC["dark"]
    for x in range(12): P(x, 0, D[1]); P(x, 1, g[1] if x in (0, 1, 2, 9, 10, 11) else (g[0] if x in (3, 8) else w[0]))   # saddle cap
    for y in range(2, 6): P(0, y, g[1]); P(11, y, g[1])
    P(5, 1, w[0]); P(6, 1, w[0])
    E = PC["eye"]; WH = (255, 255, 255); BRW = g[2]
    def eye(xl, o2):
        """xl = left column of a 3-wide eye cell; highlights always top-left (one light source, not mirrored)"""
        if e in ("happy", "love", "proud"):                                  # ^ closed happy
            P(xl, 6, E); P(xl + 1, 5, E); P(xl + 2, 6, E)
        elif e == "sleepy":
            for x in range(xl, xl + 3): P(x, 6, E)
        elif e in ("scared", "shock"):                                       # white rim, small pupil
            for y in (4, 5, 6):
                for x in range(xl, xl + 3): P(x, y, WH)
            P(xl + 1, 5, E); P(xl + 1, 6, E)
        elif e in ("sad", "worried"):                                        # big glossy eyes
            for y in (4, 5, 6):
                for x in range(xl, xl + 3): P(x, y, E)
            P(xl, 4, WH); P(xl + 1, 4, WH) if e == "sad" else None
            if e == "sad": P(xl + 2, 7, (150, 200, 250))                     # tiny tear glint
        elif e == "determined":
            for x in range(xl, xl + 3): P(x, 5, E); P(x, 6, E)
            P(xl, 5, WH)
        else:                                                                # neutral / excited: 3x3 dark + highlight (reads in wide shots)
            for y in (4, 5, 6):
                for x in range(xl, xl + 3): P(x, y, E)
            P(xl, 4, WH)
            if e == "excited": P(xl + 1, 5, WH)
    eye(2, 1); eye(7, 0)
    # brows (grey pixels)
    if e in ("sad", "worried", "scared"):
        for (x, y) in ((1, 3), (2, 3), (3, 2), (4, 2)): P(x, y, BRW); P(11 - x, y, BRW)
    elif e == "determined":
        for (x, y) in ((1, 2), (2, 2), (3, 3), (4, 3)): P(x, y, BRW); P(11 - x, y, BRW)
    elif e in ("excited", "shock"):
        for x in (1, 2, 3, 4): P(x, 2, BRW); P(11 - x, 2, BRW)
    if e in ("happy", "love", "excited", "proud"):                          # pink cheeks
        for (x, y) in ((0, 7), (1, 7), (10, 7), (11, 7)): P(x, y, PC["ear_in"][0])
    return im


def puff_blink():
    im = Image.new("RGBA", (12, 12), CLEAR); w = PC["white"][1]
    for x0 in (1, 7):
        for y in (4, 5, 6):
            for x in range(x0, x0 + 4): im.putpixel((x, y), w + (255,))
        for x in range(x0, x0 + 4): im.putpixel((x, 6), PC["eye"] + (255,))
    return im


def build():
    ender_atlas()
    for e in E_EXPRS:
        im, mk = ender_face(e)
        im.resize((256, 256), Image.NEAREST).save(os.path.join(OUT, f"ender_{e}.png"))
        mk.resize((256, 256), Image.NEAREST).save(os.path.join(OUT, f"ender_{e}_emask.png"))
    ender_blink().resize((256, 256), Image.NEAREST).save(os.path.join(OUT, "ender_blink.png"))
    for e in P_EXPRS: puff_face(e).resize((240, 240), Image.NEAREST).save(os.path.join(OUT, f"puff_{e}.png"))
    puff_blink().resize((240, 240), Image.NEAREST).save(os.path.join(OUT, "puff_blink.png"))
    import quad                                           # puff atlas is painted from quad.py's box table
    quad.paint_atlas(os.path.join(OUT, "puff_atlas.png"))
    # preview sheets
    names = list(E_EXPRS)
    sh = Image.new("RGB", (8 * 136, ((len(names) + 7) // 8) * 136), (120, 170, 110))
    for i, e in enumerate(names):
        sh.paste(Image.open(os.path.join(OUT, f"ender_{e}.png")).convert("RGB").resize((128, 128), Image.NEAREST), ((i % 8) * 136 + 4, (i // 8) * 136 + 4))
    sh.save(os.path.join(OUT, "_ender_faces.png"))
    sp = Image.new("RGB", (len(P_EXPRS) * 136, 136), (120, 170, 110))
    for i, e in enumerate(P_EXPRS):
        sp.paste(Image.open(os.path.join(OUT, f"puff_{e}.png")).convert("RGB").resize((128, 128), Image.NEAREST), (i * 136 + 4, 4))
    sp.save(os.path.join(OUT, "_puff_faces.png"))
    Image.open(os.path.join(OUT, "ender_atlas.png")).resize((512, 512), Image.NEAREST).save(os.path.join(OUT, "_ender_atlas_x8.png"))
    print("ok", OUT)


# ================================================================== Blender side: install the `ender` kind into rig.Char
def install(rig):
    """register 'ender' in rig.SPEC and wrap Char builders for this kind only (every other kind untouched)."""
    if getattr(rig, "_ms36_installed", False): return
    rig._ms36_installed = True
    px = ENDER_H / EJ["TOP"]
    rig.SPEC.setdefault("ender", dict(h=px * 32.0, skin=EB[1], hair=EB[1], torso=[(12, 24, EB[1])],
                                      arm=[(12, 24, EB[1])], leg=[(0, 12, EB[1])]))   # h chosen so Char.px = ENDER_H / 50
    Char = rig.Char
    o_arm, o_body, o_face = Char._build_armature, Char._build_body53, Char._build_face53

    def _build_armature(self):
        if self.kind != "ender": return o_arm(self)
        _ender_armature(self)

    def _build_body53(self):
        if self.kind != "ender": return o_body(self)
        _ender_body(self, rig)

    def _build_face53(self):
        if self.kind != "ender": return o_face(self)
        _ender_face(self)

    Char._build_armature, Char._build_body53, Char._build_face53 = _build_armature, _build_body53, _build_face53


def _ender_armature(self):
    import bpy
    from mathutils import Vector as V
    from core import link
    J = EJ; px = self.px; self.J = J; self.height = ENDER_H
    ad = bpy.data.armatures.new(self.name + "_rig"); ad.display_type = "STICK"
    self.arm = arm = link(bpy.data.objects.new(self.name, ad))
    bpy.context.view_layer.objects.active = arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
    def B(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h) * px; b.tail = V(t) * px
        if parent: b.parent = eb[parent]; b.use_connect = False
        return b
    B("hips", (0, 0, J["HIP"]), (0, 0, J["SPINE"]))
    B("spine", (0, 0, J["SPINE"]), (0, 0, J["CHEST"]), "hips")
    B("chest", (0, 0, J["CHEST"]), (0, 0, J["NECK"]), "spine")
    B("neck", (0, 0, J["NECK"] - 0.6), (0, 0, J["NECK"] + 0.4), "chest")
    B("head", (0, 0, J["NECK"]), (0, 0, J["TOP"]), "neck")
    B("hat", (0, 0, J["TOP"] - 1), (0, 0, J["TOP"] + 2), "head")
    sx, hx = J["SH_X"], J["HIP_X"]
    for s, sd in ((1, "L"), (-1, "R")):
        B("upperarm." + sd, (sx * s, 0, J["SHOULDER"]), (sx * s, 0.05, J["ELBOW"]), "chest")
        B("forearm." + sd, (sx * s, 0.05, J["ELBOW"]), (sx * s, 0, J["WRIST"]), "upperarm." + sd)
        B("hand." + sd, (sx * s, 0, J["WRIST"]), (sx * s, 0, J["TIP"]), "forearm." + sd)
        B("thigh." + sd, (hx * s, 0, J["HIP"]), (hx * s, 0, J["KNEE"]), "hips")
        B("shin." + sd, (hx * s, 0, J["KNEE"]), (hx * s, 0, J["ANKLE"]), "thigh." + sd)
        B("foot." + sd, (hx * s, 0, J["ANKLE"]), (hx * s, -J["FOOT"], J["ANKLE"]), "shin." + sd)
    bpy.ops.object.mode_set(mode="OBJECT")
    self.bones = [b.name for b in ad.bones]
    self.rest = {b.name: b.matrix_local.copy() for b in ad.bones}
    for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
    self.L_thigh = (J["HIP"] - J["KNEE"]) * px; self.L_shin = (J["KNEE"] - J["ANKLE"]) * px


def _ender_body(self, rig):
    """ONE skinned mesh: ring-subdivided 2x2x30 px limbs (wide smooth blends at knee/elbow = bendy, no seams),
    8x4x12 torso, 8x8x8 head; one pixel-atlas material (Closest). UVs from rest px coordinates."""
    import bpy
    from core import MATS, _img
    J = EJ; px = self.px; mb = rig.MeshBuilder(px); _ss = rig._ss; zs_for = rig.zs_for
    name = "skin36_ender"
    if name in MATS: mat = MATS[name]
    else:
        mat = bpy.data.materials.new(name); mat.use_nodes = True; n = mat.node_tree.nodes; l = mat.node_tree.links
        b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _img(os.path.join(OUT, "ender_atlas.png"))
        t.interpolation = "Closest"; l.new(t.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.62                    # a little sheen so the black form reads
        try: b.inputs["Specular IOR Level"].default_value = 0.32
        except Exception: pass
        MATS[name] = mat
    one = lambda z: mat
    KN, AN, EL, WR, HIP = J["KNEE"], J["ANKLE"], J["ELBOW"], J["WRIST"], J["HIP"]
    def leg_w(sd):
        def f(p):
            z = p[2]; s1 = _ss(KN + 2.6, KN - 2.6, z); s2 = _ss(AN + 0.4, AN - 0.4, z)
            return {"thigh." + sd: 1 - s1, "shin." + sd: s1 * (1 - s2), "foot." + sd: s1 * s2}
        return f
    def arm_w(sd):
        def f(p):
            z = p[2]; s1 = _ss(EL + 2.6, EL - 2.6, z); s2 = _ss(WR + 0.6, WR - 0.6, z)
            return {"upperarm." + sd: 1 - s1, "forearm." + sd: s1 * (1 - s2), "hand." + sd: s1 * s2}
        return f
    SP, CH = J["SPINE"], J["CHEST"]
    def torso_w(p):
        z = p[2]; s1 = _ss(SP - 1.4, SP + 1.4, z); s2 = _ss(CH - 1.4, CH + 1.4, z)
        return {"hips": 1 - s1, "spine": s1 * (1 - s2), "chest": s1 * s2}
    self.torso_w, self.arm_w, self.leg_w = torso_w, arm_w, leg_w
    self.head_w = head_w = lambda p: {"head": 1.0}
    F = lambda part: faces_of(E_PARTS, part)
    def tag(part, bounds, regions): mb.tag = (part, bounds, regions)
    L = J["LIMB"]; hx, sx = J["HIP_X"], J["SH_X"]
    for s_, sd in ((1, "L"), (-1, "R")):
        x0, x1 = hx * s_ - L / 2, hx * s_ + L / 2
        tag("leg" + sd, (x0, x1, -L / 2, L / 2, 0, HIP + 0.8), F("legL" if s_ > 0 else "legR"))
        mb.tube(x0, x1, -L / 2, L / 2, zs_for(0, HIP + 0.8, [KN, AN], [], dense=3.2, step=0.8, coarse=2.5), one, leg_w(sd))
        ax0, ax1 = sx * s_ - L / 2, sx * s_ + L / 2
        top = J["ARM_TOP"]
        tag("arm" + sd, (ax0, ax1, -L / 2, L / 2, top - 30, top), F("armL" if s_ > 0 else "armR"))
        mb.tube(ax0, ax1, -L / 2, L / 2, zs_for(top - 30, top, [EL, WR], [], dense=3.2, step=0.8, coarse=2.5), one, arm_w(sd))
    tw, td = J["TORSO_W"], J["TORSO_D"]
    tag("body", (-tw / 2, tw / 2, -td / 2, td / 2, HIP, J["NECK"]), F("body"))
    mb.tube(-tw / 2, tw / 2, -td / 2, td / 2, zs_for(HIP, J["NECK"], [SP, CH], [], dense=1.6, step=0.8), one, torso_w)
    H = J["HEAD"] / 2
    tag("head", (-H, H, -H, H, J["HEAD_C"] - H, J["HEAD_C"] + H), F("head"))
    mb.box((0, 0, J["HEAD_C"]), (2 * H, 2 * H, 2 * H), mat, head_w)
    mb.tag = None
    self.mb = mb
    self.body = ob = mb.build(self.name + "_body", self.bones)
    ob.parent = self.arm
    me = ob.data; uvl = me.uv_layers.new(name="skin")
    for pi, poly in enumerate(me.polygons):
        tg = mb.ftag[pi]
        if tg is None: continue
        part, (x0, x1, y0, y1, z0, z1), regs = tg
        nrm = poly.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
        side = {(0, -1): "right", (0, 1): "left", (1, -1): "front", (1, 1): "back", (2, 1): "top", (2, -1): "bottom"}[(ax, 1 if nrm[ax] > 0 else -1)]
        rx, ry, rw, rh = regs[side]
        W_, D_, H_ = max(1e-6, x1 - x0), max(1e-6, y1 - y0), max(1e-6, z1 - z0)
        cl = lambda t: min(0.999, max(0.001, t))
        for li in poly.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co / px
            if side == "front": u, v = (p.x - x0) / W_, (z1 - p.z) / H_
            elif side == "back": u, v = (x1 - p.x) / W_, (z1 - p.z) / H_
            elif side == "right": u, v = (y1 - p.y) / D_, (z1 - p.z) / H_
            elif side == "left": u, v = (p.y - y0) / D_, (z1 - p.z) / H_
            elif side == "top": u, v = (p.x - x0) / W_, (y1 - p.y) / D_
            else: u, v = (p.x - x0) / W_, (p.y - y0) / D_
            uvl.data[li].uv = ((rx + cl(u) * rw) / 64.0, 1.0 - (ry + cl(v) * rh) / 64.0)
    am = ob.modifiers.new("rig", "ARMATURE"); am.object = self.arm; am.use_deform_preserve_volume = True


EYE_EMIT = 4.0


def _ender_face(self, eye_light=True):
    """opaque 16x16 face sheet per expression (glowing eyes: emission colour = sheet colour, strength = eye mask)
    + closed-eye overlay. Planes are parented to the head bone at the head front (y = -4.03 px, z = HEAD_C)."""
    import bpy
    from core import SHEET, link, c8
    J = EJ; px = self.px
    self.exprs = {}
    for e in E_EXPRS:
        mat = SHEET(f"ender_face_{e}", os.path.join(OUT, f"ender_{e}.png"), opaque=True)
        nt = mat.node_tree; n = nt.nodes; l = nt.links
        if "emask" not in n:
            b = n["Principled BSDF"]; tex = next(x for x in n if x.type == "TEX_IMAGE")
            b.inputs["Roughness"].default_value = 0.7
            t = n.new("ShaderNodeTexImage"); t.name = "emask"; t.interpolation = "Closest"; t.extension = "CLIP"
            t.image = bpy.data.images.load(os.path.join(OUT, f"ender_{e}_emask.png"), check_existing=True)
            try: t.image.colorspace_settings.name = "Non-Color"
            except Exception: pass
            mu = n.new("ShaderNodeMath"); mu.name = "eyemul"; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = EYE_EMIT
            l.new(t.outputs["Color"], mu.inputs[0]); l.new(mu.outputs[0], b.inputs["Emission Strength"])
            l.new(tex.outputs["Color"], b.inputs["Emission Color"])
        o = self._plane(f"{self.name}_f36{e}", mat, -4.03, e == "neutral")
        o.location = (0, -(J["HEAD"] / 2 + 0.03) * px, J["HEAD_C"] * px)
        self.exprs[e] = o
    self.pupils = {}
    self.blinkp = self._plane(self.name + "_blink36", SHEET("ender_blink", os.path.join(OUT, "ender_blink.png")), -4.08, False)
    self.blinkp.location = (0, -(J["HEAD"] / 2 + 0.08) * px, J["HEAD_C"] * px)
    self.eye_nodes = [o.data.materials[0].node_tree.nodes["eyemul"] for o in self.exprs.values()]
    self.eye_light = None
    if eye_light:
        from mathutils import Matrix
        Ld = bpy.data.lights.new(self.name + "_eyeglow", "POINT"); Ld.energy = 0.6; Ld.color = c8((214, 110, 255)); Ld.shadow_soft_size = 0.05
        lo = link(bpy.data.objects.new(self.name + "_eyeglow", Ld))
        lo.parent = self.arm; lo.parent_type = "BONE"; lo.parent_bone = "head"
        bl = self.arm.data.bones["head"]
        lo.matrix_parent_inverse = (self.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        lo.location = (0, -7.0 * px, (J["HEAD_C"] + 0.5) * px)
        self.eye_light = Ld


def eye_glow(ch, f, strength, light=None):
    """key the eye emission (e.g. flare on 'determined'): strength multiplies the eye mask (default EYE_EMIT)"""
    for nd in ch.eye_nodes:
        nd.inputs[1].default_value = strength; nd.inputs[1].keyframe_insert("default_value", frame=f)
    if ch.eye_light is not None and light is not None:
        ch.eye_light.energy = light; ch.eye_light.keyframe_insert("energy", frame=f)


if __name__ == "__main__":
    build()
