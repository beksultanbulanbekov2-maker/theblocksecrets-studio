"""SH23 "He Thought He Caught a GIANT Fish" — v5.1 cartoon, 1080x1920 vertical, 24 fps.
usage: python sh23.py -- OUTDIR W H SPP [all | frames=1,30,60 | every=12 | range=a-b] [threads]
Self-contained with core.py / rig.py / anim.py / world.py / calib.json / assets/ next to it."""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import core
from core import *
from rig import Char
from anim import Perf, keyc, spring, angdiff
import world as W
from mathutils import Vector as V, Matrix

N = 636
HERE = os.path.dirname(os.path.abspath(__file__))
CAL = json.load(open(os.path.join(HERE, "calib.json")))
for _k, _v in json.load(open(os.path.join(HERE, "calib_bend.json"))).items(): CAL[_k].update(_v)

# ------------------------------------------------------------------ layout
PB = V((-2.9, 1.6)); RB = V((2.9, 1.6)); GB = V((-6.1, 1.05))
XS = V((0.0, -3.2, -0.38))                   # snag spot under water (both hooks)
GBOB = V((-5.5, -1.5, -0.1))                  # grandpa bobber
BUCKET = V((-5.28, 0.79, 0.0))
def yaw_to(a, b): d = V(b[:2]) - V(a[:2]); return math.degrees(math.atan2(d.x, -d.y))
PYAW = yaw_to(PB, XS); RYAW = yaw_to(RB, XS); GYAW = 18.0
def fwd(yaw): return V((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))))
PF = PB + fwd(PYAW) * 0.30; RF = RB + fwd(RYAW) * 0.30
SHOTS = [(1, 60), (61, 144), (145, 228), (229, 324), (325, 356), (357, 396), (397, 468), (469, 540), (541, 596), (597, 636)]
TANGLE_POS = {}; FISH_POS = {}


# ------------------------------------------------------------------ world
def build_world():
    core.set_blk_dir("blk2"); W.TINT.clear()
    FLAT("tuft", (112, 208, 70), 0.7); FLAT("stem", (80, 176, 56)); FLAT("leaf", (96, 192, 62)); FLAT("lily", (70, 170, 56), 0.6)
    FLAT("fmid", (255, 214, 50), 0.5); FLAT("cloud", (255, 255, 255), 0.95, 0.1)
    vx = W.Vox()
    W.ground(vx, -30, 30, -16, 60)
    cells = set()
    for x in range(-13, 14):
        for y in range(-12, 0):
            if abs(x) >= 11 and y > -1 - 2 * (abs(x) - 10): continue      # pond corners rounded at the far ends
            cells.add((x, y))
    W.pond(vx, cells)
    rb = random.Random(9)
    prof = {(-1, 1): 2, (-1, 2): 3, (-1, 3): 2, (0, 1): 3, (0, 2): 3, (0, 3): 2}
    for (x, y), h in prof.items():
        for z in range(h): vx.set(x, y, z, "cobble" if rb.random() < 0.35 else "stone")
    for (x, y, z) in ((-1, 2, 3), (0, 3, 2), (0, 1, 3), (-1, 1, 2), (-1, 3, 2)): vx.set(x, y, z, "leaves")
    vx.set(-4, 4, 0, "cobble")
    W.hills(vx, -30, 30, 16, 60, seed=4, base_y=16, hmax=8)
    trees = [(-6, 7, 5), (-2, 9, 6), (3, 8, 5), (7, 10, 6), (11, 7, 5), (-10, 6, 5), (-13, 10, 6), (14, 12, 6),
             (0, 14, 5), (-6, 13, 6), (9, 15, 6), (-16, 15, 6), (17, 7, 5), (5, 18, 7), (-9, 20, 7), (-19, 8, 5)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    for (x, y) in ((-4, 5), (-5, 5), (5, 5), (6, 5), (6, 4), (-11, 3), (12, 3)): vx.set(x, y, 0, "leaves")
    vx.build("world")
    d = W.Decor(); r = random.Random(11)
    cols = [(240, 50, 50), (255, 210, 40), (250, 250, 255), (80, 120, 245), (245, 110, 190), (255, 140, 30)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    keep = [(PB.x, PB.y, 1.1), (RB.x, RB.y, 1.1), (GB.x, GB.y, 1.1), (BUCKET.x, BUCKET.y, 0.6), (-3.2, 2.0, 0.9), (3.2, 2.0, 0.9)]
    def clear(x, y): return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep) and not (-3.6 < x < 3.6 and y < 1.3)
    for _ in range(420):
        x = r.uniform(-14, 14); y = r.uniform(0.2, 14)
        if free(x, y) and clear(x, y):
            c = r.choice(cols)
            for k in range(r.randint(2, 4)):
                xx, yy = x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3)
                if free(xx, yy) and clear(xx, yy): d.flower(xx, yy, c, r)
    for _ in range(420):
        x = r.uniform(-15, 15); y = r.uniform(0.1, 16)
        if free(x, y) and clear(x, y): d.tuft(x, y, r)
    for (x, y) in ((-4.2, -2.3), (3.6, -1.6), (5.4, -3.6), (-2.0, -5.5), (2.4, -6.2), (-5.4, -4.2), (7.5, -2.4), (-8.6, -3.0),
                   (1.6, -1.3), (-1.9, -1.4), (-3.4, -0.7), (4.2, -0.7)):
        d.lily(x, y)
    d.build("decor")
    W.clouds(12, seed=21, z=30, area=(-60, 60, 40, 140))
    return vx


