"""SH22 "Low IQ vs High IQ vs GRANDPA IQ" — v5.1 cartoon (624 f, 24 fps, 1080x1920).
usage: python sh22.py -- OUTDIR W H SPP [all | frames=1,30,60 | range=A-B] [k M]   (k M: only frames with f % M == k)
env SH22_THREADS=2 -> fixed render threads."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import core
from core import *
from rig import Char
from anim import Perf, keyc
import world as W
from mathutils import Vector as V, Matrix

N = 624
TP = [float(x) for x in os.environ.get("TEMPLE", "15,120,155,-90").split(",")]
# ---------------------------------------------------------------- layout
PIP0 = (-1.0, 0.3); KAI0 = (1.5, 0.05); GP0 = (0.9, 9.45)
GEM0 = V((0.5, 5.45, 0.78))
WZ = -0.125            # water surface
SHOTS = [  # id, f0, f1
    ("s01", 1, 48), ("s02", 49, 96), ("s03", 97, 150), ("s04a", 151, 184), ("s04b", 185, 216), ("s05", 217, 264),
    ("s06", 265, 372), ("s07", 373, 420), ("s08", 421, 444), ("s09", 445, 540), ("s10a", 541, 575), ("s10b", 576, 600), ("s10c", 601, 624)]
YANK = 404; CATCH = 446; SPL1 = 139; SPL2 = 590
POPS = [297, 321, 345]
TEXTS = [("hook", 3, 48), ("iq5", 51, 96), ("iq160", 219, 264), ("iq9999", 449, 540), ("end", 597, 624)]
EV = {}   # event log for audio


def kf(o, path, f, idx=-1):
    o.keyframe_insert(path, frame=f, index=idx)


def constant(o):
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def box_obj(name, size, mat, loc=(0, 0, 0), origin=(0, 0, 0)):
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2; ox, oy, oz = origin
    vs = [(x - ox, y - oy, z - oz) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me)); o.location = loc; return o


def EMIT(name, rgb, strength=2.0, base=None):
    if name in MATS: return MATS[name]
    m = FLAT(name, base or rgb, 0.4)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Strength"].default_value = strength
    return m


def block_obj(name, tex, center):
    """one textured block (blk2), origin at its centre"""
    vx = W.Vox(); vx.set(0, 0, 0, tex); o = vx.build(name)
    for v in o.data.vertices: v.co -= V((0.5, 0.5, 0.5))
    o.location = center; return o


# ---------------------------------------------------------------- world
def pond_cells():
    cells = set()
    for x in range(-5, 7):
        for y in range(0, 10):
            dx = (x + 0.5 - 0.5) / 4.6; dy = (y + 0.5 - 4.5) / 3.8
            if dx * dx + dy * dy < 1.0: cells.add((x, y))
    for c in ((0, 4), (1, 4), (0, 5), (1, 5)): cells.discard(c)   # island
    return cells


def hills_back(vx, x0, x1, y0, y1, seed=5, top_y=-12, hmax=7):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            ramp = max(0.0, min(1.0, (top_y - y) / 14.0))
            hn = (math.sin(x * 0.15 + ph[0]) + 0.6 * math.sin(x * 0.31 - y * 0.12 + ph[1]) + 0.5 * math.sin(y * 0.23 + ph[2])) / 2.1
            h = int(round(ramp * (hmax * (0.55 + 0.45 * hn))))
            for z in range(0, h): vx.set(x, y, z, "grass" if z == h - 1 else "dirt")


def build_world():
    core.set_blk_dir("blk2"); W.TINT.clear()
    FLAT("tuft", (112, 208, 70), 0.7); FLAT("stem", (80, 176, 56)); FLAT("leaf", (96, 192, 62)); FLAT("lily", (70, 170, 56), 0.6)
    FLAT("fmid", (255, 214, 50), 0.5); FLAT("cloud", (255, 255, 255), 0.95, 0.1)
    vx = W.Vox()
    W.ground(vx, -34, 34, -44, 60)
    cells = pond_cells(); W.pond(vx, cells)
    for (x, y) in ((0, 4), (1, 4), (0, 5), (1, 5)): vx.set(x, y, -2, "dirt")
    W.hills(vx, -34, 34, 22, 60, seed=3, base_y=22, hmax=8)
    hills_back(vx, -34, 34, -44, -12, seed=5, top_y=-13, hmax=7)
    trees = [(-5, 13, 5), (-2, 16, 6), (4, 14, 5), (8, 12, 6), (12, 16, 5), (-9, 11, 5), (-12, 15, 6), (6, 19, 6), (-6, 20, 6),
             (15, 11, 5), (0, 21, 6), (-16, 13, 5),
             (-5, -5, 5), (3, -6, 6), (-9, -3, 5), (8, -4, 5), (0, -10, 6), (-12, -8, 6), (11, -9, 6), (-3, -13, 6), (6, -12, 5),
             (-7, 3, 5), (8, 4, 6), (-8, 8, 5), (9, 8, 5)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    for (x, y, z) in ((-3, -2, 0), (-4, -2, 0), (-4, -1, 0), (-4, -2, 1), (4, -2, 0), (5, -2, 0), (5, -1, 0), (-4, 10, 0), (-5, 10, 0), (5, 10, 0)):
        vx.set(x, y, z, "leaves")   # bushes
    vx.build("world")
    d = W.Decor(); r = random.Random(11)
    cols = [(240, 50, 50), (255, 210, 40), (250, 250, 255), (80, 120, 245), (245, 110, 190), (255, 140, 30)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    keep = [(-1.0, -0.6, 1.25), (-1.0, 0.5, 0.8), (1.0, 0.25, 0.9), (1.5, 0.05, 0.8), (0.5, 0.6, 0.7), (0.9, 9.4, 1.1),
            (0.9, 8.5, 0.9), (0.5, 4.9, 1.6), (0.0, 1.0, 1.0), (-3.0, 0.2, 0.9), (-2.7, 1.0, 0.7), (2.5, -3.1, 1.1)]
    def clear(x, y): return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep)
    for _ in range(380):
        x = r.uniform(-9, 11); y = r.uniform(-4.0, 14)
        if free(x, y) and clear(x, y):
            c = r.choice(cols)
            for k in range(r.randint(2, 4)):
                xx, yy = x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3)
                if free(xx, yy) and clear(xx, yy): d.flower(xx, yy, c, r)
    for _ in range(420):
        x = r.uniform(-12, 13); y = r.uniform(-5, 16)
        if free(x, y) and clear(x, y): d.tuft(x, y, r)
    for (x, y) in ((-2.2, 2.3), (2.9, 3.0), (-1.9, 6.4), (3.2, 6.6), (2.4, 1.6), (-2.8, 4.4)): d.lily(x, y)
    d.build("decor")
    W.clouds(14, seed=21, z=30, area=(-70, 70, -120, 140))
    return vx


# ---------------------------------------------------------------- props / VFX
def gem():
    """blocky pixel diamond (voxel octahedron), spinning + bobbing; sparkles; cyan glow light"""
    s = 0.066
    mats = {0: EMIT("gem_d", (20, 120, 175), 0.12, (25, 150, 200)), 1: EMIT("gem_m", (40, 170, 215), 0.15, (60, 205, 240)),
            2: EMIT("gem_l", (120, 220, 245), 0.2, (150, 240, 255)), 3: EMIT("gem_w", (255, 255, 255), 0.6)}
    vs, fs, fm = [], [], []
    def cube(c, mi):
        i = len(vs)
        for dx in (-s / 2, s / 2):
            for dy in (-s / 2, s / 2):
                for dz in (-s / 2, s / 2): vs.append((c[0] + dx, c[1] + dy, c[2] + dz))
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            fs.append(tuple(i + k for k in q)); fm.append(mi)
    R_ = 3
    for x in range(-R_, R_ + 1):
        for y in range(-R_, R_ + 1):
            for z in range(-R_, R_ + 2):
                zz = z - 0.5
                lim = (R_ + 0.5) - (abs(zz) if zz > 0 else abs(zz) * 0.62)
                if abs(x) + abs(y) <= lim and (abs(x) + abs(y) >= lim - 1.2 or abs(x) == R_ or abs(y) == R_ or abs(zz) > 2.4):
                    t = (x - y) * 0.5 + zz * 0.6
                    mi = 3 if (x == -1 and y == 1 and zz > 0) else (2 if t > 1.2 else (1 if t > -1.2 else 0))
                    cube((x * s, y * s, zz * s), mi)
    me = bpy.data.meshes.new("gem"); me.from_pydata(vs, [], fs); me.update()
    for m in (mats[0], mats[1], mats[2], mats[3]): me.materials.append(m)
    for i, p in enumerate(me.polygons): p.material_index = fm[i]
    g = link(bpy.data.objects.new("gem", me))
    lo = None
    # sparkles (small emissive plus signs orbiting)
    sp_m = EMIT("spark", (255, 255, 240), 4.0)
    sp = []
    for k in range(6):
        e = link(bpy.data.objects.new(f"spark{k}", None)); e.parent = g
        a = box_obj(f"spk{k}a", (0.09, 0.018, 0.018), sp_m); b = box_obj(f"spk{k}b", (0.018, 0.018, 0.09), sp_m)
        a.parent = e; b.parent = e; sp.append(e)
    return g, lo, sp


def gem_anim(g, sp, path):
    """path(f) -> (loc Vector, spin speed factor, visible scale)"""
    for f in range(1, N + 1):
        p, spin, sc = path(f)
        g.location = p; kf(g, "location", f)
        g.rotation_euler = (0, 0, f * 0.11 * spin if spin < 5 else f * 0.11 + (f - YANK) * 0.6); kf(g, "rotation_euler", f)
        g.scale = (sc, sc, sc); kf(g, "scale", f)
        for k, e in enumerate(sp):
            a = k * 1.047 + f * 0.05; rr = 0.42 + 0.06 * math.sin(f * 0.13 + k)
            e.location = (rr * math.cos(a), rr * math.sin(a), 0.25 * math.sin(f * 0.09 + k * 2.1)); kf(e, "location", f)
            tw = max(0.0, math.sin(f * 0.21 + k * 1.7)) ** 2
            e.scale = (tw, tw, tw); kf(e, "scale", f)
            e.rotation_euler = (0, -g.rotation_euler.z * 0, -f * 0.11); kf(e, "rotation_euler", f)
    for o in [g] + sp: constant(o) if False else None


def splash(tag, f0, c, size=1.0, seed=0, n=16):
    """water splash: droplet cubes on ballistic arcs + an expanding ripple ring"""
    r = random.Random(seed); m = FLAT("splash", (235, 248, 255), 0.25); m2 = FLAT("splash2", (150, 215, 245), 0.2)
    for k in range(n):
        o = box_obj(f"{tag}_d{k}", (1, 1, 1), m if k % 3 else m2)
        a = r.uniform(0, 6.28); sp = r.uniform(0.6, 2.0) * size; up = r.uniform(2.6, 4.6) * math.sqrt(size)
        s0 = r.uniform(0.06, 0.12) * size; life = r.randint(12, 18)
        o.scale = (0, 0, 0); o.location = (c[0], c[1], WZ); kf(o, "scale", f0 - 1); kf(o, "location", f0 - 1)
        for i in range(0, life + 1):
            t = i / FPS
            o.location = (c[0] + math.cos(a) * sp * t, c[1] + math.sin(a) * sp * t, WZ + up * t - 9.0 * t * t)
            ss = s0 * (1 - (i / life) ** 2) if o.location.z > WZ - 0.05 else 0.0
            o.scale = (ss, ss, ss); kf(o, "location", f0 + i); kf(o, "scale", f0 + i)
        o.scale = (0, 0, 0); kf(o, "scale", f0 + life + 1)
        constant(o)
    ripple(tag, f0, c, 1.4 * size)


def ripple(tag, f0, c, r1, dur=22):
    me = bpy.data.meshes.new(tag + "_rip"); vs = []; fs = []; n = 24
    for i in range(n):
        a = 6.283 * i / n
        vs += [(math.cos(a) * 0.9, math.sin(a) * 0.9, 0), (math.cos(a), math.sin(a), 0)]
    for i in range(n):
        j = (i + 1) % n; fs.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    me.from_pydata(vs, [], fs); me.update(); me.materials.append(FLAT("ripple", (240, 250, 255), 0.3))
    o = link(bpy.data.objects.new(tag + "_rip", me)); o.location = (c[0], c[1], WZ + 0.012)
    o.scale = (0, 0, 0); kf(o, "scale", f0 - 1)
    for i in range(0, dur + 1):
        u = i / dur; s = 0.25 + (r1 - 0.25) * (1 - (1 - u) ** 2); w = 1 - u
        o.scale = (s, s, max(0.0, w)); kf(o, "scale", f0 + i)
    o.scale = (0, 0, 0); kf(o, "scale", f0 + dur + 1)


def drips(tag, ch_obj_fn, f0, f1, seed=3):
    """falling water drops around a character: ch_obj_fn(f) -> body centre Vector"""
    r = random.Random(seed); m = FLAT("drip", (120, 200, 250), 0.15)
    f = f0
    k = 0
    while f < f1:
        o = box_obj(f"{tag}{k}", (0.045, 0.045, 0.07), m)
        c = ch_obj_fn(f); off = V((r.uniform(-0.22, 0.22), r.uniform(-0.12, 0.12), r.uniform(0.2, 0.9)))
        o.scale = (0, 0, 0); kf(o, "scale", f - 1)
        for i in range(0, 9):
            t = i / FPS; p = c + off; p.z -= 4.9 * t * t
            o.location = p; o.scale = (1, 1, 1) if p.z > 0.02 else (0, 0, 0); kf(o, "location", f + i); kf(o, "scale", f + i)
        o.scale = (0, 0, 0); kf(o, "scale", f + 10); constant(o)
        f += r.randint(3, 6); k += 1


def puff(tag, f0, c, n=8, seed=1):
    r = random.Random(seed); m = FLAT("dust", (245, 240, 228), 0.9)
    for k in range(n):
        o = box_obj(f"{tag}{k}", (1, 1, 1), m); a = r.uniform(0, 6.28); sp = r.uniform(0.5, 1.0)
        o.scale = (0, 0, 0); kf(o, "scale", f0 - 1)
        for i in range(0, 11):
            t = i / FPS; s = 0.09 * (1 - i / 10) + 0.02
            o.location = (c[0] + math.cos(a) * sp * t, c[1] + math.sin(a) * sp * t, c[2] + 0.5 * t); o.scale = (s, s, s)
            kf(o, "location", f0 + i); kf(o, "scale", f0 + i)
        o.scale = (0, 0, 0); kf(o, "scale", f0 + 11)


def rootfx(ch, pivot):
    """parent empty for whole-body offsets (sinking into water, fainting tilt) — pivot = rotation centre"""
    e = link(bpy.data.objects.new(ch.name + "_fx", None)); e.location = pivot
    bpy.context.view_layer.update()
    ch.arm.parent = e; ch.arm.matrix_parent_inverse = e.matrix_world.inverted()
    return e


# ---------------------------------------------------------------- camera (per-frame CONSTANT keys, smooth within each shot)
CAMK = {
    "s01": [(1, (0.5, 6.85, 1.3), (0.35, 0.3, 0.9), 36), (48, (0.5, 6.6, 1.28), (0.35, 0.3, 0.9), 36)],
    "s02": [(49, (-1.25, 2.55, 1.1), (-0.85, 0.2, 1.05), 34), (96, (-1.2, 2.4, 1.08), (-0.95, -0.4, 0.92), 30)],
    "s03": [(97, (-3.4, 3.2, 1.2), (-1.0, -0.9, 0.8), 26), (118, (-3.4, 3.3, 1.2), (-1.0, 0.6, 0.9), 26), (150, (-3.3, 3.5, 1.15), (-1.0, 2.3, 0.35), 26)],
    "s04a": [(151, (-0.55, -1.35, 1.0), (-1.0, 2.2, 0.25), 38), (184, (-0.55, -1.5, 1.0), (-1.0, 1.9, 0.3), 38)],
    "s04b": [(185, (2.6, -3.4, 1.3), (0.1, 1.1, 0.6), 26), (216, (2.55, -3.6, 1.3), (0.4, 0.6, 0.72), 26)],
    "s05": [(217, (1.35, 2.6, 1.25), (1.15, 0.0, 1.05), 28), (264, (1.33, 2.4, 1.25), (1.15, 0.0, 1.07), 28)],
    "s06": [(265, (3.4, 3.2, 1.75), (0.6, 0.6, 0.75), 28), (372, (3.3, 5.2, 1.8), (0.5, 3.0, 0.75), 28)],
    "s07": [(373, (1.45, 7.3, 1.25), (0.5, 4.8, 0.95), 32), (420, (1.42, 7.1, 1.25), (0.5, 4.9, 0.95), 32)],
    "s08": [(421, (3.8, 6.2, 1.0), (0.6, 6.8, 1.7), 24), (444, (3.75, 6.4, 1.0), (0.8, 7.8, 1.6), 24)],
    "s09": [(445, (1.2, 6.95, 1.4), (1.22, 9.4, 1.38), 28), (540, (1.15, 7.05, 1.4), (1.12, 9.4, 1.4), 28)],
    "s10a": [(541, (0.2, 7.35, 1.35), (0.0, 2.6, 0.75), 30), (575, (0.2, 7.2, 1.35), (0.0, 2.6, 0.77), 30)],
    "s10b": [(576, (-0.3, 4.7, 1.0), (-1.0, 0.95, 0.6), 32), (600, (-0.3, 4.6, 0.95), (-1.0, 1.4, 0.3), 32)],
    "s10c": [(601, (0.2, 7.0, 1.35), (0.0, 2.6, 0.8), 30), (624, (0.2, 6.85, 1.35), (0.0, 2.6, 0.82), 30)],
}


CAMFN = {}


def camera():
    d = bpy.data.cameras.new("cam"); d.clip_end = 600; d.clip_start = 0.05; d.sensor_fit = "AUTO"; d.dof.use_dof = False
    o = link(bpy.data.objects.new("cam", d)); S().camera = o
    shake = {}
    for (f, amp, dur) in ((SPL1, 0.05, 9), (SPL2, 0.035, 8), (YANK, 0.03, 6)):
        for i in range(dur): shake[f + i] = amp * (1 - i / dur)
    rnd = random.Random(5)
    for sid, f0, f1 in SHOTS:
        ks = CAMK[sid]
        for f in range(f0, f1 + 1):
            if f <= ks[0][0]: a = b = ks[0]; u = 0
            else:
                a, b = ks[-1], ks[-1]; u = 0
                for k0, k1 in zip(ks, ks[1:]):
                    if f <= k1[0]: a, b = k0, k1; u = smooth((f - k0[0]) / (k1[0] - k0[0])); break
            loc = V(a[1]).lerp(V(b[1]), u); look = V(a[2]).lerp(V(b[2]), u); lens = lerp(a[3], b[3], u)
            if sid in CAMFN: loc, look, lens = CAMFN[sid](f)
            # gentle handheld breath
            t = f / FPS
            look += V((0.012 * math.sin(t * 0.9 + f0), 0, 0.01 * math.sin(t * 1.3 + f0)))
            if f in shake: look += V((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * shake[f]
            dv = look - loc; q = dv.to_track_quat("-Z", "Y")
            o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
            kf(o, "location", f); kf(o, "rotation_quaternion", f)
            d.lens = lens; d.keyframe_insert("lens", frame=f)
    constant(o); constant(d)
    return o


# ---------------------------------------------------------------- performances
def hand_world(ch, sd, f=None):
    if f is not None: S().frame_set(f)
    pb = ch.arm.pose.bones["hand." + sd]
    return ch.arm.matrix_world @ pb.tail


def build_scene():
    reset()
    build_world()
    sky(zenith=(70, 150, 245), horizon=(196, 226, 250), light_strength=0.9, cam_strength=1.0)
    sun((42, 0, 150), energy=3.1, rgb=(255, 222, 172), angle=9.0)
    pip = Char("pip", style="v51"); kai = Char("kai", style="v51"); gp = Char("grandpa", style="v51")
    pp = Perf(pip, N, PIP0, 180, seed=1); pk = Perf(kai, N, KAI0, 180, seed=2); pg = Perf(gp, N, GP0, 0, seed=3)
    g, glo, sparks = gem()
    gem_at = lambda f: V(GEM0)

    # ================= PIP (IQ 5)
    pp.look(1, tuple(GEM0), 0.8); pp.expr(1, "happy")
    pp.take(52, 1.0); pp.expr(54, "grin"); pp.brow(54, 0.6)
    pp.pose_layer([(55, 0), (61, 1), (78, 1), (86, 0)],      # points at the diamond with the outside (left) arm
                  lambda f: {"armL.fwd": 112, "armL.abd": 22, "armL.elbow": 6, "armL.twist": 0, "armL.wrist": -6})
    pp.add(lambda f: {"chest.pitch": -5 * smooth((f - 56) / 6) * (1 - smooth((f - 80) / 6)), "hips.dz": 0})
    pp.look(60, tuple(GEM0), 0.5); pp.expr(70, "smirk"); pp.brow(72, 0.5)
    pp.jump(82, 91, (-1.0, -0.5), h=0.16, ant=3, rec=3, arms=False)   # two cocky hops backwards for a run-up
    pp.jump(91, 100, (-1.0, -1.3), h=0.16, ant=3, rec=3, arms=False)
    pp.look(84, tuple(GEM0), 0.9)
    pp.expr(98, "focus")
    pp.walk(100, 118, (-1.0, 0.6), ts=5.8, run=True)            # RUN
    pp.jump(117, 145, (-1.0, 2.5), h=0.78, ant=5, rec=7)        # off 122, land 138
    pp.expr(121, "grin"); pp.expr(128, "oh"); pp.brow(128, 0.8); pp.expr(132, "shock")
    pp.pose_layer([(127, 0), (130, 1), (138, 1), (142, 0)],      # windmill when he realises
                  lambda f: {"armL.fwd": 90 + 85 * math.sin((f - 127) * 0.75), "armR.fwd": 90 + 85 * math.sin((f - 127) * 0.75 + 3.14),
                             "armL.abd": 35, "armR.abd": 35, "armL.elbow": 25, "armR.elbow": 25})
    # in the water
    pp.look(148, None); pp.expr(149, "angry"); pp.turn(150, 159, 0); pp.brow(149, -0.6)
    pp.add(lambda f: {"head.yaw": 17 * math.sin((f - 151) * 0.9) * smooth((f - 151) / 3) * (1 - smooth((f - 163) / 4)) if 150 < f < 168 else 0.0})
    pp.walk(165, 194, (-1.0, 1.35), ts=8.5)                       # wades back to the bank (faces camera)
    pp.pose_layer([(164, 0), (169, 1), (190, 1), (195, 0)],      # paddling arms (breaststroke)
                  lambda f: {"armL.fwd": 55 + 20 * math.sin((f - 164) * 0.42), "armR.fwd": 55 + 20 * math.sin((f - 164) * 0.42),
                             "armL.abd": 30 + 25 * math.cos((f - 164) * 0.42), "armR.abd": 30 + 25 * math.cos((f - 164) * 0.42),
                             "armL.elbow": 45, "armR.elbow": 45})
    pp.jump(194, 212, (-1.0, 0.3), h=0.55, ant=4, rec=6)        # hops out: off 198, land 206
    pp.add(lambda f: (lambda w: {"hips.roll": 9 * math.sin((f - 209) * 1.6) * w, "chest.roll": -12 * math.sin((f - 209) * 1.6 + 0.6) * w,
                                 "head.roll": 8 * math.sin((f - 209) * 1.6 + 1.2) * w})(smooth((f - 208) / 3) * (1 - smooth((f - 224) / 4))) if 207 < f < 230 else {})
    pp.expr(208, "angry")
    pp.turn(226, 238, 200)
    pp.pose_layer([(232, 0), (240, 1), (300, 1), (308, 0)],      # grumpy fists on hips
                  lambda f: {"armL.abd": 34, "armR.abd": 34, "armL.fwd": -8, "armR.fwd": -8, "armL.elbow": 105, "armR.elbow": 105,
                             "armL.twist": -55, "armR.twist": 55})
    pp.look(240, pk, 0.5)
    pp.expr(300, "oh"); pp.brow(300, 0.6); pp.expr(330, "worried"); pp.expr(362, "sad")
    pp.look(330, pk, 0.6)
    pp.look(398, lambda f: tuple(GEM0), 0.6)
    pp.take(406, 1.0); pp.expr(407, "shock")
    pp.look(410, lambda f: tuple(g.matrix_world.translation), 0.6)
    pp.expr(430, "oh")
    pp.look(445, (0.9, 9.4, 1.4), 0.6)
    pp.take(541, 1.2); pp.expr(542, "shock"); pp.brow(542, 0.9)
    pp.expr(556, "worried")
    pp.walk(556, 572, (-1.0, 0.82), ts=7.0)                       # wobbles to the edge
    pp.add(lambda f: {"chest.roll": 8 * math.sin((f - 556) * 0.55) * smooth((f - 556) / 4), "head.roll": -7 * math.sin((f - 556) * 0.55 + 0.8) * smooth((f - 556) / 4)} if 555 < f < 580 else {})
    for b in (560, 566, 571, 575): pp.blink(b)
    pp.expr(576, "sad")
    pp.pose_layer([(577, 0), (582, 1), (624, 1)], lambda f: {"armL.fwd": 165, "armR.fwd": 165, "armL.abd": 8, "armR.abd": 8, "armL.elbow": 8, "armR.elbow": 8})

    # ================= KAI (IQ 160)
    pk.look(1, tuple(GEM0), 0.8); pk.expr(1, "smirk")
    pk.look(50, pp, 0.45); pk.expr(72, "smirk"); pk.brow(74, 0.7)
    pk.look(100, pp, 0.6)
    pk.take(139, 0.9); pk.expr(140, "oh")
    pk.expr(146, "laugh")
    pk.turn(150, 160, 10)
    pk.look(152, pp, 0.25)
    pk.laugh_big(152, 210, hz=4.2)
    pk.expr(212, "smile")
    pk.turn(212, 222, 180)
    pk.look(214, None)
    pk.pose_layer([(226, 0), (233, 1), (252, 1), (259, 0)],      # taps his temple (right hand, outside)
                  lambda f: {"armR.fwd": TP[0], "armR.abd": TP[1], "armR.elbow": TP[2] + 10 * max(0, math.sin((f - 233) * 0.9)), "armR.twist": TP[3], "armR.wrist": 10})
    pk.expr(230, "smirk"); pk.brow(234, 0.8); pk.brow(244, 0.6)
    pk.add(lambda f: {"head.roll": 6 * smooth((f - 230) / 6) * (1 - smooth((f - 254) / 6))})
    # bridge
    pk.walk(266, 284, (0.5, 0.55), ts=8.0, lead="R")
    pk.turn(284, 290, 180)
    pk.expr(266, "focus")
    def place(f0, pop):
        pk.pose_layer([(f0, 0), (f0 + 5, 1), (pop + 2, 1), (pop + 6, 0)],
                      lambda f: {"armR.fwd": 62, "armR.abd": 8, "armR.elbow": 18, "armR.twist": 0, "armR.wrist": -15})
        pk.add(lambda f: (lambda w: {"spine.pitch": 14 * w, "chest.pitch": 9 * w, "hips.dz": -2.2 * w, "head.pitch": -10 * w})(
            smooth((f - f0) / 5) * (1 - smooth((f - pop - 2) / 5))))
    place(291, POPS[0]); pk.walk(303, 315, (0.5, 1.5), ts=5.0)
    place(315, POPS[1]); pk.walk(327, 339, (0.5, 2.5), ts=5.0)
    place(339, POPS[2]); pk.walk(351, 363, (0.5, 3.5), ts=5.0)
    pk.expr(300, "smirk"); pk.expr(352, "grin")
    pk.look(266, lambda f: (0.5, 5.5, 0.6), 0.5)
    pk.walk(364, 384, (0.5, 4.86), ts=8.0)
    pk.expr(386, "grin"); pk.brow(386, 0.6)
    pk.pose_layer([(385, 0), (390, 1), (397, 1), (400, 0)],      # rubs hands
                  lambda f: {"armL.fwd": 48, "armR.fwd": 48, "armL.abd": -6, "armR.abd": -6, "armL.elbow": 92, "armR.elbow": 92,
                             "armL.twist": -20 + 15 * math.sin((f - 385) * 1.4), "armR.twist": 20 + 15 * math.sin((f - 385) * 1.4)})
    pk.pose_layer([(398, 0), (403, 1), (411, 1), (418, 0)],      # reaches for it
                  lambda f: {"armL.fwd": 82, "armR.fwd": 82, "armL.abd": 6, "armR.abd": 6, "armL.elbow": 8, "armR.elbow": 8})
    pk.look(386, lambda f: tuple(GEM0), 1.0)
    pk.take(405, 1.1); pk.expr(406, "shock")
    pk.add(lambda f: {"spine.pitch": 6 * smooth((f - 403) / 4) * (1 - smooth((f - 414) / 8)), "chest.pitch": 6 * smooth((f - 403) / 4) * (1 - smooth((f - 414) / 8))})
    pk.look(412, (0.9, 9.4, 1.6), 0.45)
    pk.expr(434, "oh")
    pk.look(445, (0.9, 9.4, 1.4), 0.7)
    pk.take(541, 1.1); pk.expr(542, "shock")
    pk.expr(562, "sad")
    pk.add(lambda f: {"chest.pitch": 9 * smooth((f - 560) / 8), "head.pitch": 6 * smooth((f - 560) / 8)} if f > 558 else {})
    pk.look(586, pp, 0.35); pk.take(591, 0.7); pk.expr(592, "oh")
    pk.look(604, None); pk.expr(604, "worried"); pk.brow(604, 0.7)
    pk.pose_layer([(603, 0), (610, 1), (624, 1)],                # worried shrug to camera
                  lambda f: {"armL.abd": 38, "armR.abd": 38, "armL.fwd": 22, "armR.fwd": 22, "armL.elbow": 84, "armR.elbow": 84,
                             "armL.twist": 55, "armR.twist": -55})
    pk.add(lambda f: {"chest.pitch": -9 * smooth((f - 603) / 6), "head.roll": 7 * smooth((f - 605) / 6)} if f > 602 else {})

    # ================= GRANDPA (IQ 9999)
    pg.expr(1, "smirk"); pg.look(1, (0.5, 5.4, 0.6), 0.5)
    rod_fwd = keyc([(1, 52), (YANK - 1, 52), (YANK + 2, 96), (YANK + 8, 80), (CATCH, 74), (CATCH + 6, 60), (600, 60)])
    pg.pose_layer([(1, 1), (624, 1)], lambda f: {"armR.fwd": rod_fwd(f), "armR.abd": 6, "armR.elbow": 32, "armR.twist": 0, "armR.wrist": 6})
    lft = keyc([(1, 0), (CATCH - 9, 0), (CATCH - 2, 74), (CATCH + 4, 64), (CATCH + 9, 150), (CATCH + 26, 152), (CATCH + 36, 66), (624, 62)])
    lab = keyc([(1, 4), (CATCH - 2, 26), (CATCH + 9, 18), (CATCH + 36, 12), (624, 12)])
    lel = keyc([(1, 12), (CATCH - 2, 28), (CATCH + 4, 40), (CATCH + 9, 16), (CATCH + 26, 14), (CATCH + 36, 72), (624, 76)])
    pg.pose_layer([(CATCH - 10, 0), (CATCH - 3, 1), (624, 1)], lambda f: {"armL.fwd": lft(f), "armL.abd": lab(f), "armL.elbow": lel(f), "armL.twist": 0})
    pg.take(YANK, 0.6); pg.take(CATCH, 0.5)
    pg.expr(CATCH + 2, "happy"); pg.expr(CATCH + 14, "grin"); pg.expr(CATCH + 32, "smirk")
    pg.look(CATCH - 20, lambda f: tuple(g.matrix_world.translation), 0.6)
    pg.look(CATCH + 14, None)
    pg.brow(CATCH + 40, 0.8); pg.brow(CATCH + 47, 0.8)
    pg.add(lambda f: {"head.pitch": 12 * math.sin(math.pi * max(0, min(1, (f - 505) / 12))), "chest.pitch": 4 * math.sin(math.pi * max(0, min(1, (f - 505) / 12)))})
    pg.add(lambda f: (lambda w: {"chest.pitch": -3 * w + 2.5 * math.sin((f - 518) * 1.3) * w, "hips.dz": 0.3 * abs(math.sin((f - 518) * 1.3)) * w})(
        smooth((f - 518) / 4) * (1 - smooth((f - 538) / 4))) if 517 < f < 545 else {})
    pg.expr(518, "laugh"); pg.expr(522, "laugh2"); pg.expr(526, "laugh"); pg.expr(530, "laugh2"); pg.expr(536, "smirk")

    for p in (pp, pk, pg): p.bake()
    # root fx for Pip: water dunk 1 (139), hop out (198-203), faint into the pond (578-594)
    fx = rootfx(pip, (-1.0, 0.95, 0.0))
    zk = keyc([(1, 0), (133, 0), (140, -1.12), (146, -0.84), (151, -0.97), (156, -0.95), (198, -0.95), (202, 0.0), (575, 0.0),
               (586, -0.05), (592, -0.55), (598, -0.42), (604, -0.5), (624, -0.47)])
    yk = keyc([(1, 0), (582, 0), (592, 0.3), (624, 0.32)])
    rk = keyc([(1, 0), (577, 0), (580, -4), (588, -92), (591, -98), (595, -94), (624, -95)])
    for f in range(1, N + 1):
        fx.location = (-1.0, 0.95 + yk(f), zk(f)); fx.rotation_euler = (R(rk(f)), 0, 0)
        kf(fx, "location", f); kf(fx, "rotation_euler", f)
    EV["pip_dunk"] = SPL1; EV["pip_faint_splash"] = SPL2

    # ---------------- bridge blocks
    for i, (yc, pf) in enumerate(zip((1.5, 2.5, 3.5), POPS)):
        b = block_obj(f"bridge{i}", "planks", (0.5, yc, -0.5))
        for f, s in ((pf - 1, 0.0), (pf, 0.55), (pf + 2, 1.14), (pf + 4, 0.95), (pf + 6, 1.0)):
            b.scale = (s, s, s); kf(b, "scale", f)
        puff(f"puff{i}", pf + 1, (0.5, yc - 0.45, 0.05), 8, i + 2)

    # ---------------- diamond path (rests over the island, yanked at YANK, flies into Grandpa's left hand at CATCH)
    S().frame_set(CATCH); bpy.context.view_layer.update()
    h_catch = hand_world(gp, "L") + V((0, -0.05, 0.02))
    held = {}
    for f in range(CATCH, N + 1):
        S().frame_set(f); bpy.context.view_layer.update(); held[f] = hand_world(gp, "L") + V((0, -0.05, 0.02))
    def gpath(f):
        if f < YANK:
            return V(GEM0) + V((0, 0, 0.05 * math.sin(f * 0.12))), 1.0, 1.0
        if f < CATCH:
            u = (f - YANK) / (CATCH - YANK); ue = 1 - (1 - u) ** 1.6
            p = V(GEM0).lerp(h_catch, ue); p.z += 2.3 * 4 * ue * (1 - ue)
            return p, 6.0, 1.0
        return held[f], 1.0, 0.78
    gem_anim(g, sparks, gpath)

    # ---------------- fishing rod (bone-parented to Grandpa's right hand) + line
    S().frame_set(1); bpy.context.view_layer.update()
    rod_m = FLAT("rod", (150, 98, 48), 0.6); L_ROD = 1.55
    rod = box_obj("rod", (0.05, L_ROD, 0.05), rod_m, origin=(0, -L_ROD / 2 + 0.02, 0))
    tipm = box_obj("rodtip", (0.03, 0.35, 0.03), FLAT("rodtip", (60, 40, 30)), loc=(0, L_ROD + 0.12, 0)); tipm.parent = rod
    reel = box_obj("reel", (0.1, 0.12, 0.12), FLAT("reel", (120, 125, 135), 0.4), loc=(0.07, 0.25, -0.03)); reel.parent = rod
    pb = gp.arm.pose.bones["hand.R"]; M = gp.arm.matrix_world @ pb.matrix
    hy = (M.to_3x3() @ V((0, 1, 0))).normalized()           # along the hand (towards the fingers)
    fwd = V((0, -1, 0))
    d = (fwd * 0.82 + V((0, 0, 0.57))).normalized()
    base = M.translation + hy * (1.9 * gp.px)
    side = d.cross(V((0, 0, 1))).normalized(); up = side.cross(d)
    rod.matrix_world = Matrix((side, d, up)).transposed().to_4x4()
    rod.location = base
    bpy.context.view_layer.update(); mw = rod.matrix_world.copy()
    rod.parent = gp.arm; rod.parent_type = "BONE"; rod.parent_bone = "hand.R"; rod.matrix_world = mw
    line_m = FLAT("line", (245, 245, 245), 0.5)
    line = box_obj("line", (0.012, 1.0, 0.012), line_m, origin=(0, -0.5, 0))
    for f in range(1, N + 1):
        S().frame_set(f); bpy.context.view_layer.update()
        tip = rod.matrix_world @ V((0, L_ROD + 0.28, 0))
        if YANK <= f < CATCH:
            gp_ = g.matrix_world.translation + V((0, 0, 0.3)); dv = gp_ - tip
            line.location = tip; line.rotation_mode = "QUATERNION"; line.rotation_quaternion = dv.to_track_quat("Y", "Z")
            line.scale = (1, dv.length, 1)
        else:
            line.location = tip; line.scale = (0, 0, 0)
        kf(line, "location", f); kf(line, "rotation_quaternion", f); kf(line, "scale", f)
    constant(line)

    # ---------------- splashes / drips / bubbles
    S().frame_set(SPL1)
    splash("spl1", SPL1, (-1.0, 2.55), 1.15, 3, 18)
    for (f, c, r1) in ((152, (-1.0, 2.5), 0.9), (168, (-1.0, 2.2), 0.7), (178, (-1.0, 1.9), 0.7), (188, (-1.0, 1.6), 0.7)):
        ripple(f"wr{f}", f, c, r1, 18)
    splash("spl3", 199, (-1.0, 1.25), 0.5, 7, 8)
    def pip_c(f):
        S().frame_set(f); return pip.arm.matrix_world.translation.copy()
    drips("pdrip", pip_c, 207, 300, 4)
    splash("spl2", SPL2, (-1.0, 1.9), 1.1, 9, 18)
    ripple("wr_end", 606, (-1.0, 2.0), 1.0, 18)
    for i, pf in enumerate(POPS): EV[f"pop{i}"] = pf
    gl = {}
    for f in range(415, 450):
        S().frame_set(f); gl[f] = g.matrix_world.translation.copy()
    def s08cam(f):   # tracks the flying diamond from the side, slightly behind and below
        p = gl[max(f - 2, 415)]; q = gl[f]
        return p + V((2.1, -1.2, -0.35)), q.lerp(V((0.9, 9.4, 1.0)), 0.25), 26
    CAMFN["s08"] = s08cam
    def track(perf, fx_z=None, k=4):
        def at(f):
            ps = [perf.P(min(N, max(1, f + i))) for i in range(-k, k + 1)]
            p = sum(ps, V((0, 0))) / len(ps)
            z = sum(perf.Z(min(N, max(1, f + i))) + (fx_z(f + i) if fx_z else 0) for i in range(-k, k + 1)) / (2 * k + 1)
            return V((p.x, p.y, z))
        return at
    tp = track(pp, lambda f: zk(min(N, max(1, f))), 3); tk = track(pk, None, 6)
    CAMFN["s03"] = lambda f: (V((-3.0, 0.2, 1.2)).lerp(V((-3.6, 3.3, 1.35)), smooth((f - 97) / 26)), tp(f) + V((0, 0, 0.8)), 28)
    CAMFN["s06"] = lambda f: (tk(f) + V((2.7, 2.4, 1.15)), tk(f) + V((0.0, 0.2, 0.75)), 28)
    cam = camera()
    EV["steps"] = {p.ch.kind: sorted(round(s_["land"], 2) for sd in "LR" for s_ in p.feet[sd]["steps"] if 1 <= s_["land"] <= N and s_.get("kind") != "jump")
                   for p in (pp, pk, pg)}
    EV["jumps"] = {p.ch.kind: [(j["off"], j["land"]) for j in p.jumps] for p in (pp, pk, pg)}
    return pip, kai, gp, pp, pk, pg


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    mode = argv[4] if len(argv) > 4 else "all"
    build_scene()
    setup_render(Wd, Hd, spp, 1, N, motion_blur=0.25)
    S().render.motion_blur_position = "START"   # camera keys are CONSTANT per frame -> no smear across frames/cuts
    if os.environ.get("SH22_THREADS"):
        S().render.threads_mode = "FIXED"; S().render.threads = int(os.environ["SH22_THREADS"])
    os.makedirs(out, exist_ok=True)
    if mode == "all": frames = list(range(1, N + 1))
    elif mode.startswith("range="): a, b = mode.split("=")[1].split("-"); frames = list(range(int(a), int(b) + 1))
    else: frames = [int(x) for x in mode.split("=")[1].split(",")]
    if len(argv) > 6: frames = [f for f in frames if f % int(argv[6]) == int(argv[5])]
    import time, json
    json.dump(EV, open(os.path.join(out, "events.json"), "w"), indent=1)
    for f in frames:
        p = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME %d %.1fs" % (f, time.time() - t0), flush=True)
