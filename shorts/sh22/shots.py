import os
"""SH22 "Low IQ vs High IQ vs GRANDPA IQ" — vertical Short, 24 fps.
World: big-block meadow (1 block = 2 units, characters ~2 blocks tall), pond x[-6,8] y[2,16] water z=-0.3,
1-block grass island cell x[0,2] y[8,10] with the diamond chest; Kai's stepping blocks at (1,3) (1,5) (1,7).
Grandpa fishes from a chair on the south-west shore (always there — the boys never look behind them)."""
from sets import *
import eng

B = 2.0                     # block size
WZ = -0.3                   # water surface
CHEST = (1.0, 9.0, 0.0)
STEPS = [(1.0, 3.0), (1.0, 5.0), (1.0, 7.0)]
GP = (-9.5, -1.5, 0.0)      # grandpa chair
GROT = 131.0
TABLE = (GP[0] - 1.75 * math.cos(math.radians(GROT)), GP[1] - 1.75 * math.sin(math.radians(GROT)), 0.0)   # grandpa's left (armL) side

K = 0.5   # design space (1 block = 2 units) -> real world (1 block = 1 unit); see world_rescale()

def castD(kind, loc=(0, 0, 0), rotz=0):
    """character at design scale (2x the real Minecraft-scale cast); world_rescale() halves everything at the end"""
    c = cast(kind, loc, rotz); c.root.scale = tuple(v / K for v in c.root.scale); return c

def _scale_fc(idblock, path, k):
    ad = idblock.animation_data
    if not ad or not ad.action: return
    for fc in _all_fc(idblock):
        if fc.data_path.endswith(path):
            for kp in fc.keyframe_points:
                kp.co[1] *= k; kp.handle_left[1] *= k; kp.handle_right[1] *= k

def _all_fc(idb):
    ad = idb.animation_data; a = ad.action; out = []
    if hasattr(a, "fcurves"): return list(a.fcurves)
    try:
        for ly in a.layers:
            for st in ly.strips:
                cb = st.channelbag(ad.action_slot)
                if cb: out += list(cb.fcurves)
    except Exception: pass
    return out

def world_rescale():
    """parent every top-level object to one empty scaled by K -> real 1-unit voxel grid and Minecraft-scale cast.
    keeps light falloff and DOF consistent (point/area energy * K^2, focus distance * K)."""
    flush_static()
    root = emp("WORLD", (0, 0, 0))
    for o in list(S().objects):
        if o is root or o.parent is not None: continue
        o.parent = root
    root.scale = (K, K, K)
    for l in bpy.data.lights:
        if l.type in ("POINT", "AREA", "SPOT"):
            l.energy *= K * K; _scale_fc(l, "energy", K * K)
            l.shadow_soft_size *= K
    for c in bpy.data.cameras:
        c.dof.focus_distance *= K; _scale_fc(c, "focus_distance", K)
        c.dof.aperture_fstop /= K       # same depth of field look at the smaller real scale

def T2(name, side, top=None, tint=(1, 1, 1), **k): return BLK("t2" + name, side, top, tint, tile=1.0, **k)   # shader uses real (rescaled) world position: 1 texture per real block

def forearm(c, s):
    """lower-arm joint (follows elbow bend); falls back to the arm fx layer"""
    el = getattr(c, "elbow", None)
    if el: return el[s]
    return c.fx["armR" if s == 1 else "armL"]

# ------------------------------------------------------------------ set
def tree2(x, y, h=3, seed=0):
    lg = T2("log", "log", "log_top"); lv = T2("leaves", "leaves"); rnd = random.Random(seed)
    sbox((B, B, h * B), (x, y, h * B / 2), lg)
    sbox((5 * B, 5 * B, 2 * B), (x, y, h * B + B), lv)
    sbox((3 * B, 3 * B, B), (x, y, h * B + 2.5 * B), lv)
    for (dx, dy) in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5)):
        if rnd.random() < 0.5: sbox((B, B, B), (x + dx * B * 0.8, y + dy * B * 0.8, h * B + 0.5 * B), lv)

def flower2(x, y, c):
    sbox((0.14, 0.14, 0.7), (x, y, 0.35), T2("stem", "leaves"))
    sbox((0.36, 0.36, 0.36), (x, y, 0.8), wool(c))

def grass_tuft(x, y):
    m = T2("tuft", "leaves", None, (0.75, 1.15, 0.6))
    for a in (0, 90): sbox((0.6, 0.06, 0.55), (x, y, 0.27), m, a + 45)

def ground_slab(x0, x1, y0, y1):
    g = T2("grass", "grass_side", "grass_top"); d = T2("dirt", "dirt")
    sbox((x1 - x0, y1 - y0, B), ((x0 + x1) / 2, (y0 + y1) / 2, -B / 2), g)
    sbox((x1 - x0, y1 - y0, B), ((x0 + x1) / 2, (y0 + y1) / 2, -1.5 * B), d)

def rim(parent, s, w, z, mat, c=(0, 0)):
    """square frame of 4 strips (outer size s, strip width w) at height z"""
    for (sz, p) in (((s, w, w), (0, -s / 2 + w / 2)), ((s, w, w), (0, s / 2 - w / 2)), ((w, s - 2 * w, w), (-s / 2 + w / 2, 0)), ((w, s - 2 * w, w), (s / 2 - w / 2, 0))):
        box(sz, (c[0] + p[0], c[1] + p[1], z), mat, parent=parent, bevel=False)

def chest_obj(loc):
    """hollow chest: walls, floor with a square hole (water below), paper note, hinged lid, cyan glow seam + light"""
    e = emp("chest", loc)
    wood = M("chestwood", (170, 112, 48), 0.18, 10, 0.7); dark = M("chestdark", (86, 56, 26), 0.15, 10, 0.7)
    iron = M("chestiron", (205, 205, 210), 0.08, 10, 0.35, 0.6); inner = M("chestin", (88, 58, 28), 0.15, 8, 0.9)
    s = 1.75; h = 1.15; t = 0.16; a = s - 2 * t; hw = 0.5; q = (a - hw) / 2; fz = 0.12
    box((s, t, h), (0, -s / 2 + t / 2, h / 2), wood, parent=e); box((s, t, h), (0, s / 2 - t / 2, h / 2), wood, parent=e)
    box((t, a, h), (-s / 2 + t / 2, 0, h / 2), wood, parent=e); box((t, a, h), (s / 2 - t / 2, 0, h / 2), wood, parent=e)
    off = hw / 2 + q / 2
    box((a, q, 0.12), (0, -off, fz), inner, parent=e, bevel=False); box((a, q, 0.12), (0, off, fz), inner, parent=e, bevel=False)
    box((q, hw, 0.12), (-off, 0, fz), inner, parent=e, bevel=False); box((q, hw, 0.12), (off, 0, fz), inner, parent=e, bevel=False)
    box((hw, hw, 0.02), (0, 0, fz - 0.045), M("holewater", (20, 50, 120), 0.25, 6, 0.1), parent=e, bevel=False)
    for z in (0.04, h - 0.05): rim(e, s + 0.02, 0.1, z, dark)
    for x in (-1, 1):
        for y in (-1, 1): box((0.12, 0.12, h), (x * (s / 2 - 0.05), y * (s / 2 - 0.05), h / 2), dark, parent=e, bevel=False)
    gm = E("chestglow", (90, 255, 245), 5.0)
    for (sz, p) in (((s + 0.03, 0.05, 0.06), (0, -s / 2, h + 0.01)), ((0.05, s + 0.03, 0.06), (-s / 2, 0, h + 0.01)),
                    ((0.05, s + 0.03, 0.06), (s / 2, 0, h + 0.01))):
        box(sz, p, gm, parent=e, bevel=False)
    plane(0.7, 0.7, (0.0, -off + 0.02, fz + 0.065), IMG("note", "note_lookbehind.png"), parent=e, rot=(0, 0, 4))
    hinge = emp("lidhinge", (0, s / 2, h), parent=e); lid = emp("lid", (0, 0, 0), parent=hinge)
    box((s, s, 0.5), (0, -s / 2, 0.25), wood, parent=lid); rim(lid, s + 0.02, 0.1, 0.05, dark, (0, -s / 2))
    box((0.26, 0.08, 0.36), (0, -s - 0.03, 0.02), iron, parent=lid, bevel=False)
    lt = light("POINT", (loc[0], loc[1] - 0.4, loc[2] + h + 2.2), 40, (90, 255, 240), 1.6)
    return dict(root=e, hinge=hinge, glow=gm, light=lt)