# ------------------------------------------------------------------ prop helpers
def boxmesh(name, parts, mats):
    d = W.Decor()
    for (c, s, mi) in parts: d.box(c, s, mats[mi])
    return d.build(name)


def make_curve(name, npts, depth, mat, radii=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = depth; cu.bevel_resolution = 1
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(npts - 1)
    for i, p in enumerate(sp.points):
        p.co = (0, 0, i * 0.1, 1); p.radius = radii[i] if radii else 1.0
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def key_curve(ob, f, pts):
    for p, q in zip(ob.data.splines[0].points, pts):
        p.co = (q.x, q.y, q.z, 1); p.keyframe_insert("co", frame=f)


def key_vis(ob, f, on):
    ob.scale = (1, 1, 1) if on else (0.0005, 0.0005, 0.0005); ob.keyframe_insert("scale", frame=f)


def const_scale(ob):
    for fc in fcurves(ob):
        if fc.data_path == "scale":
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ rod poses (calib.json from calib2.py)
MIRROR = {"pip": True, "rocky": False, "grandpa": False}   # Pip holds the rod on his LEFT side (mirror of the calibrated right-side hold)


def arm_ch(kind, name):
    c = CAL[kind][name]; d = {}
    for sd0 in "LR":
        f_, abd, tw, el = c[sd0]["pose"]
        sd = sd0
        if MIRROR[kind]: sd = "R" if sd0 == "L" else "L"; tw = -tw
        d[f"arm{sd}.fwd"] = f_; d[f"arm{sd}.abd"] = abd; d[f"arm{sd}.twist"] = tw; d[f"arm{sd}.elbow"] = el; d[f"arm{sd}.wrist"] = 6
    return d


def rod_hold(p, kind, sched, crank=None, tr=6.0):
    fr = "L" if MIRROR[kind] else "R"
    P = {k: arm_ch(kind, k) for k in CAL[kind]}
    ks = sorted(sched)
    def ch(f):
        i = 0
        for j, (kf, nm) in enumerate(ks):
            if kf <= f: i = j
        kf, nm = ks[i]; prev = ks[i - 1][1] if i > 0 else nm
        u = smoother((f - kf) / tr) if f >= kf else 1.0
        a, b = P[prev], P[nm]; d = {c: lerp(a[c], b[c], u) for c in a}
        if crank:
            w = crank(f)
            if w > 0:   # right hand cranks the reel in small circles
                t = f / FPS * 2 * math.pi * 3.0
                d[f"arm{fr}.fwd"] += 7 * w * math.sin(t); d[f"arm{fr}.elbow"] += 10 * w * math.cos(t)
        return d
    p.pose_layer([(1, 1.0), (N + 10, 1.0)], ch)


# ------------------------------------------------------------------ performance helpers
def strain(p, f0, f1, amp=1.6, hz=8.0):
    def add(f):
        if f < f0 or f > f1: return {}
        e = smooth((f - f0) / 6) * (1 - smooth((f - f1 + 6) / 6)); s = math.sin(f / FPS * hz * 6.283)
        return {"chest.roll": amp * e * s, "head.roll": -0.6 * amp * e * math.sin(f / FPS * hz * 6.283 + 1)}
    p.add(add)


def lean(p, keys):
    """+forward / -back (deg); pelvis shifts opposite for balance"""
    k = keyc(keys)
    p.add(lambda f: {"spine.pitch": 0.55 * k(f), "chest.pitch": 0.45 * k(f), "head.pitch": -0.45 * k(f), "hips.dy": 0.03 * k(f)})


def sway(p, keys):
    """sideways lean (deg, + = toward the character's own left), whole spine, head counters a little"""
    k = keyc(keys)
    p.add(lambda f: {"hips.roll": 0.2 * k(f), "spine.roll": 0.45 * k(f), "chest.roll": 0.45 * k(f), "head.roll": -0.25 * k(f)})


def author(pip, rocky, gp):
    pp = Perf(pip, N, PB, PYAW, seed=1); pr = Perf(rocky, N, RB, RYAW, seed=2); pg = Perf(gp, N, GB, GYAW, seed=3)
    EV = [("yank", 10), ("both", 30), ("P", 78), ("R", 108), ("P", 140), ("R", 170), ("P", 200), ("R", 242), ("P", 270), ("R", 298)]
    def side(p, me, B, Fp, sch, lk, ex):
        pos = "B"
        for (ev, f) in EV:
            if ev == "yank":
                p.walk(f, f + 8, Fp, ts=5, face=False); pos = "F"
                lk += [(f - 1, 0), (f + 3, 12), (f + 10, 4)]; sch.append((f, "reel")); p.take(f + 1, 1.0)
                ex.append((f + 2, "shock"))
            elif ev == "both" or ev == me:
                if pos == "F": p.walk(f, f + 10, B, ts=6, face=False); pos = "B"
                lk += [(f, 4), (f + 6, -20), (f + 16, -11)]; sch += [(f, "high"), (f + 14, "heave")]
                ex += [(f + 1, "focus" if ev == "both" else "angry"), (f + 10, "focus")]
            else:
                if pos == "B": p.walk(f + 1, f + 9, Fp, ts=5, face=False); pos = "F"
                lk += [(f, -10), (f + 4, 16), (f + 12, -6)]; sch += [(f, "reel"), (f + 12, "heave")]
                ex += [(f + 2, "worried"), (f + 12, "focus")]; p.brow(f + 2, 0.6)
        return pos
    psch = [(1, "hold")]; plk = [(1, 0)]; pex = [(1, "smile")]
    rsch = [(1, "hold")]; rlk = [(1, 0)]; rex = [(1, "smile")]
    posP = side(pp, "P", PB, PF, psch, plk, pex)
    posR = side(pr, "R", RB, RF, rsch, rlk, rex)
    for (p, pos, B, Fp, sch, lk, ex, s, yw) in ((pp, posP, PB, PF, psch, plk, pex, 1, PYAW), (pr, posR, RB, RF, rsch, rlk, rex, -1, RYAW)):
        if pos == "F": p.walk(322, 331, B, ts=6, face=False)
        sch += [(324, "heave"), (330, "reel"), (335, "high"), (350, "heave"), (360, "reel")]
        lk += [(324, -8), (330, 12), (335, -26), (340, -30), (350, -8), (356, 0)]
        ex += [(326, "focus"), (334, "angry"), (342, "shock"), (352, "grin"), (366, "focus")]
        p.take(337, 1.3); p.brow(342, 0.9)
        back = B + fwd(yw) * -0.32
        p.walk(338, 349, back, ts=5, face=False)
        C = V((-2.45 * s, 0.38 if s == 1 else 0.32)); D = V((-0.83 if s == 1 else 0.43, 0.38 if s == 1 else 0.32))
        p.walk(366, 392, C, ts=5.5, face=False)
        lk += [(366, -6), (372, 14), (392, 16)]
        p.turn(392, 400, 80 * s, steps=True)
        p.walk(403, 420, D, ts=4.5, face=False)
        lk += [(401, -6), (418, -8)]
        strain(p, 12, 334); strain(p, 366, 420, amp=2.2, hz=9)
        sch += [(398, "heave"), (420, "bend"), (436, "heave"), (470, "hold")]
    # BONK: both reach the tangle at their feet and bend down to grab it at the same moment -> heads collide
    plk += [(420, -6), (429, 30), (431, 24), (435, -16), (446, -4), (468, 0)]
    rlk += [(420, -6), (429, 64), (431, 54), (435, -18), (446, -5), (468, 0)]
    pex += [(421, "grin"), (430, "shock"), (452, "worried")]; rex += [(421, "grin"), (430, "shock"), (452, "worried")]
    pp.take(430, 1.4); pr.take(430, 1.2); pp.brow(430, 1.0); pr.brow(430, 1.0)
    pp.walk(434, 447, V((-1.3, 0.38)), ts=6, face=False)
    pr.walk(434, 447, V((0.9, 0.32)), ts=6, face=False)
    pp.turn(468, 479, 42); pr.turn(468, 479, -40)
    tang = lambda f: tuple(TANGLE_POS.get(f, V((-0.45, -0.2, 1.8))))
    pp.look(1, XS, 0.5); pr.look(1, XS, 0.5)
    pp.look(344, tang, 0.6); pr.look(344, tang, 0.6)
    pp.look(402, pr, 0.6); pr.look(402, pp, 0.6)
    pp.look(419, tang, 0.9); pr.look(419, tang, 0.9)
    pp.look(470, pr, 0.55); pr.look(470, pp, 0.55)
    pex += [(482, "oh")]; rex += [(484, "oh")]; pp.brow(482, 0.6); pr.brow(484, 0.6)
    pp.look(496, tang, 0.8); pr.look(498, tang, 0.8)
    pex += [(502, "shock"), (518, "worried"), (530, "smile")]; rex += [(503, "shock"), (519, "sad"), (532, "smirk")]
    pp.look(516, pr, 0.55); pr.look(517, pp, 0.55)
    pp.look(560, pg, 0.6); pr.look(562, pg, 0.6)
    pex += [(582, "shock"), (606, "oh")]; rex += [(583, "shock"), (608, "worried")]
    pp.take(581, 0.8); pr.take(582, 0.8)
    for p, lk, ex in ((pp, plk, pex), (pr, rlk, rex)):
        lean(p, lk)
        for (f, e) in ex: p.expr(f, e)
    crank = keyc([(358, 0), (364, 1), (414, 1), (420, 0)])
    rod_hold(pp, "pip", psch, crank); rod_hold(pr, "rocky", rsch, crank)
    # Grandpa
    gsch = [(1, "hold"), (558, "reel"), (561, "high"), (586, "heave"), (600, "hold")]
    pg.expr(1, "smile"); pg.look(1, GBOB, 0.5)
    pg.brow(552, 0.6); pg.expr(552, "oh"); pg.expr(560, "focus")
    pg.look(566, lambda f: tuple(FISH_POS.get(f, BUCKET + V((0, 0, 0.5)))), 0.7)
    lean(pg, [(1, 0), (556, 6), (561, -14), (572, -4), (590, 0)])
    pg.expr(584, "smirk")
    pg.add(lambda f: {"head.pitch": 7 * math.sin(max(0, f - 586) / FPS * 2 * math.pi * 2.2) * smooth((f - 586) / 3) * (1 - smooth((f - 598) / 3))})
    pg.look(600, pp, 0.5); pg.brow(602, 0.6); pg.expr(602, "smile")
    pg.expr(612, "laugh"); pg.laugh_big(612, 640, hz=3.6, hold_belly=False)
    rod_hold(pg, "grandpa", gsch, tr=4.0)
    return pp, pr, pg


# ------------------------------------------------------------------ per-frame props
def hand_grip(ch, sd):
    m = ch.arm.matrix_world @ ch.arm.pose.bones["hand." + sd].matrix
    return m @ V((0, 1.3 * ch.px, 0))


def rod_points(ch, L, bend, pull_dir, n=9):
    """rod passes through the left fist (butt) and the right fist, bends toward the pull"""
    m = MIRROR[ch.kind]
    gl = hand_grip(ch, "R" if m else "L"); gr = hand_grip(ch, "L" if m else "R")
    d = gr - gl
    if d.length < 1e-4: d = V((0, -1, 0.5))
    d.normalize()
    base = gl - d * 0.07
    e = pull_dir - d * pull_dir.dot(d)
    if e.length < 1e-5: e = V((0, 0, -1))
    e.normalize()
    pts = [base]; p = V(base); ds = L / (n - 1); phi = math.radians(60) * bend
    for i in range(1, n):
        s = i / (n - 1); a = phi * s ** 1.7
        p = p + (d * math.cos(a) + e * math.sin(a)) * ds; pts.append(V(p))
    return pts, d


def line_points(a, b, sag, n=12):
    out = []
    for i in range(n):
        u = i / (n - 1); p = a.lerp(b, u); p.z -= sag * 4 * u * (1 - u); out.append(p)
    return out


def build_props():
    M = dict(rod=FLAT("rod", (160, 100, 52), 0.5), line=FLAT("line", (250, 250, 250), 0.35),
             reel=FLAT("reel", (175, 180, 192), 0.35, 0.5), reelr=FLAT("reelr", (230, 60, 40), 0.4), hook=FLAT("hook", (205, 210, 220), 0.3, 0.6),
             knot=FLAT("knot", (250, 250, 250), 0.5), fish=FLAT("fish", (255, 140, 40), 0.45), fish2=FLAT("fish2", (60, 150, 240), 0.45),
             eye=FLAT("fisheye", (20, 20, 30), 0.3), white=FLAT("fishw", (255, 255, 255), 0.3),
             bucket=FLAT("bucket", (150, 156, 166), 0.4, 0.5), bucketd=FLAT("bucketd", (100, 104, 114), 0.5),
             water=FLAT("bwater", (70, 150, 235), 0.1, 0.5), splash=FLAT("splash", (225, 245, 255), 0.2, 0.4),
             ring=FLAT("ring", (240, 250, 255), 0.25, 0.4), star=FLAT("star", (255, 222, 40), 0.4), bob=FLAT("bob", (240, 50, 40), 0.4),
             bobw=FLAT("bobw", (250, 250, 250), 0.4))
    b = M["star"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c8((255, 210, 40)), 1); b.inputs["Emission Strength"].default_value = 1.5
    radii = [1.7, 1.55, 1.4, 1.25, 1.1, 0.95, 0.8, 0.68, 0.56]
    props = {}
    for k in ("pip", "rocky", "grandpa"):
        props[k + "_rod"] = make_curve(k + "_rod", 9, 0.02, M["rod"], radii)
        props[k + "_line"] = make_curve(k + "_line", 12, 0.0065, M["line"])
        props[k + "_reel"] = boxmesh(k + "_reel", [((0, 0, 0), (0.08, 0.08, 0.08), 0), ((0.06, 0, 0), (0.03, 0.1, 0.1), 1)], [M["reel"], M["reelr"]])
    props["tangle"] = boxmesh("tangle", [((0, 0, 0), (0.1, 0.1, 0.1), 0), ((-0.07, 0, -0.08), (0.025, 0.025, 0.13), 1), ((-0.035, 0, -0.145), (0.08, 0.025, 0.025), 1),
                                         ((0.07, 0.01, -0.07), (0.025, 0.025, 0.12), 1), ((0.035, 0.01, -0.13), (0.08, 0.025, 0.025), 1),
                                         ((0.0, 0.0, 0.08), (0.06, 0.06, 0.06), 0)], [M["knot"], M["hook"]])
    props["fish"] = boxmesh("fish", [((0, 0, 0), (0.36, 0.13, 0.2), 0), ((-0.22, 0, 0), (0.08, 0.04, 0.24), 1), ((0.0, 0, 0.12), (0.15, 0.03, 0.05), 1),
                                     ((0.12, -0.067, 0.03), (0.05, 0.01, 0.05), 3), ((0.12, 0.067, 0.03), (0.05, 0.01, 0.05), 3),
                                     ((0.13, -0.072, 0.035), (0.025, 0.01, 0.025), 2), ((0.13, 0.072, 0.035), (0.025, 0.01, 0.025), 2)],
                           [M["fish"], M["fish2"], M["eye"], M["white"]])
    bk = W.Decor()
    bk.box((0, 0, 0.02), (0.46, 0.46, 0.04), M["bucketd"])
    for (c, s) in (((0, -0.21, 0.22), (0.46, 0.04, 0.4)), ((0, 0.21, 0.22), (0.46, 0.04, 0.4)), ((-0.21, 0, 0.22), (0.04, 0.46, 0.4)), ((0.21, 0, 0.22), (0.04, 0.46, 0.4))):
        bk.box(c, s, M["bucket"])
    bk.box((0, 0, 0.32), (0.4, 0.4, 0.02), M["water"])
    for (c, s) in (((0, -0.235, 0.4), (0.48, 0.02, 0.05)), ((0, 0.235, 0.4), (0.48, 0.02, 0.05))): bk.box(c, s, M["bucketd"])
    bucket = bk.build("bucket"); bucket.location = BUCKET; props["bucket"] = bucket
    props["gbob"] = boxmesh("gbob", [((0, 0, 0.0), (0.1, 0.1, 0.07), 0), ((0, 0, 0.06), (0.1, 0.1, 0.05), 1)], [M["bob"], M["bobw"]])
    props["rings"] = []
    for i in range(3):
        parts = [((0, -0.5, 0), (1.0, 0.06, 0.02), 0), ((0, 0.5, 0), (1.0, 0.06, 0.02), 0), ((-0.5, 0, 0), (0.06, 1.0, 0.02), 0), ((0.5, 0, 0), (0.06, 1.0, 0.02), 0)]
        props["rings"].append(boxmesh(f"ring{i}", parts, [M["ring"]]))
    props["splash"] = [boxmesh(f"spl{i}", [((0, 0, 0), (0.09, 0.09, 0.09), 0)], [M["splash"]]) for i in range(16)]
    props["stars"] = [boxmesh(f"star{i}", [((0, 0, 0), (0.12, 0.035, 0.035), 0), ((0, 0, 0), (0.035, 0.035, 0.12), 0), ((0, 0, 0), (0.065, 0.04, 0.065), 0)], [M["star"]])
                      for i in range(8)]
    for o in props["stars"] + props["splash"] + props["rings"]: o.visible_shadow = False
    return props


T_BURST, T_LAND = 336, 356; LAND = V((-0.2, 0.06, 0.06)); F0, F1 = 563, 580


def bake_props(props, pp, pr, pg):
    sc = S(); rng = random.Random(4)
    FB = BUCKET + V((0, 0, 0.42))
    tension = {"pip": keyc([(1, 0.05), (9, 0.05), (11, 1.0), (330, 0.85), (336, 1.0), (338, 0.0), (362, 0.25), (366, 0.8), (416, 0.8), (422, 0.1)]),
               "rocky": keyc([(1, 0.05), (9, 0.05), (11, 1.0), (330, 0.85), (336, 1.0), (338, 0.0), (362, 0.25), (366, 0.8), (416, 0.8), (422, 0.1)]),
               "grandpa": keyc([(1, 0.08), (552, 0.08), (556, 0.5), (560, 0.9), (563, 0.3), (580, 0.1)])}
    Ls = {"pip": 1.55, "rocky": 1.85, "grandpa": 1.7}
    perfs = {"pip": pp, "rocky": pr, "grandpa": pg}
    for f in range(1, N + 1):
        if f <= T_BURST: tp = V(XS)
        elif f <= T_LAND:
            u = (f - T_BURST) / (T_LAND - T_BURST); tp = V(XS).lerp(LAND, u); tp.z = lerp(XS.z, LAND.z, u) + 2.6 * 4 * u * (1 - u)
        else: tp = V(LAND)
        TANGLE_POS[f] = tp
        if f <= F0: fp = GBOB + V((0, 0, -0.25))
        elif f <= F1:
            u = (f - F0) / (F1 - F0); fp = (GBOB + V((0, 0, -0.1))).lerp(FB, u); fp.z += 0.8 * 4 * u * (1 - u)
        else: fp = V(FB)
        FISH_POS[f] = fp
    tips = {k: {} for k in perfs}
    for f in range(1, N + 1):
        sc.frame_set(f)
        for k, p in perfs.items():
            ch = p.ch
            anchor = TANGLE_POS[f] if k != "grandpa" else (GBOB if f <= F0 else FISH_POS[f])
            gr = hand_grip(ch, "L" if MIRROR[k] else "R"); pull = anchor - gr
            pull = pull.normalized() if pull.length > 1e-4 else V((0, 0, -1))
            ten = tension[k](f)
            pts, d = rod_points(ch, Ls[k], (0.12 + 0.88 * ten) if k != "grandpa" else (0.08 + 0.7 * ten), pull)
            tips[k][f] = pts[-1]
            key_curve(props[k + "_rod"], f, pts)
            ro = props[k + "_reel"]; ro.location = pts[0] + d * 0.12 - V((0, 0, 0.06))
            ro.rotation_euler = (0, 0, math.radians(p.Y(f)))
            ro.keyframe_insert("location", frame=f); ro.keyframe_insert("rotation_euler", frame=f)
    lift = keyc([(438, 0.0), (462, 1.0)]); raw = {}
    for f in range(1, N + 1):
        hang = (tips["pip"][f] + tips["rocky"][f]) * 0.5 - V((0, 0, 0.5))
        raw[f] = TANGLE_POS[f].lerp(hang, lift(f))
    comp = [spring([raw[max(1, f)][i] for f in range(N + 1)], 2.2, 0.55) for i in range(3)]
    for f in range(438, N + 1): TANGLE_POS[f] = V((comp[0][f], comp[1][f], comp[2][f]))
    tg = props["tangle"]
    for f in range(1, N + 1):
        tg.location = TANGLE_POS[f]
        tg.rotation_euler = (0.5 * math.sin(f * 0.6) if T_BURST < f < T_LAND + 2 else 0.0, 0, 0.3 * math.sin(f * 0.07))
        tg.keyframe_insert("location", frame=f); tg.keyframe_insert("rotation_euler", frame=f)
        for k in ("pip", "rocky"):
            ten = tension[k](f); a = tips[k][f]; b = TANGLE_POS[f]
            key_curve(props[k + "_line"], f, line_points(a, b, (1 - ten) * 0.06 * (a - b).length + 0.01))
        ten = tension["grandpa"](f); a = tips["grandpa"][f]
        if f <= F0: b = GBOB + V((0, 0, -(0.08 * smooth((f - 550) / 6) if f > 550 else 0) + 0.012 * math.sin(f * 0.25)))
        elif f <= F1 + 3: b = FISH_POS[min(f, F1)] + V((0, 0, 0.1))
        else: b = a + V((0.06 * math.sin(f * 0.2), 0, -0.55))
        key_curve(props["grandpa_line"], f, line_points(a, b, (1 - ten) * 0.08 * (a - b).length + 0.01))
        gb = props["gbob"]; gb.location = b; gb.keyframe_insert("location", frame=f)
        fi = props["fish"]; fi.location = FISH_POS[f]
        if f <= F0: fi.rotation_euler = (0, 0, 0)
        elif f <= F1: u = (f - F0) / (F1 - F0); fi.rotation_euler = (0.0, -1.2 + 2.4 * u, 0.6 + 4 * u)
        else: fi.rotation_euler = (0.0, -1.45, 0.6 + 0.35 * math.sin((f - F1) * 0.9) * math.exp(-(f - F1) / 30))
        fi.keyframe_insert("location", frame=f); fi.keyframe_insert("rotation_euler", frame=f)
    key_vis(props["fish"], 1, False); key_vis(props["fish"], F0, True); const_scale(props["fish"])
    # ripples at the snag spot during the struggle + grandpa's bobber dip
    sched = [f for f in range(12, 334, 9)] + [552, 559]
    for ob in props["rings"]: key_vis(ob, 1, False)
    for i, f0 in enumerate(sched):
        ob = props["rings"][i % 3]; c = XS if f0 < 400 else GBOB; sz = 1.0 if f0 < 400 else 0.6
        for f in range(f0, f0 + 17):
            u = (f - f0) / 16; on = f < f0 + 16; s = (0.25 + sz * u) if on else 0.0005
            ob.location = (c.x, c.y, -0.11); ob.scale = (s, s, 1 if on else 0.0005)
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f)
    for ob in props["rings"]:
        for fc in fcurves(ob):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    bursts = [(11, XS, 6, 1.6), (79, XS, 5, 1.2), (109, XS, 5, 1.2), (141, XS, 5, 1.2), (171, XS, 5, 1.2), (201, XS, 5, 1.2),
              (243, XS, 5, 1.2), (271, XS, 5, 1.2), (299, XS, 5, 1.2), (T_BURST, XS, 16, 2.6), (F0, GBOB, 10, 1.8), (F1, FB, 8, 1.1)]
    spl = props["splash"]
    for o in spl: key_vis(o, 1, False)
    for (f0, c, n, spd) in bursts:
        z0 = -0.1 if c.z < 0 else c.z + 0.02; floor = -0.12 if c.z < 0 else c.z - 0.1
        for j in range(n):
            o = spl[j]; a = rng.uniform(0, 6.283); v = rng.uniform(0.4, 1.0) * spd * 0.6; vz = rng.uniform(0.7, 1.0) * spd
            key_vis(o, f0, True)
            for k in range(15):
                t = k / FPS
                o.location = (c.x + math.cos(a) * v * t, c.y + math.sin(a) * v * t, max(floor, z0 + vz * t - 4.9 * t * t))
                o.keyframe_insert("location", frame=f0 + k)
            key_vis(o, f0 + 15, False)
    for o in spl: const_scale(o)
    ST0, ST1 = 431, 512
    for i, o in enumerate(props["stars"]):
        ch = pp.ch if i < 4 else pr.ch; ph = (i % 4) * math.pi / 2
        key_vis(o, 1, False); key_vis(o, ST0, True); key_vis(o, ST1, False)
        for f in range(ST0, ST1 + 1):
            sc.frame_set(f)
            hb = ch.arm.matrix_world @ ch.arm.pose.bones["head"].matrix @ V((0, 8.6 * ch.px, 0))
            a = ph + 4.2 * (f - ST0) / FPS * (1 if i < 4 else -1); r = 0.34 * (ch.px / 0.047) ** 0.5
            o.location = hb + V((math.cos(a) * r, math.sin(a) * r * 0.8, 0.06 * math.sin(a * 2)))
            o.keyframe_insert("location", frame=f)
        const_scale(o)


