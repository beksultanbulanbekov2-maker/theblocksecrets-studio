"""SH21 world + acting helpers (shared by every shot). 2 m blocks (tile=2).
Pip's small oak house left (door x=-6), Rocky's big spruce house right (door x=8)."""
from sets import *
import eng

# Shots are authored on a 2x grid (2-unit blocks, characters cast at 2x UNIT); finalize() then scales the whole scene
# by K=0.5 so the rendered world is the real Minecraft grid: 1 block = 1 unit, BLK tile=1, characters at cast.UNIT.
K = 0.5
def T2(name, side, top=None, tint=(1, 1, 1), **k): return BLK(name + "_1", side, top, tint, tile=1.0, **k)
import cast as _castmod
def cast(kind, loc=(0, 0, 0), rotz=0):
    c = Char(kind, loc, rotz, _castmod.CAST_SCALE.get(kind, 1.0) * _castmod.UNIT / K); rest(c, 1); return c
NOLIFE = []
def nolife(ch):
    """exclude from auto_life (exact prop contact); mouth/blink keys are made constant in finalize()."""
    if ch in eng.CHARS: eng.CHARS.remove(ch)
    NOLIFE.append(ch)
def finalize():
    """call at the end of every shot: bake static boxes, scale the whole scene by K about the origin."""
    eng.flush_static()
    end = int(getattr(eng, "SHOT_N", 60)) + 2
    for i, ch in enumerate(list(eng.CHARS)): sway(ch, end, 7 + i * 13, hip=True)
    for i, ch in enumerate(NOLIFE): sway(ch, end, 3 + i * 5, hip=False)
    for ch in NOLIFE: _castmod._const_all(ch)
    NOLIFE.clear()
    sc = emp("WORLDSCALE"); sc.scale = (K, K, K)
    for o in list(S().objects):
        if o is sc or o.parent is not None: continue
        if o.type == "LIGHT" and o.data.type != "SUN": o.data.energy *= K * K
        if o.type == "LIGHT" and o.data.type != "SUN" and o.data.type in ("POINT", "SPOT"): o.data.shadow_soft_size *= K
        if o.type == "LIGHT" and o.data.type == "AREA": o.data.size *= K
        o.parent = sc
    cam = S().camera
    if cam:
        for fc in eng.fcurves_data(cam.data) if hasattr(eng, "fcurves_data") else _datacurves(cam.data):
            if fc.data_path.endswith("focus_distance"):
                for kp in fc.keyframe_points: kp.co[1] *= K; kp.handle_left[1] *= K; kp.handle_right[1] *= K
        cam.data.dof.focus_distance *= K
def sway(ch, end, seed=0, hip=True, amp=1.0):
    """secondary motion so nobody ever stands still: head tilt/turn sways on the fx layer + hip weight-shift twist."""
    rnd = random.Random(seed); h = ch.fx["head"]; f = 1
    while f <= end:
        h.rotation_euler = (R(rnd.uniform(-5, 5) * amp), R(rnd.uniform(-8, 8) * amp), R(rnd.uniform(-10, 10) * amp)); h.keyframe_insert("rotation_euler", frame=f)
        f += rnd.randint(12, 18)
    if hip:
        f = 1; sgn = rnd.choice([-1, 1])
        while f <= end:
            ch.hip.rotation_euler.z = R(5 * sgn * amp); ch.hip.keyframe_insert("rotation_euler", frame=f, index=2); sgn = -sgn
            f += rnd.randint(14, 20)
def _datacurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, "fcurves"): return list(a.fcurves)
    out = []
    try:
        for ly in a.layers:
            for st in ly.strips:
                cb = st.channelbag(ad.action_slot)
                if cb: out += list(cb.fcurves)
    except Exception: pass
    return out