def gem(parent, loc, s=0.32, rot=(0, 0, 0)):
    g = emp("gem", loc, rot, parent)
    cy = E("diamond", (60, 235, 240), 0.9); wh = E("diamondhi", (220, 255, 255), 1.6); dk = E("diamonddk", (20, 150, 175), 0.5)   # low: must not tint faces
    box((s, s * 0.5, s), (0, 0, 0), cy, parent=g, bevel=False, rot=(0, 45, 0))
    box((s * 0.45, s * 0.52, s * 0.45), (-s * 0.12, -0.01, s * 0.12), wh, parent=g, bevel=False, rot=(0, 45, 0))
    box((s * 0.45, s * 0.52, s * 0.45), (s * 0.14, 0.01, -s * 0.14), dk, parent=g, bevel=False, rot=(0, 45, 0))
    return g

def gem_bundle(loc, parent=None, rot=(0, 0, 0)):
    e = emp("bundle", loc, rot, parent)
    for (p, r, s) in (((0, 0, 0), (0, 0, 10), 0.4), ((0.27, 0.05, 0.14), (0, 0, -20), 0.34), ((-0.27, -0.04, 0.12), (0, 0, 25), 0.34),
                      ((0.1, 0.06, -0.24), (0, 0, 0), 0.32), ((-0.12, -0.05, 0.32), (0, 0, 40), 0.3)):
        gem(e, p, s, r)
    return e

def sparkles(center, n=10, r=1.2, seed=1, z0=0.2, z1=2.2, size=0.08, parent=None):
    rnd = random.Random(seed); m = E("spark", (200, 255, 255), 3)
    for i in range(n):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.3, r)
        p0 = (center[0] + rr * math.cos(a), center[1] + rr * math.sin(a), center[2] + rnd.uniform(z0, z0 + 0.6))
        p1 = (p0[0] + rnd.uniform(-0.2, 0.2), p0[1] + rnd.uniform(-0.2, 0.2), center[2] + rnd.uniform(z1 - 0.5, z1))
        cpart(p0, p1, rnd.randint(22, 34), rnd.randint(0, 30), m, size, parent=parent, grow=True)

def chair(loc, rotz):
    e = emp("chair", loc, (0, 0, rotz)); w = PLANKS(); dk = T2("planksd", "planks_dark")
    box((1.35, 1.25, 0.18), (0, 0.05, 0.42), w, parent=e)
    box((1.35, 0.18, 1.6), (0, 0.66, 1.2), w, parent=e)
    for x in (-0.6, 0.6):
        for y in (-0.48, 0.58): box((0.16, 0.16, 0.42), (x, y, 0.2), dk, parent=e, bevel=False)
    return e

def side_table(loc):
    e = emp("table", loc); w = PLANKS(); dk = T2("planksd", "planks_dark")
    box((0.8, 0.8, 0.12), (0, 0, 0.92), w, parent=e); box((0.16, 0.16, 0.9), (0, 0, 0.45), dk, parent=e, bevel=False)
    box((0.5, 0.5, 0.08), (0, 0, 0.04), dk, parent=e, bevel=False)
    return e

def teacup(loc, parent=None):
    e = emp("cup", loc, parent=parent); wh = M("cupw", (245, 245, 240), 0.05, 10, 0.3); tea = M("tea", (150, 80, 30), 0.1, 8, 0.2)
    box((0.26, 0.26, 0.24), (0, 0, 0.14), wh, parent=e, bevel=False); box((0.2, 0.2, 0.02), (0, 0, 0.255), tea, parent=e, bevel=False)
    box((0.06, 0.12, 0.14), (0.16, 0, 0.15), wh, parent=e, bevel=False)
    box((0.42, 0.42, 0.03), (0, 0, 0.015), wh, parent=e, bevel=False)
    return e

def build_set(chest=True):
    mc_light((0, 4, 1), key_dir=(55, 0, 20), key=3.2, rim=False, sky=1.1)
    ground_slab(-120, 120, -120, 2); ground_slab(-120, 120, 16, 120); ground_slab(-120, -6, 2, 16); ground_slab(8, 120, 2, 16)
    sbox((14, 14, 0.6), (1, 9, -4.3), T2("sand", "sand"))
    g = T2("grass", "grass_side", "grass_top"); d = T2("dirt", "dirt")
    box((B, B, B), (1, 9, -B / 2), g, bevel=False); box((B, B, B), (1, 9, -1.5 * B), d, bevel=False)
    wat = BLK("t2water", "water", None, (0.85, 1.0, 1.05), rough=0.45, emit=0.35, alpha=0.86, tile=1.0)
    plane(14 - 0.02, 14 - 0.02, (1, 9, WZ), wat, rot=(0, 0, 0))
    for (x, y, h, s) in ((-17, 23, 3, 1), (13, 25, 4, 2), (25, 13, 3, 3), (-23, 9, 4, 4), (-25, -11, 3, 5), (19, -13, 3, 6), (35, 33, 4, 7),
                         (-37, 31, 3, 8), (3, 37, 4, 9), (-11, 43, 3, 10), (27, -27, 4, 11), (-15, -27, 3, 12), (43, 5, 3, 13), (-45, -3, 4, 14)):
        tree2(x, y, h, s)
    rnd = random.Random(22)
    cols = [(230, 40, 40), (245, 215, 50), (240, 240, 240), (120, 90, 220), (255, 130, 180)]
    for i in range(160):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-22, 34)
        if -7.5 < x < 9.5 and 0.5 < y < 17.5: continue
        if abs(x - GP[0]) < 2.6 and abs(y - GP[1]) < 2.6: continue
        if -2 < x < 4 and -16 < y < 2: continue           # run lane / shore spots stay clear
        if -6 < x < -1 and -3 < y < 2: continue
        if rnd.random() < 0.45: flower2(x, y, rnd.choice(cols))
        else: grass_tuft(x, y)
    for k in range(18):
        a = math.radians(k * 20 + 7); dd = rnd.uniform(70, 90); hh = rnd.choice([2, 3, 4]) * B
        sbox((rnd.choice([10, 14, 18]), rnd.choice([10, 14]), hh), (math.cos(a) * dd, math.sin(a) * dd, hh / 2), g)
    ch = chest_obj(CHEST) if chest else None
    chair(GP, GROT); side_table(TABLE)
    return ch

def stepping_blocks(appear):
    """appear: frame per block (None = not placed yet in this shot, <=1 = already there); pop-grow with overshoot"""
    cob = T2("cobble", "cobble"); out = []
    for (x, y), f in zip(STEPS, appear):
        o = box((B, B, B), (x, y, -B / 2), cob, bevel=False, name="step")
        if f is None:
            o.scale = (0.001,) * 3; kf(o, "scale", 1)
        elif f > 1:
            o.scale = (0.001,) * 3; kf(o, "scale", 1); kf(o, "scale", f - 1)
            o.scale = (1.3,) * 3; kf(o, "scale", f + 2)
            o.scale = (0.92,) * 3; kf(o, "scale", f + 4)
            o.scale = (1.0,) * 3; kf(o, "scale", f + 6)
        out.append(o)
    return out

