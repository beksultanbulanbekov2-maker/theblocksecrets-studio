"""v5 WORLD: clean Minecraft-like voxel world.
Vox: dict voxel grid -> ONE merged mesh with only visible faces (per-face UV 0..1, crisp 16px textures, softened contrast).
Builders: ground(), pond(), path_line(), oak(), hills(), Decor (geometric flowers, grass tufts, lily pads), clouds().
Ground top surface is z = 0 (ground blocks occupy z in [-1, 0]).
"""
import bpy, math, random, os
from mathutils import Vector as V
from core import *

BT = {  # block type -> (top, side, bottom, height)
    "grass": ("grass_top", "grass_side", "dirt", 1.0),
    "dirt": ("dirt", "dirt", "dirt", 1.0),
    "path": ("path", "dirt", "dirt", 0.9375),
    "sand": ("sand", "sand", "sand", 1.0),
    "stone": ("stone", "stone", "stone", 1.0),
    "cobble": ("cobble", "cobble", "cobble", 1.0),
    "log": ("log_top", "log", "log_top", 1.0),
    "leaves": ("leaves", "leaves", "leaves", 1.0),
    "planks": ("planks", "planks", "planks", 1.0),
    "gravel": ("gravel", "gravel", "gravel", 1.0),
}
TINT = {"grass_top": (1.0, 1.0, 1.0), "leaves": (0.92, 1.0, 0.88)}
BT.update({"roof": ("roof", "roof", "roof", 1.0), "glass": ("glass", "glass", "glass", 1.0), "door": ("door", "door", "door", 1.0),
           "log_y": ("log", "log", "log", 1.0)})
VTINT = 0.0        # v5.2: per-block tone variation (two tones, e.g. 0.035 = -3.5%): keeps calm blocks readable as blocks
ROUGH52 = None     # v5.2: matte toy look (e.g. 0.92), spec low
PARTIAL = {"path", "water"}
# ---- v5.3 "classic Minecraft" mode: assets/blk4 16x16 pixel art (mktex53.py), Closest filtering, alpha cut-outs
STYLE53 = False
BT.update({"door_lo": ("planks", "door_lo", "planks", 1.0), "door_hi": ("planks", "door_hi", "planks", 1.0),
           "spruce": ("spruce", "spruce", "spruce", 1.0)})
SEETHRU = {"glass", "door_hi", "water", "path"}
BT.update({k: (k, k, k, 1.0) for k in ("dark_oak", "spruce_leaves", "stone_bricks", "mossy_bricks", "deepslate", "deepslate_bricks",
                                      "mossy_cobble", "snow", "crystal", "crystal_cyan")})
BT.update({"spruce_log": ("log_top", "spruce_log", "log_top", 1.0), "snowy": ("snow", "grass_side", "dirt", 1.0)})
EMIT = {"crystal": 1.6, "crystal_cyan": 1.6, "crystal_shard": 3.0, "crystal_cyan_shard": 3.0}    # emissive blocks (strength)   # neighbours that do NOT hide a face in v5.3


def BLK4(tex):
    """v5.3 block material: crisp 16x16 pixel texture (Closest), alpha cut-out where the texture has alpha, matte."""
    name = "b4_" + tex
    if name in MATS: return MATS[name]
    import core as _c
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _c._img(_c.A + "blk4" + os.sep + tex + ".png")
    t.interpolation = "Closest"; l.new(t.outputs["Color"], b.inputs["Base Color"])
    if tex in ("glass", "door_hi", "water") or tex in SPRITES:
        if tex == "glass":
            b.inputs["Alpha"].default_value = 1.0
            mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.18
            l.new(t.outputs["Alpha"], mx.inputs[0]); l.new(mx.outputs[0], b.inputs["Alpha"])
        else: l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if tex in EMIT:
        l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = EMIT[tex]
    b.inputs["Roughness"].default_value = 0.88 if tex not in ("water", "glass") else 0.15
    try: b.inputs["Specular IOR Level"].default_value = 0.12 if tex not in ("water", "glass") else 0.5
    except Exception: pass
    MATS[name] = m; return m


SPRITES = {"poppy", "dandelion", "cornflower", "oxeye", "tallgrass", "cobweb", "vine", "crystal_shard", "crystal_cyan_shard"}


