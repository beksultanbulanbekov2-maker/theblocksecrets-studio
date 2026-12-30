"""T5b: v5.1 CARTOON test (120 f, 24 fps, 1080x1920).
Beat: Pip waves "hi". Rocky snaps round (surprise take), answers with a HUGE two-arm wave, gets carried away,
hops toward Pip (anticipation -> stretch -> squash), stumbles on landing, arms windmilling; Pip flinches; both burst out laughing.
Look = albedo + light only (no grade / bloom / vignette; Standard view).
usage: python t5b.py -- OUTDIR W H SPP [frames=1,30,60 | all] [part k]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import core
from core import *
from rig import Char
from anim import Perf
import world as W

N = 120
PIP0 = (-0.3, -0.25); ROCKY0 = (0.62, 1.7)
ROCKY_LAND = (0.46, 1.3); ROCKY_END = (0.36, 1.1)


def build_world():
    core.set_blk_dir("blk2"); W.TINT.clear()
    # cartoon decor palette (pre-cache the names Decor uses)
    FLAT("tuft", (112, 208, 70), 0.7); FLAT("stem", (80, 176, 56)); FLAT("leaf", (96, 192, 62)); FLAT("lily", (70, 170, 56), 0.6)
    FLAT("fmid", (255, 214, 50), 0.5); FLAT("cloud", (255, 255, 255), 0.95, 0.1)
    vx = W.Vox()
    W.ground(vx, -30, 30, -12, 64)
    cells = set()
    for x in range(1, 11):
        for y in range(5, 12):
            dx = (x - 5.8) / 4.6; dy = (y - 8.2) / 3.0
            if dx * dx + dy * dy < 1.0: cells.add((x, y))
    W.pond(vx, cells)
    W.hills(vx, -30, 30, 20, 64, seed=3, base_y=20, hmax=8)
    trees = [(-5, 9, 5), (-2, 13, 6), (3, 15, 5), (11, 11, 6), (14, 16, 5), (-9, 7, 5), (-8, 15, 6), (7, 19, 6),
             (-13, 12, 5), (16, 9, 5), (0, 19, 5), (-4, 22, 6), (19, 18, 6), (-17, 19, 6), (11, 25, 7), (-11, 26, 7)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    vx.set(-3, 4, 0, "leaves"); vx.set(-4, 4, 0, "leaves"); vx.set(-4, 5, 0, "leaves"); vx.set(-4, 4, 1, "leaves")  # bush
    vx.set(12, 6, 0, "leaves"); vx.set(12, 7, 0, "leaves")
    vx.build("world")
    d = W.Decor(); r = random.Random(11)
    cols = [(240, 50, 50), (255, 210, 40), (250, 250, 255), (80, 120, 245), (245, 110, 190), (255, 140, 30)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    keep = [(PIP0[0], PIP0[1], 0.75), (ROCKY0[0], ROCKY0[1], 0.85), (ROCKY_LAND[0], ROCKY_LAND[1], 0.8), (ROCKY_END[0], ROCKY_END[1], 0.8),
            (0.68, 1.2, 0.7)]
    def clear(x, y): return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep)
    for _ in range(300):
        x = r.uniform(-9, 12); y = r.uniform(-2.0, 14)
        if free(x, y) and clear(x, y):
            c = r.choice(cols)
            for k in range(r.randint(2, 4)):
                xx, yy = x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3)
                if free(xx, yy) and clear(xx, yy): d.flower(xx, yy, c, r)
    # foreground framing flowers (lower corners) - keep the characters clear
    for (x, y, c) in ((-0.72, -1.0, (240, 50, 50)), (-0.62, -1.12, (255, 210, 40)), (-0.82, -0.9, (250, 250, 255)),
                      (0.62, -1.05, (245, 110, 190)), (0.72, -0.92, (255, 210, 40)), (0.58, -1.16, (80, 120, 245))):
        d.flower(x, y, c, random.Random(int(x * 100 + y * 10)))
    for _ in range(360):
        x = r.uniform(-12, 14); y = r.uniform(-2.5, 16)
        if free(x, y) and clear(x, y): d.tuft(x, y, r)
    for (x, y) in ((3.4, 7.4), (6.3, 9.1), (5.0, 6.6), (7.7, 7.9)): d.lily(x, y)
    d.build("decor")
    W.clouds(12, seed=21, z=30, area=(-60, 60, 45, 140))
    return vx


def cam_path():
    return [(1, (-0.1, -3.25, 1.0), (0.04, 0.8, 1.15), 33),
            (40, (-0.08, -3.4, 1.03), (0.06, 0.8, 1.2), 33),
            (62, (-0.06, -3.55, 1.08), (0.04, 0.7, 1.22), 33),
            (84, (-0.04, -3.15, 1.0), (0.04, 0.5, 1.05), 34),
            (120, (-0.02, -2.85, 0.96), (0.04, 0.42, 0.99), 34)]


def build_scene():
    reset()
    build_world()
    sky(zenith=(70, 150, 245), horizon=(196, 226, 250), light_strength=0.9, cam_strength=1.0)
    sun((64, 0, -22), energy=3.1, rgb=(255, 222, 172), angle=9.0)
    pip = Char("pip", style="v51"); rocky = Char("rocky", style="v51")
    pp = Perf(pip, N, PIP0, 22, seed=1)
    pr = Perf(rocky, N, ROCKY0, -30, seed=2)
    # ---------------- Pip: "hi!" small wave -> watches Rocky's over-the-top wave -> flinches at the hop -> laughs
    pp.look(1, pr, 0.22)
    pp.expr(1, "smile"); pp.expr(7, "happy")
    pp.wave(6, 34, "L", abd=122, fwd=30)
    pp.expr(36, "oh"); pp.brow(36, 0.5)
    pp.look(36, pr, 0.25)
    pp.take(63, 1.0); pp.expr(64, "shock")
    def flinch(f):   # lean back away from the incoming hop, hands up
        w = smooth((f - 62) / 5) * (1 - smooth((f - 84) / 7))
        return {"spine.pitch": -9 * w, "chest.pitch": -6 * w, "head.pitch": 3 * w, "hips.dy": 0.8 * w}
    pp.add(flinch)
    pp.pose_layer([(62, 0), (67, 1), (82, 1), (88, 0)],
                  lambda f: {"armL.fwd": 62, "armR.fwd": 62, "armL.abd": 24, "armR.abd": 24, "armL.elbow": 96, "armR.elbow": 96,
                             "armL.twist": -30, "armR.twist": 30})
    pp.expr(84, "laugh"); pp.laugh_big(86, 134, hz=4.4)
    pp.look(88, pr, 0.18)
    # ---------------- Rocky: idle humming (looking off right, cheated) -> TAKE -> grin -> huge wave -> hop -> stumble -> laugh
    pr.look(1, (3.0, 0.6, 1.4), 0.35)
    pr.expr(1, "smile")
    pr.look(13, pp, 0.7)
    pr.take(12, 1.25); pr.expr(14, "oh"); pr.expr(21, "grin"); pr.brow(21, 0.6)
    pr.wave_big(22, 56, hz=2.4)
    pr.jump(52, 78, ROCKY_LAND, h=0.42, ant=7, rec=8)      # crouch 52-59, air 59-70, land 70
    pr.expr(58, "grin"); pr.expr(71, "worried"); pr.brow(71, 0.7)
    pr.stumble(70, 94)
    pr.walk(72, 84, ROCKY_END, ts=5.5, lead="L", face=False)
    pr.look(72, pp, 0.6)
    pr.expr(88, "laugh"); pr.laugh_big(89, 136, hz=4.0)
    pp.bake(); pr.bake()
    cam = Cam(30)
    for (f, loc, look, lens) in cam_path(): cam.at(f, loc, look, lens)
    cam.finish(handheld=0.01, end=N)
    return pip, rocky, pp, pr


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    mode = argv[4] if len(argv) > 4 else "all"
    build_scene()
    setup_render(Wd, Hd, spp, 1, N, motion_blur=0.35)
    os.makedirs(out, exist_ok=True)
    frames = list(range(1, N + 1)) if mode == "all" else [int(x) for x in mode.split("=")[1].split(",")]
    if len(argv) > 6: frames = [f for f in frames if f % int(argv[6]) == int(argv[5])]
    import time
    for f in frames:
        p = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME %d %.1fs" % (f, time.time() - t0), flush=True)
