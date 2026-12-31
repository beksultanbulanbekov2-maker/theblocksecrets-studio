"""MS35 "We Went Looking for HEROBRINE" - ENVIRONMENT SETS (Blender 5.2 / 4.2, CPU).
STYLE53 approved world (16x16 pixel blocks, assets/blk4) + own extra pixel art (ms35/assets/blk35, mk35assets.py).
World units: 1 block = 1 m, ground top z = 0 (ground blocks occupy z in [-1, 0]). Steve = 1.8 m.

Every set function builds the location (call core.reset() first) and returns a SetInfo dict:
  name, origin
  marks   {name: (x, y, z)}            character spots / prop spots (world coords, z = floor height)
  facing  {name: yaw_deg}               suggested yaw for a mark (rig convention: front = (sin yaw, -cos yaw))
  paths   {name: [(x, y, z), ...]}      walk / run lanes (checked free of voxels + prop solids)
  cams    {name: dict(loc, look, lens, roll, note)}  suggested cameras (checked: never inside voxels)
  lights  {name: bpy light object}      the base light rig (night sky + practicals); weather hooks add more
  props   {name: object or dict}        toggle-able / animatable props (posters, shutter, lanterns, compass ...)
  solids  [((x0, y0, z0), (x1, y1, z1)), ...]  AABBs for collision checks (voxels z >= 0 merged + prop boxes)
  vox     world.Vox  (cell lookup)   walkable  [AABBs that are solid but meant to be walked ON (bridge log)]
  weather dict: defaults + areas used by the weather hooks
  qc      list of warnings found by the build-time checks (empty = clean)
Weather hooks:  add_rain(I, ...), rain_fall(obj, f0, f1), add_fog(I, ...), add_lightning(I, frames|None), make_wet(I),
                apply_weather(I, kind)  kind in {"default", "none", "drizzle", "rain", "storm", "fog"}
Utilities:      make_cam(I, name), is_free(I, p, r), check_cam(I, loc), check_path(I, pts), yaw_to(a, b)
Props:          compass_prop(), amber_lantern(), white_lamp(), minecart(), poster_quad()
CLI still:      python sets35.py -- SETNAME OUT_RAW.png W H SPP [CAMNAME]   (grade: python3 ../v52/h35post2.py RAW OUT [exposure])
"""
import sys, os, math, random
MS35DIR = os.path.dirname(os.path.abspath(__file__))
V52 = os.path.join(os.path.dirname(MS35DIR), "v52")
for p in (V52, MS35DIR):
    if p not in sys.path: sys.path.insert(0, p)
import bpy
from mathutils import Vector as V, Quaternion
import core
from core import *
import world as W
import s53 as S5
import h35 as H
from h35 import fog, plight, spot, night_sky, moonlight, spruce, moon_disc
import h35v2 as H2

W.STYLE53 = True
B35 = os.path.join(MS35DIR, "assets", "blk35") + os.sep
_ORIG_BLK4 = W.BLK4 if not getattr(W.BLK4, "_ms35", False) else W._ORIG_BLK4
W._ORIG_BLK4 = _ORIG_BLK4
EMIT35 = {"amber_crystal": 1.1, "amber_shard": 2.2}
ALPHA35 = {"amber_shard", "rail", "mark_scratch", "mark_arrow", "footprints", "burn_ring", "poster_brother", "compass_face", "compass_lid"}


def BLK(tex):
    """STYLE53 block/decal material; looks in ms35/assets/blk35 first, then the approved assets/blk4."""
    if not os.path.exists(B35 + tex + ".png"): return _ORIG_BLK4(tex)
    name = "b35_" + tex
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = core._img(B35 + tex + ".png"); t.interpolation = "Closest"
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    if tex in ALPHA35: l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if tex in EMIT35:
        l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = EMIT35[tex]
    b.inputs["Roughness"].default_value = 0.85
    try: b.inputs["Specular IOR Level"].default_value = 0.15
    except Exception: pass
    MATS[name] = m; return m


BLK._ms35 = True
W.BLK4 = BLK                       # runtime extension (world.py itself is not edited)
W.BT.update({"amber": ("amber_crystal", "amber_crystal", "amber_crystal", 1.0), "bookshelf": ("planks", "bookshelf", "planks", 1.0),
             "furnace": ("cobble", "furnace", "cobble", 1.0), "mud": ("mud", "mud", "mud", 1.0),
             "wool_red": ("wool_red", "wool_red", "wool_red", 1.0), "wool_grey": ("wool_grey", "wool_grey", "wool_grey", 1.0)})
W.EMIT["amber_crystal"] = 1.1
NONSOLID = {"water", "door", "door_lo", "door_hi"}


