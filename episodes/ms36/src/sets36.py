"""MS36 "The Enderman Who Was Afraid of Water" - ENVIRONMENT SETS (Blender 4.2+ / 5.x, CPU).
Approved STYLE53 world (v52/world.py, 16x16 pixel blocks assets/blk4) + our own extra pixel art ms36/assets/blk36 (mk36assets.py).
DAYTIME cartoon: no colour grade; weather = light (vfx36.Daylight presets), rain (vfx36.Rain), river speed/flood (vfx36.RiverSurface).
World units: 1 block = 1 m, ground top z = 0 (ground blocks occupy z in [-1, 0]).

Sets (call core.reset() first; one set per scene):
  meadow_hut(weather="sunny")   forest-edge meadow, Ender's dark-oak hut (porch, windows, furnished interior, separate south wall
                                + roof for cutaways), big climbable oak, drip oak, log seat, muddy puddle, fence + bucket rack,
                                big leaf plant, sad stone, village path, calm river in the distance
  riverbank(weather="sunny")    wide river (ford for wading), slippery mossy stones at the south edge, grassy banks, floating log
  waterfall(weather="storm")    the flooded river running over a 9-block waterfall lip, rocks at the edge, pool, floating log,
                                waterfall sheet, foam, spray, mist
Every set returns SetInfo dict I:
  name, origin, marks {name: (x, y, z)}, facing {name: yaw}, paths {name: [(x, y, z)...]}, cams {name: dict(loc, look, lens, roll, note)},
  props {name: obj | dict}, solids [AABB world], walkable [...], water [(x0, x1, y0, y1, z_surface)], vox, qc [warnings],
  daylight (vfx36.Daylight), rivers {name: RiverSurface}, falls {name: Waterfall}, fx {name: ...}, root (empty SET_<name>)
Helpers: is_free(I, p, r), check_cam(I, loc), check_path(I, pts), make_cam(I, name), yaw_to(a, b), finish_fx(I, n) (closes river /
fall / daylight keys - the ms36 framework calls it), floating_log(), bucket_prop(), leaf_umbrella(), stick_prop().
CLI still: python sets36.py -- SET OUT.png W H SPP [CAM] [WEATHER]
"""
import sys, os, math, random
MS36DIR = HERE = os.path.dirname(os.path.abspath(__file__))
V52 = os.path.join(os.path.dirname(HERE), "v52")
for p in (V52, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
from mathutils import Vector as V, Quaternion, Matrix
import core
from core import *
import world as W
import vfx36 as FX

W.STYLE53 = True
B36 = os.path.join(MS36DIR, "assets", "blk36") + os.sep
_ORIG_BLK4 = W.BLK4 if not getattr(W.BLK4, "_ms36", False) else W._ORIG_BLK4_36
W._ORIG_BLK4_36 = _ORIG_BLK4


def BLK(tex):
    """STYLE53 block material; looks in ms36/assets/blk36 first, then the approved assets/blk4 (via world.BLK4)."""
    if not os.path.exists(B36 + tex + ".png"): return _ORIG_BLK4(tex)
    name = "b36_" + tex
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = core._img(B36 + tex + ".png"); t.interpolation = "Closest"
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    if tex in ("bigleaf",): l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.85 if tex != "bucket" else 0.35
    try: b.inputs["Specular IOR Level"].default_value = 0.15 if tex != "bucket" else 0.5
    except Exception: pass
    MATS[name] = m; return m


BLK._ms36 = True
W.BLK4 = BLK                       # runtime extension (world.py itself is not edited)
W.BT.update({"dark_log": ("dark_log_top", "dark_log", "dark_log_top", 1.0), "mossy_stone": ("mossy_stone_top", "mossy_stone", "stone", 1.0),
             "wet_dirt": ("wet_dirt", "wet_dirt", "wet_dirt", 1.0), "mud": ("mud", "mud", "mud", 1.0),
             "mud_dip": ("mud", "wet_dirt", "wet_dirt", 0.78), "wool_bed": ("wool_red2", "wool_red2", "planks", 1.0)})
W.PARTIAL = set(W.PARTIAL) | {"mud_dip"}
NONSOLID = {"water", "door", "door_lo", "door_hi"}


# ================================================================== geometry helpers
class UVBoxes:
    """textured boxes with 16 px / block UVs (fences, posts, furniture) - crisp pixels like the blocks (copy of s53.UVBoxes)"""
    def __init__(self): self.v, self.f, self.uv, self.fm, self.mats = [], [], [], [], []
    def box(self, c, s, mat, rz=0.0):
        if isinstance(mat, str): mat = BLK(mat)
        if mat not in self.mats: self.mats.append(mat)
        mi = self.mats.index(mat); cx, cy, cz = c; hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2; ca, sa = math.cos(rz), math.sin(rz)
        def P(dx, dy, dz):
            x, y = dx * hx, dy * hy; return (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + dz * hz)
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


class Quads:
    """free textured quads (leaves, signs) - one mesh, per-quad material, 0..1 UVs"""
    def __init__(self): self.v, self.f, self.uv, self.fm, self.mats = [], [], [], [], []
    def add(self, c, u, v, mat, uvr=(0, 0, 1, 1)):
        c, u, v = V(c), V(u), V(v)
        if isinstance(mat, str): mat = BLK(mat)
        if mat not in self.mats: self.mats.append(mat)
        i = len(self.v); self.v += [tuple(c - u - v), tuple(c + u - v), tuple(c + u + v), tuple(c - u + v)]
        self.f.append((i, i + 1, i + 2, i + 3)); u0, v0, u1, v1 = uvr; self.uv += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.fm.append(self.mats.index(mat))
    def build(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = self.uv[lp.vertex_index]
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fm[i]
        return link(bpy.data.objects.new(name, me))


def yaw_to(a, b):
    """rig yaw so that a character at a faces b (front = (sin yaw, -cos yaw))"""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def big_oak(vx, x, y, h=9, seed=0, r_can=4):
    """huge 2x2 oak: thick trunk, roots, side branches (climbable look), wide flat irregular canopy"""
    r = random.Random(seed)
    for dx in (0, 1):
        for dy in (0, 1):
            for z in range(0, h): vx.set(x + dx, y + dy, z, "log")
    for (dx, dy) in ((-1, 0), (2, 1), (0, -1), (1, 2)):
        if r.random() < 0.7: vx.set(x + dx, y + dy, 0, "log")
    for (ddx, ddy, z) in ((1, 0, h - 4), (-1, 0, h - 3), (0, 1, h - 5)):
        for s in range(1, 3): vx.set(x + (1 if ddx > 0 else 0) + ddx * s, y + (1 if ddy > 0 else 0) + ddy * s, z + s // 2, "log")
    cx, cy = x + 1, y + 1
    for dz in range(-2, 2):
        rad = r_can - (1 if dz == 1 else 0) - (1 if dz == -2 else 0)
        for ddx in range(-rad - 1, rad + 1):
            for ddy in range(-rad - 1, rad + 1):
                dd = math.hypot(ddx + 0.5, ddy + 0.5)
                if dd > rad + r.uniform(-0.6, 0.4): continue
                vx.set(cx + ddx, cy + ddy, h + dz, "leaves")


def boulder(vx, x, y, r_, seed, t=("stone", "mossy_cobble", "cobble"), z0=0):
    rr = random.Random(seed)
    for dx in range(-r_, r_ + 1):
        for dy in range(-r_, r_ + 1):
            for dz in range(0, r_ + 1):
                if math.sqrt(dx * dx + dy * dy + (dz * 1.4) ** 2) <= r_ + rr.uniform(-0.3, 0.3): vx.set(x + dx, y + dy, z0 + dz, rr.choice(t))


def fence_line(U, ps, p0, p1, h=1.5, every=1.0, tex="spruce"):
    """fence (posts + 2 rails) from p0 to p1; collision AABBs appended to ps (local coords)"""
    p0, p1 = V((*p0, 0)), V((*p1, 0)); d = p1 - p0; L = d.length; u = d / L; n = int(round(L / every))
    for i in range(n + 1):
        q = p0 + u * (i * every)
        U.box((q.x, q.y, h / 2), (0.25, 0.25, h), tex); ps.append(((q.x - 0.13, q.y - 0.13, 0), (q.x + 0.13, q.y + 0.13, h)))
        if i < n:
            c = q + u * (every / 2)
            for z in (0.55, 1.1):
                U.box((c.x, c.y, z), (max(abs(u.x) * every + 0.02, 0.1), max(abs(u.y) * every + 0.02, 0.1), 0.12), tex)
            ps.append(((min(q.x, q.x + u.x * every) - 0.07, min(q.y, q.y + u.y * every) - 0.07, 0.45),
                       (max(q.x, q.x + u.x * every) + 0.07, max(q.y, q.y + u.y * every) + 0.07, 1.2)))


def sprites_scatter(vx, r, n, x0, x1, y0, y1, keep, kinds=("poppy", "dandelion", "cornflower", "oxeye"), p_flower=0.3, name="sprites"):
    """flowers + tall grass crossed sprites on free grass (keep = [(x, y, radius)] stays clear)"""
    sp = W.Sprites()
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1)
        if any(math.hypot(x - a, y - b) < rr for (a, b, rr) in keep): continue
        cx, cy = math.floor(x), math.floor(y); z = 0
        while vx.get(cx, cy, z) is not None: z += 1
        if vx.get(cx, cy, z - 1) != "grass": continue
        if r.random() < p_flower: sp.add(cx + 0.5, cy + 0.5, z, r.choice(kinds), 1.0, r.uniform(0.6, 1.0))
        else: sp.add(cx + 0.5, cy + 0.5, z, "tallgrass", 1.0, r.uniform(0.6, 1.0))
    return sp.build(name) if sp.v else None


# ================================================================== props (reusable)
def floating_log(name="float_log", length=2.6, d=0.62):
    """oak log prop lying along its local Y (ends = log_top), origin at its centre. Animate location/rotation (bobbing on water:
    put its centre ~0.1 below the surface)."""
    U = UVBoxes(); s = d
    U.box((0, 0, 0), (s, s, length), "log")                    # built along Z (bark grain runs along the log), rotated to Y
    q = Quads(); h = s / 2
    q.add((0, -length / 2 - 0.004, 0), (h, 0, 0), (0, 0, h), "log_top"); q.add((0, length / 2 + 0.004, 0), (-h, 0, 0), (0, 0, h), "log_top")
    ob = U.build(name); ob.data.transform(Matrix.Rotation(math.radians(-90), 4, "X"))
    e = q.build(name + "_ends"); e.parent = ob
    U2 = UVBoxes(); U2.box((0.0, length * 0.18, h + 0.09), (0.16, 0.16, 0.2), "log"); U2.box((-h - 0.08, -length * 0.25, 0.05), (0.18, 0.16, 0.16), "log")
    st = U2.build(name + "_stubs"); st.parent = ob
    return ob


def bucket_prop(name="bucket", full=True):
    """iron bucket (0.42 m), origin = bottom centre; child 'water' surface + 'handle'. Tip it around its bottom edge:
    rotate the returned object (rotation_euler.x) and move its origin with the tip."""
    U = UVBoxes(); w, h, t = 0.42, 0.42, 0.05
    U.box((0, 0, t / 2), (w, w, t), "bucket")
    for (cx, cy, sx, sy) in ((0, -w / 2 + t / 2, w, t), (0, w / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, w), (w / 2 - t / 2, 0, t, w)):
        U.box((cx, cy, h / 2), (sx, sy, h), "bucket")
    ob = U.build(name)
    hd = W.Decor(); hm = FLAT("bucket_handle", (70, 72, 78), 0.4)
    hd.box((0, -w / 2 - 0.01, h + 0.12), (0.03, 0.03, 0.25), hm); hd.box((0, w / 2 + 0.01, h + 0.12), (0.03, 0.03, 0.25), hm)
    hd.box((0, 0, h + 0.24), (0.03, w + 0.05, 0.03), hm)
    hob = hd.build(name + "_handle"); hob.parent = ob
    wat = None
    if full:
        wq = Quads(); wq.add((0, 0, h - 0.06), (w / 2 - t, 0, 0), (0, w / 2 - t, 0), FX._water_mat(name + "_wmat", alpha=0.9)["mat"])
        wat = wq.build(name + "_water"); wat.parent = ob
    return dict(obj=ob, handle=hob, water=wat, lip_height=h)


def leaf_umbrella(name="leaf_umbrella", size=1.6):
    """huge leaf used as an umbrella: a stem (grip at the origin, along +Z) + a big curved leaf canopy on top"""
    U = UVBoxes(); U.box((0, 0, 0.55), (0.07, 0.07, 1.1), FLAT("leaf_stem", (70, 130, 40), 0.7))
    ob = U.build(name); q = Quads(); s = size / 2
    # canopy: 3 tilted quads (pixel leaf texture) forming a shallow dome
    for (ang, tilt) in ((0, 0), (-0.5, 0.35), (0.5, -0.35)):
        c = V((math.sin(ang) * s * 0.55, 0, 1.15 + 0.06 * abs(ang)))
        u = V((math.cos(ang) * s * 0.55, 0, -math.sin(ang) * s * 0.55 * 0.6)); v = V((0, s, 0))
        q.add(c, u, v, "bigleaf")
    can = q.build(name + "_canopy"); can.parent = ob
    return ob


def stick_prop(name="stick", length=0.75):
    U = UVBoxes(); U.box((0, 0, 0), (0.07, length, 0.07), "log"); U.box((0.05, length * 0.2, 0.03), (0.06, 0.12, 0.05), "log")
    return U.build(name)


def big_leaf_plant(Q, U, x, y, s=1.0, seed=3, ps=None):
    """giant leaf plant: short stem clump + 4 big flat leaves angled up/out. Returns the main (hero) leaf drop point."""
    r = random.Random(seed)
    U.box((x, y, 0.35 * s), (0.12, 0.12, 0.7 * s), FLAT("leaf_stem", (70, 130, 40), 0.7))
    hero = None
    for k, (ang, lift, L) in enumerate(((math.pi / 2 + 0.2, 0.55, 1.2), (-0.4, 0.45, 1.0), (math.pi + 0.5, 0.5, 1.05), (-math.pi / 2 + 0.6, 0.62, 0.9))):
        d = V((math.cos(ang), math.sin(ang), 0)); side = V((-d.y, d.x, 0))
        base = V((x, y, 0.62 * s)); up = V((0, 0, 1))
        axis = (d * math.cos(lift) + up * math.sin(lift)).normalized() * L * s
        c = base + axis / 2
        Q.add(c, side * 0.42 * L * s, axis / 2, "bigleaf", (0, 0, 1, 1))
        if k == 0: hero = base + axis * 0.55 + V((0, 0, 0.02))
    if ps is not None: ps.append(((x - 0.15, y - 0.15, 0), (x + 0.15, y + 0.15, 0.7 * s)))
    return hero


# ================================================================== SetInfo + checks
def _begin(name, origin=(0, 0, 0)):
    return dict(name=name, origin=tuple(origin), marks={}, facing={}, paths={}, cams={}, props={}, solids=[], walkable=[], water=[],
                weather={}, qc=[], rivers={}, falls={}, fx={}, rain_exclude=[], _before=set(o.name for o in bpy.data.objects), _psol=[])


def vox_boxes(vx):
    cols = {}
    for (x, y, z), t in vx.b.items():
        if z >= 0 and t not in NONSOLID: cols.setdefault((x, y), []).append(z)
    out = []
    for (x, y), zs in cols.items():
        zs.sort(); s = p = zs[0]
        for z in zs[1:] + [None]:
            if z is not None and z == p + 1: p = z; continue
            out.append(((x, y, s), (x + 1, y + 1, p + 1)))
            if z is not None: s = p = z
    return out


def _local(I, p): o = I["origin"]; return (p[0] - o[0], p[1] - o[1], p[2] - o[2])


def is_free(I, p, r=0.3, ground=True):
    """True if a cube of radius r at world point p touches no voxel (any set Vox), no prop solid, and is not under a water surface"""
    q = _local(I, p)
    for vx in I["_voxes"]:
        for x in range(math.floor(q[0] - r), math.floor(q[0] + r) + 1):
            for y in range(math.floor(q[1] - r), math.floor(q[1] + r) + 1):
                for z in range(math.floor(q[2] - r), math.floor(q[2] + r) + 1):
                    t = vx.get(x, y, z)
                    if t is None: continue
                    if not ground and z < 0: continue
                    return False
    for (a, b) in I["_psol"]:
        if all(a[k] - r < q[k] < b[k] + r for k in range(3)): return False
    for (x0, x1, y0, y1, zs) in I["_water"]:
        if x0 - r < q[0] < x1 + r and y0 - r < q[1] < y1 + r and q[2] < zs + r: return False
    return True


def check_cam(I, loc, r=0.3): return is_free(I, loc, r)


def check_path(I, pts, r=0.28, hmax=1.8, step=0.25, water_ok=True):
    """body column (r, z+0.05..z+hmax) along a path must not hit solid voxels (z>=floor, not doors) or prop solids; returns bad points.
    Wading (points below a water surface) is allowed unless water_ok=False."""
    bad = []
    for i in range(len(pts) - 1):
        a, b = V(pts[i]), V(pts[i + 1]); n = max(1, int((b - a).length / step))
        for k in range(n + 1):
            p = V(_local(I, a.lerp(b, k / n))); hit = False
            for vx in I["_voxes"]:
                for z in range(math.floor(p.z + 0.05), math.floor(p.z + hmax) + 1):
                    for x in range(math.floor(p.x - r), math.floor(p.x + r) + 1):
                        for y in range(math.floor(p.y - r), math.floor(p.y + r) + 1):
                            t = vx.get(x, y, z)
                            if t is not None and t not in NONSOLID and t not in W.PARTIAL and z + 1 > p.z + 0.45: hit = True
            for (lo, hi) in I["_psol"]:
                if lo[0] - r < p.x < hi[0] + r and lo[1] - r < p.y < hi[1] + r and lo[2] < p.z + hmax and hi[2] > p.z + 0.05: hit = True
            if not water_ok:
                for (x0, x1, y0, y1, zs) in I["_water"]:
                    if x0 < p.x < x1 and y0 < p.y < y1 and p.z < zs: hit = True
            if hit: bad.append(tuple(round(v, 2) for v in p))
    return bad


def _cam(I, name, loc, look, lens=28, roll=0.0, note=""):
    I["cams"][name] = dict(loc=tuple(loc), look=tuple(look), lens=lens, roll=roll, note=note)


def make_cam(I, name, set_active=True):
    c = I["cams"][name]; d = bpy.data.cameras.new("cam_" + name); d.lens = c["lens"]; d.clip_start = 0.05; d.clip_end = 1500
    d.sensor_width = 36; d.sensor_fit = "HORIZONTAL"; d.dof.use_dof = False
    o = link(bpy.data.objects.new("cam_" + name, d)); o.location = c["loc"]
    q = (V(c["look"]) - V(c["loc"])).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(c["roll"]))
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
    if set_active: S().camera = o
    return o


def _finish(I, voxes):
    I["_voxes"] = voxes; I["vox"] = voxes[0]
    o = V(I["origin"])
    new = [ob for ob in bpy.data.objects if ob.name not in I["_before"]]
    root = link(bpy.data.objects.new("SET_" + I["name"], None)); root.location = o
    for ob in new:
        if ob.parent is None: ob.parent = root
    I["root"] = root
    sh = lambda p: tuple(p[k] + o[k] for k in range(3))
    I["_water"] = list(I["water"])
    sols = []
    for vx in voxes: sols += vox_boxes(vx)
    I["solids"] = [(sh(a), sh(b)) for (a, b) in sols] + [(sh(a), sh(b)) for (a, b) in I["_psol"]]
    I["water"] = [(a + o[0], b + o[0], c + o[1], d + o[1], z + o[2]) for (a, b, c, d, z) in I["water"]]
    I["rain_exclude"] = [(sh(a), sh(b)) for (a, b) in I["rain_exclude"]]
    I["marks"] = {k: sh(v) for k, v in I["marks"].items()}
    I["paths"] = {k: [sh(p) for p in v] for k, v in I["paths"].items()}
    for c in I["cams"].values(): c["loc"] = sh(c["loc"]); c["look"] = sh(c["look"])
    for n, c in I["cams"].items():
        if not is_free(I, c["loc"], 0.3):
            L, T = V(c["loc"]), V(c["look"]); d = (T - L).normalized(); ok = False
            for k in range(1, 9):
                q = L + d * (0.4 * k)
                if is_free(I, q, 0.3): c["loc"] = tuple(q); c["note"] += " [auto-nudged %.1f m]" % (0.4 * k); ok = True; break
            if not ok: I["qc"].append("CAM INSIDE/TOUCHING GEOMETRY: %s at %s" % (n, tuple(round(v, 2) for v in c["loc"])))
    for n, p in I["paths"].items():
        bad = check_path(I, p)
        if bad: I["qc"].append("PATH BLOCKED: %s (%d pts) first %s" % (n, len(bad), bad[0]))
    _clear_sprites_near_cams(I)
    I.pop("_before", None)
    print("[sets36] %s: %d voxels, %d solid boxes, %d marks, %d cams, %d paths, QC: %s" % (
        I["name"], sum(len(v.b) for v in voxes), len(I["solids"]), len(I["marks"]), len(I["cams"]), len(I["paths"]), "OK" if not I["qc"] else I["qc"]))
    return I


def _clear_sprites_near_cams(I, rad=1.4):
    """remove flower / tall-grass sprites right in front of low suggested cameras (a poppy filling the lens)"""
    import bmesh
    cams = [(V(c["loc"]), V((c["look"][0] - c["loc"][0], c["look"][1] - c["loc"][1])).normalized()) for c in I["cams"].values() if c["loc"][2] < 3.0]
    for ob in bpy.data.objects:
        if not ob.name.startswith("sprites") or ob.type != "MESH": continue
        bm = bmesh.new(); bm.from_mesh(ob.data); dead = []
        for f in bm.faces:
            c = ob.matrix_world @ f.calc_center_median()
            for (cl, dv) in cams:
                dd = math.hypot(c.x - cl.x, c.y - cl.y)
                if dd < rad or (dd < 4.0 and c.z < cl.z + 0.5 and (V((c.x - cl.x, c.y - cl.y)).normalized().dot(dv) > 0.55)):
                    dead.append(f); break
        if dead: bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(ob.data)
        bm.free()


def finish_fx(I, n, start=1):
    """write the time-based keys of the set's VFX (river/fall scroll offsets, foam planes, daylight presets). Call once, after all
    weather/river keys for the block are set (the ms36 framework does it in Block.finish)."""
    for r in I["rivers"].values(): r.finish(n, start)
    for w in I["falls"].values(): w.finish(n, start)
    for k, v in I["fx"].items():
        if hasattr(v, "finish") and not isinstance(v, (FX.Daylight,)): v.finish(n, start)
    if I.get("daylight"): I["daylight"].finish(n, start)


def weather_preset(I, f, kind, rain=None, river=True):
    """convenience: key the whole set to a named weather at frame f (light preset + river look + wetness). Rain is keyed by the
    framework's Rain (camera bound). kind: sunny|overcast|drizzle|storm|golden|post_storm"""
    D = I["daylight"]; D.key(f, kind)
    wet = {"sunny": 0.0, "overcast": 0.0, "drizzle": 0.5, "storm": 0.9, "golden": 0.0, "post_storm": 0.35}[kind]
    D.wet(f, wet)
    if river:
        for nm, r in I["rivers"].items():
            if nm.startswith("puddle"): continue
            if kind == "storm": r.speed(f, r.storm_speed); r.look(f, fast=1.0, flood=1.0, foam=1.0); r.waves(f, r.storm_waves)
            elif kind == "drizzle": r.speed(f, r.calm_speed * 1.5); r.look(f, fast=0.5, flood=0.2, foam=0.35); r.waves(f, r.calm_waves * 1.5)
            elif kind == "post_storm": r.speed(f, r.calm_speed * 2.0); r.look(f, fast=0.7, flood=0.35, foam=0.4); r.waves(f, r.calm_waves * 1.5)
            else: r.speed(f, r.calm_speed); r.look(f, fast=0.0, flood=0.0, foam=0.15); r.waves(f, r.calm_waves)


def _river(I, name, x0, x1, y0, y1, z, calm=0.7, storm=3.6, calm_waves=0.03, storm_waves=0.22, foam_fn=None, res=0.5, alpha=0.86):
    r = FX.RiverSurface(name, x0, x1, y0, y1, z, res=res, foam_fn=foam_fn, alpha=alpha, waves=calm_waves)
    r.calm_speed, r.storm_speed, r.calm_waves, r.storm_waves = calm, storm, calm_waves, storm_waves
    I["rivers"][name] = r; I["water"].append((x0, x1, y0, y1, z)); return r


def _daylight(I, weather, area, **kw):
    D = FX.Daylight("sunny", area=area, **kw); I["daylight"] = D
    weather_preset(I, 1, weather)
    return D


# ================================================================== 1. MEADOW + HUT
HUT = dict(x0=-16, x1=-11, y0=0, y1=5, h=4)          # wall cells (inclusive); interior x -15..-12, y 1..4, floor top z=0, ceiling z=4


def _hut(vx_main, vx_south, vx_roof, U, I):
    x0, x1, y0, y1, h = HUT["x0"], HUT["x1"], HUT["y0"], HUT["y1"], HUT["h"]
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            vx_main.set(x, y, -1, "dark_oak" if (x0 < x < x1 and y0 < y < y1) else "cobble")     # floor / foundation
            if not (x in (x0, x1) or y in (y0, y1)): continue
            corner = x in (x0, x1) and y in (y0, y1)
            tgt = vx_south if (y == y0 and not corner) else vx_main
            for z in range(0, h):
                t = "dark_log" if corner else ("cobble" if z == 0 else "dark_oak")
                tgt.set(x, y, z, t)
    door = (x1, 2)
    for z in range(0, 3): vx_main.clear(x1, 2, z)                      # 3-high open doorway on the east wall (Ender is tall)
    vx_main.set(x1, 2, 3, "dark_log")                                   # lintel
    for x in (-14, -13):
        for z in (1, 2): vx_main.set(x, y1, z, "glass"); vx_south.set(x, y0, z, "glass")   # north (river view) + south windows
    for z in (1, 2): vx_main.set(x1, 4, z, "glass")                    # east window beside the door
    # stepped dark-oak roof, ridge along y; porch roof continues over x = x1+1..x1+2
    k = 0
    while True:
        xa, xb = x0 - 1 + k, x1 + 1 - k
        if xa > xb: break
        for x in range(xa, xb + 1):
            for y in range(y0 - 1, y1 + 2):
                if x in (xa, xb) or xb - xa <= 1: vx_roof.set(x, y, h + k, "dark_log" if (xb - xa <= 1) else "dark_oak")
        for x in range(xa + 1, xb):
            for y in (y0, y1): vx_roof.set(x, y, h + k, "dark_oak")
        k += 1
    for y in range(y0 - 1, y1 + 2):
        vx_roof.set(x1 + 2, y, h - 1, "dark_oak")                      # porch roof (one lower, overhang)
    for (px, py) in ((x1 + 2, y0), (x1 + 2, y1)):
        for z in range(0, h - 1): vx_main.set(px, py, z, "dark_log")   # porch posts
    for x in (x1 + 1, x1 + 2):
        for y in range(y0, y1 + 1): vx_main.set(x, y, -1, "dark_oak")  # porch deck (flush with the grass)
    # interior furniture (UVBoxes, solids)
    ps = I["_psol"]
    U.box((-14.9, 3.5, 0.28), (0.9, 1.9, 0.56), "planks"); U.box((-14.9, 3.5, 0.6), (0.9, 1.9, 0.1), "wool_red2")     # bed
    U.box((-14.9, 4.35, 0.75), (0.9, 0.2, 0.4), "wool_grey")                                                           # pillow
    ps.append(((-15.35, 2.55, 0), (-14.45, 4.45, 0.66)))
    U.box((-12.5, 1.5, 0.5), (0.18, 0.18, 1.0), "dark_oak"); U.box((-12.5, 1.5, 1.02), (0.9, 0.9, 0.08), "dark_oak")   # table
    ps.append(((-12.95, 1.05, 0), (-12.05, 1.95, 1.06)))
    # chair (Ender hides behind it): seat 0.55, back toward +x
    for (dx, dy) in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)): U.box((-13.6 + dx, 2.4 + dy, 0.27), (0.08, 0.08, 0.54), "spruce")
    U.box((-13.6, 2.4, 0.57), (0.5, 0.5, 0.07), "spruce"); U.box((-13.38, 2.4, 0.95), (0.07, 0.5, 0.75), "spruce")
    ps.append(((-13.87, 2.13, 0), (-13.33, 2.67, 1.33)))
    U.box((-12.3, 4.6, 1.6), (1.2, 0.3, 0.08), "spruce"); U.box((-12.0, 4.6, 1.74), (0.2, 0.2, 0.2), FLAT("jar", (120, 160, 200), 0.2))
    U.box((-12.55, 4.6, 1.72), (0.18, 0.18, 0.16), FLAT("flowerpot", (170, 90, 60), 0.8))
    # warm interior light (reads through the windows)
    L = bpy.data.lights.new("hut_inside", "POINT"); L.energy = 140; L.color = c8((255, 200, 130)); L.shadow_soft_size = 0.4
    lo = link(bpy.data.objects.new("hut_inside", L)); lo.location = (-13.5, 2.7, 3.2); I["props"]["hut_light"] = lo
    lt = FX.mat_emit_alpha("hut_lantern_m", (255, 190, 110), 6.0, 1.0)[0]
    U.box((-13.5, 2.7, 3.55), (0.2, 0.2, 0.24), lt)
    return door