SIT = dict(legL=(-88, 0, 4), legR=(-88, 0, -4), kneeL=(88, 0, 0), kneeR=(88, 0, 0), z=-0.8, chest=(4, 0, 0))
def grandpa_seated(f=1, rod=True, cup_on_table=True):
    gp = castD("grandpa", GP, GROT)
    rest(gp, f, armR=(-62, 0, 0), elbowR=(-28, 0, 0), armL=(-48, 0, 14), elbowL=(-45, 0, 0), **SIT)
    out = dict(gp=gp)
    life(gp, 160, 3, arms=False, amp=0.7)
    if rod:
        piv = emp("rodpiv", (0, -0.05, -0.62), parent=forearm(gp, 1))
        piv.rotation_euler = (R(145), 0, 0)
        box((0.09, 0.09, 4.2), (0, 0, 1.8), M("rod", (120, 78, 40), 0.15, 10, 0.6), parent=piv, bevel=False)
        box((0.18, 0.22, 0.22), (0, 0.05, -0.1), M("reel", (60, 60, 65), 0.1, 10, 0.4, 0.5), parent=piv, bevel=False)
        out["tip"] = emp("rodtip", (0, 0, 3.9), parent=piv); out["rod"] = piv
    if cup_on_table: out["cup"] = teacup((TABLE[0], TABLE[1], 0.98))
    return out

def fish_line(f0, f1, tip, endp):
    m = M("fline", (240, 240, 240), 0.0, 4, 0.4)
    def p0(f):
        S().frame_set(f); bpy.context.view_layer.update(); return tip.matrix_world.translation.copy()
    return beam(f0, f1, p0, endp, m, w=0.03, grow=1, step=1)

def drips(ch, n=10, seed=3):
    m = E("drip", (150, 210, 255), 1.2); rnd = random.Random(seed)
    for i in range(n):
        p0 = (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.4, 0.4), rnd.uniform(1.8, 4.0))
        cpart(p0, (p0[0], p0[1], 0.05), rnd.randint(14, 22), rnd.randint(0, 20), m, 0.07, ch.root)

def splash(f, c, big=1.0, seed=0):
    w = M("splw", (240, 250, 255), 0.05, 8, 0.2); bl = E("splb", (150, 215, 255), 1.0)
    burst(f, (c[0], c[1], WZ + 0.1), int(46 * big), [w, bl, w], speed=7.5 * big, size=(0.12, 0.32), life=26, grav=14, seed=seed, spread=(0.6, 0.6, 0.2), up=2.6)
    burst(f + 1, (c[0], c[1], WZ + 0.1), int(20 * big), [w], speed=4 * big, size=(0.2, 0.45), life=18, grav=12, seed=seed + 5, spread=(1, 1, 0.1), up=0.8)
    ripple(f, c, 2.4 * big); ripple(f + 7, c, 1.6 * big)

def ripple(f, c, r1):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.035, location=(c[0], c[1], WZ + 0.02))
    o = bpy.context.object; o.data.materials.append(M("ripple", (235, 248, 255), 0.02, 4, 0.2))
    o.scale = (0.01, 0.01, 0.01); kf(o, "scale", f - 1); o.scale = (0.4, 0.4, 0.4); kf(o, "scale", f)
    o.scale = (r1, r1, 0.5); kf(o, "scale", f + 18); o.scale = (0.001,) * 3; kf(o, "scale", f + 19)
    return o

def puff(f, c, n=16, seed=4):
    m = M("dustp", (215, 205, 185), 0.12, 6, 1.0); m2 = M("dustp2", (175, 165, 150), 0.12, 6, 1.0)
    burst(f, c, n, [m, m2], speed=2.2, size=(0.08, 0.2), life=20, grav=-1.5, seed=seed, spread=(1, 1, 0.6), up=1.2)

def lab(img, t0, t1, pop=330): TL.setdefault("overlays", []).append(dict(img=img, t0=t0, t1=t1, pop=pop))   # pop = text centre y (px)
def keyhead(ch, f, rot=(0, 0, 0)): fxkey(ch, "head", f, rot)

def _nkeys(o):
    return len({round(kp.co[0]) for fc in eng.fcurves(o) for kp in fc.keyframe_points})

def life(ch, n, seed=0, arms=True, spans=(), amp=1.0):
    """constant secondary motion on the additive fx layer (never fights the shot's poses):
    head tilts/turns (only if the shot doesn't animate the head itself), chest sway, small arm
    gestures; spans = idle (f0, f1) ranges that also get weight shifts (knee bend + hip dip + settle)."""
    rnd = random.Random(seed * 97 + len(ch.kind))
    if _nkeys(ch.fx["head"]) <= 1:
        f = 1; fxkey(ch, "head", 1, (0, 0, 0))
        while f < n + 12:
            f += rnd.randint(10, 16)
            fxkey(ch, "head", f, (rnd.uniform(-6, 9) * amp, rnd.uniform(-10, 10) * amp, rnd.uniform(-18, 18) * amp))
    c = ch.fx["chest"]; f = rnd.randint(1, 6); k = 0
    while f < n + 20:
        c.rotation_euler.y = R((5 if k % 2 else -5) * amp); c.keyframe_insert("rotation_euler", frame=f, index=1)
        f += rnd.randint(14, 22); k += 1
    if arms:
        for p in ("armL", "armR"):
            f = 1; fxkey(ch, p, 1, (0, 0, 0))
            while f < n + 12:
                f += rnd.randint(11, 18)
                fxkey(ch, p, f, (rnd.uniform(-16, 6) * amp, 0, rnd.uniform(-7, 7) * amp))
    for (f0, f1) in spans:
        f = f0; k = 0
        while f + 10 < f1:
            sd = 1 if k % 2 else -1
            pose(ch, f, kneeL=(5, 0, 0), kneeR=(5, 0, 0), hip=(0, 0, 0), z=0)
            pose(ch, f + 5, kneeL=(18 if sd > 0 else 5, 0, 0), kneeR=(5 if sd > 0 else 18, 0, 0), hip=(0, 3 * sd, 5 * sd), z=-0.09)
            pose(ch, f + 9, z=0.02); pose(ch, f + 12, z=-0.03)
            f += rnd.randint(16, 22); k += 1

def jump_arc(ch, f0, f1, p0, p1, h):
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0); p = V(p0).lerp(V(p1), u); p.z += 4 * h * u * (1 - u)
        ch.root.location = p; kf(ch.root, "location", f)

# ------------------------------------------------------------------ poses / character state
CROSS = dict(armL=(-62, 0, -40), armR=(-62, 0, 40), elbowL=(-95, 0, 0), elbowR=(-95, 0, 0))
KPOS0 = (-3.6, -1.9, 0)          # kai during tier 1
BPOS2 = (3.4, -0.8, 0)           # bolt (soaked) during tier 2
KCHEST = (0.95, 7.3, 0)          # kai at the chest (on block 3)
BCHEST = (1.45, 5.0, 0)          # bolt behind him (on block 2)
TURN = 306.0                     # facing grandpa from the bridge

def chuckle(ch, f0, f1, step=4, amp=1.0):
    """laugh bounce: chest pumps + hip bobs, head tilts back"""
    k = 0
    for f in range(f0, f1, step):
        sd = 1 if k % 2 else -1
        pose(ch, f, chest=((-10 if sd > 0 else 6) * amp, 0, 4 * sd * amp), z=(-0.07 if sd > 0 else 0.0) * amp); k += 1
    pose(ch, f1, chest=(0, 0, 0), z=0)