class Sprites:
    """crossed-plane pixel sprites (flowers, tall grass) - Minecraft style, one merged mesh with UVs"""
    def __init__(self): self.v, self.f, self.uv, self.fm, self.mats = [], [], [], [], []
    def add(self, x, y, z, tex, s=1.0, rot=0.785):
        m = BLK4(tex)
        if m not in self.mats: self.mats.append(m)
        mi = self.mats.index(m); h = s * 0.5
        for a in (rot, rot + math.pi / 2):
            dx, dy = math.cos(a) * h, math.sin(a) * h; i = len(self.v)
            self.v += [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + s), (x - dx, y - dy, z + s)]
            self.f.append((i, i + 1, i + 2, i + 3)); self.uv += [(0, 0), (1, 0), (1, 1), (0, 1)]; self.fm.append(mi)
    def build(self, name="sprites"):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = self.uv[lp.vertex_index]
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fm[i]; p.use_smooth = False
        return link(bpy.data.objects.new(name, me))


def blkmat(tex):
    if STYLE53: return BLK4(tex)
    if VTINT > 0: return BLKV("b3_" + tex, tex, TINT.get(tex, (1, 1, 1)))
    return BLK("b_" + tex, tex, TINT.get(tex, (1, 1, 1)), rough=0.9 if tex != "leaves" else 0.75)


def BLKV(name, file, tint=(1, 1, 1)):
    """v5.2 block material: crisp texture x per-block tone attribute 'btint' (flat, matte, low spec)"""
    if name in MATS: return MATS[name]
    import core as _c
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _c._img(_c.BA + file + ".png"); t.interpolation = "Closest"
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "btint"; at.attribute_type = "GEOMETRY"
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    l.new(t.outputs["Color"], mx.inputs[6]); l.new(at.outputs["Color"], mx.inputs[7]); src = mx.outputs[2]
    if tuple(tint) != (1, 1, 1):
        m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1.0
        l.new(src, m2.inputs[6]); m2.inputs[7].default_value = (*tint, 1); src = m2.outputs[2]
    l.new(src, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = ROUGH52 or 0.9
    try: b.inputs["Specular IOR Level"].default_value = 0.1
    except Exception: pass
    MATS[name] = m; return m


class Vox:
    def __init__(self): self.b = {}
    def set(self, x, y, z, t): self.b[(int(x), int(y), int(z))] = t
    def get(self, x, y, z): return self.b.get((x, y, z))
    def fill(self, x0, x1, y0, y1, z0, z1, t):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): self.set(x, y, z, t)
    def clear(self, x, y, z): self.b.pop((x, y, z), None)

    def build(self, name="world"):
        verts, faces, uvs, fm = [], [], [], []; mats = []
        def mi(tex):
            m = blkmat(tex) if (tex != "water" or STYLE53) else WATER()
            if m not in mats: mats.append(m)
            return mats.index(m)
        tints = []
        def quad(ps, tex):
            i = len(verts); verts.extend(ps); faces.append((i, i + 1, i + 2, i + 3))
            uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)]); fm.append(mi(tex))
            if VTINT > 0:
                bx, by, bz = cur
                hsh = ((bx * 73856093) ^ (by * 19349663) ^ (bz * 83492791)) & 0xffff
                tints.append(1.0 - VTINT if (hsh % 3 == 0) else 1.0)
        def solid(t): return t is not None and t not in PARTIAL and t != "water" and not (STYLE53 and t in SEETHRU)
        for (x, y, z), t in self.b.items():
            cur = (x, y, z)
            if t == "water":
                if self.get(x, y, z + 1) != "water":
                    h = z + 0.875; quad([(x, y, h), (x + 1, y, h), (x + 1, y + 1, h), (x, y + 1, h)], "water")
                continue
            top, side, bot, hgt = BT[t]; z1 = z + hgt
            if not solid(self.get(x, y, z + 1)) or hgt < 1:
                quad([(x, y, z1), (x + 1, y, z1), (x + 1, y + 1, z1), (x, y + 1, z1)], top)
            if not solid(self.get(x, y, z - 1)) and z >= 0:
                quad([(x, y + 1, z), (x + 1, y + 1, z), (x + 1, y, z), (x, y, z)], bot)
            for (dx, dy, ps) in ((0, -1, [(x, y, z), (x + 1, y, z), (x + 1, y, z1), (x, y, z1)]),
                                 (1, 0, [(x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z1), (x + 1, y, z1)]),
                                 (0, 1, [(x + 1, y + 1, z), (x, y + 1, z), (x, y + 1, z1), (x + 1, y + 1, z1)]),
                                 (-1, 0, [(x, y + 1, z), (x, y, z), (x, y, z1), (x, y + 1, z1)])):
                nb = self.get(x + dx, y + dy, z)
                if solid(nb): continue
                if nb is None and z < -1 and not getattr(self, 'allsides', False): continue
                if nb == "path" and hgt == 1 and z < -1: continue
                quad(ps, "dirt" if (t == "grass" and nb == "water") else side)
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = uvs[lp.vertex_index]
        for m in mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = fm[i]
        if VTINT > 0:
            ca = me.color_attributes.new("btint", "FLOAT_COLOR", "CORNER")
            for i, p in enumerate(me.polygons):
                k = tints[i]
                for li in p.loop_indices: ca.data[li].color = (k, k, k, 1.0)
        ob = link(bpy.data.objects.new(name, me))
        return ob