def meadow_hut(weather="sunny", origin=(0, 0, 0), river_fx=True):
    I = _begin("meadow_hut", origin); r = random.Random(36); ps = I["_psol"]
    vx = W.Vox(); hut_m = W.Vox(); hut_s = W.Vox(); hut_r = W.Vox(); U = UVBoxes(); Q = Quads()
    W.ground(vx, -90, 90, -45, 130)
    # --- distant river (flows +x), sand banks, hills beyond
    RY0, RY1 = 60, 70
    for x in range(-90, 91):
        for y in range(RY0, RY1):
            for z in (-1, -2): vx.clear(x, y, z)
            dep = -3 if RY0 + 1 < y < RY1 - 2 else -2
            for z in range(-4, dep + 1): vx.set(x, y, z, "sand" if z == dep else "dirt")
        for y in (RY0 - 2, RY0 - 1, RY1, RY1 + 1):
            if r.random() < 0.85: vx.set(x, y, -1, "sand")
        for y in range(RY0 - 3, RY1 + 3):
            for z in (-2, -3, -4):
                if vx.get(x, y, z) is None and not (RY0 <= y < RY1): vx.set(x, y, z, "dirt")
    vx.allsides = True
    W.hills(vx, -90, 90, 80, 130, seed=5, base_y=80, hmax=10)
    # --- hut at the forest edge (west), door faces east (+x), north window looks at the river
    door = _hut(hut_m, hut_s, hut_r, U, I)
    for x in range(HUT["x0"], HUT["x1"] + 3):
        for y in range(HUT["y0"], HUT["y1"] + 1): vx.clear(x, y, -1)          # the hut Vox owns its floor (no double faces)
    for x in range(-8, 20):                                              # path from the porch into the meadow
        for y in (2, 3) if x > -9 else (2,):
            if vx.get(x, y, -1) == "grass" and r.random() < 0.92: vx.set(x, y, -1, "path")
    # --- village path (east), north-south
    for y in range(-45, 58):
        for x in (20, 21):
            if vx.get(x, y, -1) == "grass": vx.set(x, y, -1, "path" if r.random() < 0.88 else "gravel")
    # --- muddy puddle (shallow water in a dirt dip)
    PUD = {(6, -6), (7, -6), (8, -6), (9, -6), (6, -5), (7, -5), (8, -5), (9, -5), (7, -7), (8, -7), (7, -4), (8, -4), (10, -5)}
    for (x, y) in PUD: vx.set(x, y, -1, "mud_dip"); vx.set(x, y, -2, "wet_dirt")
    for (x, y) in PUD:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                k = (x + dx, y + dy)
                if k not in PUD and vx.get(k[0], k[1], -1) == "grass" and r.random() < 0.7: vx.set(k[0], k[1], -1, "mud")
    # --- trees: forest edge west + north-west, single oaks in the meadow (keep the window->river sightline + action areas open)
    big_oak(vx, -5, 12, h=9, seed=11, r_can=4)                           # THE big climbable oak (canopy top z=10..11)
    W.oak(vx, 2, 2, 6, seed=4)                                           # drip oak (009: leaf drop), canopy z 4..7 over (0..4, 0..4)
    W.oak(vx, 15, 6, 5, seed=8)                                          # "behind tree" (010)
    W.oak(vx, 15, -14, 5, seed=9); W.oak(vx, -4, -16, 6, seed=10); W.oak(vx, 26, 12, 6, seed=12); W.oak(vx, 30, -6, 5, seed=13)
    W.oak(vx, 12, 30, 6, seed=14); W.oak(vx, 2, 38, 5, seed=15); W.oak(vx, 34, 30, 6, seed=16)
    taken = []
    for _ in range(140):
        x, y = r.randint(-70, -20), r.randint(-40, 56)
        if any(abs(x - a) < 4 and abs(y - b) < 4 for (a, b) in taken): continue
        if -19 <= x and -2 <= y <= 14: continue
        taken.append((x, y))
        if r.random() < 0.3: big_oak(vx, x, y, r.randint(8, 11), seed=r.randint(0, 9999), r_can=r.randint(3, 4))
        else: W.oak(vx, x, y, r.randint(5, 7), seed=r.randint(0, 999))
    for (x, y) in ((-18, 9), (-17, 14), (-9, 20), (-19, 24), (-21, 4), (-19, -6), (-12, -9)):     # near the hut (north-west)
        W.oak(vx, x, y, r.randint(5, 6), seed=x * 7 + y)
    for _ in range(40):                                                  # far trees east/south and across the river
        x, y = r.randint(-80, 85), r.randint(-44, 125)
        if (RY0 - 4 <= y <= RY1 + 3) or (-25 < x < 40 and -30 < y < 50): continue
        if vx.get(x, y, 0) is not None: continue
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        W.oak(vx, x, y, r.randint(5, 7), seed=r.randint(0, 999), z0=z0)
    for (x, y) in ((13, 3), (14, 4), (-7, 7), (4, 9), (24, -2), (-9, -3)): vx.set(x, y, 0, "leaves")     # bushes (Puff bursts out: 13,3)
    # --- sad stone (039): 2x2 mossy stone, sit on top (z=1)
    for (x, y) in ((18, 18), (19, 18), (18, 19), (19, 19)): vx.set(x, y, 0, "mossy_stone")
    # --- fence + bucket training rack (027-031)
    fence_line(U, ps, (3.5, 9.5), (6.5, 9.5)); fence_line(U, ps, (10.5, 9.5), (14.5, 9.5))
    for px in (6.5, 10.5):
        U.box((px, 9.5, 1.75), (0.3, 0.3, 3.5), "log"); ps.append(((px - 0.16, 9.34, 0), (px + 0.16, 9.66, 3.5)))
    U.box((8.5, 9.5, 3.42), (4.3, 0.42, 0.16), "planks"); ps.append(((6.35, 9.29, 3.34), (10.65, 9.71, 3.5)))         # beam top z=3.5
    for (cx, z) in ((11.5, 0), (11.5, 1), (12.5, 0)):                                                                  # crate steps for Puff
        vx.set(math.floor(cx), 9, z, "planks")
    # --- log seat (005, 013) + big leaf plant (023-026) + leaf drip point
    lg = floating_log("seat_log", 3.0, 0.7); lg.rotation_euler = (0, 0, math.radians(90)); lg.location = (-0.5, -3.0, 0.35)
    ps.append(((-2.0, -3.35, 0), (1.0, -2.65, 0.7))); I["props"]["seat_log"] = lg
    hero = big_leaf_plant(Q, U, 3.0, -8.0, 1.0, ps=ps)
    # --- flowers / tall grass, keep action areas clear
    keep = [(-0.5, -3.0, 2.2), (7.8, -5.5, 3.2), (3.0, -8.0, 1.8), (8.5, 8.5, 2.5), (2.5, 0.6, 1.6), (15.5, 7.2, 1.5), (-4, 6.5, 2.0),
            (-9.5, 2.5, 2.0), (4.0, -2.0, 3.5), (-3.5, 13.0, 2.5), (18.9, 18.9, 1.8), (13.5, 3.5, 1.2)]
    sprites_scatter(vx, r, 1500, -30, 45, -40, 57, keep, name="sprites")
    # --- build
    wob = vx.build("meadow_world"); hm = hut_m.build("hut"); hs = hut_s.build("hut_south_wall"); hr = hut_r.build("hut_roof")
    U.build("meadow_props"); Q.build("meadow_leaves")
    I["props"].update(hut=hm, hut_south_wall=hs, hut_roof=hr, leaf_plant_drop=tuple(hero))
    I["rain_exclude"] = [((HUT["x0"] - 1.2, HUT["y0"] - 1.2, -1.0), (HUT["x1"] + 3.2, HUT["y1"] + 2.2, 9.0))]   # hut + porch roof
    # --- props for animation
    bk = bucket_prop("bucket"); bk["obj"].location = (10.0, 9.5, 3.5); I["props"]["bucket"] = bk
    st = stick_prop("stick"); st.location = (-1.2, -4.0, 0.04); st.rotation_euler = (0, 0, 0.6); I["props"]["stick"] = st
    um = leaf_umbrella("leaf_umbrella"); um.location = (4.5, -7.5, 0); um.hide_render = False; I["props"]["leaf_umbrella"] = um
    I["props"]["dewdrop"] = FX.dewdrop(tuple(hero), 0.07, "dewdrop")
    # --- water: distant river + puddle surface
    _river(I, "river_far", -90, 91, RY0, RY1, -0.15, calm=0.6, storm=3.0, res=1.0, alpha=0.88)
    pud = FX.RiverSurface("puddle", 5.9, 11.1, -7.1, -2.9, -0.08, res=0.25, alpha=0.75, waves=0.0)
    me = pud.ob.data                                                           # keep only the faces over puddle cells
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    dead = [f for f in bm.faces if (math.floor(f.calc_center_median().x), math.floor(f.calc_center_median().y)) not in PUD]
    bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(me); bm.free()
    pud.calm_speed, pud.storm_speed, pud.calm_waves, pud.storm_waves = 0.03, 0.08, 0.0, 0.0
    pud.speed(1, 0.03); I["rivers"]["puddle"] = pud
    I["props"]["puddle_cells"] = sorted(PUD)
    # --- marks (x, y, floor z) + facing (yaw: front = (sin, -cos); 0 = faces -y/camera, 90 = +x, 180 = +y, -90 = -x)
    M = I["marks"]; Fc = I["facing"]
    M.update(log_seat=(-0.5, -3.0, 0.7), log_front=(-0.5, -3.9, 0.0), log_seat_b=(0.6, -3.0, 0.7), stick_spot=(-1.2, -4.0, 0.0),
             porch=(-9.6, 2.5, 0.0), door_in=(-11.5, 2.5, 0.0), door_out=(-9.0, 2.5, 0.0), hut_window_in=(-13.5, 4.2, 0.0),
             hut_behind_chair=(-14.1, 2.0, 0.0), hut_center=(-13.5, 2.5, 0.0), hut_window_north_glass=(-13.5, 5.0, 2.0),
             oak_drip_under=(2.6, 0.2, 0.0), oak_drip_point=(2.7, 0.6, 4.0), behind_tree=(15.5, 7.6, 0.0), behind_tree_peek=(14.7, 7.2, 0.0),
             puddle_center=(7.6, -5.5, -0.22), puddle_edge_w=(5.2, -5.5, 0.0), puddle_edge_s=(7.5, -8.2, 0.0), puddle_puff=(8.3, -5.3, -0.22),
             leaf_plant=(3.0, -8.0, 0.0), leaf_kneel=(3.0, -6.4, 0.0), leaf_puff=(4.4, -6.6, 0.0), leaf_drop=tuple(hero),
             under_bucket=(8.5, 9.0, 0.0), bucket_start=(10.0, 9.5, 3.5), bucket_over_head=(8.5, 9.5, 3.5), crate_top=(11.5, 9.5, 2.0),
             bucket_puff_ground=(11.0, 8.2, 0.0),
             oak_top=(-4.0, 13.0, 11.0), oak_land=(-4.0, 6.6, 0.0), oak_puff=(-2.2, 6.2, 0.0),
             meadow_mid=(4.0, -2.0, 0.0), throw_from=(0.5, -14.0, 0.0), throw_land=(8.0, -14.5, 0.0), tp_catch=(7.6, -14.4, 0.0),
             bush_burst=(13.5, 3.5, 0.0), puff_arrive=(0.2, -4.3, 0.0),
             sheep=(20.5, 4.0, 0.0), chicken=(21.6, 7.0, 0.0), village_wave=(17.5, 5.5, 0.0),
             sad_stone=(19.0, 19.0, 1.0), sad_stone_puff=(17.3, 18.6, 0.0),
             yard_center=(6.0, 2.0, 0.0), sit_two_a=(-0.9, -3.0, 0.7), sit_two_b=(0.6, -3.5, 0.0),
             river_far_view=(-2.0, 64.0, -0.15), drizzle_leaf=(4.5, -7.5, 0.0))
    Fc.update(log_seat=0, log_front=0, porch=90, hut_window_in=180, hut_behind_chair=90, oak_drip_under=200, behind_tree=150,
              behind_tree_peek=210, puddle_edge_w=90, puddle_edge_s=180, leaf_kneel=0, leaf_puff=-30, under_bucket=0, oak_land=0,
              sad_stone=20, sad_stone_puff=70, sheep=-90, chicken=-90, village_wave=90, throw_from=90, sit_two_a=0, sit_two_b=-30,
              bush_burst=-120, puff_arrive=-20)
    I["paths"].update(
        porch_to_meadow=[(-9.2, 2.5, 0), (-4, 2.5, 0), (4, 1.2, 0), (6, -1.5, 0)],
        puff_bush_to_ender=[(13.6, 2.4, 0), (8, -1, 0), (2, -3.6, 0), (0.2, -4.3, 0)],
        fetch_run=[(0.5, -13.8, 0), (4, -14.2, 0), (8.0, -14.5, 0)],
        chase_butterfly=[(1.5, -4.5, 0), (5, -1, 0), (7.8, 4, 0), (8.0, 12, 0), (6, 22, 0), (4, 40, 0), (2, 56, 0)],
        ender_after_puff=[(-0.5, -4.2, 0), (2.2, -4.1, 0), (3.6, -2, 0), (7.8, 4, 0), (8.0, 12, 0), (6, 18, 0)],
        puff_back_to_hut=[(0, 20, 0), (1, 8, 0), (-5, 5.5, 0), (-9.0, 2.5, 0), (-12.5, 2.5, 0)],
        village_path=[(20.5, -30, 0), (20.5, 50, 0)],
        animals_flee=[(20.5, 4, 0), (23, 10, 0), (28, 16, 0)],
        to_puddle=[(3.5, -5.5, 0), (5.2, -5.5, 0)],
        to_sad_stone=[(9, 1.5, 0), (16, 1.5, 0), (17.5, 12, 0), (18.2, 17.0, 0)],
        puff_to_stone=[(8, 6, 0), (8.2, 12, 0), (13, 14, 0), (17.3, 18.6, 0)])
    # --- checked cameras (shot numbers in the note)
    _cam(I, "est_wide", (16, -28, 9), (-4, 6, 2.5), 24, note="005 establishing (crane-down from z 16)")
    _cam(I, "est_wide_high", (16, -28, 16), (-4, 6, 1.5), 24, note="005 crane start")
    _cam(I, "village_path", (27, -4, 2.2), (20.5, 6, 1.4), 30, note="006")
    _cam(I, "grass_low", (1.2, -6.8, 0.35), (-0.3, -3.2, 1.0), 22, note="007 low angle from the grass")
    _cam(I, "play_wide", (4.5, -24, 3.2), (4.5, -14, 1.5), 26, note="008 wide side")
    _cam(I, "oak_mcu", (4.2, -2.6, 2.4), (2.6, 0.4, 2.5), 32, note="009 MCU under the oak")
    _cam(I, "behind_tree", (16.6, 2.4, 2.1), (15.0, 7.0, 2.2), 30, note="010")
    _cam(I, "puddle_wide", (7.5, -15, 3.0), (7.2, -5.5, 0.8), 30, note="011")
    _cam(I, "puddle_feet", (4.0, -7.0, 0.45), (5.6, -5.5, 0.15), 40, note="012 feet CU")
    _cam(I, "log_twoshot", (-0.5, -8.5, 1.6), (-0.5, -3.0, 1.2), 30, note="013")
    _cam(I, "sky_wide", (2, -22, 1.6), (2, 20, 11), 20, note="014 clouds roll in")
    _cam(I, "follow_end_porch", (-4.0, -3.5, 2.5), (-9.6, 2.5, 1.5), 28, note="016 end (porch)")
    _cam(I, "window_ots", (-13.1, 3.0, 2.7), (-13.6, 64, 0.2), 28, note="017 inside, over Ender's shoulder, through the north window")
    _cam(I, "window_face", (-13.5, 8.6, 2.5), (-13.5, 4.3, 2.5), 34, note="019 outside north, Ender's face through the glass")
    _cam(I, "hut_cutaway", (-13.5, -6.0, 2.6), (-13.5, 2.5, 1.2), 24, note="020 hide props['hut_south_wall'] (cutaway)")
    _cam(I, "yard_title", (6, -12, 3.2), (6, 4, 2.0), 24, note="022")
    _cam(I, "leaf_cu", (3.2, -10.6, 1.05), (3.0, -7.4, 1.15), 45, note="023 leaf + drop, Ender behind (kneels at leaf_kneel)")
    _cam(I, "leaf_two", (7.0, -10.5, 1.6), (3.6, -6.9, 1.1), 30, note="025 two-shot")
    _cam(I, "hero_low", (3.9, -3.6, 0.4), (3.0, -6.4, 1.8), 22, note="026 low hero")
    _cam(I, "bucket_wide", (8.5, -1.5, 2.6), (8.5, 9.0, 2.3), 24, note="027")
    _cam(I, "bucket_med", (11.5, 4.0, 2.4), (8.5, 9.0, 2.6), 30, note="028/030")
    _cam(I, "oak_wide", (-4.0, -10.0, 5.5), (-4.0, 10.0, 5.2), 22, note="029 comic fall")
    _cam(I, "drizzle_wide", (3.0, -16.0, 3.0), (4.0, -7.5, 1.4), 28, note="032")
    _cam(I, "puddle_med", (9.5, -10.5, 1.8), (7.2, -5.4, 1.1), 30, note="037/038")
    _cam(I, "sunset_stone", (13.5, 12.5, 2.0), (19.0, 19.0, 1.5), 28, note="039 golden sunset")
    _cam(I, "stone_low", (15.2, 15.0, 0.5), (18.5, 18.8, 1.9), 24, note="041 low push-in")
    _cam(I, "storm_meadow", (10, -20, 6), (0, 30, 4), 22, note="042 storm wide")
    _daylight(I, weather, (-90, 90, -45, 130))
    return _finish(I, [vx, hut_m, hut_s, hut_r])