def shiver(ch, f0, f1, amp=6):
    """wet/cold shiver: fast chest wobble"""
    for i, f in enumerate(range(f0, f1, 2)): pose(ch, f, chest=(0, amp * (1 if i % 2 else -1), 0))
    pose(ch, f1, chest=(0, 0, 0))

def foot_tap(ch, f0, f1, side="R", step=6):
    leg, knee = "leg" + side, "knee" + side
    for f in range(f0, f1 - step, step):
        pose(ch, f, **{leg: (0, 0, 0), knee: (5, 0, 0)}); pose(ch, f + step // 2, **{leg: (-14, 0, 0), knee: (26, 0, 0)})
    pose(ch, f1, **{leg: (0, 0, 0), knee: (5, 0, 0)})

def kai_idle_cross(k, n, ex="smirk"):
    rest(k, 1, **CROSS); expr(k, 1, ex); keyhead(k, 1)
    blink(k, [18, 70])
    life(k, n, 11, arms=False, amp=1.2)
    if ex == "laugh":
        chuckle(k, 6, 26); chuckle(k, 34, min(n, 50)); pose(k, 14, head=(-14, 0, 0)); pose(k, 30, head=(0, 0, 8)); pose(k, 44, head=(-12, 0, 0))
    else:
        foot_tap(k, 4, n, "L"); pose(k, 1, chest=(0, 0, 0)); pose(k, 18, chest=(0, 0, 8)); pose(k, 34, chest=(0, 0, -6)); pose(k, 48, chest=(0, 0, 4))

def bolt_soaked(b, n, angry=True, until=None):
    rest(b, 1, **CROSS); expr(b, 1, "angry" if angry else "sad"); keyhead(b, 1); drips(b, 12, 5)
    e = min(n, until or n)
    life(b, n, 5, arms=False, amp=1.2)
    shiver(b, 3, 13); shiver(b, 30, 40, 5)
    if e > 24: pose(b, 18, legR=(0, 0, 0), kneeR=(5, 0, 0)); pose(b, 21, legR=(-30, 0, 0), kneeR=(50, 0, 0)); pose(b, 24, legR=(0, 0, 0), kneeR=(5, 0, 0), z=-0.08); pose(b, 27, z=0)   # angry stomp

# tier-1 Bolt master timeline (T = frame of s03 local); s04 = T-51, s05 = T-87
T3, T4 = 51, 36
def bolt_tier1(b, o):
    """keys Bolt for tier 1. o = T offset of this shot (local f = T - o)."""
    L = lambda T: T - o
    rest(b, L(1), z=-0.35, chest=(-22, 0, 0), armL=(30, 0, 8), armR=(30, 0, -8), legL=(-25, 0, 0), kneeL=(55, 0, 0), kneeR=(30, 0, 0), legR=(20, 0, 0))
    place(b, L(1), (1, -11, 0), 180); expr(b, L(1), "focus"); keyhead(b, L(1))
    pose(b, L(7), z=-0.45, chest=(-28, 0, 0))
    locomote(b, L(8), L(34), [(1, -11, 0), (1, 1.7, 0)], run=True); expr(b, L(10), "happy")
    # takeoff
    pose(b, L(34), z=-0.3, kneeL=(70, 0, 0), kneeR=(70, 0, 0))
    jump_arc(b, L(34), L(58), (1, 1.7, 0), (1, 5.4, -3.2), 3.2)
    expr(b, L(38), "laugh"); expr(b, L(46), "shock", 3)
    for i, T in enumerate(range(36, 58, 4)):      # wild windmill arms + bicycle legs
        s = 1 if i % 2 else -1
        pose(b, L(T), armL=(-165 if s > 0 else -40, 0, 25), armR=(-40 if s > 0 else -165, 0, -25), elbowL=(-30, 0, 0), elbowR=(-30, 0, 0),
             legL=(-60 if s > 0 else 15, 0, 0), legR=(15 if s > 0 else -60, 0, 0), kneeL=(80 if s > 0 else 20, 0, 0), kneeR=(20 if s > 0 else 80, 0, 0),
             chest=(-10, 0, 6 * s), z=0)
    # under water, then pop up spluttering
    place(b, L(66), (1, 5.4, -3.6)); place(b, L(74), (1, 5.4, -2.45)); place(b, L(78), (1, 5.3, -2.65))
    pose(b, L(66), armL=(-150, 0, 20), armR=(-150, 0, -20), legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(10, 0, 0), kneeR=(10, 0, 0), chest=(0, 0, 0))
    expr(b, L(72), "shock"); expr(b, L(80), "angry", 3)
    # swim back to the shore (dog paddle)
    for i, T in enumerate(range(76, 112, 6)):
        s = 1 if i % 2 else -1
        pose(b, L(T), chest=(-32, 0, 5 * s), armL=(-150 if s > 0 else -60, 0, 10), armR=(-60 if s > 0 else -150, 0, -10), elbowL=(-40, 0, 0), elbowR=(-40, 0, 0),
             legL=(25 * s, 0, 0), legR=(-25 * s, 0, 0), kneeL=(30, 0, 0), kneeR=(30, 0, 0))
    place(b, L(64), None, 180); place(b, L(70), None, 0)
    place(b, L(80), (1, 5.25, -2.62)); place(b, L(110), (1, 2.6, -2.62))
    # climb out
    pose(b, L(112), chest=(-30, 0, 0), armL=(-120, 0, 8), armR=(-120, 0, -8), elbowL=(-20, 0, 0), elbowR=(-20, 0, 0))
    place(b, L(119), (1, 2.45, 0.15)); pose(b, L(119), chest=(-40, 0, 0), legL=(-70, 0, 0), kneeL=(95, 0, 0), legR=(10, 0, 0), kneeR=(30, 0, 0),
                                              armL=(-40, 0, 8), armR=(-40, 0, -8), elbowL=(-60, 0, 0), elbowR=(-60, 0, 0))
    place(b, L(126), (1, 1.0, 0)); rest(b, L(127), chest=(-5, 0, 0), armL=(5, 0, 20), armR=(5, 0, -20))
    # angry shake + stomp
    for i, T in enumerate(range(128, 140, 3)):
        s = 1 if i % 2 else -1; pose(b, L(T), chest=(0, 12 * s, 0), head=(0, 18 * s, 0))
    pose(b, L(141), chest=(0, 0, 0), head=(0, 0, 0), armL=(-20, 0, 35), armR=(-20, 0, -35), elbowL=(-80, 0, 0), elbowR=(-80, 0, 0), legR=(-40, 0, 0), kneeR=(60, 0, 0))
    expr(b, L(128), "angry")
    return L

# tier-2: s06 Kai intro (42), s07 build (78), s08 open (42)
T6, T7, T8 = 42, 78, 42
def kai_build(k, o):
    """kai's bridge building; o = offset so s07 local f = T - o (T=1 is s07 f1)"""
    L = lambda T: T - o
    place(k, L(1), (0.3, -0.3, 0), 180); rest(k, L(1)); expr(k, L(1), "smirk"); keyhead(k, L(1))
    locomote(k, L(1), L(8), [(0.3, -0.3, 0), (1, 1.1, 0)])
    pts = [(1, 1.1, 0), (1, 3.0, 0), (1, 5.0, 0), (1, 7.3, 0)]
    T = 8
    for i in range(3):
        rest(k, L(T), chest=(-4, 0, 0))
        pose(k, L(T + 2), armR=(-30, 0, -6), elbowR=(-20, 0, 0), chest=(4, 0, 0))                      # wind up
        pose(k, L(T + 5), armR=(-85, 0, -4), elbowR=(-10, 0, 0), chest=(-14, 0, 0), head=(14, 0, 0))     # place!
        pose(k, L(T + 9), armR=(-15, 0, 0), elbowR=(-25, 0, 0), chest=(-4, 0, 0), head=(0, 0, 0))
        locomote(k, L(T + 9), L(T + 18), [pts[i], pts[i + 1]]); rest(k, L(T + 19))
        T += 18
    # T = 62: proud pose on block 3, grin, fist pump
    expr(k, L(63), "happy"); pose(k, L(64), armR=(-150, 0, -10), elbowR=(-70, 0, 0), chest=(6, 0, 0))
    pose(k, L(70), armR=(-130, 0, -10), elbowR=(-95, 0, 0)); pose(k, L(76), armR=(-150, 0, -10), elbowR=(-70, 0, 0))
    return L, [L(13), L(31), L(49)]

def bolt_follow(b, o):
    L = lambda T: T - o
    place(b, L(1), BPOS2, 200); bolt_soaked(b, 200, until=L(44) if L(44) > 1 else 1)
    locomote(b, L(46), L(70), [BPOS2, (1.6, 1.1, 0), (1.45, 3.0, 0)])
    rest(b, L(71), armL=(-20, 0, 10), armR=(-20, 0, -10)); place(b, L(71), None, 180)
    expr(b, L(50), "worried")
    locomote(b, L(80), L(92), [(1.45, 3.0, 0), BCHEST]); rest(b, L(93), chest=(-10, 0, 0)); expr(b, L(84), "happy")

# ------------------------------------------------------------------ shots
def s01(n):   # HOOK: push-in on the glowing chest over the water
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    sparkles((CHEST[0], CHEST[1], 1.0), 16, 1.3, 1)
    cam = Cam(30); cam.at(1, (1.2, -1.5, 2.4), (1, 9, 1.0)); cam.at(n, (1.1, 4.6, 1.8), (1, 9, 1.0), 36)
    lab("hook.png", 0.0, n / FPS)
    sfx("shimmer", 0.0, 0.8); sfx("slam", 0.05, 0.8); sfx("meadow", 0.0, 0.5)

def s02(n):   # IQ 5: Bolt sizes it up, points at the chest, struts off for a run-up
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    b = castD("bolt", (1.2, -0.6, 0), 180); k = castD("kai", KPOS0, 165); kai_idle_cross(k, n, "neutral")
    keyhead(b, 1); expr(b, 1, "happy")
    pose(b, 1, armL=(-10, 0, 10), armR=(-10, 0, -10))
    pose(b, 8, armR=(-120, 0, -8), elbowR=(-10, 0, 0), chest=(-6, 0, 0)); pose(b, 14, armR=(-105, 0, -8))   # points at the island
    expr(b, 10, "smirk")
    pose(b, 24, armR=(-115, 0, -8)); rest(b, 30, armR=(-30, 0, -6))
    place(b, 28, (1.2, -0.6, 0), 180); place(b, 34, None, 360)                               # turns around
    locomote(b, 34, n, [(1.2, -0.6, 0), (1.1, -3.2, 0)], run=False)
    expr(k, 30, "smirk")
    pose(b, 1, z=0, kneeL=(5, 0, 0), kneeR=(5, 0, 0)); pose(b, 5, z=-0.12, kneeL=(22, 0, 0), kneeR=(22, 0, 0)); pose(b, 9, z=0.05, kneeL=(4, 0, 0), kneeR=(4, 0, 0)); pose(b, 12, z=0)   # cocky bounce into the point
    pose(b, 16, chest=(-6, 0, 10)); pose(b, 22, chest=(-6, 0, -6)); pose(b, 27, chest=(0, 0, 0))   # swagger
    life(b, n, 2, arms=False)
    cam = Cam(26); cam.at(1, (3.4, 5.4, 3.0), (0.0, -1.0, 2.0)); cam.at(n, (3.2, 4.6, 2.9), (0.0, -1.4, 2.0))
    lab("iq5.png", 0.08, n / FPS)
    sfx("slam", 0.08, 1.0); sfx("point", 0.3, 0.6); sfx("whoosh", 1.2, 0.35); sfx("step", 1.5, 0.5); sfx("step", 1.8, 0.5)

def s03(n):   # run-up + jump (from behind)
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    b = castD("bolt", (1, -11, 0), 180); bolt_tier1(b, 0)
    k = castD("kai", KPOS0, 165); kai_idle_cross(k, n, "smirk")
    cam = Cam(30)
    for f in range(1, n + 1, 4):
        S().frame_set(f); p = b.root.matrix_world.translation.copy()
        cy = min(p.y - 6.5, -4.0); cam.at(f, (4.4, cy, 2.6 + max(0, f - 30) * 0.03), (p.x - 0.3, p.y + 1.5, max(1.8, p.z + 1.8)))
    sfx("run_steps", 0.33, 0.8); sfx("boing", 34 / FPS, 1.0); sfx("whoosh", 36 / FPS, 0.6); sfx("yell_up", 36 / FPS, 0.6)

def s04(n):   # SPLASH (low, water level, from the east)
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    b = castD("bolt", (1, 5, 0), 180); L = bolt_tier1(b, T3)
    hit = 52 - T3     # water contact (local)
    splash(hit, (1, 5.4), 1.2, 3)
    cam = Cam(24); cam.at(1, (6.8, 3.3, 0.9), (1.0, 5.1, 2.4)); cam.at(6, (6.7, 3.35, 0.85), (1.0, 5.2, 1.4)); cam.at(n, (6.3, 3.5, 0.7), (1.0, 5.2, 0.5))
    cam.shake(hit, hit + 8, 0.25)
    sfx("splash", hit / FPS, 1.0); sfx("bubbles", (hit + 6) / FPS, 0.6); sfx("splutter", 22 / FPS, 0.7)

def s05(n):   # swims back, climbs out soaked and furious
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    b = castD("bolt", (1, 3, -2.6), 0); L = bolt_tier1(b, T3 + T4); keyhead(b, 1); drips(b, 14, 2)
    k = castD("kai", KPOS0, 165); kai_idle_cross(k, n, "laugh")
    cam = Cam(26); cam.at(1, (5.2, -3.4, 2.6), (1.0, 3.6, 0.4)); cam.at(n, (5.6, -4.8, 3.0), (1.0, 1.2, 2.0))
    for t in (0.1, 0.35, 0.6, 0.85): sfx("paddle", t, 0.5)
    sfx("climb", 26 / FPS, 0.6); sfx("drip", 1.4, 0.5); sfx("grumble", 41 / FPS, 0.7); sfx("stomp", 54 / FPS, 0.9)

def s06(n):   # IQ 160: Kai cracks his knuckles, taps his head
    build_set(); stepping_blocks([None] * 3); g = grandpa_seated()
    k = castD("kai", (0.3, -0.3, 0), 180); keyhead(k, 1); expr(k, 1, "smirk")
    b = castD("bolt", BPOS2, 200); bolt_soaked(b, n)
    rest(k, 1)
    pose(k, 5, armL=(-62, 0, 26), armR=(-62, 0, -26), elbowL=(-40, 0, 0), elbowR=(-40, 0, 0))
    pose(k, 11, armL=(-66, 0, 32), armR=(-66, 0, -32), elbowL=(-30, 0, 0), elbowR=(-30, 0, 0), chest=(-4, 0, 0))
    pose(k, 17, armL=(-62, 0, 26), armR=(-62, 0, -26), elbowL=(-40, 0, 0), elbowR=(-40, 0, 0), chest=(2, 0, 0))
    pose(k, 21, armL=(-66, 0, 32), armR=(-66, 0, -32), elbowL=(-30, 0, 0), elbowR=(-30, 0, 0))
    expr(k, 22, "focus"); life(k, n, 4, arms=False, amp=0.6)
    pose(k, 1, z=0); pose(k, 11, z=-0.08, kneeL=(14, 0, 0), kneeR=(14, 0, 0)); pose(k, 21, z=-0.08); pose(k, 25, z=0.04, kneeL=(4, 0, 0), kneeR=(4, 0, 0)); pose(k, 29, z=0)
    pose(k, 40, chest=(4, 0, 6))
    pose(k, 28, armL=(-10, 0, 8), armR=(-150, 0, 40), elbowR=(-95, 0, 0))     # taps temple
    pose(k, 36, armR=(-150, 0, 40), elbowR=(-100, 0, 0)); expr(k, 30, "smirk")
    cam = Cam(30); cam.at(1, (-0.3, 3.9, 3.0), (0.3, -0.3, 2.8)); cam.at(n, (-0.2, 3.3, 3.0), (0.3, -0.3, 2.9))
    lab("iq160.png", 0.08, n / FPS)
    sfx("slam", 0.08, 1.0); sfx("knuckle", 11 / FPS, 0.9); sfx("knuckle", 21 / FPS, 0.9); sfx("tap", 30 / FPS, 0.6)

def s07(n):   # the bridge: pop, pop, pop
    build_set(); g = grandpa_seated()
    k = castD("kai", (0.3, -0.3, 0), 180); L, pops = kai_build(k, 0)
    stepping_blocks(pops)
    b = castD("bolt", BPOS2, 200); bolt_follow(b, 0); life(k, n, 7, arms=False, amp=0.6)
    cam = Cam(24); cam.at(1, (-3.6, 7.6, 3.8), (1.4, 2.2, 1.0)); cam.at(n, (-4.4, 9.4, 3.8), (1.0, 6.4, 1.6), 22)
    for i, p in enumerate(pops): sfx("pop", (p - 1) / FPS, 0.9, 0.1 * i)
    for p in pops: sfx("whoosh_s", (p - 4) / FPS, 0.3)
    sfx("steps_walk", 0.0, 0.5); sfx("ding_small", 64 / FPS, 0.5)

def s08(n):   # opens the chest... EMPTY (glow dies, dust puff)
    ch = build_set(); stepping_blocks([1, 1, 1]); g = grandpa_seated()
    k = castD("kai", KCHEST, 180); keyhead(k, 1); expr(k, 1, "happy")
    b = castD("bolt", BCHEST, 180); bolt_follow(b, T7); keyhead(b, 1)
    rest(k, 1, chest=(-6, 0, 0)); pose(k, 4, armL=(-60, 0, -25), armR=(-60, 0, 25), elbowL=(-60, 0, 0), elbowR=(-60, 0, 0))
    pose(k, 8, armL=(-66, 0, -30), armR=(-66, 0, 30), elbowL=(-55, 0, 0), elbowR=(-55, 0, 0))   # rubs hands
    pose(k, 12, chest=(-30, 0, 0), armL=(-70, 0, -6), armR=(-70, 0, 6), elbowL=(-10, 0, 0), elbowR=(-10, 0, 0))   # grabs lid
    pose(k, 20, chest=(-8, 0, 0), armL=(-140, 0, -6), armR=(-140, 0, 6), elbowL=(-15, 0, 0), elbowR=(-15, 0, 0))  # flips it up
    pose(k, 26, chest=(10, 0, 0), armL=(-60, 0, 10), armR=(-60, 0, -10), elbowL=(-30, 0, 0), elbowR=(-30, 0, 0))
    h = ch["hinge"]; h.rotation_euler.x = 0; kf(h, "rotation_euler", 13); h.rotation_euler.x = R(-118); kf(h, "rotation_euler", 20)
    h.rotation_euler.x = R(-100); kf(h, "rotation_euler", 23); h.rotation_euler.x = R(-108); kf(h, "rotation_euler", 26)
    key_emit(ch["glow"], 17, 5.0); key_emit(ch["glow"], 19, 0.0)
    lt = ch["light"].data; lt.energy = 40; lt.keyframe_insert("energy", frame=17); lt.energy = 0; lt.keyframe_insert("energy", frame=19)
    puff(19, (CHEST[0], CHEST[1], 1.25))
    expr(k, 22, "shock", 2); expr(b, 22, "shock", 2)
    for f, z, kn in ((1, 0, 5), (4, -0.12, 24), (7, 0.14, 4), (10, -0.06, 16), (13, 0.12, 4), (16, 0, 8)): pose(b, f, z=z, kneeL=(kn, 0, 0), kneeR=(kn, 0, 0))   # excited hops
    pose(b, 4, armL=(-40, 0, 20), armR=(-40, 0, -20), elbowL=(-70, 0, 0), elbowR=(-70, 0, 0))
    pose(b, 22, z=0.18, chest=(12, 0, 0), armL=(-35, 0, 45), armR=(-35, 0, -45), elbowL=(-20, 0, 0), elbowR=(-20, 0, 0))   # recoil
    pose(b, 26, z=-0.08, chest=(4, 0, 0)); pose(b, 30, z=0); pose(k, 23, z=0.12); pose(k, 27, z=-0.05); pose(k, 31, z=0)
    life(b, n, 8, arms=False, amp=0.5)
    cam = Cam(26); cam.at(1, (-3.1, 10.0, 3.6), (0.8, 7.9, 1.9)); cam.at(n, (-2.8, 9.7, 3.5), (0.8, 7.9, 1.9))
    sfx("creak", 12 / FPS, 0.9); sfx("poof", 19 / FPS, 0.8); sfx("glow_off", 18 / FPS, 0.5)

def s09(n):   # CU: shock. sad trombone
    ch = build_set(); stepping_blocks([1, 1, 1]); g = grandpa_seated()
    ch["hinge"].rotation_euler.x = R(-108); kf(ch["hinge"], "rotation_euler", 1)
    key_emit(ch["glow"], 1, 0.0); ch["light"].data.energy = 0
    k = castD("kai", KCHEST, 180); b = castD("bolt", BCHEST, 180)
    rest(k, 1, armL=(-12, 0, 18), armR=(-12, 0, -18), elbowL=(-20, 0, 0), elbowR=(-20, 0, 0), chest=(10, 0, 0)); expr(k, 1, "shock")
    rest(b, 1, chest=(-10, 0, 0)); expr(b, 1, "shock"); keyhead(k, 1, (-8, 0, 0)); keyhead(b, 1, (-6, 0, 0))
    pose(k, 10, chest=(0, 0, 0)); expr(k, 14, "sad"); expr(b, 16, "sad")
    pose(k, 22, head=(16, 0, 0)); pose(b, 24, head=(14, 0, 0))
    pose(k, 12, z=0.04); pose(k, 20, z=-0.1, armL=(0, 0, 8), armR=(0, 0, -8), elbowL=(-6, 0, 0), elbowR=(-6, 0, 0))   # shoulders drop
    pose(b, 8, head=(-6, 0, 14)); pose(b, 14, head=(-2, 0, -14)); pose(b, 20, head=(6, 0, 10))   # head shake: no...
    cam = Cam(30); cam.at(1, (-1.3, 10.4, 3.4), (1.2, 6.3, 3.0)); cam.at(n, (-1.0, 9.9, 3.35), (1.2, 6.3, 3.0))
    sfx("wahwah", 0.05, 1.0)

def s10(n):   # insert: the empty chest — a hole and a note
    ch = build_set(); stepping_blocks([1, 1, 1]); g = grandpa_seated()
    ch["hinge"].rotation_euler.x = R(-108); kf(ch["hinge"], "rotation_euler", 1)
    key_emit(ch["glow"], 1, 0.0); ch["light"].data.energy = 0
    k = castD("kai", KCHEST, 180); rest(k, 1, chest=(-10, 0, 0)); expr(k, 1, "sad"); life(k, n, 9, amp=0.7)
    pose(k, 14, chest=(-14, 0, 0)); pose(k, 30, chest=(-8, 0, 0))
    cam = Cam(32); cam.at(1, (1.0, 8.25, 4.4), (1.0, 8.75, 0.2)); cam.at(n, (1.0, 8.5, 2.5), (1.0, 8.8, 0.2))
    light("AREA", (1.0, 8.2, 4.0), 60, (255, 245, 225), 1.5)
    sfx("paper", 0.2, 0.7); sfx("sting_q", 0.6, 0.6)

def s11(n):   # ...they slowly turn around
    ch = build_set(); stepping_blocks([1, 1, 1]); g = grandpa_seated()
    ch["hinge"].rotation_euler.x = R(-108); kf(ch["hinge"], "rotation_euler", 1); key_emit(ch["glow"], 1, 0.0); ch["light"].data.energy = 0
    fish_line(1, n, g["tip"], lambda f: V((-4.2, 5.2, WZ)))
    k = castD("kai", KCHEST, 180); b = castD("bolt", BCHEST, 180)
    for c, d in ((k, 0), (b, 4)):
        rest(c, 1); expr(c, 1, "worried"); keyhead(c, 1)
        place(c, 6 + d, None, 180); place(c, 22 + d, None, TURN)
        pose(c, 6 + d, head=(0, 0, -30)); pose(c, 18 + d, head=(0, 0, 0))
        expr(c, 22 + d, "shock", 3)
        pose(c, 4 + d, z=-0.06, kneeL=(14, 0, 0), kneeR=(14, 0, 0)); pose(c, 22 + d, z=0.1, chest=(10, 0, 0), kneeL=(4, 0, 0), kneeR=(4, 0, 0)); pose(c, 26 + d, z=0, chest=(4, 0, 0))
        life(c, n, d + 1, amp=0.5)
    cam = Cam(22); cam.at(1, (-2.6, 1.8, 2.6), (1.2, 6.2, 2.9)); cam.at(n, (-2.3, 2.2, 2.7), (1.2, 6.2, 2.9))
    sfx("turn_creep", 0.1, 0.7); sfx("gulp", 0.85, 0.6)

def grandpa_reel(n, o=0):
    """s12 reveal: reels, diamonds burst out of the water and fly into his left hand; ends lowering them to the lap"""
    L = lambda T: T - o
    g = grandpa_seated(); gp = g["gp"]; expr(gp, L(1), "smirk"); keyhead(gp, L(1))
    LAND = V((-5.6, 2.4, WZ))
    # reel: left hand circles at the reel while the line comes in
    for i, T in enumerate(range(6, 40, 4)):
        s = 1 if i % 2 else -1
        pose(gp, L(T), armL=(-60 + 10 * s, 0, 14), elbowL=(-55 - 12 * s, 0, 0))
    pose(gp, L(40), armL=(-55, 0, 14), elbowL=(-50, 0, 0))
    pose(gp, L(44), armL=(-100, 45, 0), elbowL=(-20, 0, 0), chest=(0, 0, 0))     # reaches out to the side to catch
    pose(gp, L(52), armL=(-95, 50, 0), elbowL=(-35, 0, 0))
    pose(gp, L(56), armL=(-110, 45, 0), elbowL=(-30, 0, 0)); expr(gp, L(50), "happy")
    pose(gp, L(62), armL=(-60, 0, 12), elbowL=(-60, 0, 0)); pose(gp, L(68), armL=(-38, 0, 12), elbowL=(-62, 0, 0))
    pose(gp, L(30), armR=(-66, 0, 0)); pose(gp, L(38), armR=(-74, 0, 0))   # rod lifts as he strikes
    bun = gem_bundle((0, 0, 0))
    S().frame_set(L(1))
    def endp(f):
        T = f + o
        if T <= 34:
            u = max(0.0, (T - 6) / 28.0); u = u * u * (3 - 2 * u); return V((-4.2, 5.2, WZ)).lerp(LAND, u)
        return bun.matrix_world.translation.copy() + V((0, 0, 0.25))
    # bundle path: hidden under water until T34, bursts out, arcs into the raised left hand at T47, then follows the hand
    for T in range(1, 75):
        f = L(T)
        if T < 34: p = V(LAND) + V((0, 0, -1.0))
        elif T <= 47:
            u = (T - 34) / 13.0; S().frame_set(L(47)); bpy.context.view_layer.update(); hp = gp.hand(-1)
            p = V(LAND).lerp(hp, u); p.z += 2.2 * 4 * u * (1 - u)
        else:
            S().frame_set(f); bpy.context.view_layer.update(); p = gp.hand(-1) + V((0, 0, 0.05))
        bun.location = p; kf(bun, "location", f)
        bun.rotation_euler = (0, 0, T * 0.25 if T < 47 else 0.3); kf(bun, "rotation_euler", f)
    fish_line(L(1), L(47), g["tip"], endp)
    return g, bun, LAND

def s12(n):   # IQ 9999: Grandpa was behind them all along
    ch = build_set(); stepping_blocks([1, 1, 1])
    g, bun, LAND = grandpa_reel(n)
    splash(34, (LAND.x, LAND.y), 0.45, 9)
    sparkles((0, 0, 0), 8, 0.6, 3, 0.0, 1.2, 0.06, parent=bun)
    cam = Cam(44); cam.at(1, (-2.6, 4.6, 3.2), (-8.2, -0.8, 1.7)); cam.at(n, (-3.3, 3.8, 3.1), (-8.6, -1.1, 2.0))
    lab("iq9999.png", 0.08, n / FPS)
    sfx("slam", 0.08, 1.0); sfx("reel", 6 / FPS, 0.9); sfx("splash_small", 34 / FPS, 0.8); sfx("whoosh", 36 / FPS, 0.5)
    sfx("catch", 47 / FPS, 0.8); sfx("shimmer", 48 / FPS, 0.6)

def s13(n):   # sips tea, tips hat
    ch = build_set(); stepping_blocks([1, 1, 1])
    g = grandpa_seated(cup_on_table=False); gp = g["gp"]; rest(gp, 1, **SIT); keyhead(gp, 1)
    pose(gp, 1, armR=(-74, 0, 0), elbowR=(-28, 0, 0), armL=(-38, 0, 12), elbowL=(-62, 0, 0)); expr(gp, 1, "smirk")
    S().frame_set(1); bpy.context.view_layer.update()
    h0 = gp.hand(-1) + V((0, 0, 0.05))
    kn = (gp.knee[-1].matrix_world.translation + gp.knee[1].matrix_world.translation) / 2; hp = gp.hip.matrix_world.translation
    lap = V((kn.x * 0.6 + hp.x * 0.4, kn.y * 0.6 + hp.y * 0.4, kn.z + 0.42)); print("LAP", h0, lap, kn, hp)
    bun = gem_bundle(h0, rot=(0, 0, 0.3))   # in his hand, then set down on his lap as the hand goes for the cup
    kf(bun, "location", 1); kf(bun, "location", 3); bun.location = lap; kf(bun, "location", 7)
    sparkles((0, 0, 0), 8, 0.6, 5, 0.0, 1.0, 0.06, parent=bun)
    # left hand: cup from table -> sip -> back
    pose(gp, 6, armL=(-30, 30, 10), elbowL=(-40, 0, 0))
    pose(gp, 10, armL=(-35, 38, 8), elbowL=(-30, 0, 0))                  # at the cup
    pose(gp, 17, armL=(-75, 8, 20), elbowL=(-95, 0, 0))                  # sip
    pose(gp, 26, armL=(-75, 8, 20), elbowL=(-98, 0, 0)); pose(gp, 18, head=(-10, 0, 0)); pose(gp, 26, head=(-12, 0, 0))
    pose(gp, 32, armL=(-35, 38, 8), elbowL=(-30, 0, 0), head=(0, 0, 0))
    pose(gp, 36, armL=(-140, 0, 16), elbowL=(-70, 0, 0))                # to the hat brim
    pose(gp, 41, armL=(-150, 0, 16), elbowL=(-75, 0, 0), head=(14, 0, 0)); pose(gp, 47, head=(4, 0, 0), armL=(-145, 0, 16))
    expr(gp, 16, "happy"); expr(gp, 30, "smirk"); blink(gp, [19])
    pose(gp, 1, chest=(4, 0, 0)); pose(gp, 6, chest=(-2, 0, -6)); pose(gp, 17, chest=(10, 0, 4)); pose(gp, 30, chest=(4, 0, 0))
    for i, f in enumerate(range(40, n, 3)): pose(gp, f, chest=((-6 if i % 2 else 6), 0, 0))   # chuckle
    cup = teacup((TABLE[0], TABLE[1], 0.98))
    for f in range(1, n + 1):
        if 10 <= f <= 32:
            S().frame_set(f); bpy.context.view_layer.update(); p = gp.hand(-1) + V((0, 0, -0.05))
            if f in (10, 32): p = V((TABLE[0], TABLE[1], 0.98))
        else: p = V((TABLE[0], TABLE[1], 0.98))
        cup.location = p; kf(cup, "location", f)
    # hat tip: straw hat parts pivot together
    hat = [o for o in gp.fx["head"].children_recursive if o.type == "MESH" and o.data.materials and o.data.materials[0].name in ("straw", "hatband")]
    piv = emp("hatpiv", (0, -0.5, 1.0), parent=gp.fx["head"]); S().frame_set(1); bpy.context.view_layer.update()
    for o in hat:
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
    for f, a in ((1, 0), (38, 0), (42, -26), (47, -20)): piv.rotation_euler.x = R(a); kf(piv, "rotation_euler", f)
    cam = Cam(30); cam.at(1, (-5.6, 1.6, 3.0), (-9.8, -1.0, 2.0)); cam.at(n, (-5.9, 1.3, 3.0), (-9.8, -1.0, 2.1))
    if os.environ.get("SH22_THUMB"):   # thumbnail-only framing (never used by the kit render)
        cam = Cam(30); cam.at(1, (-5.5, 1.8, 3.0), (-9.3, -1.3, 2.05)); cam.at(n, (-5.5, 1.8, 3.0), (-9.3, -1.3, 2.05))
    sfx("cup", 10 / FPS, 0.5); sfx("sip", 17 / FPS, 0.9); sfx("ahh", 26 / FPS, 0.5); sfx("ding", 42 / FPS, 0.9)

def s14(n):   # both shocked... Bolt faints backwards into the pond. WHICH IQ ARE YOU?
    ch = build_set(); stepping_blocks([1, 1, 1]); g = grandpa_seated()
    ch["hinge"].rotation_euler.x = R(-108); kf(ch["hinge"], "rotation_euler", 1); key_emit(ch["glow"], 1, 0.0); ch["light"].data.energy = 0
    k = castD("kai", KCHEST, TURN); b = castD("bolt", BCHEST, TURN)
    for c in (k, b): rest(c, 1, armL=(-25, 0, 18), armR=(-25, 0, -18)); expr(c, 1, "shock"); keyhead(c, 1)
    pose(k, 1, z=0); pose(k, 4, z=0.2, chest=(12, 0, 0)); pose(k, 9, z=-0.1, chest=(2, 0, 0), kneeL=(24, 0, 0), kneeR=(24, 0, 0)); pose(k, 13, z=0, kneeL=(6, 0, 0), kneeR=(6, 0, 0))
    pose(b, 1, z=0); pose(b, 5, z=0.16); pose(b, 10, z=-0.08); pose(b, 14, z=0)
    for i, f in enumerate(range(14, 26, 3)): pose(b, f, chest=(0, 7 * (1 if i % 2 else -1), 0))   # wobbly knees
    pose(b, 26, chest=(0, 0, 0))
    for i, f in enumerate(range(46, n, 5)): pose(k, f, chest=(0, 0, 5 * (1 if i % 2 else -1)))
    life(k, n, 14, amp=0.5)
    pose(k, 8, armL=(-40, 0, 25), armR=(-40, 0, -25), elbowL=(-40, 0, 0), elbowR=(-40, 0, 0))
    pose(b, 6, armL=(-30, 0, 30), armR=(-30, 0, -30)); pose(b, 18, head=(0, 0, 25)); pose(b, 24, head=(0, 0, 0))   # glance at kai
    expr(k, 30, "sad"); pose(k, 34, head=(0, 0, 0)); pose(k, 44, head=(0, 0, -30))   # kai watches bolt fall
    # bolt faints backwards (root tilts back about local X; feet stay at the block edge)
    br = b.root; br.rotation_euler = (0, 0, R(TURN)); kf(br, "rotation_euler", 26)
    br.rotation_euler = (R(-12), 0, R(TURN)); kf(br, "rotation_euler", 30)
    br.rotation_euler = (R(-96), 0, R(TURN)); kf(br, "rotation_euler", 40)
    pose(b, 28, armL=(-70, 30, 0), armR=(-70, -30, 0)); expr(b, 27, "shock")
    back = V((-math.sin(math.radians(TURN)), math.cos(math.radians(TURN)), 0)) * -1   # unused helper
    place(b, 26, BCHEST); place(b, 34, (1.75, 5.15, 0.0)); place(b, 40, (2.15, 5.35, -0.9)); place(b, 48, (2.4, 5.5, -3.4))
    hit = 41
    splash(hit, (4.2, 6.6), 1.0, 11)
    cam = Cam(22); cam.at(1, (-4.6, 5.0, 3.4), (1.5, 6.4, 2.7)); cam.at(n, (-4.4, 5.0, 3.4), (1.6, 6.4, 2.6))
    lab("end.png", 1.25, n / FPS)
    sfx("dun", 0.0, 0.9); sfx("faint", 28 / FPS, 0.7); sfx("splash", hit / FPS, 1.0); sfx("slam", 1.25, 0.8)

SHOTS = [("s01", 2.0, s01), ("s02", 2.0, s02), ("s03", 2.125, s03), ("s04", 1.5, s04), ("s05", 2.25, s05),
         ("s06", 1.75, s06), ("s07", 3.25, s07), ("s08", 1.75, s08), ("s09", 1.25, s09), ("s10", 1.75, s10),
         ("s11", 1.25, s11), ("s12", 2.75, s12), ("s13", 2.0, s13), ("s14", 2.5, s14)]

MAJ, MIN = [0, 4, 7], [0, 3, 7]
MUSIC = [("s01", "s05", dict(root=48, prog=((0, MAJ), (5, MAJ), (7, MAJ), (5, MAJ)), bpm=128, pad=0.25, bass=0.8, arp=0.7, perc=0.8, bright=4200)),
         ("s06", "s08", dict(root=50, prog=((0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)), bpm=128, pad=0.25, bass=0.8, arp=0.8, perc=0.7, bright=4800)),
         ("s12", "s14", dict(root=45, prog=((0, MAJ), (9, MIN), (2, MIN), (7, MAJ)), bpm=110, pad=0.4, bass=0.7, arp=0.5, perc=0.6, bright=3600))]

def _wrap(fn):
    def g(n):
        fn(n); world_rescale()
    g.__name__ = fn.__name__; return g
SHOTS = [(i, d, _wrap(f)) for (i, d, f) in SHOTS]