# ------------------------------------------------------------------ builders
def ground(vx, x0, x1, y0, y1, t="grass"):
    vx.fill(x0, x1, y0, y1, -1, -1, t)


def pond(vx, cells, bed="sand"):
    """cells: iterable of (x,y) -> one block deep water, sand bed; surface at z=-0.125"""
    for (x, y) in cells:
        vx.set(x, y, -1, "water"); vx.set(x, y, -2, bed)
    for (x, y) in cells:   # dirt walls under neighbours so the pond side shows soil
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if vx.get(x + dx, y + dy, -1) not in (None, "water"): vx.set(x + dx, y + dy, -2, "dirt")


def path_line(vx, p0, p1, width=2.0):
    p0 = V(p0); p1 = V(p1); d = p1 - p0; L = d.length; u = d / L; n = V((-u.y, u.x))
    cells = set()
    steps = int(L * 4) + 1
    for i in range(steps + 1):
        c = p0 + u * (L * i / steps)
        for w in (-width / 2 + 0.25, 0, width / 2 - 0.25):
            q = c + n * w; cells.add((math.floor(q.x), math.floor(q.y)))
    for (x, y) in cells:
        if vx.get(x, y, -1) == "grass": vx.set(x, y, -1, "path")
    return cells


def oak(vx, x, y, h=5, seed=0, z0=0):
    r = random.Random(seed)
    for z in range(z0, z0 + h): vx.set(x, y, z, "log")
    top = z0 + h
    for dz, rad in ((-2, 2), (-1, 2), (0, 1), (1, 1)):
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if rad == 2 and abs(dx) == 2 and abs(dy) == 2 and r.random() < 0.7: continue
                if dz == 1 and abs(dx) == 1 and abs(dy) == 1: continue
                if (dx, dy) == (0, 0) and dz < 0: continue
                vx.set(x + dx, y + dy, top + dz, "leaves")


def hills(vx, x0, x1, y0, y1, seed=1, base_y=20, hmax=7):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            ramp = max(0.0, min(1.0, (y - base_y) / 14.0))
            hn = (math.sin(x * 0.13 + ph[0]) + 0.6 * math.sin(x * 0.29 + y * 0.11 + ph[1]) + 0.5 * math.sin(y * 0.21 + ph[2])) / 2.1
            h = int(round(ramp * (hmax * (0.55 + 0.45 * hn))))
            for z in range(0, h): vx.set(x, y, z, "grass" if z == h - 1 else "dirt")


class Decor:
    """small geometric details merged into one mesh: flowers, grass tufts, lily pads, pebbles"""
    def __init__(self): self.v, self.f, self.fm, self.mats = [], [], [], []
    def _m(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def box(self, c, s, m, rz=0.0):
        cx, cy, cz = c; sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2; ca, sa = math.cos(rz), math.sin(rz)
        i = len(self.v)
        for (dx, dy, dz) in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
            self.v.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, cz + dz))
        mi = self._m(m)
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.f.append(tuple(i + k for k in q)); self.fm.append(mi)
    def flower(self, x, y, col, r=None, z=0.0):
        r = r or random.Random(int(x * 1000 + y * 7)); rz = r.uniform(0, 3.14); h = r.uniform(0.32, 0.46)
        stem = FLAT("stem", (70, 150, 50)); pet = FLAT("petal_%d_%d_%d" % col, col, 0.55); mid = FLAT("fmid", (250, 210, 60), 0.5)
        self.box((x, y, z + h / 2), (0.05, 0.05, h), stem, rz)
        self.box((x + 0.07 * math.cos(rz + 1), y + 0.07 * math.sin(rz + 1), z + h * 0.45), (0.11, 0.04, 0.05), FLAT("leaf", (80, 165, 55)), rz + 1)
        for k in range(4):
            a = rz + k * math.pi / 2
            self.box((x + 0.065 * math.cos(a), y + 0.065 * math.sin(a), z + h + 0.02), (0.08, 0.08, 0.06), pet, rz)
        self.box((x, y, z + h + 0.035), (0.07, 0.07, 0.07), mid, rz)
    def tuft(self, x, y, r=None, z=0.0):
        r = r or random.Random(int(x * 997 + y * 13)); g = FLAT("tuft", (92, 168, 62), 0.7)
        for k in range(3):
            a = r.uniform(0, 6.28); h = r.uniform(0.16, 0.3)
            self.box((x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), z + h / 2), (0.04, 0.04, h), g, a)
    def lily(self, x, y, z=-0.12):
        self.box((x, y, z + 0.01), (0.55, 0.55, 0.02), FLAT("lily", (60, 140, 50), 0.6), random.Random(int(x * 31 + y)).uniform(0, 1.5))
    def build(self, name="decor"):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fm[i]
        return link(bpy.data.objects.new(name, me))