# ================================================================== geometry helpers
class Quads:
    """free textured quads (decals, posters, signs, floor marks) - one mesh, per-quad material, 0..1 UVs"""
    def __init__(self): self.v, self.f, self.uv, self.fm, self.mats = [], [], [], [], []
    def add(self, c, u, v, mat, uvr=(0, 0, 1, 1)):
        c, u, v = V(c), V(u), V(v)
        if mat not in self.mats: self.mats.append(mat)
        i = len(self.v); self.v += [tuple(c - u - v), tuple(c + u - v), tuple(c + u + v), tuple(c - u + v)]
        self.f.append((i, i + 1, i + 2, i + 3)); u0, v0, u1, v1 = uvr; self.uv += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.fm.append(self.mats.index(mat))
    def floor(self, x, y, z, w, h, mat, rot=0.0, uvr=(0, 0, 1, 1)):
        ca, sa = math.cos(rot), math.sin(rot)
        self.add((x, y, z), (ca * w / 2, sa * w / 2, 0), (-sa * h / 2, ca * h / 2, 0), mat, uvr)
    def wall(self, c, facing, w, h, mat, uvr=(0, 0, 1, 1), off=0.012):
        nrm = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}[facing]
        u = {"+x": (0, w / 2, 0), "-x": (0, -w / 2, 0), "+y": (-w / 2, 0, 0), "-y": (w / 2, 0, 0)}[facing]
        cc = V(c) + V(nrm) * off
        self.add(cc, u, (0, 0, h / 2), mat, uvr)
    def build(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = self.uv[lp.vertex_index]
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fm[i]
        return link(bpy.data.objects.new(name, me))


def emis(name, rgb, strength): return S5.emis(name, rgb, strength)


def darken_mat(tex, k):
    m = BLK(tex); n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    t = [x for x in n if x.type == "TEX_IMAGE"][0]
    mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    l.new(t.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (k, k, k, 1); l.new(mul.outputs[2], b.inputs["Base Color"])


def own_emis(name, rgb, strength):
    """a NEW emissive material every call (so each lantern can be keyed on/off on its own)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
    b.inputs["Emission Strength"].default_value = strength; return m


def ubox(u, c, s, tex):
    """textured box (16px/block pixel UVs) into an S5.UVBoxes builder"""
    u.box(c, s, BLK(tex) if isinstance(tex, str) else tex)


def yaw_to(a, b):
    """rig yaw so that the character at a faces b (front = (sin yaw, -cos yaw))"""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def rot_cell(x, y, rot):
    cx, cy = x + 0.5, y + 0.5
    if rot == 90: cx, cy = -cy, cx
    elif rot == 180: cx, cy = -cx, -cy
    elif rot == 270: cx, cy = cy, -cx
    return math.floor(cx), math.floor(cy)


def rot_pt(x, y, rot):
    if rot == 90: return -y, x
    if rot == 180: return -x, -y
    if rot == 270: return y, -x
    return x, y


def place(vx, tmp, ox, oy, rot):
    for (x, y, z), t in tmp.b.items():
        rx, ry = rot_cell(x, y, rot); vx.set(rx + ox, ry + oy, z, t)


def shell(vx, carved, t_fn, thick=2):
    """solid rock only around carved space (fast caves/tunnels): every non-carved cell within `thick` of a carved cell"""
    for (x, y, z) in carved:
        for dx in range(-thick, thick + 1):
            for dy in range(-thick, thick + 1):
                for dz in range(-thick, thick + 1):
                    k = (x + dx, y + dy, z + dz)
                    if k not in carved and k not in vx.b: vx.b[k] = t_fn(*k)


def house(vx, ox, oy, w=7, d=6, h=3, rot=0, z0=-1, boarded=False, U=None, lit=0.0, name="house"):
    """approved house53 placed with rotation (door on the -y face before rotation; rot 90 -> door faces +x, 270 -> -x).
    Floor top at z=0 (z0=-1), windows at z=1..2 (eye level), interior height 3. Returns door/window info in world coords."""
    tmp = W.Vox(); dxx = w // 2; W.house53(tmp, 0, 0, w, d, h, dxx, z0)
    place(vx, tmp, ox, oy, rot)
    def P(x, y): px, py = rot_pt(x, y, rot); return (px + ox, py + oy)
    def N(nx, ny): return rot_pt(nx, ny, rot)
    door_c = P(dxx + 0.5, 0.5); out = P(dxx + 0.5, -0.9); inside = P(dxx + 0.5, 1.6)
    wins = []
    for (x, y, z), t in tmp.b.items():
        if t == "glass":
            n = (0, -1) if y == 0 else ((-1, 0) if x == 0 else ((1, 0) if x == w - 1 else (0, 1)))
            c = P(x + 0.5, y + 0.5); nn = N(*n); wins.append(dict(c=(c[0], c[1], z + 0.5), n=nn))
    if boarded and U is not None:
        for wd in wins:
            c = V(wd["c"]); nn = V((wd["n"][0], wd["n"][1], 0)); p = c + nn * 0.56
            tang = V((-nn.y, nn.x, 0))
            for (dz, ang) in ((0.22, 1), (-0.18, -1)):
                sz = (abs(tang.x) * 1.15 + abs(nn.x) * 0.06, abs(tang.y) * 1.15 + abs(nn.y) * 0.06, 0.16)
                U.box((p.x, p.y, p.z + dz), sz, BLK("dark_oak"))
    ctr = P(w / 2, d / 2)
    if lit > 0: plight((ctr[0], ctr[1], 1.6), lit, (255, 170, 90), 0.6, name + "_warm")
    return dict(door=door_c, out=(out[0], out[1], 0.0), inside=(inside[0], inside[1], 0.0), wins=wins, center=(ctr[0], ctr[1], 0.0), rot=rot)


def big_oak(vx, x, y, h=9, seed=0, r_can=4):
    """huge 2x2 oak (MC 'dark forest' style): thick trunk, roots, wide flat irregular canopy"""
    r = random.Random(seed)
    for dx in (0, 1):
        for dy in (0, 1):
            for z in range(0, h): vx.set(x + dx, y + dy, z, "log")
    for (dx, dy) in ((-1, 0), (2, 1), (0, -1), (1, 2)):
        if r.random() < 0.6: vx.set(x + dx, y + dy, 0, "log")
    for k in range(r.randint(2, 3)):                                     # side branches
        z = r.randint(h - 4, h - 2); ddx, ddy = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        for s in range(1, 3): vx.set(x + (1 if ddx > 0 else 0) + ddx * s, y + (1 if ddy > 0 else 0) + ddy * s, z + s // 2, "log")
    cx, cy = x + 1, y + 1
    for dz in range(-2, 2):
        rad = r_can - (1 if dz == 1 else 0) - (1 if dz == -2 else 0)
        for ddx in range(-rad - 1, rad + 1):
            for ddy in range(-rad - 1, rad + 1):
                dd = math.hypot(ddx + 0.5, ddy + 0.5)
                if dd > rad + r.uniform(-0.6, 0.4): continue
                vx.set(cx + ddx, cy + ddy, h + dz, "leaves")


def dead_tree(vx, x, y, h, seed, z0=0, t="spruce_log"):
    r = random.Random(seed)
    for z in range(z0, z0 + h): vx.set(x, y, z, t)
    for k in range(r.randint(2, 4)):
        z = r.randint(z0 + h // 2, z0 + h - 1); dx, dy = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        for s in range(1, r.randint(2, 4)): vx.set(x + dx * s, y + dy * s, z + (s // 2), t)


def boulder(vx, x, y, r_, seed, t=("stone", "mossy_cobble", "cobble"), z0=0):
    rr = random.Random(seed)
    for dx in range(-r_, r_ + 1):
        for dy in range(-r_, r_ + 1):
            for dz in range(0, r_ + 1):
                if math.sqrt(dx * dx + dy * dy + (dz * 1.4) ** 2) <= r_ + rr.uniform(-0.3, 0.3): vx.set(x + dx, y + dy, z0 + dz, rr.choice(t))


def forest(vx, r, x0, x1, y0, y1, n, free, kinds=("spruce",), hmin=10, hmax=17, gap=3, taken=None):
    """scatter trees; free(x, y, rad) -> bool keeps lanes/clearings open"""
    taken = taken if taken is not None else []
    for _ in range(n):
        x, y = r.randint(x0, x1), r.randint(y0, y1)
        k = r.choice(kinds); rad = 3.0 if k == "oak2" else (1.6 if k == "spruce" else 1.0)
        if not free(x, y, rad): continue
        if any(abs(x - a) < gap and abs(y - b) < gap for (a, b) in taken): continue
        taken.append((x, y))
        if k == "spruce": spruce(vx, x, y, r.randint(hmin, hmax), 0, seed=r.randint(0, 99999))
        elif k == "oak2": big_oak(vx, x, y, r.randint(8, 11), seed=r.randint(0, 9999), r_can=r.randint(3, 5))
        elif k == "dead": dead_tree(vx, x, y, r.randint(5, 9), r.randint(0, 9999))
        elif k == "oak": W.oak(vx, x, y, r.randint(5, 7), seed=r.randint(0, 999))
    return taken


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def poly_dist(px, py, pts):
    return min(seg_dist(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(len(pts) - 1))


def fence_line(U, solids, p0, p1, h=1.5, every=1.0, skip=None):
    """spruce fence (posts + 2 rails) from p0 to p1"""
    p0, p1 = V((*p0, 0)), V((*p1, 0)); d = p1 - p0; L = d.length; u = d / L; m = BLK("spruce")
    n = int(L / every)
    for i in range(n + 1):
        q = p0 + u * (i * every)
        if skip and skip(q.x, q.y): continue
        U.box((q.x, q.y, h / 2), (0.25, 0.25, h), m); solids.append(((q.x - 0.13, q.y - 0.13, 0), (q.x + 0.13, q.y + 0.13, h)))
        if i < n:
            c = q + u * (every / 2)
            if skip and skip(c.x, c.y): continue
            for z in (0.55, 1.1):
                sz = (abs(u.x) * every + 0.1, abs(u.y) * every + 0.1, 0.12)
                U.box((c.x, c.y, z), (max(sz[0], 0.1), max(sz[1], 0.1), 0.12), m)
            solids.append(((min(q.x, c.x + u.x * every / 2) - 0.08, min(q.y, c.y + u.y * every / 2) - 0.08, 0.45),
                           (max(q.x, c.x + u.x * every / 2) + 0.08, max(q.y, c.y + u.y * every / 2) + 0.08, 1.2)))


# ================================================================== props
def compass_prop(name="compass", d=0.15, open_lid=0.0, cord=True):
    """iron pocket compass, pixel style. Lies flat (face +z) at the origin. Returns dict(root, needle, lid, ring).
    needle: child, rotate rotation_euler.z (0 = needle red tip toward +y). lid: child hinged at +y edge, rotation_euler.x
    (0 = closed, ~-1.9 rad = open, inside drawing of two brothers faces the viewer)."""
    iron = FLAT("cmp_iron", (128, 130, 138), 0.35, 0.6); dark = FLAT("cmp_dark", (70, 72, 78), 0.4, 0.5)
    t = d * 0.2
    dec = W.Decor()
    dec.box((0, 0, t / 2), (d, d * 0.72, t), iron); dec.box((0, 0, t / 2 - 0.0006), (d * 0.72, d, t - 0.0012), iron)
    dec.box((0, d * 0.5 + 0.012, t * 0.6), (0.03, 0.03, 0.02), dark)                  # crown / bail
    root = dec.build(name)
    q = Quads(); q.floor(0, 0, t + 0.0015, d * 0.98, d * 0.98, BLK("compass_face")); fo = q.build(name + "_face"); fo.parent = root
    nd = W.Decor(); red = FLAT("cmp_red", (200, 30, 30), 0.4); wht = FLAT("cmp_white", (235, 235, 235), 0.4)
    nd.box((0, d * 0.17, 0), (d * 0.08, d * 0.34, 0.006), red); nd.box((0, -d * 0.17, 0), (d * 0.08, d * 0.34, 0.006), wht)
    nd.box((0, 0, 0.0015), (d * 0.1, d * 0.1, 0.006), dark)
    needle = nd.build(name + "_needle"); needle.parent = root; needle.location = (0, 0, t + 0.006)
    ld = W.Decor(); ld.box((0, -d / 2, 0.006), (d, d * 0.72, 0.012), iron); ld.box((0, -d / 2, 0.0055), (d * 0.72, d * 0.999, 0.0108), iron)   # slightly lower: no coplanar overlap (Cycles self-shadow)
    lid = ld.build(name + "_lid"); lid.parent = root; lid.location = (0, d / 2, t)
    q2 = Quads(); q2.add((0, -d / 2, -0.0015), (-d * 0.47, 0, 0), (0, d * 0.47, 0), BLK("compass_lid")); lin = q2.build(name + "_lid_in"); lin.parent = lid
    lid.rotation_euler = (open_lid, 0, 0)
    ring = None
    if cord:
        cd = W.Decor(); cm = FLAT("cmp_cord", (50, 38, 28), 0.8)
        for k in range(14):                                                           # loop of cord upward (for wearing)
            a = k / 14 * 2 * math.pi; a2 = (k + 1) / 14 * 2 * math.pi
            p1 = V((0.11 * math.sin(a), d / 2 + 0.03 + 0.2 * (1 - math.cos(a)), 0.01)); p2 = V((0.11 * math.sin(a2), d / 2 + 0.03 + 0.2 * (1 - math.cos(a2)), 0.01))
            c = (p1 + p2) / 2; ln = (p2 - p1).length; ang = math.atan2(p2.y - p1.y, p2.x - p1.x)
            cd.box(tuple(c), (ln + 0.004, 0.008, 0.008), cm, ang)
        ring = cd.build(name + "_cord"); ring.parent = root
    return dict(root=root, needle=needle, lid=lid, face=fo, cord=ring)


def amber_lantern(name, loc, scale=1.0, emit=9.0, light=40.0, chain=0.35, own=True, radius=0.08):
    """AMBER lantern (the lure/danger colour): iron frame + glowing core + chain up. loc = hang point (top of chain).
    Returns dict(obj, light, mat). Key mat emission + light.energy to switch it on/off."""
    s = scale; fr = FLAT("lan_iron", (38, 36, 34), 0.45)
    gm = own_emis(name + "_glow", (255, 150, 40), emit) if own else emis("lan_glow", (255, 150, 40), emit)
    d = W.Decor(); zc = -chain - 0.2 * s
    d.box((0, 0, zc), (0.2 * s, 0.2 * s, 0.22 * s), gm)
    for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): d.box((0.105 * s * x, 0.105 * s * y, zc), (0.03 * s, 0.03 * s, 0.27 * s), fr)
    d.box((0, 0, zc + 0.14 * s), (0.26 * s, 0.26 * s, 0.05 * s), fr); d.box((0, 0, zc - 0.14 * s), (0.26 * s, 0.26 * s, 0.05 * s), fr)
    d.box((0, 0, zc + 0.19 * s), (0.08 * s, 0.08 * s, 0.06 * s), fr)
    if chain > 0: d.box((0, 0, -chain / 2), (0.02 * s, 0.02 * s, chain), fr)
    ob = d.build(name); ob.location = loc; ob.visible_shadow = False
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = light; L.color = c8((255, 150, 50)); L.shadow_soft_size = radius * s
    lo = link(bpy.data.objects.new(name + "_L", L)); lo.parent = ob; lo.location = (0, 0, zc)
    return dict(obj=ob, light=lo, mat=gm)


def white_lamp(name, loc, light=30.0, emit=12.0):
    """WHITE lamp (protection colour) - a small blocky iron lamp with a white core, standing (loc = base)"""
    fr = FLAT("wl_iron", (60, 62, 66), 0.4); gm = own_emis(name + "_glow", (235, 242, 255), emit)
    d = W.Decor(); d.box((0, 0, 0.03), (0.22, 0.22, 0.06), fr); d.box((0, 0, 0.18), (0.16, 0.16, 0.22), gm)
    for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): d.box((0.085 * x, 0.085 * y, 0.18), (0.025, 0.025, 0.26), fr)
    d.box((0, 0, 0.32), (0.2, 0.2, 0.04), fr); d.box((0, 0, 0.36), (0.05, 0.05, 0.05), fr)
    ob = d.build(name); ob.location = loc; ob.visible_shadow = False
    L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = light; L.color = c8((225, 235, 255)); L.shadow_soft_size = 0.06
    lo = link(bpy.data.objects.new(name + "_L", L)); lo.parent = ob; lo.location = (0, 0, 0.18)
    return dict(obj=ob, light=lo, mat=gm)


def minecart(name, loc, yaw=0.0, tilt=0.0):
    """blocky iron minecart (open top), wheels; loc = floor point under its centre"""
    ir = FLAT("cart_iron", (96, 98, 104), 0.45, 0.4); dk = FLAT("cart_dark", (36, 36, 40), 0.6); wd = FLAT("cart_wheel", (30, 30, 32), 0.6)
    d = W.Decor(); L, Wd, Hh, t = 1.0, 0.8, 0.55, 0.07; z0 = 0.16
    d.box((0, 0, z0 + t / 2), (Wd, L, t), ir)
    d.box((0, -L / 2 + t / 2, z0 + Hh / 2), (Wd, t, Hh), ir); d.box((0, L / 2 - t / 2, z0 + Hh / 2), (Wd, t, Hh), ir)
    d.box((-Wd / 2 + t / 2, 0, z0 + Hh / 2), (t, L, Hh), ir); d.box((Wd / 2 - t / 2, 0, z0 + Hh / 2), (t, L, Hh), ir)
    d.box((0, 0, z0 + t + 0.01), (Wd - 2 * t, L - 2 * t, 0.02), dk)
    for x in (-Wd / 2 - 0.02, Wd / 2 + 0.02):
        for y in (-0.3, 0.3): d.box((x, y, 0.13), (0.05, 0.24, 0.24), wd)
    ob = d.build(name); ob.location = loc; ob.rotation_euler = (tilt, 0, R(yaw))
    return ob


def poster_quad(name, tex, c, facing, w, h):
    q = Quads(); q.wall(c, facing, w, h, BLK(tex)); return q.build(name)


def hinge(name, pivot, child):
    """empty pivot for hinged props (shutters, lids): rotate the returned empty's Z"""
    e = link(bpy.data.objects.new(name, None)); e.location = pivot
    child.parent = e; child.location = (child.location.x - pivot[0], child.location.y - pivot[1], child.location.z - pivot[2]); return e


def fireflies(name, center, n=24, spread=(2.5, 1.2, 0.8), seed=3, strength=30.0):
    r = random.Random(seed); m = emis("firefly", (220, 255, 120), strength); d = W.Decor()
    for _ in range(n):
        d.box((center[0] + r.uniform(-spread[0], spread[0]), center[1] + r.uniform(-spread[1], spread[1]), center[2] + r.uniform(0, spread[2])),
              (0.035, 0.035, 0.035), m)
    o = d.build(name); o.visible_shadow = False; return o


def eyes_pair(name, pos, yaw=0.0, s=1.0, strength=40.0):
    """two white glowing eyes (Herobrine in the dark) - own material so they can blink/fade"""
    m = own_emis(name + "_m", (255, 255, 255), strength); d = W.Decor()
    for x in (-0.11, 0.11): d.box((x * s, 0, 0), (0.08 * s, 0.03, 0.05 * s), m)
    o = d.build(name); o.location = pos; o.rotation_euler = (0, 0, R(yaw)); o.visible_shadow = False
    return dict(obj=o, mat=m)


# ================================================================== SetInfo + checks
def _begin(name, origin):
    return dict(name=name, origin=tuple(origin), marks={}, facing={}, paths={}, cams={}, lights={}, props={}, solids=[], walkable=[],
                weather={}, qc=[], _before=set(o.name for o in bpy.data.objects), _psol=[])


def vox_boxes(vx):
    cols = {}
    for (x, y, z), t in vx.b.items():
        if z >= 0 and t not in NONSOLID: cols.setdefault((x, y), []).append(z)
    runs = {}
    for (x, y), zs in cols.items():
        zs.sort(); s = zs[0]; p = s
        for z in zs[1:] + [None]:
            if z is not None and z == p + 1: p = z; continue
            runs.setdefault((y, s, p), []).append(x)
            if z is not None: s = p = z
    rows = {}
    for (y, z0, z1), xs in runs.items():
        xs.sort(); s = xs[0]; p = s
        for x in xs[1:] + [None]:
            if x is not None and x == p + 1: p = x; continue
            rows.setdefault((s, p, z0, z1), []).append(y)
            if x is not None: s = p = x
    out = []
    for (x0, x1, z0, z1), ys in rows.items():
        ys.sort(); s = ys[0]; p = s
        for y in ys[1:] + [None]:
            if y is not None and y == p + 1: p = y; continue
            out.append(((x0, s, z0), (x1 + 1, p + 1, z1 + 1)))
            if y is not None: s = p = y
    return out


def _local(I, p): o = I["origin"]; return (p[0] - o[0], p[1] - o[1], p[2] - o[2])


def is_free(I, p, r=0.3, ground=True):
    """True if a sphere-ish cube of radius r at world point p touches no voxel (incl. ground/water) and no prop solid"""
    q = _local(I, p); vx = I["vox"]
    for x in range(math.floor(q[0] - r), math.floor(q[0] + r) + 1):
        for y in range(math.floor(q[1] - r), math.floor(q[1] + r) + 1):
            for z in range(math.floor(q[2] - r), math.floor(q[2] + r) + 1):
                t = vx.get(x, y, z)
                if t is None: continue
                if not ground and z < 0: continue
                return False
    for (a, b) in I["_psol"]:
        if all(a[k] - r < q[k] < b[k] + r for k in range(3)): return False
    return True


def check_cam(I, loc, r=0.3): return is_free(I, loc, r)


def check_path(I, pts, r=0.28, hmax=1.8, step=0.25):
    """body column (r, z 0.05..hmax) along a path must not hit solid voxels (z>=0, not doors/water) or prop solids; returns bad points"""
    vx = I["vox"]; bad = []
    for i in range(len(pts) - 1):
        a, b = V(pts[i]), V(pts[i + 1]); n = max(1, int((b - a).length / step))
        for k in range(n + 1):
            p = V(_local(I, a.lerp(b, k / n))); hit = False
            for z in range(max(0, math.floor(p.z + 0.05)), math.floor(p.z + hmax) + 1):
                for x in range(math.floor(p.x - r), math.floor(p.x + r) + 1):
                    for y in range(math.floor(p.y - r), math.floor(p.y + r) + 1):
                        t = vx.get(x, y, z)
                        if t is not None and t not in NONSOLID and t != "path": hit = True
            for (lo, hi) in I["_psol"]:
                if lo[0] - r < p.x < hi[0] + r and lo[1] - r < p.y < hi[1] + r and lo[2] < p.z + hmax and hi[2] > p.z + 0.05: hit = True
            if hit: bad.append(tuple(round(v, 2) for v in p))
    return bad


def _finish(I, vx):
    I["vox"] = vx
    o = V(I["origin"])
    new = [ob for ob in bpy.data.objects if ob.name not in I["_before"]]
    root = link(bpy.data.objects.new("SET_" + I["name"], None)); root.location = o
    for ob in new:
        if ob.parent is None: ob.parent = root
    I["root"] = root
    sh = lambda p: tuple(p[k] + o[k] for k in range(3))
    I["solids"] = [(sh(a), sh(b)) for (a, b) in vox_boxes(vx)] + [(sh(a), sh(b)) for (a, b) in I["_psol"]]
    I["walkable"] = [(sh(a), sh(b)) for (a, b) in I["walkable"]]
    I["marks"] = {k: sh(v) for k, v in I["marks"].items()}
    I["paths"] = {k: [sh(p) for p in v] for k, v in I["paths"].items()}
    for c in I["cams"].values(): c["loc"] = sh(c["loc"]); c["look"] = sh(c["look"])
    for k, w in list(I["weather"].items()):
        if k.endswith("_center") or k.endswith("_pos") or k.endswith("_top"): I["weather"][k] = sh(w)
    # NOTE: I["_psol"] stays in LOCAL coords (used by is_free/check_path together with _local); I["solids"] is world
    for n, c in I["cams"].items():
        if not is_free(I, c["loc"], 0.3):                       # nudge toward the look point (max 3 m), else report
            L, T = V(c["loc"]), V(c["look"]); d = (T - L).normalized(); ok = False
            for k in range(1, 9):
                q = L + d * (0.4 * k)
                if is_free(I, q, 0.3): c["loc"] = tuple(q); c["note"] += " [auto-nudged %.1f m]" % (0.4 * k); ok = True; break
            if not ok: I["qc"].append("CAM INSIDE/TOUCHING GEOMETRY: %s at %s" % (n, tuple(round(v, 2) for v in c["loc"])))
    for n, p in I["paths"].items():
        bad = check_path(I, p)
        if bad: I["qc"].append("PATH BLOCKED: %s (%d pts) first %s" % (n, len(bad), bad[0]))
    for k in ("_before",): I.pop(k, None)
    print("[sets35] %s: %d voxels, %d solid boxes, %d marks, %d cams, %d paths, QC: %s" % (
        I["name"], len(vx.b), len(I["solids"]), len(I["marks"]), len(I["cams"]), len(I["paths"]), "OK" if not I["qc"] else I["qc"]))
    return I


def _cam(I, name, loc, look, lens=24, roll=0.0, note=""):
    I["cams"][name] = dict(loc=tuple(loc), look=tuple(look), lens=lens, roll=roll, note=note)


def make_cam(I, name, set_active=True):
    """static camera object from a suggested camera (the shot framework animates its own)"""
    c = I["cams"][name]; d = bpy.data.cameras.new("cam_" + name); d.lens = c["lens"]; d.clip_start = 0.05; d.clip_end = 1500; d.dof.use_dof = False
    o = link(bpy.data.objects.new("cam_" + name, d)); o.location = c["loc"]
    q = (V(c["look"]) - V(c["loc"])).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(c["roll"]))
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
    if set_active: S().camera = o
    return o


# ================================================================== weather hooks
def add_rain(I, intensity=1.0, center=None, size=None, seed=5, fall=None):
    """rain streak volume around `center` (default = set's rain_center). fall=(f0, f1) animates it (seamless loop)"""
    w = I["weather"]; c = center or w.get("rain_center", (0, 0, 6)); sz = size or w.get("rain_size", (30, 30, 14))
    n = int(w.get("rain_n", 14000) * intensity * (sz[0] * sz[1]) / 900.0)
    o = H2.rain(c, sz, max(500, n), seed=seed)
    I["lights"].setdefault("_rain", []).append(o)
    if fall: rain_fall(o, fall[0], fall[1], sz[2])
    return o


def rain_fall(o, f0, f1, height=14.0, speed=10.0):
    """animate a rain object falling (a copy above + linear cycle) so streaks move down continuously"""
    cp = o.copy(); link(cp); cp.parent = o; cp.location = (0, 0, height)
    T = height / speed * FPS; base = o.location.z
    o.location.z = base; o.keyframe_insert("location", index=2, frame=f0)
    o.location.z = base - height; o.keyframe_insert("location", index=2, frame=f0 + T)
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
        try: fc.modifiers.new("CYCLES")
        except Exception: pass
    return o


def add_fog(I, density=None, rgb=None, ground=True, center=None, size=None):
    w = I["weather"]; c = center or w.get("fog_center", (0, 0, 6)); sz = size or w.get("fog_size", (80, 80, 12))
    d = density if density is not None else w.get("fog_density", 0.02); col = rgb or w.get("fog_rgb", (150, 162, 190))
    o = fog(c, sz, d, col, 0.45, "fog_" + I["name"]); out = [o]
    if ground: out.append(fog((c[0], c[1], 0.6), (sz[0], sz[1], 1.2), d * 4, col, 0.2, "groundfog_" + I["name"]))
    I["lights"]["_fog"] = out; return out


def add_lightning(I, frames=None, energy=None, bolt=True, seed=6):
    """lightning flash rig: big cold area light (+ optional bolt in the sky). frames=None -> lit NOW (stills);
    frames=[f,...] -> double flicker keyed at each frame (CONSTANT)"""
    w = I["weather"]; E = energy or w.get("flash_energy", 16000)
    L = bpy.data.lights.new("flash", "AREA"); L.energy = E; L.size = 18; L.color = c8((205, 220, 255))
    o = link(bpy.data.objects.new("flash_" + I["name"], L)); o.location = w.get("flash_pos", (0, 0, 22)); o.visible_camera = False
    b = None
    if bolt: b = H.lightning(w.get("bolt_top", (-10, 70, 70)), 50, seed=seed, strength=200, light=0)
    if frames:
        L.energy = 0; L.keyframe_insert("energy", frame=1)
        if b: b.hide_render = True; b.keyframe_insert("hide_render", frame=1)
        for f in frames:
            for (df, k) in ((0, 1.0), (1, 0.25), (2, 0.9), (4, 0.0)):
                L.energy = E * k; L.keyframe_insert("energy", frame=f + df)
            if b:
                b.hide_render = False; b.keyframe_insert("hide_render", frame=f); b.hide_render = True; b.keyframe_insert("hide_render", frame=f + 3)
        for idb in (L, b) if b else (L,):
            for fc in fcurves(idb):
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    I["lights"]["_flash"] = o; I["props"]["_bolt"] = b
    return o, b


def make_wet(I, rough=0.22, darken=0.72):
    H2.wet(I["weather"].get("wet", ["grass_top", "grass_side", "path", "dirt"]), rough, darken)


def apply_weather(I, kind="default"):
    w = I["weather"]; kind = w.get("default", "none") if kind == "default" else kind
    if kind in ("drizzle", "rain", "storm"):
        add_rain(I, {"drizzle": 0.35, "rain": 0.8, "storm": 1.0}[kind]); make_wet(I, 0.25 if kind == "drizzle" else 0.2)
    if kind == "storm": add_lightning(I, None)
    if kind in ("fog", "drizzle", "rain", "storm") or w.get("always_fog"):
        dens = w.get("fog_density", 0.02) * (1.4 if kind == "fog" else 1.0)
        add_fog(I, dens)
    return kind


# ================================================================== 1 + 9. VILLAGE (shared layout)
def _village(I, night=False):
    vx = W.Vox(); r = random.Random(35); U = S5.UVBoxes(); Q = Quads(); ps = I["_psol"]
    W.ground(vx, -70, 70, -40, 118)
    for y in range(-40, 120):                                               # main street (3 wide) north into the forest
        for x in (-1, 0, 1): vx.set(x, y, -1, "path" if r.random() < 0.8 else ("gravel" if y < 60 else "dirt"))
    for x in range(-5, 8):                                                  # plaza
        for y in range(13, 27):
            if r.random() < 0.7: vx.set(x, y, -1, "path" if r.random() < 0.6 else "gravel")
    # ---- houses: west row (doors face +x), east row (doors face -x)
    hs = {}
    hs["grandpa"] = house(vx, -5, -2, 7, 6, 3, 90, lit=0 if night else 18, name="grandpa")
    hs["w2"] = house(vx, -5, 8, 6, 5, 3, 90, boarded=True, U=U)
    hs["kai"] = house(vx, -5, 30, 7, 6, 3, 90, name="kai")
    hs["w4"] = house(vx, -5, 42, 6, 5, 3, 90, boarded=True, U=U)
    hs["w5"] = house(vx, -5, 52, 5, 5, 3, 90, boarded=True, U=U)
    hs["e1"] = house(vx, 8, 7, 7, 6, 3, 270, lit=0 if night else 14, name="e1")
    hs["e2"] = house(vx, 8, 33, 6, 5, 3, 270, boarded=True, U=U)
    hs["mo"] = house(vx, 8, 43, 7, 6, 3, 270, name="mo")
    hs["steve"] = house(vx, 8, 55, 7, 6, 3, 270, lit=0 if night else 10, name="steve")
    for (ox, oy, rot, w_, d_) in ((-20, 6, 90, 7, 6), (-21, 22, 90, 6, 5), (-20, 40, 90, 7, 6), (24, 4, 270, 6, 5), (23, 20, 270, 7, 6), (24, 40, 270, 6, 5),
                                  (-34, 14, 90, 6, 5), (36, 28, 270, 6, 5)):
        house(vx, ox, oy, w_, d_, 3, rot, boarded=r.random() < 0.5, U=U)
    # ---- well (plaza centre)
    for x in (-1, 0, 1):
        for y in (19, 20, 21): vx.set(x, y, 0, "cobble")
    vx.clear(0, 20, 0); vx.set(0, 20, -1, "water"); vx.set(0, 20, -2, "cobble")
    for x in (-0.75, 1.75): U.box((x, 20.5, 1.3), (0.22, 0.22, 2.6), BLK("spruce")); ps.append(((x - 0.12, 20.38, 0), (x + 0.12, 20.62, 2.6)))
    U.box((0.5, 20.5, 2.66), (3.4, 3.2, 0.12), BLK("spruce")); U.box((0.5, 20.5, 2.82), (3.0, 1.0, 0.2), BLK("spruce"))
    U.box((0.5, 20.5, 2.1), (2.5, 0.1, 0.1), BLK("log")); U.box((0.5, 20.5, 1.5), (0.28, 0.28, 0.3), BLK("planks"))
    ps.append(((-1.3, 18.9, 2.55), (2.3, 22.1, 2.95)))
    # ---- notice board (faces -y, beside the plaza)
    for x in (2.8, 5.2): U.box((x, 13.0, 1.3), (0.2, 0.2, 2.6), BLK("spruce")); ps.append(((x - 0.1, 12.9, 0), (x + 0.1, 13.1, 2.6)))
    U.box((4.0, 13.0, 1.8), (2.8, 0.16, 1.6), BLK("planks")); U.box((4.0, 13.0, 2.75), (3.2, 0.5, 0.12), BLK("spruce"))
    ps.append(((2.6, 12.9, 0.95), (5.4, 13.1, 2.6)))
    I["props"]["poster_mo"] = poster_quad("poster_mo", "poster_mo", (3.35, 12.92, 1.85), "-y", 0.75, 1.0)
    I["props"]["poster_kai"] = poster_quad("poster_kai", "poster_kai", (4.65, 12.92, 1.85), "-y", 0.75, 1.0)
    rw = poster_quad("poster_reward", "poster_reward", (4.0, 12.90, 1.55), "-y", 0.7, 0.93); rw.hide_render = True; rw.hide_viewport = True
    I["props"]["poster_reward"] = rw
    I["marks"]["board_front"] = (4.0, 11.3, 0); I["facing"]["board_front"] = 180
    # ---- Grandpa's porch + shutter + candle
    g = hs["grandpa"]
    for (x, y) in ((-3.3, -1.6), (-3.3, 3.6)): U.box((x, y, 1.3), (0.2, 0.2, 2.6), BLK("spruce")); ps.append(((x - 0.1, y - 0.1, 0), (x + 0.1, y + 0.1, 2.6)))
    U.box((-4.6, 1.0, 2.66), (2.9, 6.0, 0.14), BLK("spruce"))
    for y in range(-2, 5):
        for x in (-5, -4): vx.set(x, y, -1, "planks")
    U.box((-4.4, 3.0, 0.25), (0.6, 0.6, 0.5), BLK("dark_oak")); U.box((-4.4, 3.25, 0.75), (0.6, 0.1, 0.6), BLK("dark_oak"))   # chair
    ps.append(((-4.7, 2.7, 0), (-4.1, 3.3, 1.05)))
    gw = [wd for wd in g["wins"] if abs(wd["n"][0] - 1) < 0.01]
    gw = sorted(gw, key=lambda wd: wd["c"][1])
    if gw:
        wc = gw[-1]["c"]                                                       # window right of the door
        sd = W.Decor(); sd.box((wc[0] + 0.56, wc[1] - 0.25, wc[2] + 0.05), (0.06, 0.48, 1.0), BLK("dark_oak"))
        sh_ob = sd.build("grandpa_shutter"); I["props"]["shutter"] = hinge("grandpa_shutter_hinge", (wc[0] + 0.56, wc[1] - 0.5, wc[2]), sh_ob)
        cd = W.Decor(); cd.box((wc[0] - 0.75, wc[1], 0.96), (0.3, 0.9, 0.08), BLK("spruce"))
        cd.box((wc[0] - 0.75, wc[1], 1.08), (0.08, 0.08, 0.16), FLAT("candle", (236, 226, 200), 0.6))
        fl = emis("candle_flame", (255, 190, 90), 12.0); cd.box((wc[0] - 0.75, wc[1], 1.2), (0.04, 0.04, 0.07), fl)
        I["props"]["candle"] = cd.build("grandpa_candle")
        I["lights"]["candle"] = plight((wc[0] - 0.75, wc[1], 1.28), 4, (255, 170, 80), 0.05, "candleL")
        I["marks"]["grandpa_window"] = wc
    I["marks"]["grandpa_porch"] = (-4.3, 1.5, 0); I["facing"]["grandpa_porch"] = 90
    I["marks"]["grandpa_door"] = g["out"]
    # ---- Kai's room (seen through his window): bed + drawings of the amber light on the back wall
    k = hs["kai"]
    U.box((-9.5, 32.4, 0.28), (1.0, 2.0, 0.56), BLK("wool_red")); U.box((-9.5, 31.6, 0.6), (0.8, 0.4, 0.12), FLAT("pillow", (230, 230, 225)))
    for i, y in enumerate((31.4, 32.4, 33.4, 34.4)):
        Q.wall((-10.0, y, 1.6 + 0.25 * (i % 2)), "+x", 0.62, 0.62, BLK("drawing_amber%d" % (3 + i % 3)))
    I["lights"]["kai_room"] = plight((-8.0, 33.0, 2.2), 6 if not night else 2, (200, 210, 230), 0.4, "kai_roomL")
    kw = [wd for wd in k["wins"] if abs(wd["n"][0] - 1) < 0.01]
    I["marks"]["kai_door"] = k["out"]; I["marks"]["kai_window_peek"] = (kw[0]["c"][0] + 1.1, kw[0]["c"][1], 0) if kw else k["out"]
    I["facing"]["kai_window_peek"] = -90; I["facing"]["kai_door"] = -90
    I["marks"]["mo_door"] = hs["mo"]["out"]; I["marks"]["steve_door"] = hs["steve"]["out"]; I["facing"]["steve_door"] = 90
    sw = [wd for wd in hs["steve"]["wins"] if wd["n"][1] > 0.5]
    sw = sorted(sw, key=lambda wd: -wd["c"][0])
    I["marks"]["steve_window"] = sw[0]["c"] if sw else (12.5, 54.5, 1.5)
    I["marks"]["boarding_house"] = (hs["e2"]["out"][0] - 0.6, hs["e2"]["out"][1] + 1.5, 0)
    # ---- fence along the forest edge (gate x -2..2) + street lamps (UNLIT iron lanterns)
    fence_line(U, ps, (-46, 63), (-2.5, 63), every=1.0); fence_line(U, ps, (2.5, 63), (46, 63), every=1.0)
    for (x, y) in ((-2.6, 63), (2.6, 63)): U.box((x, y, 1.0), (0.3, 0.3, 2.0), BLK("spruce_log")); ps.append(((x - 0.15, y - 0.15, 0), (x + 0.15, y + 0.15, 2.0)))
    lamp_dark = FLAT("lamp_off", (60, 52, 40), 0.5)
    for y in (2, 34, 46):
        for x in (-2.4, 2.4):
            U.box((x, y, 1.5), (0.18, 0.18, 3.0), BLK("spruce")); U.box((x, y, 3.15), (0.32, 0.32, 0.36), lamp_dark)
            ps.append(((x - 0.12, y - 0.12, 0), (x + 0.12, y + 0.12, 3.35)))
    # ---- yard oaks + forest north of the fence + the far mountain
    for (x, y) in ((-14, 18), (16, 16), (-13, 48), (17, 50), (-28, 30), (30, 10), (-26, -6), (28, 52)): W.oak(vx, x, y, r.randint(5, 7), seed=x * 7 + y)
    lane = [(0.5, 60), (0.5, 90), (1.5, 118)]
    def free(x, y, rad):
        if y < 66: return False
        if poly_dist(x + 0.5, y + 0.5, lane) < 3.2 + rad: return False
        return True
    forest(vx, r, -66, 66, 66, 116, 900, free, kinds=("spruce", "spruce", "spruce", "dead"), hmin=11, hmax=18)
    H.mountain(vx, 30, 150, 45, 38, seed=4, snow=1.5, base=0)
    vx.build("village_world")
    sp = W.Sprites()                                                          # tall grass only near/mid ground (no tiny far plants)
    for _ in range(900):
        x, y = r.randint(-30, 30), r.randint(-25, 62)
        if vx.get(x, y, -1) == "grass" and vx.get(x, y, 0) is None and abs(x) > 2 and not (-6 <= x <= 8 and 12 <= y <= 27):
            if r.random() < 0.5: sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), 0, "tallgrass", r.uniform(0.8, 1.0), r.uniform(0, 3))
    for _ in range(40):
        x, y = r.randint(-12, 14), r.randint(-20, 60)
        if vx.get(x, y, -1) == "grass" and vx.get(x, y, 0) is None and abs(x) > 2:
            sp.add(x + 0.5, y + 0.5, 0, r.choice(["poppy", "oxeye", "cornflower"]), 0.8, r.uniform(0, 3))
    sp.build("village_plants"); U.build("village_props"); Q.build("village_decals")
    # Kai's camera in the mud by the fence
    from_kai = W.Decor(); from_kai.box((0, 0, 0.055), (0.17, 0.11, 0.08), FLAT("kcam", (85, 86, 94), 0.4))
    kc = from_kai.build("kai_camera_mud"); kc.location = (1.3, 61.2, 0); kc.rotation_euler = (0, R(12), R(30)); I["props"]["kai_camera"] = kc
    Q2 = Quads(); Q2.floor(1.0, 61.0, 0.006, 1.6, 1.1, BLK("mud")); Q2.build("mud_patch")
    I["marks"]["kai_camera"] = (1.3, 61.2, 0)
    I["marks"]["gate"] = (0.5, 62.0, 0); I["marks"]["forest_lane"] = (0.6, 72, 0)
    I["marks"]["well"] = (0.5, 20.5, 0); I["marks"]["street_south"] = (0.5, -10, 0); I["marks"]["plaza"] = (-2.5, 17.0, 0)
    I["marks"]["rivals_enter"] = (0.5, -18, 0)
    I["paths"]["street_to_gate"] = [(0.5, -12, 0), (0.5, 10, 0), (-2.8, 18, 0), (-2.8, 24, 0), (0.5, 30, 0), (0.5, 61, 0)]
    I["paths"]["gate_into_forest"] = [(0.5, 60.5, 0), (0.6, 75, 0), (0.9, 95, 0)]
    I["paths"]["along_fence"] = [(-14, 61.6, 0), (-3.4, 61.6, 0), (0.5, 61.0, 0)]
    I["paths"]["board_to_steve"] = [(4.0, 11.3, 0), (6.6, 11.5, 0), (6.6, 48.0, 0), (hs["steve"]["out"][0], hs["steve"]["out"][1], 0)]
    return vx, hs


