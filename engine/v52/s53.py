"""S53: v5.3 STYLE TEST stills - classic Minecraft-look world (own 16x16 pixel textures, assets/blk4) + cartoon faces.
usage: python s53.py -- OUT.png still1|still2 W H SPP"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import core
from core import *
from rig import Char
from anim import Perf
import world as W
import rig
rig.EX52["excited"] = ("laugh", "up", "open", 0.7)     # open-mouth grin with open eyes

STY = os.environ.get("CHARSTYLE", "v53"); VAR = os.environ.get("SKINVAR", "B")
PATH_X = (-6, -5)          # 2-wide dirt path (x cells) from the door toward the camera


class UVBoxes:
    """textured boxes with 16 px / block UVs (fences, torch sticks) - crisp pixels like the blocks"""
    def __init__(self): self.v, self.f, self.uv, self.fm, self.mats = [], [], [], [], []
    def box(self, c, s, mat):
        if mat not in self.mats: self.mats.append(mat)
        mi = self.mats.index(mat); cx, cy, cz = c; hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        P = lambda dx, dy, dz: (cx + dx * hx, cy + dy * hy, cz + dz * hz)
        faces = [((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1), s[0], s[1]), ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1), s[0], s[1]),
                 ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1), s[0], s[2]), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1), s[0], s[2]),
                 ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1), s[1], s[2]), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1), s[1], s[2])]
        for (a, b, c_, d, uw, vh) in faces:
            i = len(self.v); self.v += [P(*a), P(*b), P(*c_), P(*d)]; self.f.append((i, i + 1, i + 2, i + 3)); self.fm.append(mi)
            u0 = 0.37; self.uv += [(u0, 0.1), (u0 + uw, 0.1), (u0 + uw, 0.1 + vh), (u0, 0.1 + vh)]
    def build(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = self.uv[lp.vertex_index]
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fm[i]
        return link(bpy.data.objects.new(name, me))


def emis(name, rgb, strength):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
    b.inputs["Emission Strength"].default_value = strength; MATS[name] = m; return m


def build_world():
    W.STYLE53 = True
    vx = W.Vox()
    W.ground(vx, -40, 40, -16, 90)
    # gentle blocky terrain: a 1-high grass terrace on the right with a 2-high step behind it
    r = random.Random(4)
    for x in range(3, 30):
        for y in range(2, 26):
            edge = 3 + int(1.5 * math.sin(y * 0.6)) + (1 if r.random() < 0.15 else 0)
            if x >= edge: vx.set(x, y, 0, "grass"); vx.set(x, y, -1, "dirt")
            if x >= edge + 6 and y >= 8: vx.set(x, y, 1, "grass"); vx.set(x, y, 0, "dirt")
    for x in range(-40, -14):
        for y in range(4, 30):
            if x <= -15 - int(2 * math.sin(y * 0.5)) - 1: vx.set(x, y, 0, "grass"); vx.set(x, y, -1, "dirt")
    W.hills(vx, -40, 40, 30, 90, seed=5, base_y=30, hmax=9)
    # pond (front right): water one block deep, sand rim
    pond = [(x, y) for x in range(4, 9) for y in range(-6, -2) if not (x in (4, 8) and y in (-6, -3))]
    for (x, y) in pond: vx.set(x, y, -1, "water"); vx.set(x, y, -2, "sand")
    for (x, y) in pond:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) not in pond and vx.get(x + dx, y + dy, -1) == "grass" and r.random() < 0.8: vx.set(x + dx, y + dy, -1, "sand")
    # house + dirt path from its door toward the camera
    W.house53(vx, -8, 8, w=7, d=5, h=3, door_x=-5)
    for y in range(-16, 8):
        for x in PATH_X + ((-7,) if y in (2, 3, -4) else ()) + ((-4,) if y in (5, -1, -9) else ()):
            if vx.get(x, y, -1) == "grass": vx.set(x, y, -1, "path")
    vx.set(-5, 7, -1, "path"); vx.set(-6, 7, -1, "path")
    trees = [(-12, 4, 5), (-14, 12, 6), (-1, 15, 5), (3, 20, 6), (10, 6, 5), (14, 12, 6), (8, 16, 5), (-10, 19, 6), (18, 7, 5),
             (20, 16, 6), (-19, 8, 5), (-4, 24, 6), (12, 24, 6), (-17, 20, 6), (3, 9, 4)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    for (x, y) in ((-2, 6), (-1, 6), (-9, 6), (2, 1)): vx.set(x, y, 0, "leaves")   # bushes
    vx.build("world")
    # fence along the left of the path + around a small garden, torch posts
    plank = W.BLK4("planks"); fb = UVBoxes()
    def post(x, y, z=0.0): fb.box((x, y, z + 0.75), (0.25, 0.25, 1.5), plank)
    fx = -7.0
    ys = [y + 0.5 for y in range(-5, 6) if y not in (2, 3)]
    for y in ys: post(fx + 0.5, y)
    for a, b in zip(ys, ys[1:]):
        if b - a > 1.01: continue
        for zz in (0.55, 1.1): fb.box((fx + 0.5, (a + b) / 2, zz), (0.125, 1.0, 0.19), plank)
    # torch on the post next to the path + one beside the door
    fb.box((fx + 0.5, 5.5, 1.5 + 0.3), (0.125, 0.125, 0.6), W.BLK4("log"))
    fb.box((-3.5, 7.88, 2.2), (0.125, 0.125, 0.6), W.BLK4("log"))
    fb.build("fence")
    tf = UVBoxes(); fl = emis("torch_flame", (255, 200, 70), 18.0)
    tf.box((fx + 0.5, 5.5, 2.16), (0.14, 0.14, 0.14), fl); tf.box((-3.5, 7.88, 2.56), (0.14, 0.14, 0.14), fl)
    tf.build("torch_flames")
    for (p, e) in (((fx + 0.5, 5.5, 2.3), 18), ((-3.5, 7.6, 2.7), 18)):
        L = bpy.data.lights.new("torch", "POINT"); L.energy = e; L.color = c8((255, 190, 110)); L.shadow_soft_size = 0.1
        o = link(bpy.data.objects.new("torch", L)); o.location = p
    # flowers + tall grass sprites
    sp = W.Sprites(); fl_names = ["poppy", "dandelion", "cornflower", "oxeye"]
    def free(x, y):
        z = 0
        while vx.get(math.floor(x), math.floor(y), z) is not None: z += 1
        under = vx.get(math.floor(x), math.floor(y), z - 1)
        return (z if under == "grass" else None)
    keep = [(-5.5, 1.8, 1.6), (-0.5, -5.5, 3.2), (-4.6, -2.4, 1.6)]
    for _ in range(650):
        x = r.uniform(-20, 24); y = r.uniform(-9, 26)
        if any(math.hypot(x - a, y - b) < rr for (a, b, rr) in keep): continue
        z = free(x, y)
        if z is None: continue
        cx, cy = math.floor(x) + 0.5, math.floor(y) + 0.5
        if r.random() < 0.3: sp.add(cx, cy, z, r.choice(fl_names), 1.0, r.uniform(0.6, 1.0))
        else: sp.add(cx, cy, z, "tallgrass", 1.0, r.uniform(0.6, 1.0))
    sp.build("sprites")
    L = bpy.data.lights.new("inside", "POINT"); L.energy = 60; L.color = c8((255, 196, 120)); L.shadow_soft_size = 0.5
    o = link(bpy.data.objects.new("inside", L)); o.location = (-5.0, 10.5, 2.4)
    W.clouds(30, seed=21, z=26, area=(-70, 70, 36, 130))
    return vx


def noblink(*chars):
    for ch in chars:
        o = ch.blinkp; o.animation_data_clear(); o.scale = (0.001,) * 3


def light():
    sky(zenith=(104, 158, 252), horizon=(196, 222, 255), light_strength=0.9, cam_strength=1.0)
    sun((52, 0, -32), 3.4, (255, 240, 214), angle=5)


def still1():
    pip = Char("pip", (-6.0, 3.6), 0, style=STY, skinvar=VAR); rocky = Char("rocky", (-4.45, 3.9), 0, style=STY, skinvar=VAR)
    for c in (pip, rocky): c.head_s = 1.0
    N = 40
    pp = Perf(pip, N, (-6.0, 3.6), 14, seed=2); pr = Perf(rocky, N, (-4.45, 3.9), -10, seed=3)
    pp.walk(-8, 40, (-5.85, 0.3), ts=6.5, lead="R"); pr.walk(-8, 40, (-4.35, 0.6), ts=8.5, lead="L")
    pp.look(1, pr, 0.7); pp.expr(2, "grin"); pp.brow(1, 0.5)
    pp.pose_layer([(1, 1), (40, 1)], lambda f: {"armR.fwd": 70 + 6 * math.sin(f * 0.5), "armR.abd": 24, "armR.elbow": 70, "armR.twist": -10})
    pr.look(1, (-0.6, -5.4, 2.0), 0.6); pr.expr(2, "smile"); pr.brow(1, 0.35)   # face 3/4 to camera
    pp.bake(); pr.bake(); noblink(pip, rocky)
    cam = Cam(26); cam.at(1, (-0.6, -5.4, 2.3), (-5.0, 4.0, 1.75), 25); cam.at(40, (-0.6, -5.4, 2.3), (-5.0, 4.0, 1.75), 25); cam.finish(end=N)
    return 30


def still2():
    pip = Char("pip", (-5.65, 0.35), 0, style=STY, skinvar=VAR); rocky = Char("rocky", (-4.25, 0.7), 0, style=STY, skinvar=VAR)
    for c in (pip, rocky): c.head_s = 1.0
    N = 30
    pp = Perf(pip, N, (-5.65, 0.35), 18, seed=2); pr = Perf(rocky, N, (-4.25, 0.7), -26, seed=3)
    pp.expr(2, "excited"); pp.brow(1, 1.0); pp.look(1, pr, 0.3)
    pp.pose_layer([(1, 1), (30, 1)], lambda f: {"armL.fwd": 20, "armR.fwd": 30, "armL.abd": 130, "armR.abd": 118,
                                                "armL.elbow": 40, "armR.elbow": 55, "armL.twist": 0, "armR.twist": 0})
    pp.accent({"chest.pitch": [(1, -7), (30, -7)], "head.pitch": [(1, -4), (30, -4)], "head.roll": [(1, -8), (30, -8)]})
    pr.expr(2, "worried"); pr.brow(1, 0.9); pr.look(1, pp, 0.3)
    pr.pose_layer([(1, 1), (30, 1)], lambda f: {"armL.fwd": 14, "armR.fwd": 14, "armL.abd": 16, "armR.abd": 16,
                                                "armL.elbow": 62, "armR.elbow": 62, "armL.twist": -8, "armR.twist": 8})
    pr.accent({"chest.pitch": [(1, -3), (30, -3)], "head.pitch": [(1, -5), (30, -5)], "head.roll": [(1, 6), (30, 6)]})
    pp.bake(); pr.bake(); noblink(pip, rocky)
    cam = Cam(34); cam.at(1, (-4.4, -3.75, 1.3), (-4.95, 0.6, 1.42), 34); cam.at(30, (-4.4, -3.75, 1.3), (-4.95, 0.6, 1.42), 34)
    cam.finish(end=N)
    return 24


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, which, Wd, Hd, spp = a[0], a[1], int(a[2]), int(a[3]), int(a[4])
    reset(); build_world(); light()
    f = still1() if which == "still1" else still2()
    setup_render(Wd, Hd, spp, 1, 40, motion_blur=0.0, persistent=False)
    S().frame_set(f); S().render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("WROTE", out)
