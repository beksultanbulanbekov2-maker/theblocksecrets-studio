"""SH21 "He Found a Sign at His Door Every Morning" - v5.1 cartoon engine, vertical 1080x1920, 24 fps.
10 shots (see STORYBOARD_SH21.md). Each shot is its own scene build (same world, different time of day).
usage: python sh21.py -- OUTDIR W H SPP SHOT|all [frames=all|every=12|list=1,5] [threads]
Frames are written with GLOBAL numbers OUTDIR/f%04d.png and existing files are skipped (resumable)."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import core
from core import *
from mathutils import Vector as V, Matrix
from rig import Char
from anim import Perf, keyc
import world as W

SHOTS = [("s01", 72), ("s02", 84), ("s03", 72), ("s04", 96), ("s05", 72), ("s06", 96), ("s07", 60), ("s08", 96), ("s09", 108), ("s10", 72)]
OFF = {}; _o = 0
for _n, _d in SHOTS: OFF[_n] = _o; _o += _d
TOTAL = _o
MB = 0.25          # motion blur shutter (faces must not smear)

# ---------------------------------------------------------------- layout (blocks; ground top z=0; houses face -Y)
PIP_DOOR = (-0.5, 0.0); ROCKY_DOOR = (10.0, 0.0)
SIGN_DAY_R = (0.75, -1.05); SIGN_DAY_L = (-1.75, -1.05); SIGN_NIGHT = (-0.45, -1.28); SIGN_BRO = (11.85, -1.35)
HEDGE = [(-6, -3), (-5, -3), (-4, -3)]
PIP_HIDE = (-4.55, -3.62)
FLOWERPOT = (1.55, -0.72)


def blk_extra():
    W.BT.update({"roof": ("roof", "roof", "roof", 1.0), "spruce": ("spruce", "spruce", "spruce", 1.0),
                 "glass": ("glass", "glass", "glass", 1.0), "glass_lit": ("glass_lit", "glass_lit", "glass_lit", 1.0),
                 "path2": ("path", "dirt", "dirt", 1.0), "cobble": ("cobble", "cobble", "cobble", 1.0)})


def house(vx, x0, x1, y0, y1, h, wall, doorx, door_h, windows, lit):
    """hollow block house: log corners, `wall` planks, door opening, glass windows, stepped gable roof (ridge along y)"""
    g = "glass_lit" if lit else "glass"
    for z in range(0, h):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                edge_x = x in (x0, x1); edge_y = y in (y0, y1)
                if not (edge_x or edge_y): continue
                t = "log" if (edge_x and edge_y) else (wall if z > 0 else "cobble")
                vx.set(x, y, z, t)
    for (dx, z) in doorx:
        vx.clear(dx, y0, z)
    for (wx, wz, side) in windows:
        if side == "front": vx.set(wx, y0, wz, g)
        elif side == "back": vx.set(wx, y1, wz, g)
        elif side == "left": vx.set(x0, wx, wz, g)
        else: vx.set(x1, wx, wz, g)
    # roof: stepped gable, ridge along y, overhang 1 block front/back/sides
    k = 0
    while x0 - 1 + k <= x1 + 1 - k:
        z = h + k; a = x0 - 1 + k; b = x1 + 1 - k
        for y in range(y0 - 1, y1 + 2):
            vx.set(a, y, z, "roof"); vx.set(b, y, z, "roof")
        if b - a > 1:
            for y in (y0, y1):
                for x in range(a + 1, b): vx.set(x, y, z, wall)
        else:
            for y in range(y0 - 1, y1 + 2):
                for x in range(a, b + 1): vx.set(x, y, z, "roof")
        k += 1


def build_world(tod, keep=()):
    core.set_blk_dir("blk2"); W.TINT.clear(); blk_extra()
    night = tod == "night"
    BLK("b_glass_lit", "glass_lit", rough=0.4, emit=2.2)
    FLAT("tuft", (112, 208, 70), 0.7); FLAT("stem", (80, 176, 56)); FLAT("leaf", (96, 192, 62))
    FLAT("fmid", (255, 214, 50), 0.5); FLAT("cloud", (255, 255, 255), 0.95, 0.1)
    vx = W.Vox()
    W.ground(vx, -40, 40, -16, 70)
    # paths (full height so feet stay on the surface)
    for x in range(-9, 18):
        for y in (-3, -2) if x > -1 else (-5, -4):
            pass
    for x in range(-1, 16):
        vx.set(x, -2, -1, "path2")
    for y in (-1,): vx.set(-1, y, -1, "path2"); vx.set(9, y, -1, "path2"); vx.set(10, y, -1, "path2")
    house(vx, -3, 1, 0, 4, 4, "planks", [(-1, 0), (-1, 1)], 2, [(-2, 1, "front"), (0, 1, "front"), (2, 1, "left"), (2, 1, "right")], night)
    house(vx, 6, 13, 0, 5, 5, "spruce", [(9, 0), (9, 1), (9, 2), (10, 0), (10, 1), (10, 2)], 3,
          [(7, 1, "front"), (7, 2, "front"), (12, 1, "front"), (12, 2, "front"), (2, 2, "left"), (3, 2, "left"), (2, 2, "right")], night)
    for (x, y) in HEDGE: vx.set(x, y, 0, "leaves")
    W.hills(vx, -40, 40, 22, 70, seed=3, base_y=22, hmax=9)
    trees = [(-8, 7, 5), (-12, 11, 6), (3, 9, 5), (-4, 12, 6), (17, 8, 5), (20, 13, 6), (15, 15, 6), (8, 14, 5), (-15, 6, 5),
             (-1, 18, 6), (24, 18, 6), (-19, 16, 6), (11, 22, 7), (-9, 22, 7), (4, 21, 6), (27, 9, 5), (-22, 10, 5)]
    for i, (x, y, h) in enumerate(trees):
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, h, seed=i + 3, z0=z0)
    vx.build("world")
    global VX
    VX = vx
    # decor: flowers + tufts, never in actor/camera zones
    d = W.Decor(); r = random.Random(11)
    cols = [(240, 50, 50), (255, 210, 40), (250, 250, 255), (80, 120, 245), (245, 110, 190), (255, 140, 30)]
    def free(x, y):
        return vx.get(math.floor(x), math.floor(y), -1) == "grass" and vx.get(math.floor(x), math.floor(y), 0) is None
    def clear(x, y):
        if -8.0 < x < 15.0 and -4.4 < y < -0.05:                     # main stage strip (actors, signs, paths)
            fg = (5.6 < x < 14.0 and y < -3.0) or (0.4 < x < 2.6 and y < -2.6) or (-7.5 < x < -5.4 and y < -3.9)
            if not fg: return False
        if 4.6 < x < 6.2 and -0.4 < y < 1.6: return False            # Pip's pop-out lane
        return all(math.hypot(x - a, y - b) > rr for (a, b, rr) in keep)
    for _ in range(420):
        x = r.uniform(-14, 22); y = r.uniform(-7.5, 16)
        if free(x, y) and clear(x, y):
            c = r.choice(cols)
            for k in range(r.randint(2, 4)):
                xx, yy = x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3)
                if free(xx, yy) and clear(xx, yy): d.flower(xx, yy, c, r)
    # flower bed along the house fronts (behind the stage strip)
    for x0, x1 in ((-2.7, -1.15), (0.15, 0.85), (6.3, 8.7), (11.3, 12.8)):
        x = x0
        while x < x1:
            d.flower(x, -0.22, cols[int(x * 7) % len(cols)], random.Random(int(x * 100))); x += 0.27
    for _ in range(520):
        x = r.uniform(-16, 24); y = r.uniform(-8, 18)
        if free(x, y) and clear(x, y): d.tuft(x, y, r)
    d.build("decor")
    if not night: W.clouds(12, seed=21, z=32, area=(-70, 80, 45, 150))
    # wall lanterns (glowstone-like) next to the doors
    for (lx, name) in ((-0.5, "lampP"), (10.0, "lampR")):
        lz = 2.42 if name == "lampP" else 3.42
        m = BLK("b_lamp" + ("" if night else "_day"), "lamp", rough=0.5, emit=3.0 if night else 0.0)
        ob = box_obj(name, (lx, -0.17, lz), (0.34, 0.34, 0.34), m)
    # interiors: warm glow so open doorways are not black holes
    for (x, y, z, e) in ((-1.0, 2.0, 2.2, 35), (9.5, 2.5, 2.8, 50)):
        pl = bpy.data.lights.new("in", "POINT"); pl.energy = e * (1.6 if night else 1.0); pl.color = c8((255, 196, 120)); pl.shadow_soft_size = 0.6
        o = link(bpy.data.objects.new("in", pl)); o.location = (x, y, z)
    # a table + flower pot inside Pip's house (seen through the door)
    box_obj("table", (-0.6, 2.6, 0.45), (0.9, 0.7, 0.9), BLK("b_planks", "planks"))
    return vx


def box_obj(name, c, s, mat, uv_full=True):
    me = bpy.data.meshes.new(name); x, y, z = s[0] / 2, s[1] / 2, s[2] / 2
    vs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
    me.from_pydata(vs, [], fs); me.update(); uv = me.uv_layers.new()
    for p in me.polygons:
        for k, li in enumerate(p.loop_indices): uv.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][k]
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me)); ob.location = c; return ob


def tex_box(name, s, front, back, side, origin=(0, 0, 0)):
    """box (size s) with its own material on the -Y face (front, UV 0..1), +Y face (back) and the rest (side).
    origin = offset of the box centre from the object origin."""
    me = bpy.data.meshes.new(name); x, y, z = s[0] / 2, s[1] / 2, s[2] / 2; ox, oy, oz = origin
    vs = [(ox + a, oy + b, oz + c) for (a, b, c) in [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]]
    fs = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
    me.from_pydata(vs, [], fs); me.update(); uv = me.uv_layers.new()
    for p in me.polygons:
        for k, li in enumerate(p.loop_indices): uv.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][k]
    for m in (front, back, side): me.materials.append(m)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i == 0 else (1 if i == 1 else 2)
    return link(bpy.data.objects.new(name, me))


SIGN_W, SIGN_H, POST_H = 1.0, 0.66, 0.55


def make_sign(name, tex, loc=None, yaw=0.0):
    """standing sign: origin = bottom centre of the post, board faces -Y. Board centre z = POST_H + SIGN_H/2."""
    wood = FLAT("signwood", (176, 124, 72), 0.8)
    post = tex_box(name + "_post", (0.13, 0.13, POST_H + 0.3), wood, wood, wood, origin=(0, 0.0, (POST_H + 0.3) / 2))
    board = tex_box(name, (SIGN_W, 0.08, SIGN_H), BLK("b_sign_" + tex, "sign_" + tex, rough=0.8), BLK("b_sign_back", "sign_back", rough=0.8), wood,
                    origin=(0, -0.105, POST_H + SIGN_H / 2))
    post.parent = board
    if loc: board.location = (loc[0], loc[1], 0); board.rotation_euler = (0, 0, R(yaw))
    return board


def door_obj(name, hinge, width, height, tex, opens=90.0, keys=()):
    """door leaf: origin at the hinge (x = hinge), extends +x (width>0) or -x (width<0). keys: (frame, open 0..1)."""
    m = BLK("b_" + tex, tex, rough=0.8); side = FLAT("doorside", (150, 100, 58))
    w = abs(width); sgn = 1 if width > 0 else -1
    ob = tex_box(name, (w, 0.12, height), m, m, side, origin=(sgn * w / 2, 0.0, height / 2))
    if sgn < 0:   # mirror UVs so the knob is on the free edge
        ob.scale = (1, 1, 1)
    ob.location = (hinge[0], hinge[1], 0)
    ks = list(keys) or [(1, 0.0)]
    for (f, u) in ks:
        ob.rotation_euler = (0, 0, R(opens * u * sgn)); ob.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    return ob


def doors(pip_keys=(), rocky_keys=()):
    door_obj("doorP", (-1.0, 0.06), 1.0, 2.0, "door", -92, pip_keys)
    door_obj("doorRL", (9.0, 0.06), 1.0, 3.0, "door2", -92, rocky_keys)
    door_obj("doorRR", (11.0, 0.06), -1.0, 3.0, "door2", -92, rocky_keys)


def stars_moon(direction, dist=180):
    em = bpy.data.materials.new("moon"); em.use_nodes = True; n = em.node_tree.nodes
    b = n["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*c8((250, 248, 225)), 1); b.inputs["Emission Strength"].default_value = 6.0
    b.inputs["Base Color"].default_value = (*c8((250, 248, 225)), 1)
    d = V(direction).normalized(); c = d * dist
    bpy.ops.mesh.primitive_plane_add(size=14, location=c); mo = bpy.context.object; mo.name = "moon"
    mo.data.materials.append(em); mo.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); mo.visible_shadow = False
    st = bpy.data.materials.new("star"); st.use_nodes = True; b = st.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = 4.0
    r = random.Random(5); dd = W.Decor()
    for _ in range(260):
        th = r.uniform(-1.2, 1.2) + math.atan2(d.y, d.x); el = r.uniform(0.12, 1.1)
        p = V((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el))) * 200
        s = r.choice([0.5, 0.7, 0.9]); dd.box(tuple(p), (s, s, s), st)
    so = dd.build("stars"); so.visible_shadow = False


def lighting(tod, sun_rot=None):
    if tod == "morning":
        sky(zenith=(96, 160, 236), horizon=(255, 206, 160), light_strength=0.85, cam_strength=1.0)
        sun(sun_rot or (70, 0, -38), energy=3.2, rgb=(255, 200, 140), angle=9.0)
    elif tod == "golden":
        sky(zenith=(104, 162, 236), horizon=(255, 196, 170), light_strength=0.85, cam_strength=1.0)
        sun(sun_rot or (68, 0, 36), energy=3.2, rgb=(255, 196, 140), angle=9.0)
    elif tod == "day":
        sky(zenith=(70, 150, 245), horizon=(196, 226, 250), light_strength=0.9, cam_strength=1.0)
        sun(sun_rot or (58, 0, -26), energy=3.1, rgb=(255, 228, 184), angle=9.0)
    else:   # night: moonlight + warm practicals
        sky(zenith=(22, 34, 86), horizon=(64, 88, 156), light_strength=0.85, cam_strength=1.0)
        sun(sun_rot or (62, 0, 40), energy=1.7, rgb=(156, 182, 255), angle=4.0)


def point(loc, energy, rgb=(255, 190, 110), soft=0.4, name="pt"):
    pl = bpy.data.lights.new(name, "POINT"); pl.energy = energy; pl.color = c8(rgb); pl.shadow_soft_size = soft
    o = link(bpy.data.objects.new(name, pl)); o.location = loc; return o


def area(loc, look, energy, size=2.0, rgb=(255, 255, 255), name="area"):
    al = bpy.data.lights.new(name, "AREA"); al.energy = energy; al.color = c8(rgb); al.size = size
    o = link(bpy.data.objects.new(name, al)); o.location = loc
    o.rotation_euler = (V(look) - V(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def tears(ch, f_on, f_off, n):
    """two pixel tear drops on the cheeks (bone-parented like the face planes), sliding down a little"""
    m = FLAT("tear", (120, 200, 255), 0.15, 0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*c8((140, 210, 255)), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    px = ch.px; obs = []
    for col in (3.0, 12.0):
        me = bpy.data.meshes.new("tear"); s = 0.5 * px
        me.from_pydata([(-s * 0.55, 0, -s), (s * 0.55, 0, -s), (s * 0.55, 0, s), (-s * 0.55, 0, s)], [], [(0, 1, 2, 3)])
        me.materials.append(m); ob = link(bpy.data.objects.new("tear", me))
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = "head"
        bl = ch.arm.data.bones["head"]
        pm = ch.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0)); ob.matrix_parent_inverse = pm.inverted()
        x = (col + 0.5 - 8) * 0.5 * px
        z0 = 28 * px + (8 - 9.5) * 0.5 * px; z1 = 28 * px + (8 - 12.0) * 0.5 * px
        for f, z, sc in ((1, z0, 0.001), (f_on - 1, z0, 0.001), (f_on, z0, 1.0), (f_on + 14, z1, 1.0), (f_on + 15, z0, 1.0),
                         (f_on + 30, z1, 1.0), (f_off, z1, 1.0), (f_off + 1, z1, 0.001)):
            if f > n + 1: continue
            ob.location = (x, -4.16 * px, z); ob.scale = (sc, sc, sc)
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("scale", frame=f)
        for fc in fcurves(ob):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR" if fc.data_path == "location" else "CONSTANT"
        obs.append(ob)
    return obs


def carry_sign(sign, perf, f0, f1, plant=None, fwd=0.6, h=1.0):
    """sign held in front of the chest (text facing outward) from f0..f1, following the character's root position/yaw.
    plant = (f_down0, f_release, target_xy): lowers the sign so the post touches the ground at target by f_release."""
    for f in range(max(1, f0), f1 + 1):
        p = perf.P(f); yw = perf.Y(f); fwdv = V((math.sin(R(yw)), -math.cos(R(yw))))
        c = p + fwdv * fwd; z = h - POST_H - SIGN_H / 2 + 0.03 * math.sin(f * 0.5)
        if plant:
            fd, fr, tgt = plant
            u = smooth((f - fd) / max(1, fr - fd))
            c = c.lerp(V(tgt), u); z = lerp(z, 0.0, u)
        sign.location = (c.x, c.y, z); sign.rotation_euler = (0, 0, R(yw))
        sign.keyframe_insert("location", frame=f); sign.keyframe_insert("rotation_euler", frame=f)
    if plant:
        sign.location = (plant[2][0], plant[2][1], 0); sign.keyframe_insert("location", frame=f1 + 1)
    for fc in fcurves(sign):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


HOLD = lambda f: {"armL.fwd": 58, "armR.fwd": 58, "armL.abd": 6, "armR.abd": 6, "armL.elbow": 52, "armR.elbow": 52,
                  "armL.twist": -20, "armR.twist": 20, "armL.wrist": -10, "armR.wrist": -10}


def nod(p, f, amp=11, n=1):
    def add(f_):
        d = {}
        for k in range(n):
            t = f_ - (f + k * 9)
            if 0 <= t <= 9: d["head.pitch"] = d.get("head.pitch", 0) + amp * math.sin(math.pi * t / 9)
        return d
    p.add(add)


# ---------------------------------------------------------------- shots
class Shot:
    def __init__(self, name):
        self.name = name; self.n = dict(SHOTS)[name]; self.chars = []; self.perfs = []


STRIDE = {"pip": (0.36, 0.48), "rocky": (0.54, 0.7)}


def wk(p, f0, f1, to, run=False, face=True, tsmax=10.0):
    """walk with a cadence that keeps the stride inside the leg reach (no pelvis collapse)"""
    dist = (V(to) - p.cur_pos).length; smax = STRIDE[p.ch.kind][1 if run else 0]
    ts = min(tsmax, (f1 - f0) * smax / max(1e-3, dist))
    if ts < (4.2 if run else 5.0): print("WARN fast walk", p.ch.kind, f0, f1, round(dist, 2), round(ts, 2))
    p.walk(f0, f1, to, ts=ts, run=run, face=face)


def s01(sh):
    n = sh.n; build_world("morning"); lighting("morning")
    doors(pip_keys=[(1, 0.0), (3, 0.0), (11, 1.0)])
    make_sign("sign1", "day1", SIGN_DAY_R, 0)
    pip = Char("pip", style="v51"); p = Perf(pip, n, (-0.5, 0.75), 0, seed=1)
    wk(p, 7, 34, (-0.42, -1.15))
    p.expr(1, "smile"); p.look(20, (0.0, -6, 1.3), 0.6)
    p.look(31, (0.75, -1.05, 0.9), 0.85); p.take(33, 1.1); p.expr(34, "oh")
    p.turn(37, 46, 32); p.expr(43, "happy"); p.brow(43, 0.4)
    p.look(51, (-6.0, -3.5, 1.4), 0.6); p.expr(52, "focus")
    p.look(61, (3.0, -6.0, 1.4), 0.75); p.expr(68, "oh")
    sh.chars = [pip]; sh.perfs = [p]
    cam = Cam(35)
    cam.at(1, (0.78, -2.95, 0.92), (0.76, -1.05, 0.9), 35)
    cam.at(8, (0.74, -3.05, 0.95), (0.70, -1.05, 0.92), 35)
    cam.at(30, (0.22, -4.6, 1.2), (0.16, -1.0, 1.05), 26)
    cam.at(n, (0.18, -4.4, 1.2), (0.14, -1.0, 1.06), 26)
    return cam


def s02(sh):
    n = sh.n; build_world("morning"); lighting("morning")
    doors(pip_keys=[(1, 0.0), (2, 0.0), (10, 1.0)])
    make_sign("sign2", "day2", SIGN_DAY_L, 0)
    pip = Char("pip", style="v51"); p = Perf(pip, n, (-0.5, 0.75), 0, seed=4)
    wk(p, 2, 33, (-0.3, -1.3))
    p.expr(1, "neutral"); p.expr(27, "oh")
    p.pose_layer([(25, 0), (31, 1), (40, 1), (46, 0)],
                 lambda f: {"armL.abd": 158, "armR.abd": 158, "armL.fwd": 10, "armR.fwd": 10, "armL.elbow": 26, "armR.elbow": 26,
                            "armL.twist": -60, "armR.twist": 60})
    p.add(lambda f: {"chest.pitch": -8 * smooth((f - 26) / 6) * (1 - smooth((f - 41) / 6)), "head.pitch": -8 * smooth((f - 26) / 6) * (1 - smooth((f - 41) / 6))})
    p.expr(42, "neutral")
    p.look(44, (-1.75, -1.05, 0.9), 0.4); p.take(46, 1.1); p.expr(47, "shock")
    p.turn(49, 58, -34); p.expr(57, "focus")
    p.add(lambda f: {"spine.pitch": 9 * smooth((f - 54) / 5) * (1 - smooth((f - 64) / 5)), "head.pitch": 6 * smooth((f - 54) / 5) * (1 - smooth((f - 64) / 5))})
    p.expr(65, "grin"); p.brow(65, 0.5)
    p.look(64, None)
    p.pose_layer([(64, 0), (69, 1), (n, 1)],
                 lambda f: {"armL.abd": 92, "armR.abd": 92, "armL.fwd": 6, "armR.fwd": 6, "armL.elbow": 118 + 8 * math.sin(f * 0.9),
                            "armR.elbow": 118 + 8 * math.sin(f * 0.9), "armL.twist": -88, "armR.twist": 88})
    p.jump(68, 82, (-0.3, -1.3), h=0.14, ant=5, rec=6, arms=False)
    sh.chars = [pip]; sh.perfs = [p]
    cam = Cam(30)
    cam.at(1, (-2.5, -4.6, 0.7), (-0.95, -1.0, 1.0), 25)
    cam.at(n, (-2.3, -4.15, 0.72), (-1.05, -1.1, 1.02), 26)
    return cam


def s03(sh):
    n = sh.n; build_world("day"); lighting("day")
    doors(pip_keys=[(1, 1.0)])
    make_sign("sign3", "day3", SIGN_DAY_R, 0)
    d = W.Decor(); d.flower(FLOWERPOT[0], FLOWERPOT[1], (240, 50, 50), random.Random(3), z=0.32); d.build("potflower")
    box_obj("pot", (FLOWERPOT[0], FLOWERPOT[1], 0.16), (0.32, 0.32, 0.32), FLAT("pot", (196, 96, 60), 0.8))
    pip = Char("pip", style="v51"); p = Perf(pip, n, (-0.47, -0.3), 0, seed=7)
    wk(p, 1, 22, (-0.15, -1.72))
    p.expr(1, "happy"); p.look(14, (0.75, -1.05, 0.95), 0.45)
    p.turn(21, 28, 24)
    p.expr(29, "sad"); p.brow(29, 0.6)
    p.pose_layer([(28, 0), (33, 1), (45, 1), (50, 0)],
                 lambda f: {"armR.fwd": 22, "armR.abd": -6, "armR.elbow": 100, "armR.twist": 40, "armR.wrist": 10,
                            "armL.fwd": 18, "armL.abd": -4, "armL.elbow": 96, "armL.twist": -40, "armL.wrist": 10})
    p.add(lambda f: {"head.roll": -6 * smooth((f - 30) / 5) * (1 - smooth((f - 45) / 5))})
    p.expr(42, "smile")
    p.look(50, (-6.0, -4.0, 1.3), 0.6); p.expr(51, "focus")
    p.look(57, (6.0, -4.0, 1.3), 0.6)
    p.look(63, (0.2, -3.6, 1.25), 1.0); p.brow(63, -0.3)
    nod(p, 65, amp=12, n=1)
    p.expr(71, "smirk")
    sh.chars = [pip]; sh.perfs = [p]
    cam = Cam(32)
    cam.at(1, (0.35, -4.35, 1.15), (0.3, -1.15, 1.0), 31)
    cam.at(n, (0.28, -4.2, 1.2), (0.25, -1.3, 1.06), 28)
    return cam


def s04(sh):
    n = sh.n; build_world("night"); lighting("night", sun_rot=(60, 0, -30))
    doors(pip_keys=[(1, 0.0)]); stars_moon((-0.5, 1.0, 0.45))
    point((-0.5, -0.45, 2.3), 45); point((-2.0, -4.6, 1.8), 25, (150, 180, 255), 1.0, "fill")
    pip = Char("pip", style="v51"); p = Perf(pip, n, (-0.5, -0.65), 180, seed=9)
    wk(p, 1, 26, (-1.0, -3.6), run=True)
    wk(p, 26, 56, PIP_HIDE, run=True)
    p.turn(56, 63, 180)
    p.expr(1, "focus")
    sneak = lambda f: {"armL.fwd": 42, "armR.fwd": 42, "armL.abd": 22, "armR.abd": 22, "armL.elbow": 92, "armR.elbow": 92,
                       "armL.twist": -30, "armR.twist": 30, "armL.wrist": 25, "armR.wrist": 25}
    p.pose_layer([(1, 1), (58, 1), (64, 0.4)], sneak)
    p.add(lambda f: {"hips.dz": -2.2 - 2.3 * smooth((f - 64) / 6), "spine.pitch": 10 + 6 * smooth((f - 64) / 6)})
    p.look(66, (-8.0, -5.0, 1.35), 0.95); p.expr(67, "smirk"); p.brow(67, 0.3)
    p.look(80, (-0.5, -0.5, 1.4), 1.0); p.expr(81, "focus")
    sh.chars = [pip]; sh.perfs = [p]
    cam = Cam(28)
    cam.at(1, (-8.6, -5.4, 1.7), (-1.6, -1.9, 0.9), 26)
    cam.at(50, (-8.4, -5.2, 1.5), (-3.6, -3.0, 0.8), 28)
    cam.at(n, (-7.9, -5.0, 1.35), (-4.4, -3.4, 0.85), 32)
    return cam


def pip_hiding(n, seed=11):
    pip = Char("pip", style="v51"); p = Perf(pip, n, PIP_HIDE, 180, seed=seed)
    p.add(lambda f: {"hips.dz": -4.5, "spine.pitch": 16})
    p.pose_layer([(1, 0.4), (n, 0.4)], lambda f: {"armL.fwd": 42, "armR.fwd": 42, "armL.abd": 22, "armR.abd": 22, "armL.elbow": 92,
                                                  "armR.elbow": 92, "armL.twist": -30, "armR.twist": 30})
    return pip, p


def s05(sh):
    n = sh.n; build_world("night"); lighting("night", sun_rot=(62, 0, 95)); doors(pip_keys=[(1, 0.0)])
    stars_moon((0.8, 1.0, 0.35)); point((-0.5, -0.45, 2.3), 45)
    rocky = Char("rocky", style="v51"); pr = Perf(rocky, n, (4.7, -1.45), -90, seed=12)
    wk(pr, -8, 74, (1.25, -1.3), tsmax=11)
    pr.pose_layer([(1, 1), (n, 1)], HOLD); pr.add(lambda f: {"hips.dz": -1.6, "spine.pitch": 6})
    pr.look(1, (-3, -1.4, 1.6), 0.6); pr.expr(1, "focus")
    sign = make_sign("signN", "night"); carry_sign(sign, pr, 1, n)
    sh.chars = [rocky]; sh.perfs = [pr]
    cam = Cam(30)
    cam.at(1, (-0.5, -3.75, 0.62), (2.6, -1.4, 1.05), 28)
    cam.at(n, (-0.55, -3.7, 0.6), (1.45, -1.35, 1.1), 29)
    return cam


def s06(sh):
    n = sh.n; build_world("night"); lighting("night", sun_rot=(62, 0, 40)); doors(pip_keys=[(1, 0.0)])
    stars_moon((-0.6, 1.0, 0.4))
    point((-0.5, -0.45, 2.3), 55); point((1.8, -3.6, 2.2), 30, (150, 180, 255), 1.2, "fill")
    rocky = Char("rocky", style="v51"); pr = Perf(rocky, n, (1.7, -1.15), -90, seed=13)
    wk(pr, -16, 19, (-0.45, -0.72))
    pr.turn(24, 31, 0)
    pr.pose_layer([(1, 1), (30, 1), (40, 0)], HOLD)
    pr.add(lambda f: {"hips.dz": -1.6 * (1 - smooth((f - 34) / 6)) - 3.5 * smooth((f - 28) / 5) * (1 - smooth((f - 37) / 6)),
                      "spine.pitch": 6 + 16 * smooth((f - 28) / 5) * (1 - smooth((f - 37) / 6)),
                      "head.pitch": -12 * smooth((f - 28) / 5) * (1 - smooth((f - 37) / 6))})
    sign = make_sign("signN", "night"); carry_sign(sign, pr, 1, 35, plant=(27, 35, SIGN_NIGHT))
    pr.expr(1, "focus"); pr.look(1, (-0.5, -2.0, 1.0), 0.6)
    pr.look(38, (-0.45, -1.28, 0.9), 0.8); pr.expr(40, "smile"); pr.brow(40, 0.4)
    pr.look(50, (-5.0, -4.0, 1.6), 0.55); pr.expr(50, "worried")
    pr.look(58, (5.0, -4.0, 1.6), 0.55)
    pr.expr(64, "smile")
    wk(pr, 66, 96, (2.1, -0.85))
    pr.add(lambda f: {"hips.dz": -1.4 * smooth((f - 64) / 4), "spine.pitch": 5 * smooth((f - 64) / 4)})
    pr.pose_layer([(64, 0), (69, 1), (n, 1)], lambda f: {"armL.fwd": 30, "armR.fwd": 30, "armL.abd": 18, "armR.abd": 18, "armL.elbow": 70,
                                                          "armR.elbow": 70, "armL.wrist": 25, "armR.wrist": 25})
    pr.look(70, (6.0, -1.0, 1.6), 0.5)
    sh.chars = [rocky]; sh.perfs = [pr]
    cam = Cam(32)
    cam.at(1, (-1.95, -4.5, 1.2), (0.0, -1.0, 1.3), 30)
    cam.at(60, (-1.8, -4.3, 1.15), (-0.3, -1.05, 1.25), 31)
    cam.at(n, (-1.15, -3.75, 1.0), (-0.42, -1.25, 0.92), 33)
    return cam


def s07(sh):
    n = sh.n; build_world("night"); lighting("night", sun_rot=(-58, 0, 20)); doors(pip_keys=[(1, 0.0)])
    stars_moon((-0.4, -1.0, 0.35))
    point((-0.5, -0.45, 2.3), 55); point((-4.3, -2.0, 1.7), 14, (170, 190, 255), 1.0, "fill")
    pip, p = pip_hiding(n, seed=14)
    p.add(lambda f: {"hips.dz": 2.0, "spine.pitch": -8})
    p.look(1, (-0.6, -1.1, 0.9), 0.35); p.expr(1, "oh")
    p.expr(16, "sad"); p.brow(16, 0.5)
    tears(pip, 22, n, n)
    p.add(lambda f: {"head.pitch": 1.2 * math.sin(f * 2.2) * smooth((f - 16) / 3) * (1 - smooth((f - 34) / 3))})
    p.expr(36, "smile"); p.brow(36, 0.4)
    nod(p, 44, amp=6)
    sh.chars = [pip]; sh.perfs = [p]
    cam = Cam(40)
    cam.at(1, (-4.15, -1.6, 1.2), (-4.55, -3.62, 1.13), 42)
    cam.at(n, (-4.18, -1.9, 1.19), (-4.55, -3.62, 1.14), 44)
    return cam


def s08(sh):
    n = sh.n; build_world("golden"); lighting("golden")
    doors(rocky_keys=[(1, 0.0), (5, 0.0), (15, 1.0)])
    make_sign("signB", "bro", SIGN_BRO, 0)
    rocky = Char("rocky", style="v51"); pr = Perf(rocky, n, (10.0, 0.6), 0, seed=15)
    wk(pr, 13, 40, (10.1, -1.45))
    pr.expr(1, "neutral"); pr.expr(38, "oh")
    pr.pose_layer([(38, 0), (44, 1), (52, 1), (58, 0)],
                  lambda f: {"armL.abd": 160, "armR.abd": 160, "armL.fwd": 10, "armR.fwd": 10, "armL.elbow": 24, "armR.elbow": 24,
                             "armL.twist": -60, "armR.twist": 60})
    pr.add(lambda f: {"chest.pitch": -8 * smooth((f - 39) / 6) * (1 - smooth((f - 53) / 6)), "head.pitch": -8 * smooth((f - 39) / 6) * (1 - smooth((f - 53) / 6))})
    pr.expr(55, "neutral")
    pr.look(58, (11.3, -1.35, 0.9), 0.5); pr.take(60, 1.2); pr.expr(61, "shock")
    pr.turn(63, 72, 28); pr.expr(70, "focus")
    pr.add(lambda f: {"spine.pitch": 8 * smooth((f - 68) / 5) * (1 - smooth((f - 77) / 5))})
    pr.expr(78, "worried"); pr.brow(78, 0.6)
    pr.look(79, (4.0, -4.0, 1.8), 0.55)
    pr.look(85, (16.0, -4.0, 1.8), 0.55)
    pr.expr(89, "smirk"); pr.look(90, None); pr.expr(93, "grin")
    sh.chars = [rocky]; sh.perfs = [pr]
    cam = Cam(30)
    cam.at(1, (12.5, -5.1, 1.15), (10.75, -1.0, 1.55), 25)
    cam.at(n, (12.3, -4.75, 1.1), (10.8, -1.15, 1.4), 26)
    return cam


PAT_X = 1.07


def s09(sh):
    n = sh.n; build_world("golden"); lighting("golden")
    doors(rocky_keys=[(1, 1.0)])
    make_sign("signB", "bro", SIGN_BRO, 0)
    rocky = Char("rocky", style="v51"); pr = Perf(rocky, n, (10.1, -1.45), 28, seed=16)
    pip = Char("pip", style="v51"); pp = Perf(pip, n, (6.0, -1.25), 90, seed=17)
    # Pip runs in from the left and waves big
    wk(pp, 2, 20, (7.45, -1.55), run=True)
    pp.turn(20, 26, 12)
    pp.expr(1, "happy"); pp.wave_big(22, 50, hz=2.4); pp.expr(24, "grin")
    # Rocky startled, plays it cool, breaks
    pr.expr(1, "grin"); pr.look(12, pp, 0.6); pr.take(14, 1.3); pr.expr(15, "shock")
    pr.turn(16, 26, -22)
    pr.expr(27, "smirk"); pr.look(30, (16.0, -3.0, 1.8), 0.6)
    pr.pose_layer([(28, 0), (34, 1), (52, 1), (58, 0)], lambda f: {"armL.fwd": -38, "armR.fwd": -38, "armL.abd": 12, "armR.abd": 12,
                                                                    "armL.elbow": 70, "armR.elbow": 70, "armL.twist": 30, "armR.twist": -30})
    pr.add(lambda f: {"chest.pitch": -5 * smooth((f - 30) / 5) * (1 - smooth((f - 54) / 5)), "head.pitch": -6 * smooth((f - 30) / 5) * (1 - smooth((f - 54) / 5))})
    pp.expr(51, "oh"); pp.look(50, pr, 0.6)
    pr.look(48, pp, 0.5); pr.expr(52, "grin"); pr.brow(52, 0.6)
    RX = 9.92
    wk(pp, 53, 71, (RX - PAT_X, -1.6), run=True)
    wk(pr, 54, 66, (RX, -1.6))
    pr.turn(70, 77, 0); pp.turn(75, 81, 6)
    # head pat (calibrated): arm goes up OVERHEAD while Pip is still out of reach, then comes down onto his cap from above
    def pat(f):
        up = 1.0 - smooth((f - 72) / 8)
        return {"armR.abd": 117 + 53 * up + 3.0 * max(0.0, math.sin((f - 84) * 0.75)), "armR.fwd": 8, "armR.elbow": 8 + 14 * up,
                "armR.twist": 20, "armR.wrist": 10}
    pr.pose_layer([(58, 0), (66, 1), (98, 1), (102, 0.5), (108, 0)], pat)
    pr.look(76, pp, 0.5)
    pp.expr(80, "laugh"); pp.laugh_big(82, 106, hz=4.2); pp.look(80, pr, 0.4)
    pr.expr(86, "laugh"); pr.laugh_big(90, 108, hz=3.8, hold_belly=False)
    sh.chars = [pip, rocky]; sh.perfs = [pp, pr]
    cam = Cam(22)
    cam.at(1, (8.8, -5.3, 1.45), (8.75, -1.2, 1.2), 22)
    cam.at(30, (8.85, -5.2, 1.45), (8.8, -1.25, 1.2), 23)
    cam.at(60, (8.95, -5.0, 1.45), (8.95, -1.35, 1.2), 24)
    cam.at(78, (9.3, -4.55, 1.35), (9.3, -1.5, 1.25), 27)
    cam.at(n, (9.3, -4.35, 1.33), (9.3, -1.5, 1.27), 28)
    return cam


def s10(sh):
    n = sh.n; build_world("golden"); lighting("golden")
    doors(rocky_keys=[(1, 1.0)])
    make_sign("signB", "bro", SIGN_BRO, 0)
    rocky = Char("rocky", style="v51"); pr = Perf(rocky, n, (9.8, -1.85), -6, seed=18)
    pip = Char("pip", style="v51"); pp = Perf(pip, n, (8.75, -1.92), 8, seed=19)
    pp.expr(1, "laugh"); pr.expr(1, "grin")
    pp.wave(4, 60, "R", abd=128, fwd=28); pr.wave(8, 64, "L", abd=128, fwd=28)
    pp.expr(10, "happy"); pr.expr(14, "happy")
    pp.jump(40, 56, (8.75, -1.92), h=0.2, ant=5, rec=6, arms=False)
    pp.expr(44, "laugh"); pr.expr(46, "laugh"); pr.laugh_big(46, 72, hz=3.8, hold_belly=False)
    sh.chars = [pip, rocky]; sh.perfs = [pp, pr]
    cam = Cam(28)
    cam.at(1, (9.3, -4.75, 1.38), (9.3, -1.6, 1.32), 26)
    cam.at(n, (9.3, -5.15, 1.42), (9.3, -1.6, 1.36), 26)
    return cam


FN = dict(s01=s01, s02=s02, s03=s03, s04=s04, s05=s05, s06=s06, s07=s07, s08=s08, s09=s09, s10=s10)


def build_shot(name):
    reset()
    sh = Shot(name)
    cam = FN[name](sh)
    for p in sh.perfs: p.bake()
    cam.finish(handheld=0.006, end=sh.n)
    return sh


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
    which = argv[4]; mode = argv[5] if len(argv) > 5 else "all"; thr = int(argv[6]) if len(argv) > 6 else 0
    names = [s for s, _ in SHOTS] if which == "all" else which.split(",")
    os.makedirs(out, exist_ok=True)
    import time
    for nm in names:
        n = dict(SHOTS)[nm]; o = OFF[nm]
        if mode == "all": loc = list(range(1, n + 1))
        elif mode.startswith("every="):
            k = int(mode.split("=")[1]); loc = [f for f in range(1, n + 1) if (o + f - 1) % k == 0]
        elif mode.startswith("list="): loc = [int(x) - o for x in mode.split("=")[1].split(",") if 1 <= int(x) - o <= n]
        else: loc = [int(x) for x in mode.split("=")[1].split(",")]
        todo = [f for f in loc if not (os.path.exists(os.path.join(out, "f%04d.png" % (o + f))) and os.path.getsize(os.path.join(out, "f%04d.png" % (o + f))) > 1000)]
        if not todo: continue
        build_shot(nm)
        setup_render(Wd, Hd, spp, 1, n, motion_blur=MB)
        if thr: S().render.threads_mode = "FIXED"; S().render.threads = thr
        for f in todo:
            p = os.path.join(out, "f%04d.png" % (o + f))
            t0 = time.time(); S().frame_set(f); S().render.filepath = p
            bpy.ops.render.render(write_still=True)
            print("FRAME %s %d g%d %.1fs" % (nm, f, o + f, time.time() - t0), flush=True)