# ================================================================== 2. RIVERBANK
def _carve_river(vx, x0, x1, y0, y1, bed_fn, r):
    """remove ground in the channel, set the bed (top at bed_fn(x, y)), dirt walls under the banks"""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(-1, -6, -1): vx.clear(x, y, z)
            bt = bed_fn(x, y)
            for z in range(-6, bt):
                vx.set(x, y, z, ("gravel" if r.random() < 0.35 else "sand") if z == bt - 1 else "dirt")
        for y in list(range(y0 - 3, y0)) + list(range(y1 + 1, y1 + 4)):
            for z in range(-6, -1):
                if vx.get(x, y, z) is None: vx.set(x, y, z, "dirt")
    vx.allsides = True


def riverbank(weather="sunny", origin=(0, 0, 0)):
    I = _begin("riverbank", origin); r = random.Random(361); ps = I["_psol"]
    vx = W.Vox(); U = UVBoxes()
    W.ground(vx, -90, 90, -45, 95)
    RY0, RY1 = 4, 17                                                     # water cells y 4..17 (14 wide), flows +x
    def bed(x, y):
        if 8 <= x <= 12 and 5 <= y <= 12: return -2 if y <= 11 else -3  # ford: wade lane (bed top z=-2)
        if y in (RY0, RY1): return -1
        if y in (RY0 + 1, RY0 + 2, RY1 - 1, RY1 - 2): return -2
        return -3
    _carve_river(vx, -90, 90, RY0, RY1, bed, r)
    # slippery mossy stones at the south edge (top z=0, water just below) + a few poking out
    stones = [(-6, 4), (-5, 4), (-3, 4), (-2, 4), (0, 4), (1, 4), (2, 4), (3, 4), (3, 5), (5, 4), (6, 4), (14, 4), (15, 4), (17, 4),
              (-10, 4), (-11, 4), (20, 4), (22, 4), (23, 5)]
    for (x, y) in stones:
        for z in range(bed(x, y), 0): vx.set(x, y, z, "mossy_stone")
    for (x, y) in ((1, 3), (-3, 3), (6, 3), (15, 3), (-10, 3)): vx.set(x, y, -1, "mossy_stone")
    for (x, y, z) in ((-6, 3, 0), (23, 3, 0)): vx.set(x, y, z, "mossy_stone")
    for (x, y) in ((-20, 9), (30, 12), (-35, 14), (44, 7)):              # mid-river rocks
        for z in range(-3, 1): vx.set(x, y, z, "mossy_cobble" if z == 0 else "stone")
    # north bank: trees + hills ; south bank: meadow, a few oaks (keep lanes)
    W.hills(vx, -90, 90, 34, 95, seed=7, base_y=34, hmax=9)
    for _ in range(60):
        x, y = r.randint(-85, 85), r.randint(21, 60)
        z0 = 0
        while vx.get(x, y, z0) is not None: z0 += 1
        if vx.get(x, y, z0 - 1) not in ("grass", None) or any(vx.get(x + a, y + b, z0) for a in (-1, 0, 1) for b in (-1, 0, 1)): continue
        W.oak(vx, x, y, r.randint(5, 7), seed=r.randint(0, 999), z0=z0)
    W.oak(vx, -5, 2, 6, seed=21)                                         # drip oak over the sitting spot (053), canopy bottom z=4
    for (x, y) in ((-24, -10), (-38, -4), (16, -14), (30, -8), (-52, -12), (46, -16), (6, -30), (-14, -28)):
        W.oak(vx, x, y, r.randint(5, 6), seed=x * 3 + y)
    for (x, y) in ((-17, -3), (12, -5), (25, -2)): vx.set(x, y, 0, "leaves")
    keep = [(0, 1.2, 2.5), (10, 2.0, 2.2), (-4, -3, 3.0), (-3, 0.8, 1.6)]
    keep += [(x, 1.2, 1.2) for x in range(-40, 12, 2)]                   # run lane along the bank
    keep += [(x, 0.5, 1.2) for x in range(-45, 0, 2)]                    # walk home lane
    sprites_scatter(vx, r, 1300, -60, 60, -40, 3.2, keep, name="sprites_s")
    sprites_scatter(vx, r, 500, -60, 60, 18.5, 34, [], name="sprites_n")
    vx.build("riverbank_world")
    # props
    lg = floating_log("float_log", 2.6); lg.location = (8.0, 5.3, -0.05); lg.rotation_euler = (0, 0, math.radians(8)); I["props"]["float_log"] = lg
    st = stick_prop("stick"); st.location = (7.4, 3.6, 0.04); I["props"]["stick"] = st
    def foam_fn(x, y):
        f = 0.0
        for (sx, sy) in stones + [(-20, 9), (30, 12), (-35, 14), (44, 7)]:
            d = math.hypot(x - (sx + 0.5), y - (sy + 0.5)); f = max(f, 1 - d / 1.4)
        f = max(f, 1 - min(y - RY0, RY1 + 1 - y) / 0.9)
        return f
    rv = _river(I, "river", -90, 91, RY0, RY1 + 1, -0.15, calm=0.7, storm=3.6, foam_fn=foam_fn, res=0.5)
    M = I["marks"]; Fc = I["facing"]
    M.update(slip_stone=(2.5, 4.5, 0.0), slip_paws=(2.5, 5.4, -0.15), puff_start=(-8, -6, 0.0), bank_edge=(10.0, 3.2, 0.0),
             wade_mid=(10.0, 6.5, -2.0), wade_end=(10.0, 9.5, -2.0), land_bank=(-4.0, -3.0, 0.0), land_bank_b=(-2.8, -3.6, 0.0),
             sit_bank=(-3.0, 0.8, 0.0), sit_bank_puff=(-1.8, 0.9, 0.0), drip_point=(-3.3, 1.2, 4.0), log_snag=(8.0, 5.3, -0.05),
             log_jump_from=(7.6, 3.4, 0.0), shake_spot=(-2.0, 0.2, 0.0), tp_reflex=(-4.0, 0.6, 0.0), home_walk_start=(-2.0, 0.5, 0.0),
             run_start=(-34.0, 1.2, 0.0), run_end=(8.5, 1.6, 0.0))
    Fc.update(slip_stone=180, bank_edge=180, wade_end=180, land_bank=20, sit_bank=180, sit_bank_puff=180, log_jump_from=160,
              home_walk_start=-90, run_start=90, run_end=120)
    I["paths"].update(
        puff_to_stones=[(-8, -6, 0), (-2, -1.5, 0), (1.5, 2.0, 0), (2.5, 3.3, 0), (2.5, 4.5, 0.0)],
        bank_run=[(-34, 1.2, 0), (-10, 1.2, 0), (4, 1.4, 0), (8.5, 1.6, 0)],
        wade=[(10, 3.2, 0), (10, 4.3, 0), (10, 4.6, -1.0), (10, 5.3, -1.0), (10, 5.6, -2.0), (10, 9.5, -2.0)],
        log_drift=[(8, 5.3, -0.05), (20, 7, -0.05), (40, 10, -0.05), (70, 11, -0.05)],
        home_walk=[(-2, 0.5, 0), (-20, 0.6, 0), (-45, 0.8, 0)])
    _cam(I, "slip_low", (-2.0, -2.5, 0.6), (2.5, 5.0, 0.5), 24, note="018 wide low")
    _cam(I, "bank_wide", (0, -14, 4.0), (4, 8, 0.5), 24, note="bank establishing")
    _cam(I, "log_medium", (5.0, -1.0, 1.8), (8.0, 5.0, 0.3), 30, note="043")
    _cam(I, "run_side", (-10, -8, 1.6), (-10, 1.2, 1.5), 28, note="045 tracking (move along x)")
    _cam(I, "edge_mcu", (11.6, 1.2, 1.2), (10.0, 3.4, 2.3), 32, note="046 low MCU")
    _cam(I, "wade_wide", (18.0, -6.0, 3.0), (10.0, 8.0, 0.6), 26, note="047")
    _cam(I, "land_wide", (3.5, -12.0, 2.5), (-3.5, -2.5, 0.6), 26, note="051")
    _cam(I, "crane_up_start", (0, -12.0, 1.6), (-2, 6, 2.0), 22, note="052 crane start")
    _cam(I, "crane_up_end", (0, -16.0, 11.0), (-2, 20, 6.0), 22, note="052 crane end (rainbow)")
    _cam(I, "drip_cu", (-1.6, 2.7, 1.3), (-3.1, 1.0, 0.9), 45, note="053 CU hand, from the river side (faces visible)")
    _cam(I, "twoshot_bank", (1.6, 3.3, 1.5), (-2.4, 0.9, 1.0), 28, note="054 3/4 front (they face the river)")
    _cam(I, "home_pullout", (-8.0, -9.0, 2.6), (-16.0, 0.8, 1.2), 26, note="055 pull-out start")
    D = _daylight(I, weather, (-90, 90, -45, 95))
    I["props"]["rainbow"] = None
    return _finish(I, [vx])


