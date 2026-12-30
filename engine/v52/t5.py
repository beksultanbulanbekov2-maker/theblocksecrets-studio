"""T5: 5-second rig-v5 test (120 f, 24 fps, 1080x1920).
Pip walks in along a path by a pond, notices Rocky, stops, waves; Rocky turns, laughs, walks over.
usage: python t5.py -- OUTDIR W H SPP [frames=1,30,60 | all] """
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from core import *
from rig import Char
from anim import Perf
import world as W

N = 120


def build_world():
    vx = W.Vox()
    W.ground(vx, -34, 34, -14, 70)
    # pond behind Rocky
    cells = set()
    for x in range(-1, 9):
        for y in range(3, 10):
            dx = (x - 3.6) / 5.4; dy = (y - 6.2) / 3.6
            if dx * dx + dy * dy < 1.0: cells.add((x, y))
    W.pond(vx, cells)
    W.path_line(vx, (-7.5, 8.5), (-0.4, 0.4), 2.0)
    W.hills(vx, -34, 34, 22, 70, seed=2, base_y=24, hmax=8)
    trees = [(-6, 12, 5), (-2, 15, 6), (4, 14, 5), (10, 12, 6), (13, 17, 5), (-11, 9, 5), (-9, 18, 6), (8, 21, 6),
             (-15, 14, 5), (17, 10, 5), (1, 20, 5), (-5, 24, 6), (20, 19, 6), (-19, 21, 6), (12, 27, 7), (-12, 29, 7)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i, z0=z0)
    vx.set(9, 6, 0, "leaves"); vx.set(10, 6, 0, "leaves"); vx.set(-4, 6, 0, "leaves")   # bushes
    ob = vx.build("world")
    d = W.Decor(); r = random.Random(7)
    cols = [(225, 50, 45), (250, 205, 45), (240, 240, 245), (90, 120, 230), (235, 120, 180)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    keep = [(-0.75, 0.9, 1.1), (0.55, 1.05, 1.1), (1.3, 2.0, 1.1), (-1.6, 1.8, 0.9), (-2.4, 2.7, 0.8), (0.9, 1.5, 0.9)]
    def clear_of_actors(x, y): return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep)
    for _ in range(260):
        x = r.uniform(-12, 14); y = r.uniform(-2.2, 16)
        if free(x, y) and clear_of_actors(x, y) and not (-1.0 < x < 0.8 and y < -1.6):
            c = r.choice(cols)
            for k in range(r.randint(1, 3)):
                xx, yy = x + r.uniform(-0.35, 0.35), y + r.uniform(-0.35, 0.35)
                if free(xx, yy) and clear_of_actors(xx, yy): d.flower(xx, yy, c, r)
    for _ in range(320):
        x = r.uniform(-14, 16); y = r.uniform(-4, 18)
        if free(x, y) and clear_of_actors(x, y): d.tuft(x, y, r)
    for (x, y) in ((2.3, 5.4), (5.2, 7.1), (4.1, 4.3), (6.6, 5.6)): d.lily(x + 0.3, y + 0.2)
    d.build("decor")
    W.clouds(16, seed=5)
    return vx


def build_scene():
    reset()
    build_world()
    sky(zenith=(92, 166, 236), horizon=(228, 238, 246), light_strength=0.62, cam_strength=1.0)
    sun((52, 0, -38), energy=2.7, rgb=(255, 247, 232), angle=2.5)
    # ---------------------------------------------------------------- actors
    pip = Char("pip"); rocky = Char("rocky")
    pp = Perf(pip, N, (-3.3, 3.55), 44, seed=1)
    pr = Perf(rocky, N, (1.3, 2.0), 180, seed=2)
    # Pip: already walking in, notices Rocky, stops, cheats toward camera, waves, then laughs along
    pp.walk(-24, 42, (-0.75, 0.9), ts=8.6, lead="R")
    pp.look(1, None); pp.look(16, pr, 0.5)
    pp.expr(1, "neutral"); pp.expr(18, "oh"); pp.expr(30, "happy")
    pp.turn(42, 53, 22, steps=True)
    pp.wave(47, 88, "R")
    pp.expr(92, "laugh"); pp.expr(112, "happy")
    def pip_giggle(f):
        if f < 92 or f > 114: return {}
        t = (f - 92) / FPS; env = smooth((f - 92) / 4) * (1 - smooth((f - 106) / 8))
        b = math.sin(t * 5.6 * 6.283) * env
        return {"chest.pitch": -3 * env + 2.0 * b, "head.pitch": -4 * env - 1.6 * b, "hips.dz": 0.18 * abs(b)}
    pp.add(pip_giggle)
    # Rocky: looks at the pond, hears Pip, head leads -> turn with steps, laughs, walks over
    pr.look(1, (2.4, 5.2, 0.0), 0.6)
    pr.look(34, pp, 1.0)
    pr.expr(1, "neutral"); pr.expr(36, "oh"); pr.blink(38)
    pr.turn(44, 62, -40, steps=True)
    pr.look(60, pp, 0.55)
    pr.expr(60, "happy"); pr.expr(64, "laugh")
    pr.laugh(62, 86)
    pr.expr(88, "happy")
    pr.walk(84, 114, (0.55, 1.05), ts=11.0, lead="R")
    pr.look(90, pp, 0.5)
    pp.bake(); pr.bake()
    # ---------------------------------------------------------------- camera (motivated: follow Pip in, settle on two-shot, push in)
    cam = Cam(26)
    cam.at(1, (-1.0, -2.8, 1.8), (-1.6, 2.4, 0.9))
    cam.at(40, (-0.4, -3.0, 1.8), (-0.5, 1.6, 0.95))
    cam.at(62, (0.05, -3.3, 1.8), (0.05, 1.5, 1.0))
    cam.at(120, (-0.15, -2.85, 1.75), (-0.1, 1.0, 1.02))
    cam.finish(handheld=0.012, end=N)
    return pip, rocky, pp, pr


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    mode = argv[4] if len(argv) > 4 else "all"
    build_scene()
    setup_render(Wd, Hd, spp, 1, N, motion_blur=0.35)
    os.makedirs(out, exist_ok=True)
    frames = range(1, N + 1) if mode == "all" else [int(x) for x in mode.split("=")[1].split(",")]
    if len(argv) > 5: frames = [f for f in frames if f % int(argv[6]) == int(argv[5])] if len(argv) > 6 else frames
    import time
    for f in frames:
        p = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME %d %.1fs" % (f, time.time() - t0), flush=True)