def village(origin=(0, 0, 0)):
    """SET A - village at gloomy dawn/day (A1). Grey drizzle default. Notice board with MISSING posters (Mo, Kai; REWARD hidden),
    Grandpa's porch + hinged shutter + candle, Kai's house (room with amber drawings visible through the window),
    Mo's and Steve's houses, boarded windows, well, forest-edge fence + gate, Kai's camera in the mud."""
    I = _begin("village", origin); vx, hs = _village(I, night=False)
    night_sky(zen=(56, 62, 76), hor=(104, 110, 120), light=1.1, stars=False)
    I["lights"]["sun"] = moonlight((72, 0, 25), 3.2, (196, 204, 220), 8.0)
    I["lights"]["fill"] = plight((0.5, 24, 14), 2500, (170, 180, 200), 10.0, "village_fill")
    I["lights"]["fill2"] = plight((0.5, 50, 12), 2000, (170, 180, 200), 10.0, "village_fill2")
    I["weather"] = dict(default="drizzle", rain_center=(0.5, 18, 6), rain_size=(34, 40, 14), fog_center=(0, 40, 9), fog_size=(140, 160, 18),
                        fog_density=0.012, fog_rgb=(150, 158, 172), flash_pos=(0, 30, 30), bolt_top=(-20, 110, 70),
                        wet=["grass_top", "grass_side", "path", "dirt", "gravel", "cobble", "planks", "spruce"])
    _cam(I, "A1_crane_street", (2.8, -14.0, 7.5), (-0.5, 22.0, 1.2), 22, 0, "010 wide crane-down grey village (key from z 14 -> 7.5)")
    _cam(I, "A1_board_push", (4.3, 7.6, 1.6), (4.0, 13.0, 1.8), 30, -2, "011 MS notice board push-in")
    _cam(I, "A1_kai_door", (-1.6, 27.0, 1.5), (-5.6, 33.0, 1.3), 26, 2, "012 MS Steve at Kai's door")
    km = I["marks"]["kai_window_peek"]; _cam(I, "A1_kai_window", (km[0] + 1.2, km[1] + 0.6, 1.75), (-10.0, km[1] + 0.1, 1.4), 24, 0, "013 through Kai's window (OTS Steve)")
    _cam(I, "A1_forest_edge", (-6.5, 55.5, 1.4), (0.8, 63.0, 1.2), 22, -3, "014 wide forest edge, fence, camera in mud")
    _cam(I, "A1_porch", (-0.8, -2.2, 1.6), (-5.0, 2.0, 1.5), 24, 2, "Grandpa on his porch / shutter")
    _cam(I, "A1_rivals", (-3.0, -8.0, 1.0), (0.5, 6.0, 1.6), 20, 0, "rivals march in (low wide)")
    _cam(I, "A1_into_forest", (0.0, 52.0, 0.6), (0.5, 80.0, 4.5), 18, 4, "two walk into the forest at dusk (low wide)")
    return _finish(I, vx)