def add_rainbow(I, center=None, radius=70.0, face_dir=(0, -1, 0), strength=1.3, alpha=0.5):
    """post-storm rainbow for the set (default far behind the river). Returns vfx36.Rainbow (key .key(f, alpha))"""
    c = center or {"riverbank": (10, 150, -6), "waterfall": (20, 150, -20), "meadow_hut": (10, 160, -8)}[I["name"]]
    rb = FX.Rainbow(c, radius, 2.4, 1.2, face_dir, strength, alpha); I["fx"]["rainbow"] = rb; I["props"]["rainbow"] = rb.ob
    return rb


def add_sunbeams(I, targets=None, alpha=0.2):
    t = targets or {"riverbank": [(-6, 10, 0), (6, 14, 0), (18, 8, 0), (-16, 18, 0)], "waterfall": [(-10, 6, 0), (2, 8, -6)],
                    "meadow_hut": [(0, 10, 0), (10, 0, 0), (-6, -6, 0)]}[I["name"]]
    sb = FX.Sunbeams(t, sun_dir=(0.42, 0.45, -0.79), alpha=alpha); I["fx"]["sunbeams"] = sb; return sb


# ================================================================== 3. WATERFALL
def waterfall(weather="storm", origin=(0, 0, 0), cloud_z=30):
    """river (flows +x) over the lip at x=0; drop 10 m to the pool (pool surface z=-10.15). Upper banks z=0, lower ground z=-10."""
    I = _begin("waterfall", origin); r = random.Random(362); ps = I["_psol"]
    vx = W.Vox(); U = UVBoxes()
    RY0, RY1 = 0, 11; DROP = 10
    # upper level (x < 0) and lower level (x >= 0)
    for x in range(-90, 0):
        for y in range(-45, 60): vx.set(x, y, -1, "grass")
    for x in range(0, 130):
        for y in range(-45, 60): vx.set(x, y, -1 - DROP, "grass")
    # cliff face: stone under the upper level near the edge (x -4..-1), all heights
    for x in range(-5, 0):
        for y in range(-45, 60):
            for z in range(-DROP - 1, -1): vx.set(x, y, z, "stone" if r.random() < 0.8 else ("mossy_cobble" if r.random() < 0.6 else "cobble"))
    for y in range(-45, 60):                                  # irregular (stepped) cliff edge away from the river
        if RY0 - 3 <= y <= RY1 + 3: continue
        cut = r.choice((0, 0, 1, 1, 2))
        for x in range(-cut, 0):
            for z in range(-DROP + r.randint(1, 4), 0): vx.clear(x, y, z)
    # upper river channel (bed top z=-2), flood surface z=+0.15
    for x in range(-90, 0):
        for y in range(RY0, RY1 + 1):
            for z in range(-1, -7, -1): vx.clear(x, y, z)
            for z in range(-7, -2): vx.set(x, y, z, ("gravel" if r.random() < 0.4 else "stone") if z == -3 else "dirt")
        for y in list(range(RY0 - 3, RY0)) + list(range(RY1 + 1, RY1 + 4)):
            for z in range(-6, -1):
                if vx.get(x, y, z) is None: vx.set(x, y, z, "dirt" if x < -5 else "stone")
    # the lip: the channel floor ends in a stone sill at x=-1 (top z=-1) so the water shoots over
    for y in range(RY0, RY1 + 1): vx.set(-1, y, -2, "stone"); vx.set(-1, y, -3, "stone")
    # rocks at the edge (the log bumps against the centre cluster)
    for (x, y, zt) in ((-1, 2, 1), (-1, 3, 0), (-2, 2, 0), (-1, 5, 1), (-1, 6, 1), (-2, 6, 0), (-1, 9, 0), (-1, 10, 1), (-3, 10, 0), (-6, 4, 0)):
        for z in range(-2, zt + 1): vx.set(x, y, z, "mossy_cobble" if z >= 0 else "stone")
    # pool below
    for x in range(0, 16):
        for y in range(-3, 15):
            for z in range(-DROP - 1, -DROP - 4, -1): vx.clear(x, y, z)
            for z in range(-DROP - 6, -DROP - 3): vx.set(x, y, z, "gravel" if z == -DROP - 4 else "stone")
        for y in list(range(-6, -3)) + list(range(15, 18)):
            for z in range(-DROP - 5, -DROP - 1):
                if vx.get(x, y, z) is None: vx.set(x, y, z, "stone")
    for y in range(-3, 15):
        for z in range(-DROP - 5, -DROP - 1):
            if vx.get(16, y, z) is None: vx.set(16, y, z, "stone")
    # stream leaving the pool (+x)
    for x in range(16, 130):
        for y in range(3, 10):
            vx.clear(x, y, -1 - DROP); vx.set(x, y, -2 - DROP, "gravel"); vx.set(x, y, -3 - DROP, "stone")
    vx.allsides = True
    # trees on both levels, hills
    W.hills(vx, -90, 0, 30, 60, seed=9, base_y=30, hmax=8)
    for x in range(60, 130):                                  # far valley hills (lower level) so wides never end in a void
        for y in range(-45, 60):
            h = int(max(0, (x - 60) / 7.0 + 2.5 * math.sin(y * 0.15 + x * 0.05)))
            for z in range(0, h): vx.set(x, y, -DROP + z, "grass" if z == h - 1 else "dirt")
    CAMXY = [(14, -6), (8, -2.5), (9, -13), (7.5, 2.0), (10, 4), (20, -3), (-27, -9), (-15.5, -6)]   # keep trees off the cameras
    taken = []                                                # the lower valley is a forest: tree tops far below the lip = the drop reads
    for _ in range(420):
        x, y = r.randint(-85, 125), r.randint(-44, 58)
        if RY0 - 2 <= y <= RY1 + 2 and x < 20: continue
        if 2 <= y <= 11 and x >= 16: continue
        if x < 0 and (-14 < y < 20 and x > -30): continue
        if -7 <= x <= 17 and -6 <= y <= 18: continue
        if any(abs(x - a) < 3 and abs(y - b) < 3 for (a, b) in taken): continue
        if x in range(-6, 2): continue
        if any(math.hypot(x - cx, y - cy) < 8.0 for (cx, cy) in CAMXY): continue
        z0 = 0 if x < 0 else -DROP
        while vx.get(x, y, z0) is not None: z0 += 1
        taken.append((x, y))
        W.oak(vx, x, y, r.randint(5, 7), seed=r.randint(0, 999), z0=z0)
    for (x, y) in ((-40, -16), (-26, 26), (-48, -6), (12, -26), (10, 24)):
        z0 = 0 if x < 0 else -DROP
        W.oak(vx, x, y, 6, seed=x + y, z0=z0)
    sp_keep = [(-6, -1.5, 2.5), (-10, -1.5, 2.0), (-4, -3, 2.0)]
    sprites_scatter(vx, r, 900, -60, -1, -40, -1, sp_keep, name="sprites_up_s")
    sprites_scatter(vx, r, 400, -60, -1, 13, 40, [], name="sprites_up_n")
    vx.build("waterfall_world")
    # water: upper flood river + pool + stream
    def foam_fn(x, y):
        f = 0.0
        for (rx, ry) in ((-1, 2), (-1, 3), (-2, 2), (-1, 5), (-1, 6), (-2, 6), (-1, 9), (-1, 10), (-3, 10), (-6, 4)):
            d = math.hypot(x - (rx + 0.5), y - (ry + 0.5)); f = max(f, 1 - d / 1.6)
        f = max(f, smoothstep(-5.0, 0.0, x))                             # white water toward the lip
        f = max(f, 1 - min(y - RY0, RY1 + 1 - y) / 1.0)
        return f
    rv = _river(I, "river", -90, -1.0, RY0 - 0.35, RY1 + 1.35, 0.15, calm=0.9, storm=4.2, calm_waves=0.04, storm_waves=0.25, foam_fn=foam_fn)
    def pool_foam(x, y): return max(0.0, 1 - (x - 1.5) / 6.0)
    pool = _river(I, "pool", 0.0, 16.0, -3, 15, -DROP - 0.15, calm=0.4, storm=1.4, calm_waves=0.03, storm_waves=0.14, foam_fn=pool_foam)
    stream = _river(I, "stream", 16.0, 70, 3, 10, -DROP - 0.15, calm=0.6, storm=2.6, res=1.0)
    fall = FX.Waterfall("waterfall", 0.0, RY0 - 0.2, RY1 + 1.2, 0.15, -DROP - 0.15, u0=2.4)
    I["falls"]["waterfall"] = fall
    fp = FX.FoamPlane("pool_foam", 1.0, 9.0, -1.0, 13.0, -DROP - 0.12, speed=1.2); I["fx"]["pool_foam"] = fp
    # spray / mist / churn (ambient loops)
    I["fx"]["spray_bottom"] = FX.spray_loop((2.3, 0.0, -DROP - 0.1), (2.3, 12.0, -DROP - 0.1), n=70, up=(2.5, 4.5), out=(0.3, 1.5), name="spray_bottom")
    I["fx"]["spray_rocks"] = FX.spray_loop((-1.0, 1.5, 0.3), (-1.0, 10.5, 0.3), n=30, up=(1.2, 2.2), out=(0.6, 1.6), period=(14, 22),
                                           size=(0.05, 0.09), name="spray_rocks")
    I["fx"]["churn"] = FX.foam_churn((4.0, 6.0, 0), (5.0, 12.0), n=45, z=-DROP - 0.12)
    mo, md = FX.mist((4.5, 6.0, -DROP + 2.0), (15, 22, 8.0), 0.3, name="mist_bottom"); I["props"]["mist_bottom"] = mo; I["fx"]["mist_bottom_density"] = md
    mo2, md2 = FX.mist((1.2, 6.0, 0.4), (7.0, 18, 3.5), 0.1, name="mist_lip"); I["props"]["mist_lip"] = mo2; I["fx"]["mist_lip_density"] = md2
    # props
    lg = floating_log("float_log", 2.6); lg.location = (-1.50, 4.35, 0.13); lg.rotation_euler = (0, 0, math.radians(-4)); I["props"]["float_log"] = lg
    M = I["marks"]; Fc = I["facing"]
    M.update(bank_hook=(-6.0, -1.6, 0.0), bank_hook_b=(-3.6, -1.4, 0.0), log_at_lip=(-1.50, 4.35, 0.13), lip_center=(0.0, 6.0, 0.15),
             lip_rock=(-1.0, 5.5, 1.0), fall_bottom=(3.4, 6.0, -DROP - 0.15), log_land=(5.7, 7.8, -DROP - 0.15), pool_center=(7.0, 6.0, -DROP - 0.15),
             ender_reach_log=(-3.2, 4.6, -1.9), teleport_out_air=(3.8, 7.6, -5.0), lower_bank=(6.0, -6.0, -DROP), upper_bank_safe=(-12, -6, 0.0))
    Fc.update(bank_hook=165, bank_hook_b=180, ender_reach_log=70)
    I["paths"].update(log_drift=[(-40, 5.5, 0.08), (-20, 5.5, 0.08), (-8, 2.6, 0.08), (-4, 3.0, 0.08), (-1.50, 4.35, 0.13)],
                      log_over=[(-1.50, 4.35, 0.13), (-2.6, 5.5, 0.08), (-2.6, 7.5, 0.08), (-1.2, 7.6, 0.08), (0.6, 7.8, -0.1), (1.8, 7.8, -0.6), (3.1, 7.8, -3.0), (4.6, 7.8, -6.5), (5.7, 7.8, -9.9)],
                      bank_to_edge=[(-14, -1.6, 0), (-6, -1.6, 0)])
    _cam(I, "hook_wide_start", (14.0, -6.0, 7.0), (-4.0, 4.0, -0.5), 24, note="001 push-in start: from above the valley, looking back at the lip (water falls toward the lens)")
    _cam(I, "hook_wide_end", (8.0, -2.5, 4.2), (-3.5, 3.5, 0.0), 26, note="001 push-in end")
    _cam(I, "river_up_start", (-27, -9, 10.0), (0.5, 6.0, -3.5), 24, note="alt: upstream over the flood toward the lip")
    _cam(I, "river_up_end", (-15.5, -6.0, 6.0), (-1.0, 5.8, -2.0), 26, note="alt push-in end")
    _cam(I, "hook_mcu_low", (-3.7, 0.4, 0.75), (-6.0, -1.5, 2.2), 30, note="002 low MCU 3/4 front from over the water (Ender faces the river)")
    _cam(I, "top_down", (-16, 5.4, 17), (-15, 5.6, 0), 22, note="044 top-down over the river (log passes)")
    _cam(I, "log_medium", (-6.0, 0.9, 2.3), (-2.4, 5.4, 0.6), 28, note="048")
    _cam(I, "side_fall", (9.0, -13.0, -4.5), (0.6, 6.0, -4.0), 22, note="049 side view of the drop")
    _cam(I, "midair", (7.5, 2.0, -4.2), (3.8, 7.6, -5.0), 30, note="050 CU mid-air (characters fall along log_over x~2)")
    _cam(I, "lip_from_below", (10.0, 4.0, -8.5), (0.5, 6.5, -1.0), 22, note="looking up at the lip + falling sheet")
    _cam(I, "pool_wide", (20, -3, -5.5), (1, 6, -4.0), 24, note="pool / waterfall establishing")
    D = _daylight(I, weather, (-90, 70, -45, 60), cloud_z=cloud_z)
    fall.look(1, flood=1.0 if weather == "storm" else 0.0)
    fall.speed(1, 8.0 if weather == "storm" else 6.0)
    return _finish(I, [vx])


def smoothstep(a, b, x): return FX.smoothstep(a, b, x)


SETS = dict(meadow_hut=meadow_hut, riverbank=riverbank, waterfall=waterfall)


# ================================================================== CLI still
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    setname, out, Wd, Hd, spp = a[0], a[1], int(a[2]), int(a[3]), int(a[4])
    camname = a[5] if len(a) > 5 and a[5] != "-" else None
    wx = a[6] if len(a) > 6 else None
    reset()
    I = SETS[setname](**({"weather": wx} if wx else {}))
    if camname is None: camname = list(I["cams"])[0]
    make_cam(I, camname)
    finish_fx(I, 24)
    setup_render(Wd, Hd, spp, 1, 24, motion_blur=0.0, persistent=False)
    S().cycles.volume_step_rate = 4.0
    S().frame_set(12); S().render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("WROTE", out)