# ------------------------------------------------------------------ cameras
def cam_rel(tgt, az, dist, h):
    return V((tgt[0] + math.sin(math.radians(az)) * dist, tgt[1] - math.cos(math.radians(az)) * dist, h)), V(tgt)


def cam_keys():
    P = (PB.x + 0.2, PB.y - 0.25, 1.0); Rk = (RB.x - 0.25, RB.y - 0.3, 1.35); G = (GB.x + 0.3, GB.y - 0.2, 1.15)
    s = []
    c0, l0 = cam_rel(P, PYAW + 32, 2.8, 1.32); c1, l1 = cam_rel(P, PYAW + 30, 2.4, 1.3)
    s.append([(1, c0, l0, 34), (60, c1, l1, 34)])
    c0, l0 = cam_rel((P[0], P[1], 0.95), PYAW + 18, 3.5, 0.7); c1, l1 = cam_rel((P[0], P[1], 0.95), PYAW + 14, 3.15, 0.74)
    s.append([(61, c0, l0, 30), (144, c1, l1, 30)])
    c0, l0 = cam_rel(Rk, RYAW - 20, 3.5, 1.45); c1, l1 = cam_rel(Rk, RYAW - 17, 3.15, 1.42)
    s.append([(145, c0, l0, 30), (228, c1, l1, 30)])
    s.append([(229, V((0.0, -4.5, 2.3)), V((0.0, 0.2, 0.75)), 18), (324, V((0.0, -5.6, 4.6)), V((0.0, -0.4, 0.3)), 18)])
    s.append([(325, V((0.0, -4.8, 1.8)), V((0.0, 0.3, 0.9)), 18), (356, V((0.0, -4.6, 1.75)), V((0.0, 0.3, 0.9)), 18)])
    s.append([(357, V((-1.2, -2.6, 1.15)), V((-2.75, 1.0, 0.95)), 26), (396, V((-1.0, -2.3, 1.1)), V((-2.3, 0.5, 0.95)), 26)])
    s.append([(397, V((-0.25, -3.9, 1.0)), V((-0.25, 0.45, 1.05)), 24), (468, V((-0.2, -3.6, 1.0)), V((-0.2, 0.45, 1.05)), 24)])
    s.append([(469, V((-0.2, -4.6, 1.2)), V((-0.2, 0.4, 1.1)), 24), (540, V((-0.2, -4.3, 1.18)), V((-0.2, 0.4, 1.08)), 24)])
    c0, l0 = cam_rel(G, GYAW + 48, 3.0, 1.35); c1, l1 = cam_rel(G, GYAW + 45, 2.7, 1.3)
    s.append([(541, c0, l0, 30), (596, c1, l1, 30)])
    s.append([(597, V((-0.15, -4.4, 1.2)), V((-0.15, 0.4, 1.12)), 24), (636, V((-0.15, -4.2, 1.18)), V((-0.15, 0.4, 1.1)), 24)])
    return s