def forest_edge_end(origin=(0, 0, 0)):
    """SET E - the SAME village at night in thick fog (ending): last tree by the gate where Herobrine stops, Steve's house window
    with the WHITE lamp facing the forest, Grandpa's porch with his AMBER lantern (prop, blow-out-able), warm doorways."""
    I = _begin("forest_edge_end", origin); vx, hs = _village(I, night=True)
    night_sky(zen=(4, 6, 12), hor=(16, 20, 28), light=0.22, stars=False)
    I["lights"]["moon"] = moonlight((40, 0, 200), 1.6, (140, 165, 225), 2.0)
    I["lights"]["cold_amb"] = plight((0.5, 60, 9), 3500, (120, 140, 200), 6.0, "end_coldamb")
    I["lights"]["cold_amb2"] = plight((0.5, 30, 9), 1500, (120, 140, 200), 6.0, "end_coldamb2")
    sw = I["marks"]["steve_window"]; inside = (sw[0], sw[1] - 0.75, 1.0)
    # sill board inside the window + WHITE lamp facing the forest
    U = S5.UVBoxes(); U.box((sw[0], sw[1] - 0.68, 0.96), (1.0, 0.3, 0.08), BLK("spruce")); U.build("steve_sill_ext")
    I["props"]["white_lamp"] = white_lamp("steve_window_lamp", (sw[0] - 0.15, sw[1] - 0.7, 1.0), 40, 14)
    I["marks"]["window_lamp"] = (sw[0] - 0.15, sw[1] - 0.7, 1.0)
    g = I["marks"]["grandpa_porch"]
    I["props"]["grandpa_lantern"] = amber_lantern("grandpa_lantern", (-3.4, 0.4, 2.55), 1.0, 9.0, 35, 0.35)
    for nm in ("kai", "mo"):
        d = hs[nm]["door"]; o = hs[nm]["out"]; I["lights"][nm + "_doorway"] = plight((d[0] + (o[0] - d[0]) * 0.2, d[1] + (o[1] - d[1]) * 0.2, 1.6), 25, (255, 180, 110), 0.4, nm + "_doorL")
    I["marks"]["herobrine_stop"] = (1.4, 67.4, 0); I["facing"]["herobrine_stop"] = 200
    I["marks"]["steve_at_gate"] = (-0.5, 64.9, 0); I["facing"]["steve_at_gate"] = 20
    I["paths"]["kids_out_of_fog"] = [(0.8, 90, 0), (0.6, 70, 0), (0.5, 60, 0), (0.5, 30, 0)]
    I["weather"] = dict(default="fog", always_fog=True, rain_center=(0.5, 50, 6), rain_size=(30, 34, 14), fog_center=(0, 55, 8),
                        fog_size=(130, 140, 16), fog_density=0.02, fog_rgb=(150, 160, 185), flash_pos=(0, 60, 30), bolt_top=(-20, 120, 70),
                        wet=["grass_top", "grass_side", "path", "dirt", "gravel", "planks"])
    _cam(I, "E_forest_edge", (1.2, 57.4, 1.5), (0.5, 67.0, 1.8), 28, -2, "146 wide forest edge: Herobrine at the last tree, Steve pulls his hand")
    _cam(I, "E_kids_from_fog", (-1.8, 50.0, 1.0), (0.6, 72.0, 1.4), 22, 0, "147 kids walk out of the fog toward the lights")
    _cam(I, "E_porch", (-1.2, -2.6, 1.5), (-4.0, 1.5, 1.8), 26, 2, "Grandpa + amber lantern on the porch")
    _cam(I, "E_window_ext", (sw[0] - 1.5, sw[1] + 4.5, 1.6), (sw[0], sw[1], 1.4), 30, 0, "Steve's window from the forest side: white lamp")
    _cam(I, "E_endcard_hill", (6.0, -34.0, 20.0), (0.0, 40.0, 0.0), 26, 0, "155 END CARD: village from the hill in fog")
    return _finish(I, vx)


# ================================================================== 2. STEVE'S HOUSE INTERIOR
def steve_interior(origin=(0, 0, 0)):
    """SET A' - Steve's room at night: interior x 0..9, y 0..7, height 4 (z 0..4). Left wall (x=0, faces +x): faded MISSING poster of
    his brother + framed photo of the two brothers (separate prop, can be taken down). Back wall (y=7): 2x2 window to the forest
    with a sill (white lamp + compass marks). Front wall (y=-1) is a SEPARATE object 'steve_frontwall' (hide for cutaway wides)."""
    I = _begin("steve_interior", origin); r = random.Random(12)
    vx = W.Vox(); fw = W.Vox(); U = S5.UVBoxes(); Q = Quads(); ps = I["_psol"]
    W.ground(vx, -30, 40, -25, 70)
    X0, X1, Y0, Y1, HZ = -1, 9, -1, 7, 4
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1): vx.set(x, y, -1, "planks"); vx.set(x, y, HZ, "planks")
    for z in range(0, HZ):
        for y in range(Y0, Y1 + 1):
            for x in (X0, X1): vx.set(x, y, z, "log" if y in (Y0, Y1) else ("cobble" if z == 0 else "planks"))
        for x in range(X0 + 1, X1):
            vx.set(x, Y1, z, "cobble" if z == 0 else "planks"); fw.set(x, Y0, z, "cobble" if z == 0 else "planks")
    for x in range(X0, X1 + 1, 3): vx.set(x, 3, HZ, "log_y")                 # ceiling beams
    for (x, z) in ((6, 1), (6, 2), (7, 1), (7, 2)): vx.set(x, Y1, z, "glass")   # window to the forest
    fw.set(4, Y0, 0, "door_lo"); fw.set(4, Y0, 1, "door_hi")
    for y in range(Y0 - 1, Y1 + 2):                                          # roof outside
        for k in range(7):
            for x in (X0 - 1 + k, X1 + 1 - k): vx.set(x, y, HZ + 1 + k, "spruce")
    # furniture (voxels: bookshelves; boxes: bed, table, chair, chest, sill)
    for y in (2, 3):
        for z in (0, 1, 2): vx.set(8, y, z, "bookshelf")
    U.box((1.0, 5.6, 0.28), (1.2, 2.0, 0.56), BLK("wool_red")); U.box((1.0, 6.4, 0.62), (1.0, 0.4, 0.14), FLAT("pillow", (230, 230, 225)))
    U.box((1.0, 6.85, 0.6), (1.2, 0.15, 1.2), BLK("planks")); ps.append(((0.4, 4.6, 0), (1.6, 7.0, 0.7)))
    U.box((4.5, 3.2, 0.8), (1.6, 1.0, 0.08), BLK("planks"))
    for (x, y) in ((3.8, 2.8), (5.2, 2.8), (3.8, 3.6), (5.2, 3.6)): U.box((x, y, 0.38), (0.1, 0.1, 0.76), BLK("log"))
    ps.append(((3.7, 2.7, 0), (5.3, 3.7, 0.84)))
    U.box((4.5, 2.1, 0.25), (0.5, 0.5, 0.5), BLK("planks")); ps.append(((4.25, 1.85, 0), (4.75, 2.35, 0.5)))
    U.box((7.5, 0.6, 0.35), (0.9, 0.7, 0.7), BLK("dark_oak")); ps.append(((7.05, 0.25, 0), (7.95, 0.95, 0.7)))
    U.box((7.0, 6.82, 0.96), (2.4, 0.36, 0.08), BLK("spruce")); ps.append(((5.8, 6.64, 0.9), (8.2, 7.0, 1.0)))   # sill
    cnd = W.Decor(); cnd.box((4.9, 3.35, 0.92), (0.08, 0.08, 0.16), FLAT("candle", (236, 226, 200))); cnd.box((4.9, 3.35, 1.04), (0.04, 0.04, 0.07), emis("candle_flame", (255, 190, 90), 12))
    I["props"]["candle"] = cnd.build("steve_candle"); I["lights"]["candle"] = plight((4.9, 3.35, 1.12), 18, (255, 170, 80), 0.05, "steve_candleL")
    # wall: faded MISSING poster of the brother + framed photo of two brothers (separate, removable)
    I["props"]["poster_brother"] = poster_quad("poster_brother_old", "poster_brother", (0.0, 2.6, 2.0), "+x", 0.78, 1.04)
    fr = W.Decor(); fr.box((0.03, 4.3, 1.85), (0.05, 0.72, 0.56), FLAT("frame", (70, 48, 30), 0.6)); fo = fr.build("photo_frame")
    pq = Quads(); pq.wall((0.055, 4.3, 1.85), "+x", 0.62, 0.46, BLK("photo_brothers"), off=0.004); po = pq.build("photo_brothers"); po.parent = fo
    I["props"]["photo"] = fo
    I["marks"]["photo_wall"] = (0.06, 4.3, 1.85); I["marks"]["poster_wall"] = (0.0, 2.6, 2.0)
    I["marks"]["steve_at_wall"] = (1.3, 3.5, 0); I["facing"]["steve_at_wall"] = -90
    I["marks"]["sill_lamp"] = (6.6, 6.8, 1.0); I["marks"]["sill_compass"] = (7.5, 6.78, 1.0)
    I["marks"]["steve_at_window"] = (7.0, 5.6, 0); I["facing"]["steve_at_window"] = 180
    I["marks"]["door_in"] = (4.5, 0.6, 0)
    I["props"]["white_lamp"] = white_lamp("sill_white_lamp", (6.6, 6.8, 1.0), 25, 12)
    I["props"]["white_lamp"]["obj"].hide_render = True; I["props"]["white_lamp"]["light"].hide_render = True    # ending only
    # outside: forest seen through the window
    def free(x, y, rad): return y > 11 or x < -6 or x > 14
    forest(vx, r, -28, 38, -22, 68, 600, lambda x, y, rad: free(x, y, rad) and not (X0 - 3 <= x <= X1 + 3 and Y0 - 3 <= y <= Y1 + 4),
           kinds=("spruce", "spruce", "dead"), hmin=11, hmax=17)
    vx.build("steve_house"); fwo = fw.build("steve_frontwall"); I["props"]["front_wall"] = fwo
    U.build("steve_furniture"); Q.build("steve_decals")
    night_sky(zen=(4, 6, 12), hor=(16, 20, 28), light=0.2, stars=False)
    I["lights"]["moon"] = moonlight((50, 0, 180), 1.4, (140, 165, 225), 2.0)
    A = bpy.data.lights.new("window_moon", "AREA"); A.energy = 700; A.size = 2.2; A.color = c8((150, 175, 235))
    ao = link(bpy.data.objects.new("window_moon", A)); ao.location = (7.0, 9.5, 3.0); ao.rotation_euler = (R(-60), 0, 0); I["lights"]["window_moon"] = ao
    I["lights"]["room_fill"] = plight((4.5, 3.5, 3.4), 70, (120, 140, 200), 1.5, "room_fill")
    I["weather"] = dict(default="none", rain_center=(7, 14, 6), rain_size=(20, 12, 12), fog_center=(5, 30, 6), fog_size=(60, 40, 12),
                        fog_density=0.03, fog_rgb=(150, 160, 185), flash_pos=(7, 16, 12), bolt_top=(10, 60, 50), wet=["grass_top", "grass_side", "dirt"])
    _cam(I, "A1_wall_push", (3.6, 3.4, 1.65), (0.0, 3.4, 1.95), 24, 0, "018 MS Steve's house, push-in on the wall (poster + photo)")
    _cam(I, "A1_steve_cu", (2.9, 2.2, 1.55), (1.3, 3.5, 1.55), 35, 0, "019 CU Steve with compass, looks at the forest window")
    _cam(I, "E_room_wide", (8.1, 0.5, 2.6), (2.0, 5.5, 1.3), 18, 0, "154 Steve's room at night (frontwall can stay)")
    _cam(I, "E_sill_cu", (7.3, 5.6, 1.35), (7.3, 7.2, 1.0), 40, 0, "155 CU compass on the windowsill, lamp + forest behind")
    _cam(I, "cutaway_wide", (4.5, -5.5, 2.6), (4.5, 4.0, 1.4), 20, 0, "dollhouse wide (hide props['front_wall'])")
    return _finish(I, vx)