def clouds(n=14, seed=4, z=34, area=(-70, 70, 30, 140)):
    r = random.Random(seed); d = Decor(); m = FLAT("cloud", (255, 255, 255), 0.95, 0.1)
    for _ in range(n):
        x = r.uniform(area[0], area[1]); y = r.uniform(area[2], area[3])
        for k in range(r.randint(2, 4)):
            d.box((x + r.uniform(-6, 6), y + r.uniform(-3, 3), z + r.uniform(-1, 1)), (r.choice([8, 10, 12, 14]), r.choice([4, 6, 8]), 2.0), m)
    ob = d.build("clouds")
    ob.visible_shadow = False
    return ob


def house(vx, x0, y0, w=5, d=4, h=3, door_x=None, z0=0):
    """v5.2 cosy wooden house: cobble foundation, plank walls, log corners, glass windows, 2-high door on the
    FRONT (-y) face, stepped red roof (ridge along y, gable faces the camera)."""
    x1, y1 = x0 + w - 1, y0 + d - 1
    door_x = x0 + w // 2 if door_x is None else door_x
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            if not edge: continue
            vx.set(x, y, z0, "cobble")
            for z in range(z0 + 1, z0 + h + 1):
                corner = x in (x0, x1) and y in (y0, y1)
                vx.set(x, y, z, "log" if corner else "planks")
    vx.set(door_x, y0, z0, "cobble"); vx.set(door_x, y0, z0 + 1, "door"); vx.set(door_x, y0, z0 + 2, "door")
    for x in range(x0 + 1, x1):
        if abs(x - door_x) >= 1 and x not in (x0, x1) and abs(x - door_x) != 0:
            if abs(x - door_x) == 1 and w <= 5: continue
            vx.set(x, y0, z0 + 2, "glass")
    for y in range(y0 + 1, y1):
        if (y - y0) % 2 == 1: vx.set(x0, y, z0 + 2, "glass"); vx.set(x1, y, z0 + 2, "glass")
    k = 0; zt = z0 + h + 1
    while True:
        xa, xb = x0 - 1 + k, x1 + 1 - k
        if xa > xb: break
        for x in range(xa, xb + 1):
            for y in range(y0 - 1, y1 + 2): vx.set(x, y, zt + k, "roof")
        k += 1


def house53(vx, x0, y0, w=7, d=5, h=3, door_x=None, z0=0):
    """v5.3 classic village house: cobblestone base + corner pillars, oak plank walls, oak log beams on top,
    2-high oak door on the FRONT (-y) face, glass panes, stepped spruce roof (ridge along y)."""
    x1, y1 = x0 + w - 1, y0 + d - 1
    door_x = x0 + w // 2 if door_x is None else door_x
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if not (x in (x0, x1) or y in (y0, y1)): vx.set(x, y, z0, "planks"); continue
            corner = x in (x0, x1) and y in (y0, y1)
            vx.set(x, y, z0, "cobble")
            for z in range(z0 + 1, z0 + h + 1):
                vx.set(x, y, z, "cobble" if corner else ("log_y" if z == z0 + h else "planks"))
    vx.set(door_x, y0, z0 + 1, "door_lo"); vx.set(door_x, y0, z0 + 2, "door_hi")
    for x in range(x0 + 1, x1):
        if abs(x - door_x) >= 2: vx.set(x, y0, z0 + 2, "glass")
    for y in range(y0 + 1, y1):
        if (y - y0) % 2 == 0: vx.set(x0, y, z0 + 2, "glass"); vx.set(x1, y, z0 + 2, "glass")
    k = 0; zt = z0 + h + 1
    while True:
        xa, xb = x0 - 1 + k, x1 + 1 - k
        if xa > xb: break
        for x in range(xa, xb + 1):
            for y in range(y0 - 1, y1 + 2):
                if x in (xa, xb) or xb - xa <= 1:
                    vx.set(x, y, zt + k, "spruce")
        # gable wall under each roof step (planks), so the roof is closed
        for x in range(xa + 1, xb):
            for y in (y0, y1): vx.set(x, y, zt + k, "planks")
        k += 1
