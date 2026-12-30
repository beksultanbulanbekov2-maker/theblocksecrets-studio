"""T52: v5.2 CARTOON test - HORIZONTAL 1920x1080, 24 fps, 120 frames (5.0 s).
Beat ("the cake"): Rocky proudly carries a big birthday cake past his wooden house. Pip runs in, too excited to stop,
stumbles and bumps the cake out of Rocky's hands. The cake flies up, both lunge and CATCH it together (squash),
frozen moment of tension, big relieved exhale, relieved laugh holding the cake between them.
Look = albedo + light only (Standard view, no grade / bloom / vignette). Calm blk3 textures, flat colours.
usage: python t52.py -- OUTDIR W H SPP [frames=1,30,60 | all] [part k]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Matrix, Euler, Quaternion
import core
from core import *
from rig import Char
from anim import Perf, Prop, keyc
import world as W

N = 120
# ---------------------------------------------------------------- staging (world metres, ground z = 0, camera looks +Y)
R_START, R1, R2 = (2.4, 1.33), (1.0, 0.52), (0.92, 0.41)      # Rocky: walk in -> stop -> lunge
P_START, P1, PB, P2 = (-2.45, 1.7), (-0.03, 0.25), (-0.50, 0.44), (-0.26, 0.37)   # Pip: run -> bump -> bounce back -> lunge
RY, PY = -60.0, 60.0                     # both cheated 3/4 toward camera
BUMP, CATCH = 34, 51                     # cake leaves Rocky's hands / caught
C2 = V((0.33, 0.22, 0.82))               # catch point (cake centre)
CW, CD, CH = 0.56, 0.50, 0.36            # cake size (x, y, z)
ANCH = V((0.0, -0.455, 1.10))
CAKE_YAW = -6.0                          # final cake yaw (deg): Pip's end turned a little toward him            # cake centre in Rocky's chest rest space (in front of his belly)


def build_world():
    core.set_blk_dir("blk3"); W.TINT.clear(); W.VTINT = 0.03; W.ROUGH52 = 0.92
    FLAT("tuft", (112, 214, 66), 0.85, 0.1); FLAT("stem", (78, 186, 54), 0.85, 0.1); FLAT("leaf", (92, 200, 60), 0.85, 0.1)
    FLAT("fmid", (255, 220, 40), 0.7, 0.1); FLAT("cloud", (255, 255, 255), 0.95, 0.05)
    vx = W.Vox()
    W.ground(vx, -34, 34, -14, 70)
    W.path_line(vx, (-5.5, 7.2), (-4.2, -6), width=2.0)          # path from the house door toward the camera
    W.hills(vx, -34, 34, 22, 70, seed=5, base_y=22, hmax=8)
    W.house(vx, -9, 8, w=7, d=5, h=3)                              # door at x=-6, front face y=8
    trees = [(4, 9, 5), (7, 12, 6), (11, 8, 5), (1, 15, 6), (-12, 11, 5), (14, 13, 6), (9, 17, 6), (-2, 19, 6), (-12, 17, 6),
             (18, 9, 5), (-16, 12, 6), (5, 22, 7), (-7, 24, 7), (16, 21, 7)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    for (x, y) in ((2, 6), (3, 6), (3, 7), (-11, 9), (-11, 10)): vx.set(x, y, 0, "leaves")   # bushes
    vx.set(3, 6, 1, "leaves")
    vx.build("world")
    d = W.Decor(); r = random.Random(11)
    cols = [(250, 50, 50), (255, 214, 30), (255, 255, 255), (70, 120, 255), (255, 110, 196), (255, 146, 24)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    keep = [(R_START[0] + (R1[0] - R_START[0]) * u, R_START[1] + (R1[1] - R_START[1]) * u, 0.75) for u in (0, .25, .5, .75, 1)]
    keep += [(P_START[0] + (P1[0] - P_START[0]) * u, P_START[1] + (P1[1] - P_START[1]) * u, 0.6) for u in (0, .2, .4, .6, .8, 1)]
    keep += [(R2[0], R2[1], 0.8), (PB[0], PB[1], 0.65), (P2[0], P2[1], 0.65), (C2.x, C2.y, 0.55), (0.2, 0.3, 0.9)]
    def clear(x, y): return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep)
    for _ in range(170):
        x = r.uniform(-12, 14); y = r.uniform(-1.6, 16)
        if free(x, y) and clear(x, y):
            c = r.choice(cols)
            for k in range(r.randint(1, 3)):
                xx, yy = x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3)
                if free(xx, yy) and clear(xx, yy): d.flower(xx, yy, c, r)
    # foreground framing: taller flower clumps + grass in the lower corners (kept clear of the actors)
    for (x, y, c) in ((-1.55, -1.25, (250, 50, 50)), (-1.40, -1.40, (255, 214, 30)), (-1.70, -1.05, (255, 255, 255)),
                      (-1.25, -1.15, (255, 110, 196)), (1.85, -1.20, (255, 110, 196)), (2.0, -1.05, (255, 214, 30)),
                      (1.70, -1.38, (70, 120, 255)), (2.15, -1.35, (250, 50, 50))):
        rr = random.Random(int(x * 100 + y * 10)); d.flower(x, y, c, rr)
    for _ in range(420):
        x = r.uniform(-12, 14); y = r.uniform(-2.0, 16)
        if free(x, y) and clear(x, y): d.tuft(x, y, r)
    d.build("decor")
    W.clouds(12, seed=21, z=30, area=(-60, 60, 45, 140))
    return vx


def build_cake():
    """birthday cake prop (origin = centre of the cake body): sponge / jam / sponge / icing + drips, cherries, candle"""
    d = W.Decor(); F = lambda n, c, r=0.8: FLAT("cake_" + n, c, r, 0.12)
    sp, jam, ice, chy = F("sponge", (250, 204, 128)), F("jam", (255, 84, 140)), F("icing", (255, 252, 246), 0.6), F("cherry", (235, 24, 40), 0.45)
    h0 = -CH / 2
    d.box((0, 0, h0 + 0.07), (CW, CD, 0.14), sp); d.box((0, 0, h0 + 0.16), (CW, CD, 0.04), jam)
    d.box((0, 0, h0 + 0.23), (CW, CD, 0.10), sp); d.box((0, 0, h0 + 0.32), (CW + 0.024, CD + 0.024, 0.08), ice)
    for (x, hh) in ((-0.21, 0.07), (-0.08, 0.11), (0.05, 0.06), (0.17, 0.10)):          # icing drips (front/back)
        d.box((x, -CD / 2 - 0.009, h0 + 0.28 - hh / 2 + 0.02), (0.06, 0.018, hh), ice)
        d.box((-x, CD / 2 + 0.009, h0 + 0.28 - hh / 2 + 0.02), (0.06, 0.018, hh), ice)
    for (y, hh) in ((-0.14, 0.08), (0.06, 0.1)):
        d.box((-CW / 2 - 0.009, y, h0 + 0.28 - hh / 2 + 0.02), (0.018, 0.06, hh), ice)
        d.box((CW / 2 + 0.009, -y, h0 + 0.28 - hh / 2 + 0.02), (0.018, 0.06, hh), ice)
    for (x, y) in ((-0.18, -0.15), (0.18, -0.15), (-0.18, 0.15), (0.18, 0.15)): d.box((x, y, CH / 2 + 0.035), (0.07, 0.07, 0.07), chy)
    d.box((0, 0, CH / 2 + 0.07), (0.045, 0.045, 0.14), F("candle", (90, 170, 255), 0.6))
    ob = d.build("cake")
    fl = W.Decor(); m = bpy.data.materials.new("cake_flame"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c8((255, 196, 40)), 1)
    b.inputs["Emission Color"].default_value = (*c8((255, 176, 30)), 1); b.inputs["Emission Strength"].default_value = 6.0
    fl.box((0, 0, CH / 2 + 0.17), (0.04, 0.04, 0.06), m); flo = fl.build("flame"); flo.parent = ob
    flo.visible_shadow = False
    return ob


def ease(t): return smoother(max(0.0, min(1.0, t)))


def cake_free(f, M0):
    """BUMP..end: ballistic pop + spin, catch squash, tension tremble, relief lift, laugh jiggle"""
    p0 = M0.to_translation(); q0 = M0.to_quaternion(); T = CATCH - BUMP
    qend = Euler((0, 0, math.radians(CAKE_YAW))).to_quaternion()   # front face (almost) to camera
    if f <= CATCH:
        u = (f - BUMP) / T; t = (f - BUMP) / FPS; Tt = T / FPS; g = 22.0      # cartoon gravity: high, snappy arc
        vz = (C2.z - p0.z + 0.5 * g * Tt * Tt) / Tt
        A = V((0.16, 0.02))                                            # pops forward-left into the gap (faces stay clear)
        uu = 1 - (1 - u) ** 2.2                                         # leaves Rocky's face line early
        xy = p0.xy * (1 - uu) ** 2 + A * 2 * uu * (1 - uu) + C2.xy * uu * uu
        z = p0.z + vz * t - 0.5 * g * t * t
        wob = Euler((math.radians(-26 * math.sin(math.pi * u)), math.radians(14 * math.sin(math.pi * u * 1.3)), 0)).to_quaternion()
        rot = q0.slerp(qend, ease((u - 0.25) / 0.75)) @ wob
        sc = keyc([(BUMP, 1.0), (BUMP + 2, 1.12), (BUMP + 6, 0.97), (BUMP + 10, 1.0), (CATCH - 2, 1.04), (CATCH, 1.0)])(f)
        S_ = Matrix.Diagonal((1 / math.sqrt(sc), 1 / math.sqrt(sc), sc, 1))
        return Matrix.Translation((xy.x, xy.y, z)) @ rot.to_matrix().to_4x4() @ S_
    dz = keyc([(CATCH, 0), (CATCH + 3, -0.075), (CATCH + 8, 0.012), (CATCH + 12, 0.0), (66, 0.0), (72, -0.012), (80, 0.0)])(f)
    trem = 0.0035 * math.sin(f * 2.1) * (smooth((f - CATCH - 4) / 3) * (1 - smooth((f - 64) / 3)))
    jig = 0.0
    for (tp, a) in getattr(cake_free, "pulses", []):
        x = f - tp
        if -1 <= x <= 9: jig += 0.009 * a * (smooth((x + 1) / 2) if x < 1 else math.exp(-(x - 1) / 2.6))
    sc = keyc([(CATCH, 1.0), (CATCH + 2, 0.84), (CATCH + 5, 1.07), (CATCH + 9, 0.98), (CATCH + 13, 1.0)])(f)
    roll = keyc([(CATCH, 7), (CATCH + 4, -5), (CATCH + 8, 2.5), (CATCH + 13, 0)])(f)
    rot = Euler((0, math.radians(roll), math.radians(CAKE_YAW + trem * 300))).to_quaternion()
    S_ = Matrix.Diagonal((1 / math.sqrt(sc), 1 / math.sqrt(sc), sc, 1))
    return Matrix.Translation((C2.x, C2.y, C2.z + dz + trem + jig)) @ rot.to_matrix().to_4x4() @ S_


def cam_path():
    return [(1, (0.30, -4.7, 1.42), (0.30, 0.5, 1.12), 30),
            (26, (0.28, -4.45, 1.42), (0.28, 0.45, 1.16), 31),
            (40, (0.30, -4.1, 1.44), (0.30, 0.4, 1.26), 32.5),
            (54, (0.34, -3.75, 1.36), (0.34, 0.3, 1.14), 34),
            (120, (0.36, -3.5, 1.32), (0.36, 0.28, 1.1), 35.5)]


def build_scene():
    reset()
    build_world()
    sky(zenith=(60, 150, 255), horizon=(190, 228, 255), light_strength=1.15, cam_strength=1.0)
    sun((58, 0, -28), energy=3.0, rgb=(255, 228, 182), angle=10.0)
    pip = Char("pip", style="v52"); rocky = Char("rocky", style="v52")
    cake = build_cake()
    pr = Perf(rocky, N, R_START, RY, seed=2)
    pp = Perf(pip, N, P_START, PY, seed=1)
    pc = Prop(cake, N)
    pc.anchor(1, BUMP, pr, Matrix.Translation(ANCH))
    pc.free(BUMP + 1, N, cake_free)
    cake_at = lambda f: tuple(pc.est(f).to_translation())

    # ================= ROCKY: proud careful carry -> stops -> sees Pip not stopping -> TAKE -> reach -> lunge+catch -> exhale -> laugh
    pr.walk(-6, 30, R1, ts=9.5, lead="L")
    pr.accent({"chest.pitch": [(1, -5), (30, -5), (34, -2)], "spine.pitch": [(1, -3), (30, -3), (34, 0)]})   # leans back under the weight
    HALF = (CW / 2, CD / 2, CH / 2)
    pr.hold([(1, 1), (BUMP, 1), (BUMP + 3, 0)], pc, {"L": (CW / 2, 0.06, -0.03), "R": (-CW / 2, 0.06, -0.03)}, HALF,
            {"L": (1, 0, 0), "R": (-1, 0, 0)}, until=BUMP)                      # side grip, palms on the cake sides
    pr.look(1, cake_at, 0.5); pr.expr(1, "smile")
    pr.look(16, pp, 0.55); pr.expr(17, "happy"); pr.brow(17, 0.4)
    pr.expr(27, "oh"); pr.brow(27, 0.6)
    pr.take(BUMP, 1.45); pr.expr(BUMP + 1, "shock")
    pr.look(BUMP + 1, cake_at, 0.85)
    pr.pose_layer([(BUMP + 1, 0), (BUMP + 5, 1), (BUMP + 12, 1), (BUMP + 16, 0)],        # arms fly up, reaching for the cake
                  lambda f: {"armL.fwd": 58, "armR.fwd": 52, "armL.abd": 58, "armR.abd": 62, "armL.elbow": 46, "armR.elbow": 52,
                             "armL.twist": -20, "armR.twist": 20})
    pr.expr(42, "eek"); pr.brow(42, 0.5)
    pr.walk(41, 50, R2, ts=6.0, lead="L", face=False)
    pr.crouch([(40, 0), (46, 0.7), (CATCH, 1.0), (CATCH + 12, 0.95), (68, 0.95), (80, 0.85), (120, 0.85)], depth=3.0, lean=5)
    pr.head_pitch_lim = (-22, 3)
    pr.hold([(43, 0), (49, 1), (N + 5, 1)], pc, {"L": (CW / 2, -0.11, -0.01), "R": (CW / 2, 0.11, -0.01)}, HALF,
            {"L": (1, 0, 0), "R": (1, 0, 0)}, approach=0.45)                                    # catch: hands pressed on the +x end
    pr.impact(CATCH, 0.9); pr.expr(CATCH + 1, "worried"); pr.brow(CATCH + 1, 0.8)
    pr.look(CATCH + 2, cake_at, 0.6)
    pr.look(60, (0.1, -0.9, 1.55), 0.4)              # glance toward Pip's side but keep the face up to camera
    pr.accent({"head.pitch": [(60, 0), (70, -9), (82, -7), (95, -4), (120, -4)]})   # counter the exhale/crouch chest drop
    pr.exhale(64, 0.9); pr.expr(70, "phew")
    pr.expr(78, "relief")
    pr.laugh_relief(83, 124, seed=2, amp=0.85, lean=0.5)
    pr.look(84, (0.3, -3.0, 1.6), 0.45)             # laughs out toward the camera side

    # ================= PIP: excited run (arms out for the cake) -> stumble -> bump -> recoil -> lunge+catch -> exhale -> laugh
    pp.walk(-4, 28, P1, ts=6.0, run=True, lead="R")
    pp.look(1, cake_at, 0.6); pp.expr(1, "grin"); pp.brow(2, 0.6)
    pp.pose_layer([(4, 0), (10, 1), (22, 1), (26, 0)],
                  lambda f: {"armL.fwd": 64 + 8 * math.sin(f * 0.9), "armR.fwd": 64 - 8 * math.sin(f * 0.9), "armL.abd": 18, "armR.abd": 18,
                             "armL.elbow": 34, "armR.elbow": 34})
    # skid: can't stop - leans back, arms fling back, then pitches forward and throws the hands out... into the cake
    pp.expr(23, "oh"); pp.brow(23, 0.7)
    pp.pose_layer([(20, 0), (24, 1), (27, 1), (30, 0)],
                  lambda f: {"armL.fwd": -42, "armR.fwd": -38, "armL.abd": 26, "armR.abd": 30, "armL.elbow": 20, "armR.elbow": 24})
    pp.accent({"spine.pitch": [(20, 0), (25, -12), (29, 4), (32, 1), (35, -13), (38, -15), (44, 0)],
               "head.pitch": [(20, 0), (25, 6), (29, -5), (35, -9), (43, 0)], "hips.dz": [(20, 0), (25, -1.6), (30, -0.6), (40, 0)]})
    pp.hold([(27, 0), (BUMP - 2, 1), (BUMP + 1, 1), (BUMP + 5, 0)], pc, {"L": (-0.21, -CD / 2, -0.11), "R": (-0.05, -CD / 2, -0.11)},
            HALF, {"L": (0, -1, 0), "R": (0, -1, 0)}, approach=0.3)                            # stumbling hands bump the cake's front
    pp.impact(BUMP + 1, 1.4); pp.expr(BUMP + 1, "shock"); pp.brow(BUMP + 1, 0.9)   # flinch: squash + duck as the cake flies up
    pp.walk(BUMP + 1, BUMP + 10, PB, ts=4.5, lead="L", face=False)        # bounces back from the bump
    pp.look(BUMP + 2, cake_at, 0.8)
    pp.pose_layer([(BUMP + 2, 0), (BUMP + 6, 1), (BUMP + 10, 1), (BUMP + 14, 0)],     # hands up "uh-oh" (beside the head)
                  lambda f: {"armL.fwd": 40, "armR.fwd": 40, "armL.abd": 62, "armR.abd": 62, "armL.elbow": 100, "armR.elbow": 100,
                             "armL.twist": -40, "armR.twist": 40})
    pp.expr(41, "eek")
    pp.walk(44, 51, P2, ts=5.0, lead="R", face=False)                     # lunge back in
    pp.crouch([(42, 0), (47, 0.8), (CATCH, 1.0), (CATCH + 12, 0.85), (68, 0.85), (80, 0.75), (120, 0.75)], depth=1.5, lean=6)
    pp.head_pitch_lim = (-22, 10)
    pp.hold([(43, 0), (49, 1), (N + 5, 1)], pc, {"L": (-CW / 2, 0.09, -0.01), "R": (-CW / 2, -0.09, -0.01)}, HALF,
            {"L": (-1, 0, 0), "R": (-1, 0, 0)}, approach=0.25)                                  # catch: hands pressed on the -x end
    pp.impact(CATCH, 1.0); pp.expr(CATCH + 1, "worried"); pp.brow(CATCH + 1, 0.9)
    pp.look(CATCH + 2, cake_at, 0.6)
    pp.look(58, (0.3, -1.4, 1.3), 0.45)              # glances up at Rocky but the face stays 3/4 to camera
    pp.exhale(62, 0.7); pp.expr(68, "phew")
    pp.expr(75, "relief")
    pp.laugh_relief(80, 124, seed=1, amp=0.85, lean=0.3)
    pp.look(81, (0.3, -3.0, 1.6), 0.5)

    cake_free.pulses = [(t, 0.5 * a) for (t, a) in pr.pulses + pp.pulses]   # cake jiggles with both laughs
    pr.bake()                                   # Rocky first: the cake is anchored to his chest until the bump
    pp.bake()
    pc.bake()
    cam = Cam(30)
    for (f, loc, look, lens) in cam_path(): cam.at(f, loc, look, lens)
    cam.finish(handheld=0.008, end=N)
    return pip, rocky, pp, pr, pc


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    mode = argv[4] if len(argv) > 4 else "all"
    res = build_scene()
    print("IK unreachable:", res[2].ik_err[:10], res[3].ik_err[:10], flush=True)
    setup_render(Wd, Hd, spp, 1, N, motion_blur=0.22)
    os.makedirs(out, exist_ok=True)
    frames = list(range(1, N + 1)) if mode == "all" else [int(x) for x in mode.split("=")[1].split(",")]
    if len(argv) > 6: frames = [f for f in frames if f % int(argv[6]) == int(argv[5])]
    import time
    for f in frames:
        p = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p + ".tmp.png"
        bpy.ops.render.render(write_still=True)
        os.replace(p + ".tmp.png", p)
        print("FRAME %d %.1fs" % (f, time.time() - t0), flush=True)