# ================================================================== 3. DARK FOREST AT DUSK (A2)
def dark_forest(origin=(0, 0, 0)):
    """SET B - huge dark forest at dusk (A2): winding trail, giant 2x2 oaks + spruces, scratched warning marks (eyes + crossed
    lantern) on trunks, Kai's footprints + burned rings, firefly bushes, the rivals' PIT TRAP (leaf cover = prop) + net sign,
    black stream with a fallen-log bridge (prop, walkable), a far warm hut window (Wick's hut is set wick_hut)."""
    I = _begin("dark_forest", origin); r = random.Random(77); vx = W.Vox(); U = S5.UVBoxes(); Q = Quads(); ps = I["_psol"]
    W.ground(vx, -64, 64, -24, 130)
    px = lambda y: 2.5 * math.sin(y * 0.06)
    trail = [(px(y) + 0.5, y) for y in range(-24, 131, 2)]
    for y in range(-24, 131):
        c = px(y)
        for dx in (-1, 0, 1):
            vx.set(int(math.floor(c + dx + 0.5)), y, -1, "path" if r.random() < 0.65 else "mud")
    # stream (y 66..68), 2 deep, black water, dirt banks
    for x in range(-64, 65):
        for y in (66, 67, 68):
            vx.set(x, y, -1, "water"); vx.set(x, y, -2, "water"); vx.set(x, y, -3, "gravel")
        for y in (65, 69):
            for z in (-2, -3): vx.set(x, y, z, "dirt")
    # pit trap on the trail at y 54..55
    pcx = int(math.floor(px(54.5) + 0.5))
    for x in (pcx - 1, pcx):
        for y in (54, 55): vx.clear(x, y, -1); vx.set(x, y, -2, "dirt")
    # marked trees (giant oaks right beside the trail)
    marked = []
    for (y, side) in ((12, 1), (19, -1), (26, 1), (33, -1), (40, 1)):
        c = px(y + 1); x0 = int(math.floor(c + 0.5)) + (3 if side > 0 else -4)
        big_oak(vx, x0, y, 10, seed=y, r_can=4); marked.append((x0, y, side))
        fx = x0 if side > 0 else x0 + 2
        Q.wall((fx, y + 1.0, 1.55), "-x" if side > 0 else "+x", 0.9, 0.9, BLK("mark_scratch"))
    I["marks"]["mark_tree_1"] = (marked[0][0] - 0.6, marked[0][1] + 1.0, 0); I["facing"]["mark_tree_1"] = 90
    I["marks"]["mark_decal_1"] = (marked[0][0], marked[0][1] + 1.0, 1.55)
    # footprints + burned rings on the trail (y 44..50)
    for y in range(43, 52):
        for dx in (-1, 0, 1, 2): vx.set(int(math.floor(px(y) + dx + 0.5)), y, -1, "path")
    for i, y in enumerate(range(44, 51, 2)):
        Q.floor(px(y) + 0.3, y + 0.5, 0.012 - 0.0625, 0.7, 0.7, BLK("footprints"), 0.0)
        if i % 2 == 0: Q.floor(px(y) + 1.1, y + 1.4, 0.014 - 0.0625, 0.9, 0.9, BLK("burn_ring"))
    I["marks"]["prints"] = (px(46) + 0.5, 46.5, 0)
    # firefly bushes (y 58..60, right of the trail)
    for (bx, by) in ((int(px(59)) + 4, 58), (int(px(59)) + 5, 59), (int(px(59)) + 4, 60), (int(px(59)) + 6, 60), (int(px(59)) - 5, 59)):
        vx.set(bx, by, 0, "leaves")
        if r.random() < 0.5: vx.set(bx, by, 1, "leaves")
    I["props"]["fireflies"] = fireflies("fireflies_bush", (px(59) + 5.0, 59.5, 0.4), 30, (1.8, 1.4, 1.4), seed=4, strength=25)
    I["marks"]["bushes"] = (px(59) + 4.5, 59.0, 0)
    # forest
    keep = [(px(y) + 0.5, y) for y in range(-24, 131, 3)]
    def free(x, y, rad):
        if poly_dist(x + 0.5, y + 0.5, keep) < 3.6 + rad: return False
        if 63 <= y <= 71: return False
        if any(abs(x - a) < 4 and abs(y - b) < 4 for (a, b, s) in marked): return False
        return True
    taken = [(a, b) for (a, b, s) in marked]
    forest(vx, r, -40, 40, -22, 128, 260, free, kinds=("oak2",), gap=6, taken=taken)
    forest(vx, r, -62, 62, -22, 128, 900, free, kinds=("spruce", "spruce", "dead"), hmin=12, hmax=18, taken=taken)
    vx.build("dark_forest_world")
    darken_mat("water", 0.18)                                                  # black stream
    # pit cover + net sign
    lc = Quads(); lc.floor(pcx, 55.0, -0.04, 2.0, 2.0, BLK("leafcover")); I["props"]["pit_cover"] = lc.build("pit_cover")
    I["marks"]["pit"] = (pcx, 55.0, 0)
    sx = pcx + 2.6
    U.box((sx, 53.2, 0.7), (0.15, 0.15, 1.4), BLK("spruce")); U.box((sx, 53.2, 1.35), (1.0, 0.08, 0.75), BLK("planks"))
    ps.append(((sx - 0.5, 53.1, 0), (sx + 0.5, 53.3, 1.75)))
    Q.wall((sx, 53.2 - 0.04, 1.35), "-y", 0.9, 0.66, BLK("sign_net"))
    I["marks"]["pit_sign"] = (sx, 53.2, 0)
    # fallen log bridge (prop; walkable) + far hut glow
    bxp = px(67) + 0.5
    lb = S5.UVBoxes(); lb.box((bxp, 67.5, 0.05), (0.85, 7.6, 0.85), BLK("spruce_log")); lo = lb.build("log_bridge"); I["props"]["log_bridge"] = lo
    I["walkable"].append(((bxp - 0.43, 63.7, -0.4), (bxp + 0.43, 71.3, 0.48)))
    I["marks"]["bridge_near"] = (bxp, 63.2, 0); I["marks"]["bridge_far"] = (bxp, 71.8, 0); I["marks"]["bridge_mid"] = (bxp, 67.5, 0.48)
    I["marks"]["far_bank_eyes"] = (bxp + 5.5, 80.0, 1.9)
    hw = W.Decor(); hw.box((px(124) + 0.5, 124.0, 1.6), (1.2, 0.2, 1.0), emis("hut_window_far", (255, 170, 80), 6)); hw.build("far_hut_window")
    I["lights"]["far_hut"] = plight((px(124) + 0.5, 123.0, 1.6), 60, (255, 160, 80), 0.5, "far_hutL")
    I["marks"]["far_hut"] = (px(124) + 0.5, 124.0, 0)
    I["marks"]["shape_in_trees"] = (px(36) - 11.0, 40.0, 0)
    U.build("forest_props"); Q.build("forest_decals")
    sp = W.Sprites()
    for _ in range(1400):
        x, y = r.randint(-16, 16), r.randint(-10, 100)
        if vx.get(x, y, -1) == "grass" and vx.get(x, y, 0) is None and abs(x + 0.5 - px(y) - 0.5) > 2.0 and not 62 <= y <= 72:
            sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), 0, "tallgrass", r.uniform(0.85, 1.1), r.uniform(0, 3))
    sp.build("forest_grass")
    night_sky(zen=(12, 12, 26), hor=(60, 42, 58), light=0.6, stars=False)
    I["lights"]["dusk"] = moonlight((80, 0, 20), 2.4, (190, 150, 175), 4.0)
    for k, y in enumerate((0, 12, 24, 36, 48, 60, 72, 84, 96)):
        I["lights"]["fill%d" % k] = plight((px(y) + 0.5, y, 8), 1500, (120, 140, 200), 4.0, "forest_fill%d" % k)
    I["weather"] = dict(default="rain", rain_center=(px(30), 30, 6), rain_size=(28, 34, 14), fog_center=(0, 50, 8), fog_size=(110, 150, 16),
                        fog_density=0.018, fog_rgb=(140, 150, 180), flash_pos=(0, 60, 26), bolt_top=(-10, 140, 70),
                        wet=["grass_top", "grass_side", "path", "dirt", "mud", "log", "leaves", "spruce_log", "spruce_leaves"])
    I["paths"]["trail"] = [(px(y) + 0.5, y, 0) for y in range(-20, 53, 4)]
    I["marks"]["trail_a"] = (px(9) + 0.2, 9.0, 0); I["marks"]["trail_b"] = (px(7.5) + 1.2, 7.5, 0)
    I["paths"]["trail_after_bridge"] = [(px(y) + 0.5, y, 0) for y in range(72, 121, 4)]
    m1 = marked[0]
    _cam(I, "A2_track_side", (px(5) - 2.8, 5.0, 1.4), (px(9) + 0.5, 9.0, 1.5), 24, 0, "030 tracking side, rain starts")
    _cam(I, "A2_mark_ms", (m1[0] - 2.6, m1[1] + 0.2, 1.6), (m1[0], m1[1] + 1.0, 1.5), 32, 0, "032 MS scratched mark in torchlight")
    _cam(I, "A2_prints_low", (px(42) + 0.3, 42.4, 0.35), (px(48) + 0.6, 48.0, 0.0), 24, 0, "035 LOW CU prints + burned rings")
    _cam(I, "A2_pov_trunks", (px(33) + 0.4, 33.0, 1.6), (px(36) - 11.0, 40.0, 1.6), 30, 0, "036 POV between trunks (shape_in_trees)")
    _cam(I, "A2_bushes", (px(55) - 0.5, 55.6, 1.3), (px(59) + 4.8, 59.5, 0.7), 26, 0, "038 MS bushes / fireflies")
    _cam(I, "A2_pit_low", (pcx - 2.3, 51.5, 0.45), (pcx + 0.5, 55.5, 0.2), 22, 0, "040 LOW CU boot on leaves (pit)")
    _cam(I, "A2_bridge_wide", (bxp - 7.5, 61.0, 2.4), (bxp, 67.5, 0.4), 22, -3, "042 WIDE fallen-log bridge over the black stream")
    _cam(I, "A2_far_bank_pov", (bxp + 4.5, 78.5, 1.7), (bxp, 66.0, 0.8), 30, 0, "043 POV from the far bank (eyes watch)")
    _cam(I, "A2_knock_wide", (px(100) + 0.5, 100.0, 1.3), (px(124) + 0.5, 124.0, 1.4), 28, 0, "045 WIDE rain heavier, knocking from the dark")
    return _finish(I, vx)