def build_camera():
    cam = Cam(30); shots = cam_keys()
    for sh in shots:
        for (f, loc, look, lens) in sh: cam.at(f, loc, look, lens)
    last = {sh[-1][0] for sh in shots}
    for o in (cam.o, cam.t, cam.d):
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) in last: kp.interpolation = "CONSTANT"
                else: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    return cam


def build_scene():
    reset()
    build_world()
    sky(zenith=(70, 150, 245), horizon=(196, 226, 250), light_strength=0.9, cam_strength=1.0)
    sun((58, 0, -28), energy=3.1, rgb=(255, 222, 172), angle=9.0)
    pip = Char("pip", style="v51"); rocky = Char("rocky", style="v51"); gp = Char("grandpa", style="v51")
    pp, pr, pg = author(pip, rocky, gp)
    pp.bake(); pr.bake(); pg.bake()
    props = build_props()
    bake_props(props, pp, pr, pg)
    build_camera()
    return pip, rocky, pp, pr, pg, props


def frame_list(mode):
    if mode == "all": return list(range(1, N + 1))
    if mode.startswith("every="): return list(range(1, N + 1, int(mode.split("=")[1])))
    if mode.startswith("range="): a, b = mode.split("=")[1].split("-"); return list(range(int(a), int(b) + 1))
    return [int(x) for x in mode.split("=")[1].split(",")]


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    mode = argv[4] if len(argv) > 4 else "all"; thr = int(argv[5]) if len(argv) > 5 else 0
    build_scene()
    setup_render(Wd, Hd, spp, 1, N, motion_blur=0.25)
    try: S().render.motion_blur_position = "START"
    except Exception: pass
    if thr: S().render.threads_mode = "FIXED"; S().render.threads = thr
    os.makedirs(out, exist_ok=True)
    import time
    for f in frame_list(mode):
        p = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME %d %.1fs" % (f, time.time() - t0), flush=True)