def sky(kind, moon=(-60, 200, 85)):
    """kind: morning | night | rain"""
    cols = {"morning": [(0.0, (255, 200, 150)), (0.16, (250, 210, 190)), (0.42, (120, 180, 250)), (1.0, (60, 125, 235))],
            "night": [(0.0, (46, 60, 130)), (0.3, (20, 28, 72)), (1.0, (6, 8, 28))],
            "rain": [(0.0, (40, 48, 84)), (0.3, (20, 24, 52)), (1.0, (8, 9, 22))]}[kind]
    fog = {"morning": ((250, 215, 185), 130), "night": ((26, 34, 76), 60), "rain": ((28, 32, 56), 38)}[kind]
    FOG["col"] = c8(fog[0]); FOG["dist"] = fog[1]; FOG["kind"] = kind
    if kind == "morning":
        mc_light((0, 0, 1), key_dir=(55, 0, 20), key=3.2, rim=False, sky=1.1); FOG["dist"] = 130; return
    wd = bpy.data.worlds.new("w"); S().world = wd; wd.use_nodes = True
    n = wd.node_tree.nodes; l = wd.node_tree.links; bg = n["Background"]
    g = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Incoming"], sep.inputs[0])
    mr = n.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = -1.0; l.new(sep.outputs[2], mr.inputs[0])
    cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = cols[0][0], (*c8(cols[0][1]), 1); el[1].position, el[1].color = cols[1][0], (*c8(cols[1][1]), 1)
    for p, c in cols[2:]:
        e = el.new(p); e.color = (*c8(c), 1)
    mp = n.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -0.05; mp.inputs[2].default_value = 0.9
    l.new(mr.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    if kind == "morning":
        sun((52, 0, -25), 5.0, (255, 214, 165)); clouds("day", 40)
    else:
        sun((60, 0, 155), 1.3 if kind == "night" else 0.5, (150, 175, 255))     # moon rim light from behind
        sun((70, 0, -20), 0.45, (120, 140, 235))                                 # dim blue fill
        if kind == "night":
            stars(420, 260, 5)
            mv = V(moon); box((11, 1, 11), mv, E("moon", (240, 244, 255), 5.0), bevel=False, name="moon")
            box((15, 0.8, 15), mv + V((0, 1, 0)), E("moonhalo", (90, 110, 190), 1.0), bevel=False, name="moonhalo")

def tree2(x, y, h=3, seed=0):
    lg = T2("log", "log", "log_top"); lv = T2("leaves", "leaves", None, (0.85, 1.1, 0.7)); rnd = random.Random(seed)
    th = h * 2
    sbox((1.6, 1.6, th), (x, y, th / 2), lg)
    sbox((8, 8, 2), (x, y, th + 1), lv); sbox((6, 6, 2), (x, y, th + 3), lv); sbox((4, 4, 2), (x, y, th + 5), lv)
    for (dx, dy) in ((4, 0), (-4, 0), (0, 4), (0, -4), (3, 3), (-3, -3)):
        if rnd.random() < 0.6: sbox((2, 2, 2), (x + dx, y + dy, th + rnd.choice([-1, 1, 3])), lv)

def flower(x, y, c, s=1.0):
    sbox((0.14 * s, 0.14 * s, 0.7 * s), (x, y, 0.35 * s), T2("stem", "leaves", None, (0.8, 1.1, 0.7)))
    sbox((0.42 * s, 0.42 * s, 0.36 * s), (x, y, 0.82 * s), wool(c))

def flower_bed(x0, x1, y0, y1, seed, dens=0.55):
    rnd = random.Random(seed); cols = [(235, 40, 40), (250, 215, 40), (245, 245, 245), (120, 90, 230), (255, 120, 180), (255, 140, 30)]
    for _ in range(int((x1 - x0) * (y1 - y0) * dens)):
        flower(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.choice(cols), rnd.uniform(0.85, 1.15))

def tallgrass(x0, x1, y0, y1, seed, dens=0.4, avoid=()):
    rnd = random.Random(seed); m = T2("tgrass", "leaves", None, (0.75, 1.2, 0.55))
    for _ in range(int((x1 - x0) * (y1 - y0) * dens)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if any(a[0] <= x <= a[1] and a[2] <= y <= a[3] for a in avoid): continue
        h = rnd.uniform(0.4, 0.8); sbox((0.12, 0.5, h), (x, y, h / 2), m, rz=rnd.uniform(0, 180))

def wall_box(x0, x1, y0, y1, z0, z1, mat):
    sbox((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat)

def house(x0, x1, y0, y1, h, door_x, door_w, door_h, wall, corner, roof, base=None, win=(), lit=0.0, room=(255, 190, 120)):
    """hollow house: front wall y0..y0+1 with a real door opening; returns the door pivot (hinge at door left edge)."""
    t = 1.0; dl, dr = door_x - door_w / 2, door_x + door_w / 2
    wall_box(x0, dl, y0, y0 + t, 0, h, wall); wall_box(dr, x1, y0, y0 + t, 0, h, wall); wall_box(dl, dr, y0, y0 + t, door_h, h, wall)
    wall_box(x0, x1, y1 - t, y1, 0, h, wall); wall_box(x0, x0 + t, y0, y1, 0, h, wall); wall_box(x1 - t, x1, y0, y1, 0, h, wall)
    if base:
        for (a, b) in ((x0 - 0.04, dl - 0.26), (dr + 0.26, x1 + 0.04)): wall_box(a, b, y0 - 0.04, y0 + 0.4, 0, 1.0, base)
    for cx in (x0, x1):
        wall_box(cx - 0.55, cx + 0.55, y0 - 0.06, y0 + 1.06, 0, h + 0.02, corner); wall_box(cx - 0.55, cx + 0.55, y1 - 1.06, y1 + 0.06, 0, h + 0.02, corner)
    wall_box(dl - 0.25, dl + 0.02, y0 - 0.08, y0 + 1.0, 0, door_h + 0.25, corner); wall_box(dr - 0.02, dr + 0.25, y0 - 0.08, y0 + 1.0, 0, door_h + 0.25, corner)
    wall_box(dl - 0.25, dr + 0.25, y0 - 0.08, y0 + 1.0, door_h, door_h + 0.3, corner)
    wall_box(x0 + t, x1 - t, y0 + t, y1 - t, -0.2, 0.06, PLANKS())
    wall_box(x0 + t + 1, x1 - t - 1, y1 - t - 0.6, y1 - t, 0.06, 2.0, T2("shelf", "planks_dark"))
    wall_box(x0 + t, x1 - t, y0 + t, y1 - t, h - 0.4, h, wall)                                          # ceiling
    wall_box(door_x - 1.2, door_x + 1.2, y0 + 1.6, y0 + 4.6, 0.06, 0.14, wool((215, 60, 40)))             # rug
    box((1.0, 1.0, 0.6), (door_x, (y0 + y1) / 2, h - 0.7), E("glowstone", (255, 215, 130), 4.0), bevel=False, name="glowstone")       # inside: shelf (seen through the door)
    d = y1 - y0 + 2
    for k in range(int(d / 2) + 1):                                                  # stepped gable roof (ridge along x)
        yy0, yy1 = y0 - 1 + k, y1 + 1 - k
        if yy1 - yy0 < 0.9: break
        wall_box(x0 - 1, x1 + 1, yy0, yy1, h + k, h + k + 1, roof)
        if k: wall_box(x0, x1, yy0 + 0.2, yy1 - 0.2, h + k - 1, h + k, wall)
    for (wx, wz, ww, wh) in win:                                                     # windows (frame + glass, lit at night)
        wall_box(wx - ww / 2 - 0.18, wx + ww / 2 + 0.18, y0 - 0.12, y0 + 0.02, wz - 0.18, wz + wh + 0.18, corner)
        g = E("winlit", (255, 196, 120), 3.0) if lit else T2("glass", "glass", None, (0.8, 0.9, 1.05), rough=0.1)
        box((ww, 0.04, wh), (wx, y0 - 0.14, wz + wh / 2), g, bevel=False, name="window")
        box((0.12, 0.05, wh), (wx, y0 - 0.17, wz + wh / 2), corner, bevel=False); box((ww, 0.05, 0.12), (wx, y0 - 0.17, wz + wh / 2), corner, bevel=False)
        for s in (-1, 1): box((ww * 0.2 + 0.2, 0.3, 0.5), (wx + s * 0.0, y0 - 0.35, wz - 0.35), T2("winbox", "planks_dark"), bevel=False) if s == 1 else None
        for k in range(3): flower(wx - ww / 3 + k * ww / 3, y0 - 0.35, [(235, 40, 40), (250, 215, 40), (255, 120, 180)][k], 0.5)
    light("POINT", (door_x, (y0 + y1) / 2, h * 0.6), 1100 if lit else 450, room, 1.5)
    piv = emp("doorpiv", (dl, y0 + 0.5, 0))
    dm = T2("door_" + str(door_w), "planks_dark", None, (1.0, 0.85, 0.7))
    box((door_w - 0.06, 0.24, door_h - 0.04), (door_w / 2, 0, door_h / 2), dm, parent=piv, bevel=False, name="door")
    for z in (0.9, door_h - 0.9): box((door_w - 0.2, 0.3, 0.16), (door_w / 2, 0, z), T2("doortrim", "log"), parent=piv, bevel=False)
    box((0.14, 0.12, 0.14), (door_w - 0.35, -0.2, door_h * 0.48), M("knob", (230, 185, 60), 0.1, 4, 0.3, 0.7), parent=piv, bevel=False)
    if lit: box((door_w * 0.5, 0.05, door_w * 0.4), (door_w / 2, -0.13, door_h * 0.75), E("doorwin", (255, 196, 120), 2.5), parent=piv, bevel=False)
    return piv

def lantern(x, y, z, on=1.0):
    box((0.5, 0.5, 0.6), (x, y, z), E("lanternglow%d" % int(on * 10), (255, 205, 110), 5 * on + 1.2), bevel=False, name="lantern")
    for dz in (0.34, -0.34): box((0.62, 0.62, 0.1), (x, y, z + dz), M("lanternfr", (50, 45, 45), 0.1), bevel=False)
    box((0.1, 0.4, 0.1), (x, y + 0.2, z + 0.45), M("lanternfr", (50, 45, 45), 0.1), bevel=False)
    if on: light("POINT", (x, y - 0.6, z - 0.2), 170 * on, (255, 190, 110), 0.4)

PIPSIGN = (-3.4, -1.8); ROCKSIGN = (4.4, -1.8); BOARD = (1.9, 1.27); BZ = 1.55   # board centre height
def make_sign(tex, loc=(0, 0, 0), rotz=0.0, tilt=0.0, stake=True, name="sign"):
    """standing wooden sign: board (text texture on -Y face) on a stake. origin = stake foot."""
    e = emp(name, loc, (tilt, 0, rotz)); w, h = BOARD; pl = T2("signwood", "planks")
    box((w, 0.12, h), (0, 0, BZ), pl, parent=e, bevel=False, name="board")
    plane(w * 0.995, h * 0.995, (0, -0.062, BZ), IMG("sign_" + tex, f"sign_{tex}.png"), parent=e)
    plane(w * 0.995, h * 0.995, (0, 0.062, BZ), IMG("sign_back", "sign_back.png"), parent=e, rot=(90, 0, 180))
    if stake: box((0.2, 0.2, BZ - h / 2 + 0.3), (0, 0.17, (BZ - h / 2 + 0.3) / 2), T2("signpost", "log"), parent=e, bevel=False)
    return e

def puddle(x, y, w, d):
    box((w, d, 0.02), (x, y, 0.012), BLK("puddle", "water", None, (0.6, 0.75, 1.0), rough=0.03, tile=2.0), bevel=False, name="puddle")

def bush(x, y, s=1.0, seed=0):
    lv = T2("bushleaf", "leaves", None, (0.85, 1.12, 0.7)); rnd = random.Random(seed)
    sbox((2.6 * s, 2.0 * s, 2.0 * s), (x, y, 1.0 * s), lv)
    sbox((1.6 * s, 1.4 * s, 0.6 * s), (x + 0.3 * s, y, 2.2 * s), lv)
    for k in range(3): sbox((0.9 * s, 0.9 * s, 0.9 * s), (x + rnd.uniform(-1.2, 1.2) * s, y + rnd.uniform(-0.6, 0.6) * s, rnd.uniform(0.5, 1.8) * s), lv)

BUSH = (-1.5, -7.6)
def meadow(kind="morning", awning=False, wet=False, lean=0, pip_sign=None, rock_sign=None, rain=False, moon=(-60, 200, 85), nobush=False):
    """the shared world. lean = how many collected signs lean on Pip's wall (day1, day2, day3).
    pip_sign / rock_sign = texture name of the staked sign at each door (None = none). returns dict of objects."""
    sky("rain" if rain else kind, moon); night = kind != "morning"
    W = {}
    sbox((400, 400, 2), (0, 0, -1), T2("grass", "grass_side", "grass_top", (0.95, 1.08, 0.85)))
    pth = T2("path", "path", None, (1.0, 0.97, 0.92))
    sbox((70, 2.2, 1), (0, -4.6, -0.48), pth)
    for dx in (-6, 8): sbox((2.2, 3.0, 1), (dx, -2.7, -0.47), pth)
    sbox((2.4, 1.2, 0.12), (-6, -0.62, 0.06), T2("step", "cobble")); sbox((3.4, 1.2, 0.12), (8, -0.62, 0.06), T2("step", "cobble"))
    W["pdoor"] = house(-10, -2, 0, 8, 6, -6, 2, 4, PLANKS(), T2("oaklog", "log", "log_top"), T2("roofp", "planks_dark", None, (1.0, 0.62, 0.45)),
                       win=((-8.5, 2.4, 1.6, 1.6),), lit=night)
    W["rdoor"] = house(2, 14, 0, 10, 8, 8, 3, 6, T2("spruce", "planks_dark"), T2("sprlog", "log", "log_top", (0.7, 0.55, 0.45)), T2("roofr", "bricks"),
                       base=T2("cob", "cobble"), win=((4.2, 3.4, 2, 2), (11.8, 3.4, 2, 2)), lit=night, room=(255, 180, 110))
    on = 1.0 if night else 0.0
    lantern(-7.7, -0.3, 4.6, on); lantern(-4.4, -0.3, 4.6, on); lantern(10.4, -0.3, 6.4, on)
    if awning:
        lg = T2("awnlog", "log", "log_top"); pl = PLANKS()
        for ax in (-7.25, -4.75): sbox((0.4, 0.4, 4.6), (ax, -1.6, 2.3), lg)
        sbox((3.4, 2.4, 0.4), (-6, -0.95, 4.8), pl); sbox((3.6, 0.3, 0.3), (-6, -2.1, 4.55), lg)
    for i, tx in enumerate(["day1", "day2", "day3"][:lean]):
        make_sign(tx, (-8.9 + 0.5 * i, -0.45 - 0.3 * i, 0), 4 - 5 * i, 11, stake=False, name="leansign")
    if pip_sign: W["psign"] = make_sign(pip_sign, (*PIPSIGN, 0), 0, 0, name="psign")
    if rock_sign: W["rsign"] = make_sign(rock_sign, (*ROCKSIGN, 0), 0, 0, name="rsign")
    if not nobush: bush(*BUSH, 1.0, 3)
    bush(-13.2, -1.5, 0.9, 5); bush(16.0, -1.0, 0.95, 6); bush(0.0, 6.5, 0.8, 7)
    flower_bed(-9.6, -7.9, -2.6, -1.3, 11); flower_bed(10.6, 13.6, -2.6, -1.3, 12)
    flower_bed(-16, -11, -8, -5.8, 13); flower_bed(3, 6, -9.5, -7, 14); flower_bed(12, 17, -9, -6.5, 15)
    av = ((-11, 15, -6, 0.5),)
    flower_bed(-24, -12, -14, -10, 24, 0.25); flower_bed(8, 22, -14, -10, 25, 0.2); flower_bed(-26, -14, 2, 10, 26, 0.15); flower_bed(16, 26, 2, 10, 27, 0.15)
    for (x, y, h, s) in ((-15, 12, 3, 1), (-5, 15, 3, 2), (6, 17, 4, 3), (17, 13, 3, 4), (-19, 1, 3, 5), (21, 2, 3, 6), (-20, -14, 3, 7), (24, -12, 3, 8), (0, 24, 4, 9), (-28, 8, 3, 10), (28, 9, 4, 11)):
        tree2(x, y, h, s)
    fl = PLANKS()
    for fx in range(-26, -11, 2):
        sbox((0.36, 0.36, 1.8), (fx, -9.5, 0.9), fl)
        sbox((2.0, 0.2, 0.22), (fx + 1, -9.5, 1.4), fl); sbox((2.0, 0.2, 0.22), (fx + 1, -9.5, 0.75), fl)
    sbox((9, 6, 1), (17, -16, -0.46), T2("sand", "sand")); sbox((7, 4.4, 1), (17, -16, -0.44), BLK("pond", "water", None, (0.6, 0.85, 1.1), rough=0.05, tile=2.0))
    if wet:
        for (x, y, w, d) in ((-3.0, -3.8, 2.6, 1.4), (-8.6, -3.4, 1.8, 1.2), (1.0, -5.0, 2.2, 1.0), (5.5, -3.6, 1.8, 1.3), (-11.5, -5.6, 2.0, 1.4)): puddle(x, y, w, d)
    if night and not rain:   # fireflies
        rnd = random.Random(31); m = E("firefly", (220, 255, 120), 9)
        for i in range(18):
            x, y = rnd.uniform(-14, 16), rnd.uniform(-12, -3); z = rnd.uniform(0.6, 3.0)
            cpart((x, y, z), (x + rnd.uniform(-1.5, 1.5), y + rnd.uniform(-1.5, 1.5), z + rnd.uniform(0.3, 1.2)), rnd.randint(60, 110), rnd.randint(0, 80), m, 0.09, None, 0.0)
    if rain: rainfall()
    return W

def rainfall(n=420, seed=8, center=(-4, -6), area=(22, 18)):
    rnd = random.Random(seed); m = E("rainstreak", (170, 190, 230), 0.8)
    for i in range(n):
        x = center[0] + rnd.uniform(-area[0] / 2, area[0] / 2); y = center[1] + rnd.uniform(-area[1] / 2, area[1] / 2)
        o = box((0.025, 0.025, 0.9), (x, y, 14), m, bevel=False, name="rain")
        ph = rnd.randint(0, 11); o.location = (x, y, 16); o.keyframe_insert("location", frame=1 + ph)
        o.location = (x - 0.6, y, -0.5); o.keyframe_insert("location", frame=1 + ph + 12); linear(o); cyclic(o)

# ============================================================ acting helpers
def walk(ch, f0, f1, pts, stride=34, arms=None, lean=-5, bob=0.12, tiptoe=False, face=True, sneak=0.0):
    """walk with cycle length matched to speed (no foot sliding). arms=dict(...) overrides the arm swing."""
    seg = [(V(pts[i]), V(pts[i + 1])) for i in range(len(pts) - 1)]
    Ltot = sum((b - a).length for a, b in seg) or 1e-3; n = max(1, f1 - f0)
    leg = 1.6 * ch.root.scale[0]; v = Ltot / n
    cyc = max(10, min(26, 4 * leg * math.sin(R(stride)) / max(v, 1e-4)))
    amp = math.degrees(math.asin(max(0.05, min(0.95, v * cyc / (4 * leg)))))
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / n; dist = t * Ltot; acc = 0
        for a, b in seg:
            sl = (b - a).length
            if acc + sl >= dist - 1e-6:
                u = (dist - acc) / sl if sl else 0; pos = a + (b - a) * u; dirv = b - a; break
            acc += sl
        ch.root.location = pos; ch.root.keyframe_insert("location", frame=f)
        if face and dirv.length > 0.01:
            ch.root.rotation_euler.z = math.atan2(dirv.x, -dirv.y); ch.root.keyframe_insert("rotation_euler", frame=f, index=2)
        ph = (f - f0) / cyc * 2 * math.pi; sw = math.sin(ph); cw = math.cos(ph); kmax = 50 + (20 if tiptoe else 0)
        kw = dict(legL=(amp * sw - sneak, 0, 0), legR=(-amp * sw - sneak, 0, 0),
                  kneeL=(6 + sneak * 1.5 + kmax * max(0.0, cw), 0, 0), kneeR=(6 + sneak * 1.5 + kmax * max(0.0, -cw), 0, 0),
                  chest=(lean, 0, 7 * sw), z=abs(cw) * bob - 0.05 - sneak * 0.011)
        if arms: kw.update(arms)
        else: kw.update(armL=(-amp * sw * 1.05, 0, 4), armR=(amp * sw * 1.05, 0, -4), elbowL=(-22 - 15 * max(0.0, -sw), 0, 0), elbowR=(-22 - 15 * max(0.0, sw), 0, 0))
        pose(ch, f, **kw)
    pose(ch, f1, legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(4, 0, 0), kneeR=(4, 0, 0), z=0)

def door(piv, f0, f1, ang=100, close=None):
    piv.rotation_euler.z = 0; kf(piv, "rotation_euler", f0)
    piv.rotation_euler.z = R(ang * 1.06); kf(piv, "rotation_euler", f1 - 2); piv.rotation_euler.z = R(ang); kf(piv, "rotation_euler", f1)
    if close:
        c0, c1 = close; kf(piv, "rotation_euler", c0); piv.rotation_euler.z = 0; kf(piv, "rotation_euler", c1)

def door_open(piv, ang=100):
    piv.rotation_euler.z = R(ang); kf(piv, "rotation_euler", 1)

def lids(ch, f, closed, ease_=3):
    """hold the eyes closed (blink sheet) from f, or open them."""
    p = ch.blinkp
    if not (p.animation_data and p.animation_data.action): p.scale = (0.001,) * 3; p.keyframe_insert("scale", frame=1)
    p.scale = (1, 1, 1) if closed else (0.001,) * 3; p.keyframe_insert("scale", frame=f)

def calm_head(ch):
    """disable auto look-around (shots direct the head themselves); keeps the organic noise."""
    fxkey(ch, "head", 1, (0, 0, 0))

def look(ch, f, yaw=0, pitch=0, tilt=0):
    pose(ch, f, head=(pitch, tilt, yaw))

SQUAT = dict(legL=(-55, 0, 0), legR=(-55, 0, 0), kneeL=(100, 0, 0), kneeR=(100, 0, 0), z=-0.62)

def hold(obj, ch, f0, f1, grip, hands=0, step=1, rz_off=0.0, tilt=0.0):
    """obj (a parentless empty) follows the hand(s) of ch: world grip point of obj = hand position (0 = midpoint of both)."""
    for f in range(f0, f1 + 1, step):
        if hands == 0: p = (ch.hand(1, f) + ch.hand(-1, f)) / 2
        else: p = ch.hand(hands, f)
        rz = ch.root.matrix_world.to_euler().z + R(rz_off)
        g = mathutils.Matrix.Rotation(rz, 4, "Z") @ mathutils.Matrix.Rotation(R(tilt), 4, "X") @ V(grip)
        obj.location = p - g; obj.rotation_euler = (R(tilt), 0, rz)
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f)

def tears(ch, f0, f1):
    m = E("tear", (90, 170, 255), 1.0); out = []
    for s in (-1, 1):
        for k in range(max(1, (f1 - f0) // 22)):
            d = box((0.07, 0.03, 0.06), (0.30 * s, -0.48, 0.30), m, parent=ch.head, bevel=False, name="tear"); out.append(d)
            st = f0 + k * 22 + (6 if s > 0 else 0)
            d.scale = (0.01,) * 3; kf(d, "scale", 1); kf(d, "scale", st - 1); d.scale = (1, 1, 1); kf(d, "scale", st + 3)
            d.location.z = 0.30; kf(d, "location", st); d.location.z = 0.27; kf(d, "location", st + 18)
            kf(d, "scale", st + 17); d.scale = (0.01,) * 3; kf(d, "scale", st + 19)
    return out

def bread(loc):
    e = emp("bread", loc); m = M("breadc", (215, 145, 60), 0.12, 10, 0.6); t = M("breadt", (160, 95, 35), 0.12, 10, 0.6)
    box((0.62, 0.3, 0.22), (0, 0, 0.11), m, parent=e); box((0.52, 0.24, 0.08), (0, 0, 0.24), t, parent=e, bevel=False)
    for x in (-0.15, 0.05, 0.22): box((0.05, 0.25, 0.03), (x, 0, 0.29), M("breadl", (235, 195, 120)), parent=e, bevel=False)
    return e

def crumbs(f, loc, n=10, seed=0):
    burst(f, V(loc), n, [M("breadc", (215, 145, 60)), M("breadl", (235, 195, 120))], speed=2.5, size=(0.04, 0.09), life=14, grav=9, seed=seed, up=1.5)

def hearts(f, loc, n=5, seed=0, spread=0.5):
    rnd = random.Random(seed); m = E("heartfx", (255, 70, 110), 4.0); out = []
    for i in range(n):
        st = f + i * 4; p0 = V(loc) + V((rnd.uniform(-spread, spread), rnd.uniform(-0.2, 0.2), 0)); e = emp("heart", p0)
        for (x, z, w) in ((-0.09, 0.05, 0.14), (0.09, 0.05, 0.14), (0, -0.04, 0.22), (0, -0.12, 0.12)):
            box((w, 0.05, 0.1), (x, 0, z), m, parent=e, bevel=False)
        e.scale = (0.01,) * 3; kf(e, "scale", 1); kf(e, "scale", st - 1); e.scale = (1.4,) * 3; kf(e, "scale", st + 4); e.scale = (1,) * 3; kf(e, "scale", st + 8)
        kf(e, "location", st); e.location = p0 + V((rnd.uniform(-0.4, 0.4), 0, 1.4)); kf(e, "location", st + 30)
        kf(e, "scale", st + 28); e.scale = (0.01,) * 3; kf(e, "scale", st + 31); out.append(e)
    return out

def ov(img, t0, t1): TL.setdefault("overlays", []).append(dict(img=img, t0=t0, t1=t1))

def turn(ch, f0, f1, a0, a1):
    place(ch, f0, rotz=a0); place(ch, f1, rotz=a1)

# cast.py defines the Minecraft GAME-look setup_render (Standard, look None, exposure 0, DOF off) but never installs it
# into eng, and eng.render_frames looks up eng.setup_render -> install it here so the approved look is actually rendered.
if getattr(_castmod, "setup_render", None) is not None and eng.setup_render is not _castmod.setup_render:
    eng.setup_render = _castmod.setup_render