# ================================================================== 4. WICK'S HUT (A3)
def wick_hut(origin=(0, 0, 0)):
    """SET C - the Lantern Keeper's moss-roofed hut in a forest clearing (A3). Interior x -3..3, y 1..6, height 4 (z 0..4).
    Front wall (y=0, door + window + loose SHUTTER prop) is a separate object 'hut_frontwall' for interior cutaway wides.
    Inside: stove + chimney, table with music box, shelf with jars + Mo's yellow button, 9 AMBER lanterns on the ceiling (each own
    material/light, props['ceiling_lanterns']), a bare back wall for the giant shadow."""
    I = _begin("wick_hut", origin); r = random.Random(31); vx = W.Vox(); fw = W.Vox(); U = S5.UVBoxes(); Q = Quads(); ps = I["_psol"]
    W.ground(vx, -60, 60, -50, 60)
    for y in range(-50, 0):
        cx = 0.4 * math.sin(y * 0.08)
        for dx in (-1, 0, 1): vx.set(int(math.floor(cx + dx + 0.5)), y, -1, "path" if r.random() < 0.7 else "mud")
    X0, X1, Y0, Y1, HZ = -4, 4, 0, 7, 4
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1): vx.set(x, y, -1, "spruce")
    for z in range(0, HZ):
        for y in range(Y0 + 1, Y1 + 1):
            for x in (X0, X1): vx.set(x, y, z, "spruce_log" if y == Y1 else ("cobble" if z == 0 else "spruce"))
        for x in range(X0 + 1, X1): vx.set(x, Y1, z, "cobble" if z == 0 else "spruce")
        for x in range(X0, X1 + 1): fw.set(x, Y0, z, "spruce_log" if x in (X0, X1) else ("cobble" if z == 0 else "spruce"))
    for y in range(Y0, Y1 + 1): vx.set(X0, y, HZ, "spruce"); vx.set(X1, y, HZ, "spruce")
    fw.set(0, Y0, 0, "door_lo"); fw.set(0, Y0, 1, "door_hi")
    for (x, z) in ((-2, 1), (-2, 2), (2, 1), (2, 2)): fw.set(x, Y0, z, "glass")
    for (y, z) in ((3, 1), (3, 2), (4, 1), (4, 2)): vx.set(X0, y, z, "glass")
    k = 0
    while True:                                                                 # stepped moss roof (ridge along y)
        xa, xb = X0 - 1 + k, X1 + 1 - k
        if xa > xb: break
        for x in range(xa, xb + 1):
            for y in range(Y0 - 1, Y1 + 2):
                if x in (xa, xb) or xb - xa <= 1: vx.set(x, y, HZ + k, "mossy_cobble" if r.random() < 0.7 else "cobble")
        for x in range(xa + 1, xb):
            for y in (Y0, Y1): vx.set(x, y, HZ + k, "spruce")
        k += 1
    for x in range(X0 + 1, X1):
        for y in range(Y0 + 1, Y1): vx.set(x, y, HZ, "spruce")                 # flat ceiling (interior height 4)
    for _ in range(30):                                                         # moss/leaf clumps on the roof
        x, y = r.randint(X0 - 1, X1 + 1), r.randint(Y0 - 1, Y1 + 1)
        for z in range(HZ + 6, HZ - 1, -1):
            if vx.get(x, y, z) in ("mossy_cobble", "cobble"): vx.set(x, y, z + 1, "leaves"); break
    vx.set(-3, 6, 0, "furnace")
    for z in range(1, HZ + 6): vx.set(-3, 6, z, "cobble")                       # chimney through the roof
    # interior furniture
    U.box((0.5, 3.6, 0.78), (1.8, 1.1, 0.08), BLK("planks"))
    for (x, y) in ((-0.3, 3.15), (1.3, 3.15), (-0.3, 4.05), (1.3, 4.05)): U.box((x, y, 0.37), (0.1, 0.1, 0.74), BLK("log"))
    ps.append(((-0.4, 3.05, 0), (1.4, 4.15, 0.82)))
    for (x, y) in ((-1.0, 3.6), (2.0, 3.6)): U.box((x, y, 0.22), (0.45, 0.45, 0.44), BLK("dark_oak")); ps.append(((x - 0.23, y - 0.23, 0), (x + 0.23, y + 0.23, 0.44)))
    mb = W.Decor(); mb.box((0.9, 3.5, 0.9), (0.24, 0.18, 0.16), BLK("dark_oak")); mb.box((1.04, 3.5, 0.92), (0.03, 0.03, 0.12), FLAT("crank", (200, 170, 70), 0.3, 0.7))
    I["props"]["music_box"] = mb.build("music_box"); I["marks"]["music_box"] = (0.9, 3.5, 0.82)
    for z in (1.0, 1.6, 2.2): U.box((3.62, 3.6, z), (0.36, 2.8, 0.06), BLK("planks"))
    ps.append(((3.44, 2.2, 0.95), (3.8, 5.0, 2.3)))
    jar = FLAT("jar_glass", (170, 200, 200), 0.1, 0.8); cols = [(120, 60, 40), (60, 100, 60), (160, 130, 60), (90, 60, 110)]
    jd = W.Decor()
    for zz in (1.03, 1.63, 2.23):
        for yy in (2.5, 2.95, 3.4, 4.25, 4.7):
            if r.random() < 0.8:
                jd.box((3.62, yy, zz + 0.13), (0.2, 0.2, 0.26), jar); jd.box((3.62, yy, zz + 0.09), (0.16, 0.16, 0.16), FLAT("jar_%d" % (int(yy * 10) % 4), r.choice(cols)))
    jd.build("jars")
    bt = W.Decor(); bt.box((3.6, 3.85, 1.66), (0.12, 0.12, 0.04), FLAT("mo_button", (240, 200, 40), 0.4)); I["props"]["mo_button"] = bt.build("mo_button")
    I["marks"]["mo_button"] = (3.6, 3.85, 1.66)
    pot = W.Decor(); pot.box((-3.0, 5.2, 1.08), (0.4, 0.4, 0.3), FLAT("pot", (40, 40, 44), 0.4)); pot.build("soup_pot")
    I["lights"]["stove"] = plight((-2.9, 5.4, 0.5), 60, (255, 130, 50), 0.2, "stoveL")
    lans = []
    for i, (x, y) in enumerate([(x, y) for x in (-2.0, 0.5, 2.6) for y in (1.8, 3.6, 5.4)]):
        lans.append(amber_lantern("ceil_lantern_%d" % i, (x, y, HZ - 0.02), 0.8, 8.0, 14.0, 0.45 + 0.2 * (i % 2)))
    I["props"]["ceiling_lanterns"] = lans
    I["props"]["table_lantern"] = amber_lantern("table_lantern", (0.0, 3.8, 1.25), 1.0, 9.0, 18.0, 0.0)
    I["props"]["gift_lantern"] = amber_lantern("gift_lantern", (-3.3, 1.4, 2.7), 0.9, 9.0, 10.0, 0.25)
    # loose shutter outside the right front window (hinged at its outer edge)
    sd = W.Decor(); sd.box((2.75, -0.06, 2.0), (0.48, 0.06, 1.95), BLK("dark_oak")); s_ob = sd.build("hut_shutter")
    I["props"]["shutter"] = hinge("hut_shutter_hinge", (3.0, -0.06, 2.0), s_ob)
    I["lights"]["door_glow"] = plight((0.5, 0.8, 1.6), 60, (255, 160, 70), 0.4, "door_glowL")
    for (x, nm) in ((-1.5, "winL"), (2.5, "winR")): I["lights"][nm] = plight((x, 0.9, 1.9), 40, (255, 160, 70), 0.3, "hut_" + nm)
    # clearing + forest
    def free(x, y, rad):
        if math.hypot(x + 0.5, y - 3.5) < 12 + rad: return False
        if y < 0 and abs(x) < 3 + rad: return False
        return True
    forest(vx, r, -58, 58, -48, 58, 1000, free, kinds=("spruce", "spruce", "spruce", "oak2", "dead"), hmin=12, hmax=18)
    for (x, y) in ((6, -2), (-7, 9), (7, 10)): boulder(vx, x, y, 1, x * 3 + y)
    vx.build("hut_world"); I["props"]["front_wall"] = fw.build("hut_frontwall"); U.build("hut_props"); Q.build("hut_decals")
    sp = W.Sprites()
    for _ in range(600):
        x, y = r.randint(-11, 11), r.randint(-12, 15)
        if vx.get(x, y, -1) == "grass" and vx.get(x, y, 0) is None and not (X0 - 1 <= x <= X1 + 1 and Y0 - 1 <= y <= Y1 + 1) and abs(x) > 1:
            if r.random() < 0.6: sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), 0, "tallgrass", r.uniform(0.85, 1.05), r.uniform(0, 3))
    sp.build("hut_grass")
    night_sky(zen=(4, 6, 12), hor=(14, 18, 28), light=0.22, stars=False)
    I["lights"]["moon"] = moonlight((50, 0, 160), 2.2, (140, 165, 225), 2.0)
    I["lights"]["cold_amb"] = plight((0.5, -16, 12), 1600, (120, 140, 200), 6.0, "hut_coldamb")
    I["lights"]["moon_key"] = spot((-9.0, -11.0, 11.0), (55, 0, -38), 9000, 38, (150, 175, 235), 0.5, 1.0, "hut_moonkey")
    I["marks"]["wick_door"] = (0.5, -0.8, 0); I["facing"]["wick_door"] = 0
    I["marks"]["arrive"] = (0.5, -4.5, 0); I["facing"]["arrive"] = 180
    I["marks"]["stove_steve"] = (-2.0, 4.8, 0); I["marks"]["stove_rocky"] = (-1.0, 2.2, 0); I["marks"]["wick_table"] = (1.9, 4.9, 0)
    I["marks"]["shadow_wall"] = (0.5, 6.95, 1.8); I["marks"]["window_fog"] = (-1.5, 0.95, 1.9)
    I["marks"]["window_watch"] = (-1.5, 1.4, 0)
    I["paths"]["approach"] = [(0.5, -30, 0), (0.5, -10, 0), (0.5, -1.2, 0)]
    I["weather"] = dict(default="rain", rain_center=(0.5, 0, 6), rain_size=(28, 26, 14), fog_center=(0, 0, 8), fog_size=(110, 110, 16),
                        fog_density=0.015, fog_rgb=(140, 150, 180), flash_pos=(-6, -10, 24), bolt_top=(-20, 60, 70),
                        wet=["grass_top", "grass_side", "path", "dirt", "mud", "mossy_cobble", "cobble", "spruce", "spruce_log", "spruce_leaves"])
    _cam(I, "A3_door_ms", (1.6, -4.0, 1.5), (0.5, 0.0, 1.6), 28, 2, "048 MS the door opens (exterior)")
    _cam(I, "A3_inside_wide", (2.9, 1.1, 2.3), (-1.2, 5.0, 1.0), 16, 0, "049 WIDE inside: stove, lanterns, soup")
    _cam(I, "A3_cutaway", (0.5, -6.5, 2.4), (0.5, 4.0, 1.6), 22, 0, "interior dollhouse wide (hide props['front_wall'])")
    _cam(I, "A3_shelf_pov", (1.6, 2.6, 1.6), (3.6, 3.85, 1.6), 40, 0, "053 INSERT shelf / Mo's button (Rocky POV)")
    _cam(I, "A3_shadow_wall", (0.0, 1.3, 1.4), (0.5, 6.9, 2.0), 22, 0, "056 lightning: Wick's shadow on the back wall")
    _cam(I, "A3_ext_wide", (-3.0, -10.5, 2.2), (0.5, 1.5, 2.8), 20, -2, "061 WIDE outside, hut in the rain, Wick in the window")
    return _finish(I, vx)


# ================================================================== 5. FOG FOREST PATH (A4)
def fog_forest(origin=(0, 0, 0)):
    """SET D - foggy clearing at the mountain foot (A4): open meadow with boulders + dead trees, edge forest silhouettes,
    a RIDGE (z up to 7) with a big dead tree 'arms out' + eyes mark beside it, the mountain behind. Dense fog default."""
    I = _begin("fog_forest", origin); r = random.Random(44); vx = W.Vox(); U = S5.UVBoxes(); ps = I["_psol"]
    W.ground(vx, -70, 70, -30, 110)
    for y in range(-30, 38):
        cx = 1.2 * math.sin(y * 0.09)
        for dx in (-1, 0, 1):
            if r.random() < 0.75: vx.set(int(math.floor(cx + dx + 0.5)), y, -1, "path" if r.random() < 0.6 else "gravel")
    for x in range(-70, 71):                                                    # ridge
        for y in range(36, 70):
            h = int(min(7, max(0, (y - 36) * 0.55 + 1.2 * math.sin(x * 0.15))) + (1 if y > 50 and math.sin(x * 0.4) > 0.6 else 0))
            for z in range(0, h): vx.set(x, y, z, "grass" if z == h - 1 else ("stone" if r.random() < 0.3 else "dirt"))
    rz = 0
    while vx.get(2, 50, rz) is not None: rz += 1
    t = "spruce_log"
    for z in range(rz, rz + 7): vx.set(2, 50, z, t)                              # big dead tree, arms out
    for s in range(1, 4): vx.set(2 - s, 50, rz + 4 + (s // 2), t); vx.set(2 + s, 50, rz + 4 + ((s + 1) // 2), t)
    vx.set(2 - 3, 50, rz + 6, t); vx.set(2 + 3, 50, rz + 7, t); vx.set(2, 50, rz + 7, t)
    I["marks"]["ridge_tree"] = (2.5, 50.5, rz); I["marks"]["ridge_eyes"] = (4.3, 50.2, rz + 1.85)
    for (x, y, s) in ((-6, 6, 2), (7, 14, 1), (-9, 20, 1), (10, 4, 2), (-4, 30, 1), (12, 26, 2), (-14, 12, 2), (5, -8, 1)): boulder(vx, x, y, s, x * 13 + y)
    for (x, y) in ((-11, 2), (9, 9), (-7, 24), (14, 18), (-16, 30), (6, 33), (17, -4)): dead_tree(vx, x, y, r.randint(6, 9), x * 7 + y)
    def free(x, y, rad):
        return abs(x) > 24 + rad or y > 70
    forest(vx, r, -68, 68, -28, 108, 700, free, kinds=("spruce", "spruce", "dead"), hmin=12, hmax=19)
    H.mountain(vx, -10, 100, 40, 34, seed=9, snow=1.5, base=7)
    vx.build("fog_world")
    # rivals' dropped net + shovel (props, hidden until they vanish)
    nd = W.Decor(); nd.box((1.9, 12.0, 0.04), (1.4, 0.06, 0.06), FLAT("net_pole", (120, 90, 50))); nd.box((2.8, 12.1, 0.03), (0.6, 0.6, 0.04), FLAT("net_mesh", (200, 200, 190), 0.9))
    nd.box((1.0, 13.0, 0.04), (0.08, 1.2, 0.06), FLAT("shovel_h", (110, 80, 45))); nd.box((1.0, 13.7, 0.03), (0.3, 0.32, 0.03), FLAT("shovel_b", (130, 132, 140), 0.4, 0.5))
    I["props"]["net_shovel"] = nd.build("net_and_shovel")
    I["props"]["amber_lure"] = amber_lantern("fog_lure", (4.5, 26.0, 2.2), 1.0, 9.0, 60, 0.0)
    I["props"]["eyes"] = eyes_pair("fog_eyes", (-3.5, 20.0, 1.9), 180)
    sp = W.Sprites()
    for _ in range(900):
        x, y = r.randint(-18, 18), r.randint(-20, 34)
        if vx.get(x, y, -1) == "grass" and vx.get(x, y, 0) is None and abs(x) > 2 and r.random() < 0.6:
            sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), 0, "tallgrass", r.uniform(0.85, 1.05), r.uniform(0, 3))
    sp.build("fog_grass"); U.build("fog_props")
    night_sky(zen=(4, 6, 12), hor=(18, 22, 32), light=0.25, stars=False)
    I["lights"]["moon"] = moonlight((52, 0, 190), 2.2, (150, 170, 225), 1.5)
    I["props"]["moon_disc"] = moon_disc((0.15, 1.0, 0.32), 420, 22)
    I["lights"]["cold_amb"] = plight((0.5, 10, 9), 1800, (120, 140, 200), 6.0, "fog_coldamb")
    I["marks"].update(hero_stop=(0.5, 0.0, 0), rivals=(1.5, 9.0, 0), amber_light=(4.5, 26.0, 0), eyes=(-3.5, 20.0, 0), net_drop=(1.9, 12.0, 0), rivals_b=(0.6, 10.8, 0),
                      rocky_quit=(0.5, -6.0, 0), ridge_view=(0.5, 30.0, 0))
    I["facing"].update(hero_stop=0, rivals=180)
    I["paths"]["rivals_to_lure"] = [(1.5, 9.0, 0), (3.2, 18.0, 0), (4.3, 24.5, 0)]
    I["paths"]["to_ridge"] = [(0.5, 0, 0), (0.6, 20, 0), (0.5, 32, 0)]
    I["weather"] = dict(default="fog", always_fog=True, rain_center=(0.5, 8, 6), rain_size=(30, 30, 14), fog_center=(0, 30, 7), fog_size=(120, 120, 14),
                        fog_density=0.02, fog_rgb=(150, 165, 195), flash_pos=(0, 30, 30), bolt_top=(-10, 110, 80), wet=["grass_top", "grass_side", "path", "dirt", "gravel"])
    _cam(I, "A4_fog_wide", (-3.5, -9.0, 1.4), (1.0, 8.0, 1.6), 22, -2, "062 WIDE fog rolls in")
    _cam(I, "A4_rivals_lure", (-2.5, 4.0, 1.2), (4.0, 24.0, 1.8), 24, 3, "065 WIDE amber light beyond the rivals")
    _cam(I, "A4_eyes_wide", (6.0, 6.0, 1.5), (-3.5, 20.0, 1.8), 26, 0, "067 WIDE white eyes near the rivals")
    _cam(I, "A4_net_ground", (4.6, 9.4, 0.9), (1.8, 12.6, 0.1), 28, 0, "069 only the net + shovel lie on the grass")
    _cam(I, "A4_ridge", (0.0, 26.0, 1.2), (2.5, 50.5, rz + 4.0), 28, 0, "073 MS ridge in moonlight: dead tree, then eyes")
    return _finish(I, vx)


# ================================================================== 6. MINE ENTRANCE IN THE STORM (A5)
def mine_entrance(origin=(0, 0, 0)):
    """SET E5 - old mine mouth in a cliff (A5): tunnel x -3..3 (7 wide), z 0..4 (5 high), rails from the meadow deep inside,
    dark-oak frame + supports, broken minecart, dead trees. Storm default (rain + lightning). Compass-on-rails mark inside."""
    I = _begin("mine_entrance", origin); r = random.Random(52); vx = W.Vox(); U = S5.UVBoxes(); Q = Quads(); ps = I["_psol"]
    W.ground(vx, -64, 64, -44, 22)
    for x in range(-64, 65):
        for y in range(18, 84):
            h = int(16 + 6 * math.sin(x * 0.11) + 3 * math.sin(x * 0.29 + 1) + (y - 18) * 0.35)
            for z in range(-1, h):
                t = "stone"
                if z == h - 1: t = "grass" if r.random() < 0.55 else "gravel"
                elif r.random() < 0.12: t = r.choice(["gravel", "deepslate", "mossy_cobble", "cobble"])
                vx.set(x, y, z, t)
    for y in range(18, 82):
        for x in range(-3, 4):
            for z in range(0, 5): vx.clear(x, y, z)
            vx.set(x, y, -1, "gravel" if r.random() < 0.7 else "stone")
        if y % 6 == 2 and y < 80:
            for z in range(0, 4): vx.set(-3, y, z, "dark_oak"); vx.set(3, y, z, "dark_oak")
            for x in range(-3, 4): vx.set(x, y, 4, "dark_oak")
    for z in range(0, 6): vx.set(-4, 17, z, "dark_oak"); vx.set(4, 17, z, "dark_oak")
    for x in range(-4, 5): vx.set(x, 17, 5, "dark_oak")
    vx.clear(4, 17, 2)
    for y in range(-44, 18):
        if r.random() < 0.55: vx.set(r.choice((-1, 0, 1, 2)), y, -1, "gravel")
    for (x, y) in ((-14, 4), (-9, -10), (11, -6), (16, 6), (-18, -16), (20, -20), (-24, 8), (8, -26)): dead_tree(vx, x, y, r.randint(6, 10), x * 5 + y)
    for (x, y, s) in ((-7, 10, 1), (9, 13, 1), (-12, -3, 2)): boulder(vx, x, y, s, x + y * 3)
    def free(x, y, rad): return (abs(x) > 26 + rad) and y < 16
    forest(vx, r, -62, 62, -42, 14, 300, free, kinds=("spruce", "dead"), hmin=11, hmax=16)
    vx.build("mine_ent_world")
    # rails (decals) + a gap, broken minecart, broken planks
    for y in range(-30, 80):
        if y in (6, 7): continue
        Q.floor(0.5, y + 0.5, 0.01 if y >= 18 else 0.012, 1.0, 1.0, BLK("rail"))
    Q.floor(1.6, 6.8, 0.02, 1.0, 1.0, BLK("rail"), R(35))
    Q.build("mine_rails")
    I["props"]["minecart"] = minecart("broken_minecart", (4.6, 6.0, 0.0), 30, R(14)); ps.append(((3.9, 5.3, 0), (5.3, 6.7, 0.9)))
    for (x, y, a) in ((-2.0, 9.0, 20), (2.6, 12.0, -40), (-1.4, 3.0, 70)): U.box((x, y, 0.04), (0.3, 1.4, 0.08), BLK("planks"))
    lan = amber_lantern("mine_frame_lantern", (-3.4, 16.6, 3.9), 0.9, 0.0, 0.0, 0.25); I["props"]["frame_lantern"] = lan   # broken, unlit
    U.build("mine_ent_props")
    cp = compass_prop("compass_on_rails", open_lid=0.0, cord=True); cp["root"].location = (0.8, 31.0, 0.012); cp["root"].rotation_euler = (0, 0, R(-35))
    cp["needle"].rotation_euler = (0, 0, R(160)); I["props"]["compass_on_rails"] = cp
    I["marks"].update(entrance=(0.5, 16.0, 0), inside_entrance=(0.5, 21.0, 0), compass_rails=(0.8, 31.0, 0.0), rocky_mouth=(0.5, 19.5, 0),
                      herobrine_outside=(-1.5, 4.0, 0), tunnel_far=(0.5, 70.0, 0), approach=(0.5, -8.0, 0), approach_b=(2.1, -6.6, 0))
    I["facing"].update(herobrine_outside=0, rocky_mouth=180)
    I["paths"]["run_in"] = [(0.5, -10, 0), (0.5, 8, 0), (0.5, 21, 0)]
    I["paths"]["steve_into_dark"] = [(0.5, 21, 0), (0.5, 50, 0), (0.5, 78, 0)]
    night_sky(zen=(3, 4, 8), hor=(14, 16, 24), light=0.18, stars=False, storm=True)
    I["lights"]["moon"] = moonlight((40, 0, 175), 1.4, (150, 170, 220), 1.5)
    I["lights"]["cold_amb"] = plight((0.5, 2, 8), 1800, (120, 140, 200), 6.0, "mine_coldamb")
    I["lights"]["tunnel_fill"] = plight((0.5, 24, 3.2), 60, (120, 140, 200), 1.0, "tunnel_fill")
    I["weather"] = dict(default="storm", rain_center=(0.5, 4, 7), rain_size=(32, 28, 16), fog_center=(0, 0, 7), fog_size=(110, 80, 14),
                        fog_density=0.012, fog_rgb=(140, 150, 180), flash_pos=(-6, -24, 30), bolt_top=(-18, 70, 75), flash_energy=1100,
                        wet=["grass_top", "grass_side", "dirt", "gravel", "stone", "dark_oak", "spruce_log"])
    _cam(I, "A5_storm_wide", (5.0, -16.0, 2.2), (0.0, 16.0, 4.5), 20, -3, "076 WIDE storm hits, they run into the mine")
    _cam(I, "A5_from_inside", (0.3, 32.0, 1.3), (-1.0, 4.0, 1.9), 22, 0, "077 WIDE from inside looking out (silhouette in the rain)")
    _cam(I, "A5_tunnel_pov", (0.6, 20.0, 1.65), (0.5, 70.0, 1.6), 30, 0, "080 POV Steve: amber light far in the tunnel")
    _cam(I, "A5_compass_low", (1.9, 28.6, 0.35), (0.8, 31.0, 0.0), 30, 0, "084 LOW MS compass on the rails")
    _cam(I, "A5_rocky_mouth", (2.3, 26.0, 1.5), (0.4, 17.5, 1.7), 26, 0, "085 MS Rocky alone at the entrance, storm behind")
    return _finish(I, vx)


# ================================================================== 7. MINE TUNNELS (B1)
def mine_tunnels(origin=(0, 0, 0)):
    """SET F - the mine (B1). Rock only as a 2-block shell around carved space. Main tunnel x -3..3 (7 wide, z 0..4: 5 high, supports
    every 6 m -> clear 5x4), water gutter at x=2; JUNCTION room y 56..66; RIGHT tunnel (+x, eyes) ; LEFT tunnel (-x) y 58..63 with
    the arrow mark, a FLOODED DIP (x -40..-32, knee deep), AMBER wall lanterns (x -44..-72, props['wall_lanterns'] each own mat/light),
    a stepped SLOPE down (x -76..-92, -8 m) with rails, broken track end + sand pile and the amber cavern glow at x -100."""
    I = _begin("mine_tunnels", origin); r = random.Random(61); vx = W.Vox(); Q = Quads(); ps = I["_psol"]
    C = set()
    def carve(x0, x1, y0, y1, z0, z1):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): C.add((x, y, z))
    carve(-3, 3, 0, 60, 0, 4); carve(-5, 5, 56, 66, 0, 5); carve(6, 45, 58, 63, 0, 4); carve(-2, 2, 67, 78, 0, 4)
    carve(-75, -6, 58, 63, 0, 4); carve(-40, -32, 59, 62, -1, -1)
    carve(4, 6, 18, 21, 0, 3); carve(-6, -4, 38, 41, 0, 3)                     # side alcoves
    floor = {}
    for i in range(0, 17):
        x = -76 - i; fz = -(i // 2) if i < 16 else -8; floor[x] = fz; carve(x, x, 58, 63, fz, fz + 4)
    carve(-100, -93, 57, 64, -8, -4)
    for x in range(-75, -5): floor[x] = 0
    def rock(x, y, z):
        if z < -1 and (x, y, z + 1) in C: return "gravel"
        return r.choice(["stone", "stone", "stone", "deepslate", "cobble", "gravel", "stone_bricks" if r.random() < 0.05 else "stone"])
    shell(vx, C, rock, 2)
    for (x, y, z) in list(C):                                                   # floors: gravel/stone under carved cells
        if (x, y, z - 1) not in C:
            vx.set(x, y, z - 1, "gravel" if r.random() < 0.6 else "stone")
    for y in range(0, 56): vx.set(2, y, -1, "water"); vx.set(2, y, -2, "gravel")   # gutter stream along the rails
    for x in range(-40, -31):
        for y in range(59, 63): vx.set(x, y, -1, "water"); vx.set(x, y, -2, "gravel")
    for y in range(2, 56, 6):                                                    # supports
        for z in range(0, 4): vx.set(-3, y, z, "dark_oak"); vx.set(3, y, z, "dark_oak")
        for x in range(-3, 4): vx.set(x, y, 4, "dark_oak")
    for x in range(-74, -6, 6):
        for z in range(0, 4): vx.set(x, 58, z, "dark_oak"); vx.set(x, 63, z, "dark_oak")
        for y in range(58, 64): vx.set(x, y, 4, "dark_oak")
    for x in range(10, 44, 7):
        for z in range(0, 4): vx.set(x, 58, z, "dark_oak"); vx.set(x, 63, z, "dark_oak")
    for (x, y, z) in ((-1, 76, 0), (0, 76, 0), (1, 76, 0), (-2, 77, 0), (-1, 77, 0), (0, 77, 0), (1, 77, 0), (2, 77, 0), (0, 77, 1), (-1, 78, 0), (0, 78, 0), (1, 78, 0), (0, 78, 1), (-1, 78, 1)):
        vx.set(x, y, z, "gravel")                                               # collapsed dead end
    for x in range(-99, -96):
        for y in range(59, 63): vx.set(x, y, -8, "sand")
    vx.set(-98, 60, -7, "sand"); vx.set(-98, 61, -7, "sand"); vx.set(-99, 61, -7, "sand")
    for y in range(57, 65):
        for z in range(-8, -3):
            if r.random() < 0.6: vx.set(-101, y, z, "amber")
    vx.build("mine_world")
    # rails (decals): main along y, left along x, slope
    for y in range(-0, 58): Q.floor(0.0, y + 0.5, 0.01, 1.0, 1.0, BLK("rail"))
    for x in range(-75, -4): Q.floor(x + 0.5, 60.5, 0.01, 1.0, 1.0, BLK("rail"), math.pi / 2)
    for i in range(0, 16):
        x = -76 - i; z0 = floor.get(x, 0) + 0.01
        Q.floor(x + 0.5, 60.5, z0, 1.0, 1.0, BLK("rail"), math.pi / 2)
    for x in range(-93, -96, -1): Q.floor(x + 0.5, 60.5, -7.99, 1.0, 1.0, BLK("rail"), math.pi / 2)
    Q.floor(-96.3, 61.2, -7.98, 1.0, 1.0, BLK("rail"), math.pi / 2 + 0.5)
    Q.wall((-22.0, 58.0, 1.7), "+y", 1.1, 1.1, BLK("mark_arrow"))
    Q.wall((-3.0 + 0.0, 46.0, 1.7), "+x", 1.0, 1.0, BLK("mark_scratch"))
    Q.build("mine_decals")
    # wall lanterns (amber) along the left tunnel
    wl = []                                                                      # hung near the walls, between supports
    for x in (-46.5, -52.5, -58.5, -64.5, -70.5):
        for y in (59.0, 62.2):
            wl.append(amber_lantern("wall_lantern_%02d" % len(wl), (x, y, 4.98), 0.7, 8.0, 30.0, 0.85))
    I["props"]["wall_lanterns"] = wl
    I["props"]["cart_main"] = minecart("cart_main", (0.0, 30.0, 0.0), 0); ps.append(((-0.5, 29.4, 0), (0.5, 30.6, 0.75)))
    I["props"]["cart_slope"] = minecart("cart_slope", (-73.5, 60.5, 0.0), 90)
    I["props"]["cart_end"] = minecart("cart_end", (-95.2, 60.6, -8.0), 70, R(8))
    mo = W.Decor(); mo.box((0, 0, 0), (0.09, 0.09, 0.012), FLAT("monocle_rim", (200, 170, 70), 0.3, 0.8)); mo.box((0, 0, 0.004), (0.07, 0.07, 0.012), FLAT("monocle_glass", (180, 210, 220), 0.05, 0.9))
    mon = mo.build("fuse_monocle"); mon.location = (-35.0, 61.3, -0.12); I["props"]["monocle"] = mon
    # light: almost black, cold fills + amber cavern glow at the far end
    I["lights"]["cav_glow"] = plight((-99.0, 60.5, -6.0), 260, (255, 150, 50), 1.5, "cavern_glow")
    for k, p in enumerate([(0.5, 8, 3.6), (0.5, 28, 3.6), (0.5, 48, 3.6), (0.5, 61, 4.4), (-20, 60.5, 3.6), (-55, 60.5, 3.6), (25, 60.5, 3.6), (-84, 60.5, -1.5)]):
        I["lights"]["fill%d" % k] = plight(p, 90, (110, 130, 200), 1.2, "mine_fill%d" % k)
    night_sky(zen=(0, 0, 0), hor=(0, 0, 0), light=0.0, stars=False)
    I["marks"].update(start=(0.0, 3.0, 0), torch_on_rails=(0.4, 12.0, 0), junction=(0.5, 61.0, 0), right_eyes=(40.0, 60.5, 1.9),
                      hide_beam=(-12.6, 59.4, 0), arrow_mark=(-22.0, 59.0, 0), flooded_mid=(-36.0, 60.5, -1.0), monocle=(-35.0, 61.3, -0.13),
                      lanterns_start=(-46.0, 59.7, 0), slope_top=(-74.5, 60.5, 0), slope_bottom=(-93.0, 60.5, -8.0), track_end=(-96.0, 60.5, -8.0),
                      sand=(-98.0, 60.5, -6.0), cavern_mouth=(-99.5, 60.5, -8.0), scratch_main=(-2.4, 46.0, 0))
    I["facing"].update(start=0, junction=90)
    I["paths"]["main"] = [(-0.9, 2.0, 0), (-0.9, 28.0, 0), (-0.9, 58.0, 0)]
    I["paths"]["left_tunnel"] = [(0.5, 60.6, 0), (-30.0, 60.6, 0)]
    I["paths"]["left_after_dip"] = [(-41.0, 60.6, 0), (-74.0, 60.6, 0)]
    I["paths"]["right_tunnel"] = [(6.0, 60.6, 0), (42.0, 60.6, 0)]
    I["paths"]["cart_ride"] = [(-74.5, 60.5, 0)] + [(-76.5 - i, 60.5, floor.get(-76 - i, 0)) for i in range(0, 16, 2)] + [(-93.0, 60.5, -8.0), (-95.5, 60.5, -8.0)]
    I["weather"] = dict(default="none", fog_center=(-30, 50, 2), fog_size=(150, 40, 10), fog_density=0.02, fog_rgb=(120, 130, 160),
                        rain_center=(0, 30, 2), rain_size=(6, 20, 5), flash_pos=(0, 8, 3), bolt_top=(0, 0, 60))
    _cam(I, "B1_track_behind", (-0.9, 0.6, 2.0), (-0.9, 12.0, 1.5), 22, 0, "086 TRACKING behind Rocky, beam only")
    _cam(I, "B1_cart_back", (1.3, 20.0, 1.4), (0.0, 34.0, 0.6), 26, 0, "088/089 cart in the background (moves closer)")
    _cam(I, "B1_junction_wide", (-0.5, 50.5, 2.6), (0.5, 61.5, 1.2), 18, 0, "091 WIDE junction, three tunnels")
    _cam(I, "B1_right_pov", (3.5, 60.5, 1.6), (40.0, 60.5, 1.8), 30, 0, "092 POV right tunnel: white eyes far away")
    _cam(I, "B1_left_chase", (-16.0, 61.5, 1.6), (-4.0, 60.5, 1.3), 24, 0, "094 tracking chase in the left tunnel")
    _cam(I, "B1_flooded", (-30.0, 61.8, 1.2), (-37.0, 60.5, -0.1), 26, 0, "102 MS water dip (monocle floats)")
    _cam(I, "B1_lanterns_wide", (-41.5, 60.0, 1.6), (-72.0, 61.0, 2.0), 20, 0, "103 WIDE wall lanterns light up one by one")
    _cam(I, "B1_slope_ride", (-79.0, 62.4, 1.3), (-90.0, 60.5, -6.5), 24, 0, "106/107 minecart ride down the slope")
    _cam(I, "B1_cavern_glow", (-92.0, 61.2, -6.8), (-100.5, 60.5, -6.3), 26, 0, "108 WIDE amber glow at the end of the tunnel")
    return _finish(I, vx)


# ================================================================== 8. AMBER CAVERN (B2, C, D)
def amber_cavern(origin=(0, 0, 0)):
    """SET G - the Amber Cavern: huge dome (x -22..22, y 14..54, up to z ~17), entrance tunnel from the south (x -2..2, y 0..16,
    z 0..3), arc of 6 seat stones (seat_mo, seat_brick, seat_fuse, seat_kai, seat_steve, seat_empty) around the stone PLATFORM
    (lantern altar) with the HUGE amber lantern, amber crystal clusters, Rocky's hiding boulder, ceiling CRACK with storm light."""
    I = _begin("amber_cavern", origin); r = random.Random(88); vx = W.Vox(); U = S5.UVBoxes(); ps = I["_psol"]
    C = set(); CC = V((0, 34, 4)); RAD = V((22, 20, 13))
    for x in range(-24, 25):
        for y in range(10, 58):
            for z in range(0, 18):
                q = V(((x - CC.x) / RAD.x, (y - CC.y) / RAD.y, (z - CC.z) / RAD.z))
                nn = 0.07 * math.sin(x * 0.5) + 0.07 * math.sin(y * 0.43 + 1) + 0.05 * math.sin(z * 0.7)
                if q.length < 1.0 + nn: C.add((x, y, z))
    for x in range(-2, 3):
        for y in range(-2, 17):
            for z in range(0, 4): C.add((x, y, z))
    crack = [(5, 38), (6, 38), (6, 39), (5, 39)]
    for (x, y) in crack:
        for z in range(10, 22): C.add((x, y, z))
    shell(vx, C, lambda x, y, z: r.choice(["stone", "deepslate", "deepslate", "stone", "gravel"]), 2)
    for (x, y, z) in list(C):
        if (x, y, z - 1) not in C and z == 0: vx.set(x, y, -1, "stone" if r.random() < 0.6 else "gravel")
    for (x, y) in crack:
        for z in range(22, 26): vx.clear(x, y, z)
    for x in range(-2, 3):                                                       # platform (altar) + step
        for y in range(43, 48): vx.set(x, y, 0, "stone_bricks")
    for (x, y) in ((-6, 18), (-5, 18), (-6, 19), (-5, 19)):                       # Rocky's hiding boulder by the mouth
        for z in (0, 1): vx.set(x, y, z, "stone")
    vx.set(-6, 18, 2, "stone")
    # amber crystal clusters near the walls (and a few freestanding)
    amber_cells = []; clusters = []
    for _ in range(4000):                                                       # ~22 separate clusters near the walls
        if len(clusters) >= 22: break
        x, y = r.randint(-21, 21), r.randint(14, 54)
        if (x, y, 0) not in C or (x, y, 0) in vx.b: continue
        near_wall = any((x + dx, y + dy, 0) not in C for dx in (-2, 0, 2) for dy in (-2, 0, 2))
        if not near_wall or (-5 <= x <= 5 and 26 <= y <= 50) or (-3 <= x <= 3 and y < 22): continue
        if any(math.hypot(x - a, y - b) < 5 for (a, b) in clusters): continue
        clusters.append((x, y))
        for k in range(r.randint(2, 5)):
            cx, cy = x + r.randint(-1, 1), y + r.randint(-1, 1)
            if (cx, cy, 0) in C and (cx, cy, 0) not in vx.b:
                h = r.randint(1, 3)
                for z in range(h): vx.set(cx, cy, z, "amber")
                amber_cells.append((cx, cy, h))
    for (x, y, h) in ((-9, 49, 3), (9, 49, 3), (-12, 40, 2), (12, 40, 2)):
        for z in range(h): vx.set(x, y, z, "amber")
        amber_cells.append((x, y, h))
    vx.build("cavern_world")
    sp = W.Sprites()
    for (x, y, h) in amber_cells: sp.add(x + 0.5, y + 0.5, h, "amber_shard", 1.2, r.uniform(0, 3))
    sp.build("amber_shards")
    for (x, y) in clusters + [(-9, 49), (9, 49), (-12, 40), (12, 40)]:
        plight((x + 0.5, y + 0.5, 2.2), 60, (255, 150, 50), 0.5, "amber_pl")
    # seats (stones) in an arc facing the platform
    pc = (0.5, 45.5); seats = {}
    names = ["seat_mo", "seat_brick", "seat_fuse", "seat_kai", "seat_steve", "seat_empty"]
    for i, nm in enumerate(names):
        a = math.radians(215 + i * 22); sx, sy = pc[0] + 9.5 * math.cos(a), pc[1] + 9.5 * math.sin(a)
        U.box((sx, sy, 0.27), (0.9, 0.9, 0.54), BLK("cobble" if i % 2 else "stone")); ps.append(((sx - 0.45, sy - 0.45, 0), (sx + 0.45, sy + 0.45, 0.54)))
        I["marks"][nm] = (sx, sy, 0.54); I["facing"][nm] = yaw_to((sx, sy), pc)
        I["marks"]["moth_" + nm[5:]] = (sx, sy, 2.3)
    I["props"]["altar_lantern"] = amber_lantern("altar_lantern", (0.5, 45.5, 2.25), 3.2, 10.0, 420, 0.0, radius=0.12)
    U.box((0.5, 45.5, 1.04), (1.0, 1.0, 0.08), BLK("stone_bricks"))
    ps.append(((-0.2, 44.8, 1.0), (1.2, 46.2, 2.6)))
    U.build("cavern_props")
    A = bpy.data.lights.new("crack_storm", "AREA"); A.energy = 900; A.size = 2.0; A.color = c8((150, 175, 235))
    ao = link(bpy.data.objects.new("crack_storm", A)); ao.location = (6.0, 39.0, 24.5); I["lights"]["crack"] = ao
    I["lights"]["cold_fill"] = plight((0.5, 30, 9), 1000, (110, 130, 200), 4.0, "cavern_coldfill")
    I["lights"]["rows"] = plight((0.5, 37.0, 4.5), 260, (255, 160, 80), 2.0, "rows_light")
    for k, (x, y) in enumerate(((-14, 30), (14, 30), (0, 50))): I["lights"]["dome%d" % k] = plight((x, y, 11), 600, (255, 150, 70), 3.0, "dome%d" % k)
    I["lights"]["mouth_fill"] = plight((0.5, 12, 2.5), 30, (110, 130, 200), 1.0, "mouth_fill")
    night_sky(zen=(0, 0, 0), hor=(0, 0, 0), light=0.0, stars=False)
    I["marks"].update(mouth=(0.5, 15.5, 0), rocky_hide=(-4.4, 18.6, 0), platform=(0.5, 45.5, 1.0), altar_front=(0.5, 41.2, 0),
                      herobrine_step=(-1.5, 24.0, 0), lantern_man=(0.5, 39.5, 0), crack=(6.0, 39.0, 12.0), wick_seat_steve=(2.5, 37.5, 0), rocky_peek=(-2.4, 24.6, 0))
    sk = I["marks"]["seat_kai"]; I["marks"]["seat_kai_stand"] = (sk[0] + 0.9, sk[1] - 0.6, 0); I["facing"]["seat_kai_stand"] = I["facing"]["seat_kai"]
    I["facing"].update(mouth=0, rocky_hide=0, lantern_man=180)
    I["paths"]["entrance_in"] = [(0.5, 1.0, 0), (0.5, 14.0, 0), (0.0, 22.0, 0)]
    I["paths"]["along_rows"] = [(-6.0, 34.0, 0), (0.5, 33.0, 0), (7.0, 34.0, 0)]
    I["weather"] = dict(default="none", always_fog=True, fog_center=(0, 34, 7), fog_size=(46, 44, 16), fog_density=0.012, fog_rgb=(200, 150, 110),
                        rain_center=(6, 39, 16), rain_size=(2, 2, 10), flash_pos=(6, 39, 26), bolt_top=(6, 39, 60), flash_energy=6000)
    _cam(I, "B2_reveal_crane", (0.3, 21.0, 3.2), (0.5, 40.0, 1.0), 18, 0, "109 WIDE cavern reveal, crane-down from the mouth")
    _cam(I, "B2_rows_track", (0.5, 31.0, 1.3), (-6.0, 38.0, 0.9), 26, 0, "110 TRACKING along the rows (sleepers)")
    _cam(I, "B2_seat_steve", (6.5, 35.5, 1.5), (I["marks"]["seat_steve"][0], I["marks"]["seat_steve"][1], 1.2), 30, 0, "111 MS last stone: Steve")
    _cam(I, "B2_rocky_cu", (-2.6, 20.4, 1.9), (-4.4, 18.6, 1.9), 34, 0, "113 CU Rocky behind the boulder")
    _cam(I, "C_wide_behind", (-3.5, 17.0, 2.2), (0.5, 40.0, 2.4), 20, 0, "121 WIDE behind Rocky (eyes open behind him)")
    _cam(I, "C_altar_cu", (0.5, 41.5, 2.2), (0.5, 45.5, 2.3), 34, 0, "128 CU the huge lantern cracks")
    return _finish(I, vx)


SETS = dict(village=village, steve_interior=steve_interior, dark_forest=dark_forest, wick_hut=wick_hut, fog_forest=fog_forest,
            mine_entrance=mine_entrance, mine_tunnels=mine_tunnels, amber_cavern=amber_cavern, forest_edge_end=forest_edge_end)

# still presets: camera + scale figures (kind, mark, expr, yaw override, look-at)
STILLS = {
    "village": ("A1_board_push", [("steve", "board_front", "worried", None)]),
    "steve_interior": ("A1_wall_push", [("steve", "steve_at_wall", "sad", None)]),
    "dark_forest": ("A2_track_side", [("steve", "trail_a", "worried", 180), ("rocky", "trail_b", "shock", 200)]),
    "wick_hut": ("A3_ext_wide", [("steve", "arrive", "worried", None), ]),
    "fog_forest": ("A4_rivals_lure", [("steve", "rivals", "neutral", 200), ("rocky", "rivals_b", "neutral", 170)]),
    "mine_entrance": ("A5_storm_wide", [("steve", "approach", "shock", 0), ("rocky", "approach_b", "shock", 20)]),
    "mine_tunnels": ("B1_lanterns_wide", [("rocky", "lanterns_start", "shock", -90)]),
    "amber_cavern": ("B2_reveal_crane", [("rocky", "rocky_peek", "shock", 0), ("kai", "seat_kai_stand", "neutral", None)]),
    "forest_edge_end": ("E_forest_edge", [("herobrine", "herobrine_stop", "sad", None), ("steve", "steve_at_gate", "sad", None)]),
}


def figures(I, specs):
    perfs = []
    for (kind, mk, expr, yaw) in specs:
        p = I["marks"][mk]; y = I["facing"].get(mk, 0) if yaw is None else yaw
        ch, pf = H.actor(kind, (p[0], p[1]), y, expr, None, None, seed=3)
        if p[2]: ch.arm.location.z += p[2]
        perfs.append(pf)
    if perfs: H.bake_all(perfs)
    return perfs


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    name, out, Wd, Hd, spp = a[0], a[1], int(a[2]), int(a[3]), int(a[4])
    reset(); I = SETS[name]()
    camn, figs = STILLS[name]
    if len(a) > 5: camn = a[5]
    if os.environ.get("SETS_FIG", "1") == "1": figures(I, figs)
    apply_weather(I, os.environ.get("SETS_WEATHER", "default"))
    make_cam(I, camn)
    setup_render(Wd, Hd, spp, 1, 12, motion_blur=0.0, persistent=False)
    S().cycles.volume_step_rate = 4.0 if Wd < 1400 else 2.0
    S().cycles.volume_max_steps = 256
    S().frame_set(6); S().render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("WROTE", out, "QC:", I["qc"] or "OK")
