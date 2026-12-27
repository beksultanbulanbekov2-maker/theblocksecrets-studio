"""DOOMSDAY episode engine (Blender 5.x). Characters with rigs, sets, effects, camera, render."""
import bpy, mathutils, math, random, os, sys, json, mathutils
from math import radians as R
V = mathutils.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets") + os.sep
FPS = 24

# ============================================================ basics
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.fps = FPS
    MATS.clear(); return s

def S(): return bpy.context.scene
MATS = {}
def c8(c): return tuple((v / 255.0) ** 2.2 for v in c)

def M(name, rgb, var=0.15, scale=8, rough=0.55, metal=0.0, emit=0.0):
    """pixel-noise material (cached); set/prop names are remapped to voxel block textures"""
    if name in MATS: return MATS[name]
    mb = _M_block(name)
    if mb is not None: return mb
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    a = c8(rgb)
    tc = n.new("ShaderNodeTexCoord"); mul = n.new("ShaderNodeVectorMath"); mul.operation = "SCALE"; mul.inputs[3].default_value = scale
    sn = n.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (1, 1, 1)
    wn = n.new("ShaderNodeTexWhiteNoise"); cr = n.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*[v * (1 - var) for v in a], 1); cr.color_ramp.elements[1].color = (*[min(1, v * (1 + var)) for v in a], 1)
    l.new(tc.outputs["Object"], mul.inputs[0]); l.new(mul.outputs[0], sn.inputs[0]); l.new(sn.outputs[0], wn.inputs[0])
    l.new(wn.outputs["Value"], cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    if emit:
        l.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m

def E(name, rgb, strength):
    """emission material (cached); returns material, strength socket at m['sock']"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n): n.remove(x)
    e = n.new("ShaderNodeEmission"); e.name = "EM"; e.inputs[0].default_value = (*c8(rgb), 1); e.inputs[1].default_value = strength
    o = n.new("ShaderNodeOutputMaterial"); l.new(e.outputs[0], o.inputs[0])
    MATS[name] = m; return m

def key_emit(mat, frame, value):
    s = mat.node_tree.nodes["EM"].inputs[1]; s.default_value = value; s.keyframe_insert("default_value", frame=frame)

def IMG(name, file, emit_file=None, emit=0.0, alpha=False):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(A + file); t.interpolation = "Closest"
    l.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.5
    if alpha: l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit_file:
        t2 = n.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(A + emit_file); t2.interpolation = "Closest"
        l.new(t2.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m; return m

def emp(name="e", loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); S().collection.objects.link(o)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if parent: o.parent = parent
    return o

_CUBE = None
def box(size, loc, mat, rot=(0, 0, 0), parent=None, bevel=True, name="b"):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = [v / 2 for v in size]
    vs = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); S().collection.objects.link(o)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if bevel and min(size) > 0.05:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = min(size) * 0.06; bv.segments = 1
    me.materials.append(mat)
    if parent: o.parent = parent
    return o

def plane(w, h, loc, mat, parent=None, rot=(90, 0, 0), name="p"):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c
    o = bpy.data.objects.new(name, me); S().collection.objects.link(o)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; me.materials.append(mat)
    if parent: o.parent = parent
    return o

def spike(base, length, w, mat, parent, rot):
    e = emp("sp", base, rot, parent)
    for i in range(4):
        s = w * (1 - i / 4); box((s, s, length / 4 * 1.05), (0, 0, length / 4 * (i + 0.5)), mat, parent=e, bevel=False)
    return e

def kf(o, path, frame, value=None, index=-1):
    if value is not None: setattr(o, path, value)
    o.keyframe_insert(path, frame=frame, index=index)

def vis(o, frame, on):
    """hide/show object (and children) from frame on"""
    if hasattr(o, "root"): o = o.root
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = not on; ob.keyframe_insert("hide_render", frame=frame)
        ob.hide_viewport = not on; ob.keyframe_insert("hide_viewport", frame=frame)

def ease(t): return t * t * (3 - 2 * t)

# ============================================================ characters
PAL = {
    "vinn": dict(suit=(215, 30, 35), arm=(215, 30, 35), leg=(215, 30, 35), boot=(255, 200, 60), glove=(255, 200, 60), belt=(255, 200, 60), trim=(255, 200, 60)),
    "oldvinn": dict(suit=(150, 30, 32), arm=(150, 30, 32), leg=(120, 28, 30), boot=(190, 160, 80), glove=(190, 160, 80), belt=(190, 160, 80), trim=(190, 160, 80)),
    "blaze": dict(suit=(255, 178, 25), arm=(55, 48, 50), leg=(55, 48, 50), boot=(255, 178, 25), glove=(255, 215, 90), belt=(55, 48, 50)),
    "frost": dict(suit=(232, 246, 255), arm=(30, 52, 95), leg=(30, 52, 95), boot=(120, 220, 255), glove=(120, 220, 255), belt=(30, 52, 95)),
    "zephyr": dict(suit=(150, 85, 215), arm=(195, 195, 210), leg=(195, 195, 210), boot=(150, 85, 215), glove=(85, 40, 140), belt=(195, 195, 210)),
    "grim": dict(suit=(12, 14, 13), arm=(12, 14, 13), leg=(12, 14, 13), boot=(18, 80, 38), glove=(18, 80, 38), belt=(18, 80, 38)),
    "man": dict(suit=(55, 55, 64), arm=(55, 55, 64), leg=(40, 40, 46), boot=(20, 20, 20), glove=(196, 160, 128), belt=(20, 20, 20)),
    "kid": dict(suit=(60, 150, 230), arm=(235, 190, 150), leg=(70, 70, 90), boot=(240, 240, 240), glove=(235, 190, 150), belt=(70, 70, 90)),
}
CIT_CLOTHES = [((200, 80, 60), (60, 60, 80)), ((80, 160, 90), (90, 70, 50)), ((230, 200, 80), (50, 60, 110)), ((150, 90, 170), (40, 40, 40))]
SKINS = {"grim": (196, 160, 128), "man": (196, 160, 128), "blaze": (226, 170, 128), "frost": (205, 165, 125), "zephyr": (150, 105, 75), "kid": (235, 190, 150),
         "cit0": (225, 180, 140), "cit1": (170, 120, 85), "cit2": (120, 80, 55), "cit3": (240, 200, 170)}

class Char:
    """Rig: root -> hip(z1.6) -> legL/legR, chest -> armL/armR, head. Faces -Y."""
    def __init__(self, kind, loc=(0, 0, 0), rotz=0, scale=1.0, cit=0):
        self.kind = kind; k = kind
        self.root = emp(k + "_root", loc, (0, 0, rotz)); self.root.scale = (scale,) * 3
        self.hip = emp(k + "_hip", (0, 0, 1.6), parent=self.root)
        self.chest = emp(k + "_chest", (0, 0, 0), parent=self.hip)
        self.head = emp(k + "_head", (0, 0, 1.72), parent=self.chest)
        self.arm = {s: emp(k + "_arm", (0.81 * s, 0, 1.6), parent=self.chest) for s in (-1, 1)}
        self.leg = {s: emp(k + "_leg", (0.32 * s, 0, 0), parent=self.hip) for s in (-1, 1)}
        self.mouth = None; self.lids = []; self.cape = None; self.mask = None; self.orb = None
        if k.startswith("cit"):
            top, bot = CIT_CLOTHES[cit % 4]
            pal = dict(suit=top, arm=top, leg=bot, boot=(40, 35, 30), glove=SKINS[k], belt=bot)
        else:
            pal = PAL[k]
        self.p = {n: M(f"{k}_{n}", c, 0.15, 10, 0.5, 0.3 if k in ("grim", "vinn", "oldvinn") and n == "trim" else 0.0) for n, c in pal.items()}
        self._body(); getattr(self, "_" + k if not k.startswith("cit") else "_cit")()

    # ---- generic body
    def _body(self):
        p = self.p
        for s in (-1, 1):
            box((0.5, 0.5, 1.6), (0, 0, -0.8), p["leg"], parent=self.leg[s])
            box((0.56, 0.56, 0.38), (0, 0, -1.41), p["boot"], parent=self.leg[s])
            box((0.42, 0.42, 1.3), (0, 0, -0.55), p["arm"], parent=self.arm[s])
            box((0.46, 0.46, 0.36), (0, 0, -1.08), p["glove"], parent=self.arm[s])
        box((1.2, 0.62, 1.7), (0, 0, 0.85), p["suit"], parent=self.chest)
        box((1.26, 0.68, 0.16), (0, 0, 0.12), p["belt"], parent=self.chest)

    def _face(self, tex, skin_mat, emit=0.0, hair=None, mouth=True, lids=True):
        h = self.head
        box((0.9, 0.9, 0.9), (0, 0, 0.45), skin_mat, parent=h)
        plane(0.9, 0.9, (0, -0.452, 0.45), IMG("face_" + tex, f"face_{tex}.png", f"facee_{tex}.png", emit), parent=h)
        if hair:
            box((0.96, 0.96, 0.22), (0, 0.02, 0.84), hair, parent=h); box((0.96, 0.3, 0.8), (0, 0.34, 0.45), hair, parent=h)
        if mouth:
            self.mouth = box((0.34, 0.03, 0.12), (0, -0.462, 0.2), E("mouthdark", (40, 10, 10), 0.0) if False else M("mouthdark", (45, 12, 14), 0.1), parent=h, bevel=False)
            self.mouth.scale = (1, 1, 0.01)
        if lids:
            for x in (-0.17, 0.17):
                l = box((0.24, 0.02, 0.12), (x, -0.458, 0.39), skin_mat, parent=h, bevel=False); l.scale = (1, 1, 0.01); self.lids.append(l)

    def _vinn(self, old=False):
        p = self.p; G = p["trim"]
        k = "oldvinn" if old else "vinn"
        self._face(k, p["suit"], emit=2.0, mouth=False, lids=False)
        for s in (-1, 1):
            box((0.04, 0.92, 0.3), (0.455 * s, 0, 0.5), G, parent=self.head)
            box((0.04, 0.14, 1.2), (0.25 * s, 0, -0.65), G, parent=self.leg[s])
            box((0.5, 0.5, 0.14), (0, 0, 0.05), G, parent=self.arm[s])
            box((0.04, 0.16, 1.62), (0.6 * s, 0, 0.88), G, parent=self.chest)
        box((0.92, 0.04, 0.3), (0, 0.455, 0.5), G, parent=self.head)
        box((0.26, 0.08, 0.2), (0, -0.36, 0.12), M(k + "_dred", (140, 15, 20)), parent=self.chest)
        for y in (-0.33, 0.33):          # leaf emblem front + back
            e = emp("leaf", (0, y, 1.15), parent=self.chest)
            for (w, z) in ((0.12, 0.3), (0.26, 0.2), (0.36, 0.08), (0.38, -0.04), (0.3, -0.16), (0.16, -0.26)):
                box((w, 0.06, 0.13), (0, 0, z), G, parent=e, bevel=False)
            box((0.05, 0.07, 0.6), (0, 0, -0.02), M(k + "_dred", (140, 15, 20)), parent=e, bevel=False)
        if old:
            self.cape = cape(self.chest, M("oldcape", (110, 25, 25), 0.2, 6, 0.8), M("oldcapein", (60, 40, 20), 0.2, 6, 0.8), 3.3, 2.0, torn=True)
            for (x, z) in ((0.2, 0.7), (-0.1, 0.4)): box((0.3, 0.03, 0.04), (x, -0.475, z), M("crackdark", (60, 10, 10)), rot=(0, 35, 0), parent=self.head, bevel=False)

    def _oldvinn(self): self._vinn(old=True)

    def _grim(self):
        p = self.p; BL = p["suit"]; GR = M("grim_green", (40, 140, 70), 0.3, 10, 0.4, 0.45); DG = p["boot"]
        GL = E("grimglow", (90, 255, 130), 7); GL2 = E("grimglow2", (60, 230, 100), 4)
        self._face("grim", M("skin_grim", SKINS["grim"], 0.08, 12, 0.6), hair=M("grimhair", (28, 22, 20), 0.3, 14, 0.7), mouth=False)
        h = self.head
        self.mask = plane(0.94, 0.86, (0, -0.48, 0.47), IMG("grimmask", "mask_grim.png", "maske_grim.png", 6, alpha=True), parent=h)
        self.mask_parts = [self.mask]
        for s in (-1, 1): self.mask_parts.append(box((0.04, 0.9, 0.1), (0.475 * s, -0.02, 0.6), BL, parent=h))
        self.mask_parts.append(box((0.96, 0.04, 0.1), (0, 0.475, 0.6), BL, parent=h))
        crown = emp("crown", (0, 0, 0), parent=h); self.crown = crown
        box((1.0, 1.0, 0.1), (0, 0, 0.96), BL, parent=crown)
        for k, x in enumerate((-0.36, -0.12, 0.12, 0.36)): spike((x, -0.42, 1.0), 0.2 + 0.07 * (k in (1, 2)), 0.08, BL, crown, (0, 0, 0))
        box((0.1, 0.04, 0.1), (0, -0.5, 1.05), GL, rot=(0, 45, 0), parent=crown)
        for s in (-1, 1):
            e = emp("horn", (0.45 * s, 0, 0.95), parent=crown)
            for i in range(6): w = 0.16 * (1 - i / 7); box((w, w, 0.18), (s * (0.05 * i + 0.012 * i * i), 0, 0.1 + i * 0.14), BL, rot=(0, (25 + 9 * i) * s, 0), parent=e, bevel=False)
        c = self.chest
        for (w, z) in ((1.0, 1.35), (0.9, 0.92), (0.8, 0.55)): box((w, 0.12, 0.34), (0, -0.33, z), GR, parent=c)
        self.core = box((0.3, 0.08, 0.3), (0, -0.42, 1.15), GL, rot=(0, 45, 0), parent=c)
        self.armor = []
        for s in (-1, 1):
            a = emp("paul", (0.85 * s, 0, 1.7), parent=c); self.armor.append(a)
            box((0.72, 0.78, 0.36), (0, 0, 0), GR, parent=a); box((0.62, 0.7, 0.2), (0, 0, 0.25), DG, parent=a)
            for j, dy in enumerate((-0.2, 0.05, 0.28)): spike((0.12 * s, dy, 0.35), 0.45 - 0.1 * j, 0.12, BL, a, (0, 25 * s, 0))
            box((0.58, 0.2, 0.7), (0, -0.22, -1.0), GR, parent=self.leg[s]); box((0.4, 0.2, 0.3), (0, -0.28, -0.6), GR, parent=self.leg[s])
            for kk in range(3): spike(((kk - 1) * 0.13, -0.1, -1.28), 0.24, 0.07, BL, self.arm[s], (180, 0, 0))
        self.cape = cape(c, M("grimcape", (14, 70, 30), 0.3, 6, 0.8), M("grimcapein", (6, 6, 8), 0.3, 6, 0.8), 3.9, 2.4)
        box((1.5, 0.3, 0.45), (0, 0.32, 1.9), DG, rot=(-10, 0, 0), parent=c)

    def _man(self):
        self._face("grim", M("skin_grim", SKINS["grim"], 0.08, 12, 0.6), hair=M("grimhair", (28, 22, 20), 0.3, 14, 0.7))
        box((1.26, 0.7, 0.5), (0, 0, 1.55), M("coatcollar", (20, 20, 24)), parent=self.chest)

    def _blaze(self):
        self._face("blaze", M("skin_blaze", SKINS["blaze"], 0.08, 12, 0.6), hair=M("blazehair", (255, 140, 20), 0.2, 12, 0.6))
        box((0.46, 0.64, 1.6), (0, 0, 0.88), M("blazeshirt", (170, 45, 20)), parent=self.chest)
        box((0.26, 0.08, 0.26), (0, -0.33, 1.2), E("fire2", (255, 220, 90), 8), rot=(0, 45, 0), parent=self.chest)
        rnd = random.Random(2)
        for i in range(12):
            x = rnd.uniform(-0.4, 0.4); y = rnd.uniform(-0.35, 0.4); h = rnd.uniform(0.12, 0.36)
            box((0.14, 0.14, h), (x, y, 0.96 + h / 2), E("fire", (255, 150, 30), 6) if i % 2 else E("fire2", (255, 220, 90), 8), parent=self.head, bevel=False)
        for s in (-1, 1): box((0.5, 0.5, 0.14), (0, 0, 0.05), self.p["suit"], parent=self.arm[s])

    def _frost(self):
        W = self.p["suit"]
        self._face("frost", M("skin_frost", SKINS["frost"], 0.08, 12, 0.6))
        box((1.04, 1.0, 0.2), (0, 0.03, 0.96), W, parent=self.head); box((1.04, 0.3, 1.0), (0, 0.38, 0.45), W, parent=self.head)
        for s in (-1, 1): box((0.12, 1.0, 1.0), (0.52 * s, 0.03, 0.45), W, parent=self.head)
        box((0.06, 0.66, 1.6), (0, 0, 0.88), M("frostzip", (120, 220, 255)), parent=self.chest)
        ICE = E("ice", (150, 235, 255), 3)
        for s in (-1, 1):
            for i in range(3): spike((0.85 * s, (i - 1) * 0.18, 1.75), 0.28, 0.08, ICE, self.chest, (0, 25 * s, 0))

    def _zephyr(self):
        self._face("zephyr", M("skin_zephyr", SKINS["zephyr"], 0.08, 12, 0.6), hair=M("zephair", (30, 25, 40), 0.3, 12, 0.7))
        box((0.96, 0.08, 0.22), (0, -0.47, 0.55), self.p["arm"], parent=self.head)
        for s in (-1, 1): box((0.26, 0.06, 0.18), (0.2 * s, -0.5, 0.55), E("goggle", (230, 200, 255), 2), parent=self.head)
        self.cape = cape(self.chest, M("zcape", (85, 40, 140), 0.2, 6, 0.7), M("zcapein", (150, 85, 215), 0.2, 6, 0.7), 3.4, 1.9)

    def _kid(self):
        self._face("kid", M("skin_kid", SKINS["kid"], 0.08, 12, 0.6), hair=M("kidhair", (120, 80, 40), 0.3, 12, 0.7))
        box((0.98, 0.98, 0.18), (0, 0, 0.92), M("kidcap", (230, 60, 60)), parent=self.head)
        box((0.6, 0.4, 0.06), (0, -0.62, 0.86), M("kidcap", (230, 60, 60)), parent=self.head)

    def _cit(self):
        k = self.kind
        self._face(k, M("skin_" + k, SKINS[k], 0.08, 12, 0.6), hair=M("hair" + k, [(60, 40, 25), (20, 15, 10), (15, 12, 10), (200, 160, 80)][int(k[-1])], 0.3, 12, 0.7))

    # ---- helpers
    def hand(self, s=1, frame=None):
        if frame is not None: S().frame_set(frame)
        bpy.context.view_layer.update()
        return self.arm[s].matrix_world @ V((0, 0, -1.3))

    def headpos(self, frame=None):
        if frame is not None: S().frame_set(frame)
        bpy.context.view_layer.update()
        return self.head.matrix_world @ V((0, 0, 0.5))

def cape(parent, mo, mi, length, width, top=1.95, torn=False):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(R(90), 0, 0))
    c = bpy.context.object; c.scale = (width, length, 1)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=14); bpy.ops.object.mode_set(mode="OBJECT")
    for v in c.data.vertices:
        x, z = v.co.x, v.co.z; t = (length / 2 - z) / length
        v.co.y += 0.18 * math.sin(x * 5.0) * t + 0.3 * t * t; v.co.x *= 1 + 0.25 * t; v.co.z -= length / 2
        if (torn or True) and t > 0.9 and (int((x + 3) * 6) % 3 == 0): v.co.z += 0.15
    so = c.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.04; so.material_offset = 1
    c.data.materials.append(mo); c.data.materials.append(mi)
    piv = emp("capepiv", (0, 0.4, top), parent=parent); c.parent = piv; c.location = (0, 0, 0)
    return piv

# ============================================================ animation
JOINTS = ("armL", "armR", "legL", "legR", "head", "chest", "hip")
def _j(ch, n):
    return {"armL": ch.arm[-1], "armR": ch.arm[1], "legL": ch.leg[-1], "legR": ch.leg[1], "head": ch.head, "chest": ch.chest, "hip": ch.hip}[n]

def pose(ch, f, **kw):
    """pose(ch, frame, armR=(x,y,z), ..., z=hip height offset). Unlisted joints keep their current key."""
    for n, v in kw.items():
        if n == "z":
            ch.hip.location.z = 1.6 + v; ch.hip.keyframe_insert("location", frame=f, index=2); continue
        o = _j(ch, n); o.rotation_euler = [R(a) for a in v]; o.keyframe_insert("rotation_euler", frame=f)

REST = dict(armL=(0, 0, 0), armR=(0, 0, 0), legL=(0, 0, 0), legR=(0, 0, 0), head=(0, 0, 0), chest=(0, 0, 0), hip=(0, 0, 0), z=0)
def rest(ch, f, **over):
    d = dict(REST); d.update(over); pose(ch, f, **d)

def place(ch, f, loc=None, rotz=None):
    if loc is not None: ch.root.location = loc; ch.root.keyframe_insert("location", frame=f)
    if rotz is not None: ch.root.rotation_euler.z = R(rotz); ch.root.keyframe_insert("rotation_euler", frame=f, index=2)

def face_to(p_from, p_to):
    d = V(p_to) - V(p_from); return math.degrees(math.atan2(d.x, -d.y))

def locomote(ch, f0, f1, pts, run=False, face=True):
    """walk/run along polyline pts (list of xyz). fast cycles: walk 14f, run 10f."""
    cyc = 10 if run else 14
    amp_l, amp_a = (62, 75) if run else (42, 44)
    seg = [(V(pts[i]), V(pts[i + 1])) for i in range(len(pts) - 1)]
    L = sum((b - a).length for a, b in seg) or 1
    n = f1 - f0
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / n; dist = t * L; acc = 0
        for a, b in seg:
            sl = (b - a).length
            if acc + sl >= dist - 1e-6:
                u = (dist - acc) / sl if sl else 0; pos = a + (b - a) * u; dirv = b - a; break
            acc += sl
        ch.root.location = pos; ch.root.keyframe_insert("location", frame=f)
        if face and dirv.length > 0.01:
            ch.root.rotation_euler.z = math.atan2(dirv.x, -dirv.y); ch.root.keyframe_insert("rotation_euler", frame=f, index=2)
        ph = (f - f0) / cyc * 2 * math.pi; sw = math.sin(ph)
        lean = -18 if run else -5
        pose(ch, f, legL=(amp_l * sw, 0, 0), legR=(-amp_l * sw, 0, 0), armL=(-amp_a * sw, 0, 4), armR=(amp_a * sw, 0, -4),
             chest=(lean, 0, 8 * sw), head=(0, 0, -4 * sw), z=abs(math.cos(ph)) * (0.32 if run else 0.14) - (0.2 if run else 0.06))

def idle(ch, f0, f1, seed=0):
    rnd = random.Random(seed + hash(ch.kind) % 100)
    for f in range(f0, f1 + 1, 24):
        b = math.sin((f - f0) / 48 * 2 * math.pi)
        ch.chest.rotation_euler.x = R(-3.0 * b); ch.chest.keyframe_insert("rotation_euler", frame=f, index=0)
    blink(ch, [f for f in range(f0 + rnd.randint(10, 40), f1 - 6, rnd.randint(55, 90))])

def blink(ch, frames):
    for l in ch.lids:
        for f in frames:
            for df, sz in ((0, 0.01), (2, 1.0), (4, 1.0), (6, 0.01)):
                l.scale.z = sz; l.keyframe_insert("scale", frame=f + df, index=2)

def talk(ch, f0, env, nod=True):
    """env: list of 0..1 loudness values per frame starting at f0"""
    for i, v in enumerate(env):
        f = f0 + i
        if ch.mouth and i % 2 == 0:
            ch.mouth.scale.z = max(0.01, min(1.0, v * 1.4)); ch.mouth.keyframe_insert("scale", frame=f, index=2)
        if nod and i % 6 == 0:
            ch.head.rotation_euler.x = R(-6 * v + 2 * math.sin(i / 9)); ch.head.keyframe_insert("rotation_euler", frame=f, index=0)
    if ch.mouth:
        ch.mouth.scale.z = 0.01; ch.mouth.keyframe_insert("scale", frame=f0 + len(env) + 1, index=2)

def flutter(ch, f0, f1, amp=8, speed=20):
    if not ch.cape: return
    for f in range(f0, f1 + 1, 4):
        ch.cape.rotation_euler.x = R(amp + amp * 0.6 * math.sin((f - f0) / speed * 2 * math.pi)); ch.cape.keyframe_insert("rotation_euler", frame=f, index=0)

# ============================================================ effects
def segbox(p0, p1, w, mat, name="seg"):
    d = V(p1) - V(p0); o = box((1, 1, 1), (V(p0) + V(p1)) / 2, mat, bevel=False, name=name)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.scale = (w, w, max(d.length, 1e-3)); return o

def beam(f0, f1, getp0, getp1, mat, w=0.35, grow=6, step=2, jag=0.0, segs=1, seed=0):
    """stretched emissive box(es) from p0 to p1 (callables of frame). jagged if segs>1."""
    objs = [box((1, 1, 1), (0, 0, 0), mat, bevel=False, name="beam") for _ in range(segs)]
    rnd = random.Random(seed)
    for f in sorted(set(list(range(f0, f1 + 1, step)) + [f0 - 1, f1, f1 + 1])):
        a, b = V(getp0(f)), V(getp1(f))
        g = 0 if f < f0 or f > f1 else min(1.0, (f - f0 + 1) / grow)
        pts = [a + (b - a) * (i / segs) for i in range(segs + 1)]
        for i in range(1, segs):
            pts[i] += V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jag
        end = a + (b - a) * g
        for i, o in enumerate(objs):
            p0, p1 = pts[i], pts[i + 1]
            if g < (i + 1) / segs: p1 = p0 + (p1 - p0) * max(0.0, min(1.0, g * segs - i))
            d = p1 - p0; o.location = (p0 + p1) / 2
            o.rotation_mode = "QUATERNION"
            q = d.to_track_quat("Z", "Y") if d.length > 1e-4 else o.rotation_quaternion.copy()
            if "_q" in o: q.make_compatible(mathutils.Quaternion(o["_q"]))       # shortest path: no spinning between keys
            o.rotation_quaternion = q; o["_q"] = list(q)
            o.scale = (w if g > 0 else 1e-4, w if g > 0 else 1e-4, max(d.length, 1e-4))
            for pth in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(pth, frame=f)
    return objs

def burst(f, center, n, mats, speed=6.0, size=(0.1, 0.3), life=24, grav=9.0, seed=0, spread=(1, 1, 1), up=0.0):
    rnd = random.Random(seed)
    for i in range(n):
        s = rnd.uniform(*size); o = box((s, s, s), center, mats[i % len(mats)], bevel=False, name="deb")
        vel = V((rnd.uniform(-1, 1) * spread[0], rnd.uniform(-1, 1) * spread[1], rnd.uniform(-0.2, 1) * spread[2] + up)).normalized() * speed * rnd.uniform(0.5, 1.2)
        o.scale = (0.001,) * 3; kf(o, "scale", f - 1)
        o.scale = (1, 1, 1); kf(o, "scale", f)
        for k in range(0, life + 1, 3):
            t = k / FPS; o.location = V(center) + vel * t + V((0, 0, -0.5 * grav * t * t)); kf(o, "location", f + k)
            o.rotation_euler = (k * 0.2 * (i % 3 + 1), k * 0.15, 0); kf(o, "rotation_euler", f + k)
        o.scale = (0.001,) * 3; kf(o, "scale", f + life + 1)

def smoke(f0, f1, center, rgb=(40, 60, 45), n=30, radius=2.0, rise=3.0, seed=0, emit=0.0):
    rnd = random.Random(seed); mat = M(f"smoke{rgb}", rgb, 0.2, 4, 1.0, emit=emit)
    for i in range(n):
        st = rnd.randint(f0, max(f0, f1 - 30)); life = rnd.randint(30, 60); s = rnd.uniform(0.4, 1.1)
        p = V(center) + V((rnd.uniform(-radius, radius), rnd.uniform(-radius, radius), 0))
        o = box((s, s, s), p, mat, bevel=False, name="smk"); o.scale = (0.001,) * 3; kf(o, "scale", st - 1)
        o.scale = (1, 1, 1); kf(o, "scale", st + 6); kf(o, "location", st)
        o.location = p + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rise)); kf(o, "location", st + life)
        o.scale = (0.001,) * 3; kf(o, "scale", st + life)

def flash_light(f, loc, rgb, peak, decay=10, size=2.0):
    d = bpy.data.lights.new("fl", "POINT"); d.color = c8(rgb); d.shadow_soft_size = size
    o = bpy.data.objects.new("fl", d); S().collection.objects.link(o); o.location = loc
    for ff, e in ((f - 1, 0), (f, peak), (f + decay, 0)):
        d.energy = e; d.keyframe_insert("energy", frame=ff)
    return o

def ring(f, center, rgb, r1=8.0, life=14, z=0.1):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.06, location=(center[0], center[1], z))
    o = bpy.context.object; o.data.materials.append(E(f"ring{rgb}", rgb, 6))
    o.scale = (0.01,) * 3; kf(o, "scale", f - 1); o.scale = (0.3, 0.3, 1); kf(o, "scale", f)
    o.scale = (r1, r1, 3); kf(o, "scale", f + life); o.scale = (0.001,) * 3; kf(o, "scale", f + life + 1)
    return o

def vine_path(f0, pts, mat, glow, w=0.16, grow=8, seed=0, leaves=True):
    """golden vine of cubes growing along pts (list of world points) starting f0"""
    rnd = random.Random(seed); out = []
    full = []
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); n = max(1, int((b - a).length / (w * 1.1)))
        for i in range(n): full.append(a + (b - a) * (i / n))
    N = len(full)
    for i, p in enumerate(full):
        o = box((w, w, w), p, glow if i % 4 == 0 else mat, rot=(rnd.uniform(0, 40), rnd.uniform(0, 40), 0), bevel=False, name="vine")
        fi = f0 + int(grow * i / max(N, 1))
        o.scale = (0.001,) * 3; kf(o, "scale", fi - 1); o.scale = (1, 1, 1); kf(o, "scale", fi); out.append(o)
        if leaves and i % 9 == 4:
            lf = box((w * 1.6, 0.03, w * 0.9), p + V((0, 0, w)), mat, rot=(0, 35, 0), bevel=False); lf.scale = (0.001,) * 3
            kf(lf, "scale", fi); lf.scale = (1, 1, 1); kf(lf, "scale", fi + 3); out.append(lf)
    return out

def hide_after(objs, f):
    for o in objs:
        o.scale = o.scale.copy(); kf(o, "scale", f - 1); o.scale = (0.001,) * 3; kf(o, "scale", f)

# ============================================================ sets
def world_sky(kind="day", strength=1.0):
    wd = bpy.data.worlds.new("w"); S().world = wd; wd.use_nodes = True
    n = wd.node_tree.nodes; l = wd.node_tree.links; bg = n["Background"]
    g = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Incoming"], sep.inputs[0])
    mr = n.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = -1.0; l.new(sep.outputs[2], mr.inputs[0])
    cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    cols = {"day": [(0.0, (190, 220, 255)), (0.35, (100, 160, 245)), (1.0, (40, 90, 210))],
            "sunset": [(0.0, (255, 170, 90)), (0.25, (240, 110, 120)), (0.6, (110, 70, 150)), (1.0, (30, 30, 80))],
            "night": [(0.0, (30, 30, 60)), (0.4, (12, 12, 35)), (1.0, (3, 3, 12))],
            "doom": [(0.0, (120, 150, 90)), (0.3, (60, 90, 80)), (0.7, (30, 40, 70)), (1.0, (12, 14, 35))],
            "lab": [(0.0, (5, 6, 6)), (1.0, (2, 2, 3))]}[kind]
    el[0].position, el[0].color = cols[0][0], (*c8(cols[0][1]), 1); el[1].position, el[1].color = cols[1][0], (*c8(cols[1][1]), 1)
    for p, c in cols[2:]:
        e = el.new(p); e.color = (*c8(c), 1)
    mp = n.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -0.1; mp.inputs[2].default_value = 0.9
    l.new(mr.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    return wd

def sun(rot=(50, 10, -40), energy=3.5, rgb=(255, 244, 225)):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = energy; d.color = c8(rgb); d.angle = R(3)
    o = bpy.data.objects.new("sun", d); S().collection.objects.link(o); o.rotation_euler = [R(a) for a in rot]; return o

def light(typ, loc, energy, rgb, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new("l", typ); d.energy = energy; d.color = c8(rgb)
    if typ == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new("l", d); S().collection.objects.link(o); o.location = loc; o.rotation_euler = [R(a) for a in rot]; return o

BA = A + "blk" + os.sep
def _img(n, file):
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.get(file) or bpy.data.images.load(BA + file + ".png")
    t.image.name = file; t.interpolation = "Closest"; t.projection = "BOX"; t.projection_blend = 0.0; return t

def BLK(name, side, top=None, tint=(1, 1, 1), emit=0.0, mask=None, rough=0.85, tile=1.0, alpha=1.0, metal=0.0):
    """voxel block material: 16px texture per 1m block, world-aligned box mapping; top texture on up-facing faces"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    g = n.new("ShaderNodeNewGeometry"); mp = n.new("ShaderNodeVectorMath"); mp.operation = "SCALE"; mp.inputs[3].default_value = 1.0 / tile
    l.new(g.outputs["Position"], mp.inputs[0])
    ts = _img(n, side); l.new(mp.outputs[0], ts.inputs[0]); col = ts.outputs["Color"]
    if top:
        tt = _img(n, top); l.new(mp.outputs[0], tt.inputs[0])
        sp = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], sp.inputs[0])
        gt = n.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5; l.new(sp.outputs[2], gt.inputs[0])
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(gt.outputs[0], mx.inputs[0]); l.new(col, mx.inputs[6]); l.new(tt.outputs["Color"], mx.inputs[7]); col = mx.outputs[2]
    if tuple(tint) != (1, 1, 1):
        tm = n.new("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"; tm.inputs[0].default_value = 1.0
        l.new(col, tm.inputs[6]); tm.inputs[7].default_value = (*tint, 1); col = tm.outputs[2]
    l.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        l.new(col, b.inputs["Emission Color"])
        if mask:
            tm2 = _img(n, mask); l.new(mp.outputs[0], tm2.inputs[0]); mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = emit
            l.new(tm2.outputs["Color"], mm.inputs[0]); l.new(mm.outputs[0], b.inputs["Emission Strength"])
        else: b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    MATS[name] = m; return m

# old material names -> voxel blocks (so every set/prop becomes block-textured)
REMAP = {"street": ("stone", None, (0.78, 0.78, 0.8)), "sidewalk": ("smooth", None), "plazastone": ("stonebrick", "smooth"),
         "rooftop": ("smooth", None, (0.9, 0.9, 0.9)), "ledge": ("stonebrick", None), "grass": ("grass_side", "grass_top"),
         "path": ("path", None), "trunk": ("log", "log_top"), "leaves": ("leaves", None), "lamp": ("planks_dark", None),
         "roofbox": ("cobble", None), "bench": ("planks", None), "labtable": ("planks_dark", None), "shelf": ("planks_dark", None),
         "labfloor": ("smooth", None, (0.42, 0.44, 0.48)), "labwall": ("darkbrick", None), "debrock": ("cobble", None),
         "debg": ("grass_side", "grass_top"), "debb": ("dirt", None), "wallchip": ("bricks", None)}
def _M_block(name):
    if name in REMAP:
        r = REMAP[name]; return BLK(name, r[0], r[1], r[2] if len(r) > 2 else (1, 1, 1))
    if name == "icewall": return BLK(name, "ice", None, (1, 1, 1), emit=0.5, rough=0.1)
    if name.startswith("roof"): return BLK(name, "smooth", None)
    return None

BWALLS = [(200, 190, 170), (170, 120, 100), (150, 160, 175), (220, 210, 190), (120, 110, 105), (190, 150, 120)]
FACADES = ["planks", "stonebrick", "bricks", "quartz", "cobble", "sandbrick", "birch", "dark"]
def facade_mat(name, wall=None, win=None, lit=0.0, kind=None):
    if kind is None: kind = FACADES[abs(hash(str(wall))) % 6] if wall is not None else "bricks"
    nm = f"fac_{kind}_{lit}"
    return BLK(nm, f"fac_{kind}", None, emit=lit * 1.6 if lit else 0.0, mask=f"facm_{kind}" if lit else None, tile=4.0, rough=0.75)

TRIM = {"planks": "log", "birch": "log", "stonebrick": "smooth", "bricks": "stonebrick", "quartz": "smooth", "cobble": "planks_dark", "sandbrick": "sand", "dark": "stonebrick"}
ROOFT = {"planks": "planks_dark", "birch": "planks_dark", "cobble": "planks_dark", "bricks": "darkbrick"}
def snap(v, g=1.0): return round(v / g) * g

def building(loc, w, d, h, seed, lit=0.0, z0=0.0):
    rnd = random.Random(seed); kind = rnd.choice(FACADES[:7] if lit < 2 else FACADES)
    x, y = snap(loc[0], 2), snap(loc[1], 2); w = max(4, snap(w, 2)); d = max(4, snap(d, 2)); h = max(4, snap(h, 4))
    fm = facade_mat("", lit=lit, kind=kind)
    o = box((w, d, h), (x, y, z0 + h / 2), fm, bevel=False, name="bld")
    tm = BLK("trim_" + TRIM[kind], TRIM[kind], "log_top" if TRIM[kind] == "log" else None)
    for sx in (-1, 1):
        for sy in (-1, 1): box((1.04, 1.04, h), (x + sx * (w / 2 - 0.48), y + sy * (d / 2 - 0.48), z0 + h / 2), tm, bevel=False)
    if h <= 8 and kind in ROOFT:   # small house: stepped gable roof of planks
        rm = BLK("rf_" + ROOFT[kind], ROOFT[kind])
        for k in range(int(d / 2) + 1):
            box((w + 1, max(1, d + 1 - 2 * k), 1), (x, y, z0 + h + 0.5 + k), rm, bevel=False)
    else:                          # flat roof with a 1-block parapet
        box((w + 0.6, d + 0.6, 1), (x, y, z0 + h + 0.5), tm, bevel=False)
        box((w - 1.4, d - 1.4, 0.2), (x, y, z0 + h + 0.95), BLK("roofslab", "smooth"), bevel=False)
        if rnd.random() < 0.5: box((2, 2, 2), (x + snap(rnd.uniform(-w / 4, w / 4)), y + snap(rnd.uniform(-d / 4, d / 4)), z0 + h + 2), BLK("roofbox", "cobble"), bevel=False)
    return o

def ground(size=200, rgb=(95, 95, 100), z=0.0, scale=1.0, name="ground"):
    return box((size, size, 1), (0, 0, z - 0.5), M(name, rgb, 0.12, scale, 0.85), bevel=False)

def tree(loc, seed=0, s=1.0, z0=0.0):
    """voxel tree: log trunk + leaf block canopy"""
    rnd = random.Random(seed); x, y = snap(loc[0]) + 0.5, snap(loc[1]) + 0.5; th = 4 + rnd.randint(0, 2) + (1 if s > 1.1 else 0)
    lg = BLK("trunk", "log", "log_top"); lv = BLK("leaves", "leaves")
    box((1, 1, th), (x, y, z0 + th / 2), lg, bevel=False)
    box((5, 5, 2), (x, y, z0 + th - 1), lv, bevel=False)
    box((3, 3, 1), (x, y, z0 + th + 0.5), lv, bevel=False)
    box((1, 3, 1), (x, y, z0 + th + 1.5), lv, bevel=False); box((3, 1, 1), (x, y, z0 + th + 1.5), lv, bevel=False)

def flowers(x, y, z0, rnd):
    for _ in range(rnd.randint(2, 5)):
        fx, fy = snap(x + rnd.uniform(-2, 2)) + 0.5, snap(y + rnd.uniform(-2, 2)) + 0.5
        c = rnd.choice([(230, 40, 40), (245, 215, 50), (240, 240, 240), (120, 90, 220)])
        box((0.12, 0.12, 0.5), (fx, fy, z0 + 0.25), BLK("stem", "leaves"), bevel=False)
        box((0.3, 0.3, 0.3), (fx, fy, z0 + 0.6), M(f"pet{c}", c, 0.1, 16), bevel=False)

def city(center=(0, 0), radius=60, avoid=12, seed=1, lit=0.0, block=11, street_rgb=(85, 85, 92)):
    """voxel city: stone roads, raised grass lots (1 block), block buildings, keeping a clear plaza of radius `avoid`."""
    rnd = random.Random(seed); objs = []
    ground(400, street_rgb, name="street")
    for gx in range(-radius, radius + 1, block):
        for gy in range(-radius, radius + 1, block):
            x, y = center[0] + gx, center[1] + gy
            if math.hypot(gx, gy) < avoid: continue
            box((block - 3, block - 3, 1), (snap(x), snap(y), 0.5), BLK("lot", "grass_side", "grass_top"), bevel=False)
            if rnd.random() < 0.12:
                tree((x, y), rnd.randint(0, 99), 1.2, z0=1.0); flowers(x, y, 1.0, rnd); continue
            w = rnd.uniform(6, 8.5); d = rnd.uniform(6, 8.5); h = rnd.choice([8, 8, 12, 12, 16, 20, 24])
            objs.append(building((x, y), w, d, h, rnd.randint(0, 999), lit, z0=1.0))
    return objs

def plaza(center=(0, 0), r=12):
    box((2 * r, 2 * r, 0.2), (center[0], center[1], 0.1), BLK("plazastone", "stonebrick", "smooth"), bevel=False)
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * math.pi
        x, y = center[0] + (r + 1) * math.cos(a), center[1] + (r - 1) * math.sin(a)
        box((0.3, 0.3, 4), (x, y, 2.2), BLK("lamp", "planks_dark"), bevel=False)
        box((0.8, 0.8, 0.8), (x, y, 4.5), BLK("lampglow", "glow", emit=4.0), bevel=False)

def water_pool(x, y, w, d, z0=0.0):
    """block basin: stone brick rim + water surface"""
    x, y = snap(x), snap(y)
    for (px, py, sx, sy) in ((x, y - d / 2, w + 1, 1), (x, y + d / 2, w + 1, 1), (x - w / 2, y, 1, d - 1), (x + w / 2, y, 1, d - 1)):
        box((sx, sy, 1), (px, py, z0 + 0.5), BLK("rim", "stonebrick", "smooth"), bevel=False)
    box((w - 1, d - 1, 0.8), (x, y, z0 + 0.4), BLK("water", "water", rough=0.05, emit=0.15, alpha=0.9), bevel=False)

def big_planet(loc, r, kind="blue", glow=0.35):
    if kind == "blue":
        cols = [(0.0, (15, 25, 90)), (0.44, (40, 70, 190)), (0.5, (150, 130, 220)), (0.56, (60, 160, 200)), (0.68, (90, 60, 160)), (0.8, (235, 240, 255))]
        atmo = (190, 140, 255)
    else:
        cols = [(0.0, (20, 60, 140)), (0.47, (30, 110, 200)), (0.5, (230, 210, 140)), (0.53, (70, 170, 60)), (0.64, (40, 120, 45)), (0.74, (120, 120, 120)), (0.8, (245, 250, 255))]
        atmo = (110, 200, 255)
    m = bpy.data.materials.new("pl" + kind); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.7
    tc = n.new("ShaderNodeTexCoord"); sn = n.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (r * 0.05,) * 3
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.2 / r; nz.inputs["Detail"].default_value = 3
    cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements; cr.color_ramp.interpolation = "CONSTANT"
    el[0].position, el[0].color = cols[0][0], (*c8(cols[0][1]), 1); el[1].position, el[1].color = cols[1][0], (*c8(cols[1][1]), 1)
    for p, c in cols[2:]:
        e = el.new(p); e.color = (*c8(c), 1)
    l.new(tc.outputs["Object"], sn.inputs[0]); l.new(sn.outputs[0], nz.inputs["Vector"]); l.new(nz.outputs["Fac"], cr.inputs[0])
    l.new(cr.outputs[0], b.inputs["Base Color"]); l.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=loc); o = bpy.context.object
    rm = o.modifiers.new("v", "REMESH"); rm.mode = "BLOCKS"; rm.octree_depth = 7; rm.scale = 0.99
    o.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * 1.06, location=(0, 0, 0))
    a = bpy.context.object; bpy.ops.object.shade_smooth(); a.parent = o
    am = bpy.data.materials.new("atmo" + kind); am.use_nodes = True; n = am.node_tree.nodes; l = am.node_tree.links
    for x in list(n): n.remove(x)
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.12
    em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (*c8(atmo), 1); em.inputs[1].default_value = 1.6
    tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); out = n.new("ShaderNodeOutputMaterial")
    l.new(lw.outputs["Facing"], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    a.data.materials.append(am)
    return o

def stars(n=600, dist=180, seed=3):
    rnd = random.Random(seed); m = E("star", (255, 255, 255), 6)
    for i in range(n):
        v = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1))).normalized() * dist
        s = rnd.uniform(0.3, 0.9); box((s, s, s), v, m, bevel=False, name="star")

# ============================================================ camera
class Cam:
    def __init__(self, lens=35):
        self.d = bpy.data.cameras.new("cam"); self.d.lens = lens; self.d.clip_end = 2000
        self.o = bpy.data.objects.new("cam", self.d); S().collection.objects.link(self.o); S().camera = self.o
        self.t = emp("camtgt")
        c = self.o.constraints.new("TRACK_TO"); c.target = self.t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    def at(self, f, loc, look, lens=None):
        self.o.location = loc; kf(self.o, "location", f); self.t.location = look; kf(self.t, "location", f)
        if lens: self.d.lens = lens; self.d.keyframe_insert("lens", frame=f)
    def shake(self, f0, f1, amp=0.15, every=2, seed=0):
        rnd = random.Random(seed)
        bpy.context.view_layer.update()
        for f in range(f0, f1 + 1, every):
            S().frame_set(f); base = self.t.location.copy()
            k = amp * (1 - (f - f0) / max(1, f1 - f0) * 0.5)
            self.t.location = base + V((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k))); kf(self.t, "location", f)
            self.t.location = base

# ============================================================ render
def setup_render(W, H, spp, end):
    s = S(); r = s.render; r.engine = "CYCLES"; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 3
    s.frame_start = 1; s.frame_end = end; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100
    s.cycles.device = "CPU"; dev = "CPU"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for typ in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = typ; cp.get_devices()
                if [d for d in cp.devices if d.type == typ]:
                    for d in cp.devices: d.use = (d.type == typ)
                    s.cycles.device = "GPU"; dev = typ; break
            except Exception: pass
    except Exception: pass
    if dev == "OPTIX":
        try: s.cycles.denoiser = "OPTIX"
        except Exception: pass
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.03
    try: r.use_persistent_data = True
    except Exception: pass
    s.view_settings.view_transform = "AgX"
    try: s.view_settings.look = "AgX - Punchy"
    except Exception: pass
    r.image_settings.file_format = "PNG"
    return dev

def render_frames(outdir, offset, W, H, spp, n, step=1, only=None):
    import time
    dev = setup_render(W, H, spp, n); print("RENDER DEVICE:", dev, flush=True)
    os.makedirs(outdir, exist_ok=True)
    frames = only if only else range(1, n + 1, step)
    for f in frames:
        p = os.path.join(outdir, "f%05d.png" % (offset + f))
        if os.path.exists(p): continue
        t0 = time.time(); S().frame_set(f); S().render.filepath = p; bpy.ops.render.render(write_still=True)
        print("FRAME %d (shot frame %d/%d) %.1fs" % (offset + f, f, n, time.time() - t0), flush=True)

# ============================================================ CITY v2: detail, life, fog, DOF, post FX
FOG = {"col": (0.6, 0.7, 0.9), "dist": 0.0}
_FOGK = {"day": ((175, 205, 245), 260), "sunset": ((235, 150, 120), 140), "doom": ((70, 100, 90), 120),
         "night": ((25, 28, 55), 100), "lab": ((0, 0, 0), 0)}
_world_sky0 = world_sky
def world_sky(kind="day", strength=1.0):
    c, d = _FOGK.get(kind, ((150, 170, 200), 150)); FOG["col"] = c8(c); FOG["dist"] = d; FOG["kind"] = kind
    w = _world_sky0(kind, strength)
    if kind in ("day", "sunset"): clouds(kind)
    return w

def _add_fog(m):
    """mix the material toward the sky colour with distance (cheap atmospheric perspective)"""
    if not FOG["dist"]: return
    n = m.node_tree.nodes; l = m.node_tree.links; out = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]
    src = out.inputs[0].links[0].from_socket
    cd = n.new("ShaderNodeCameraData"); a = n.new("ShaderNodeMath"); a.operation = "DIVIDE"; a.inputs[1].default_value = -FOG["dist"]
    l.new(cd.outputs["View Distance"], a.inputs[0]); ex = n.new("ShaderNodeMath"); ex.operation = "EXPONENT"; l.new(a.outputs[0], ex.inputs[0])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 0.92; l.new(ex.outputs[0], inv.inputs[1])
    cl = n.new("ShaderNodeMath"); cl.operation = "MAXIMUM"; cl.inputs[1].default_value = 0.0; l.new(inv.outputs[0], cl.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (*FOG["col"], 1); em.inputs[1].default_value = 1.0
    mx = n.new("ShaderNodeMixShader"); l.new(cl.outputs[0], mx.inputs[0]); l.new(src, mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs[0])

_BLK0 = BLK
def BLK(name, side, top=None, tint=(1, 1, 1), emit=0.0, mask=None, rough=0.85, tile=1.0, alpha=1.0, metal=0.0, warm=False):
    if name in MATS: return MATS[name]
    m = _BLK0(name, side, top, tint, emit, mask, rough, tile, alpha, metal)
    if mask:   # lit windows: warm light, only ~half of the windows on (random per window)
        n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*c8((255, 196, 120)), 1)
        for lk in list(b.inputs["Emission Color"].links): l.remove(lk)
        g = n.new("ShaderNodeNewGeometry"); sn = n.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (2, 2, 2)
        l.new(g.outputs["Position"], sn.inputs[0]); wn = n.new("ShaderNodeTexWhiteNoise"); l.new(sn.outputs[0], wn.inputs[0])
        gt = n.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.45; l.new(wn.outputs["Value"], gt.inputs[0])
        src = b.inputs["Emission Strength"].links[0].from_socket
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; l.new(src, mm.inputs[0]); l.new(gt.outputs[0], mm.inputs[1]); l.new(mm.outputs[0], b.inputs["Emission Strength"])
    if alpha >= 1: _add_fog(m)
    return m

def EM(name, rgb, strength):   # emissive block with fog
    if name in MATS: return MATS[name]
    m = E(name, rgb, strength); _add_fog(m); return m

# ---- batched static boxes (thousands of props as a few meshes)
_BATCH = {}
def sbox(size, loc, mat, rz=0.0):
    _BATCH.setdefault(mat.name, [mat, []])[1].append((size, loc, rz))
def flush_static():
    for key, (mat, lst) in list(_BATCH.items()):
        vs, fs = [], []
        for (size, loc, rz) in lst:
            sx, sy, sz = [v / 2 for v in size]; c, s = math.cos(R(rz)), math.sin(R(rz)); k = len(vs)
            for (x, y, z) in [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]:
                vs.append((loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z))
            fs += [(k + a, k + b_, k + c_, k + d) for (a, b_, c_, d) in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
        me = bpy.data.meshes.new("static_" + key); me.from_pydata(vs, [], fs); me.update(); me.materials.append(mat)
        o = bpy.data.objects.new("static_" + key, me); S().collection.objects.link(o)
    _BATCH.clear()
_reset0 = reset
def reset():
    _BATCH.clear(); FOG["dist"] = 0.0; return _reset0()

def _iron(): return BLK("ironpost", "iron", None, (0.28, 0.29, 0.32), rough=0.5, metal=0.6)
WOOL = [(200, 50, 50), (50, 90, 190), (40, 150, 70), (230, 180, 40), (150, 60, 170), (230, 120, 40), (40, 160, 170)]
def wool(c): return BLK(f"wool{c}", "wool_white", None, tuple(v / 255 for v in c))

# ---- street furniture
def streetlamp(x, y, z0=0.0, rz=0.0):
    sbox((0.3, 0.3, 5.0), (x, y, z0 + 2.5), _iron()); sbox((0.5, 0.5, 0.4), (x, y, z0 + 0.2), _iron())
    c, s = math.cos(R(rz)), math.sin(R(rz))
    sbox((1.6, 0.22, 0.22), (x + 0.7 * c, y + 0.7 * s, z0 + 5.0), _iron(), rz)
    sbox((0.7, 0.7, 0.45), (x + 1.4 * c, y + 1.4 * s, z0 + 4.75), BLK("lampglow", "glow", emit=5.0), rz)
def traffic_light(x, y, z0=0.0, rz=0.0):
    sbox((0.25, 0.25, 4.2), (x, y, z0 + 2.1), _iron()); sbox((0.6, 0.6, 1.6), (x, y, z0 + 4.4), _iron())
    for k, col in enumerate([(255, 40, 30), (255, 190, 30), (40, 255, 90)]):
        sbox((0.34, 0.66, 0.34), (x, y, z0 + 4.95 - k * 0.5), EM(f"tl{k}", col, 4 if k != 1 else 1.2), rz)
def bench(x, y, z0=0.0, rz=0.0):
    sbox((2.0, 0.6, 0.15), (x, y, z0 + 0.6), BLK("planks", "planks"), rz); sbox((2.0, 0.12, 0.5), (x, y, z0 + 0.95), BLK("planks", "planks"), rz)
    sbox((0.12, 0.6, 0.6), (x, y, z0 + 0.3), _iron(), rz)
def hydrant(x, y, z0=0.0):
    sbox((0.4, 0.4, 0.7), (x, y, z0 + 0.35), BLK("redpaint", "iron", None, (0.8, 0.12, 0.1), rough=0.4)); sbox((0.6, 0.18, 0.18), (x, y, z0 + 0.5), BLK("redpaint", "iron"))
def trashbin(x, y, z0=0.0):
    sbox((0.6, 0.6, 0.9), (x, y, z0 + 0.45), BLK("binpaint", "iron", None, (0.25, 0.45, 0.3), rough=0.5))
def planter(x, y, z0=0.0, seed=0):
    sbox((1.4, 1.4, 0.6), (x, y, z0 + 0.3), BLK("planterwall", "stonebrick")); sbox((1.0, 1.0, 1.0), (x, y, z0 + 1.0), BLK("leaves", "leaves"))
def car(x, y, z0=0.0, rz=0.0, col=(200, 50, 50), dynamic=False):
    """blocky car 2 x 4.2 m. dynamic=True -> real objects under an empty (for animation)"""
    body = wool(col); glass = BLK("carglass", "glass_dark", rough=0.15); tyre = BLK("tyre", "wool_white", None, (0.06, 0.06, 0.07))
    parts = [((2.0, 4.2, 0.9), (0, 0, 0.85), body), ((1.8, 2.2, 0.8), (0, 0.2, 1.7), glass), ((1.9, 1.9, 0.12), (0, 0.2, 2.16), body)]
    for sx in (-1, 1):
        for sy in (-1.3, 1.3): parts.append(((0.4, 0.9, 0.9), (sx * 0.85, sy, 0.45), tyre))
    for sx in (-0.65, 0.65):
        parts.append(((0.45, 0.12, 0.3), (sx, -2.12, 0.95), EM("headl", (255, 240, 200), 6)))
        parts.append(((0.45, 0.12, 0.3), (sx, 2.12, 0.95), EM("taill", (255, 30, 30), 4)))
    if dynamic:
        e = emp("car", (x, y, z0), (0, 0, rz))
        for (sz, p, m) in parts: box(sz, p, m, parent=e, bevel=False)
        return e
    c, s = math.cos(R(rz)), math.sin(R(rz))
    for (sz, p, m) in parts: sbox(sz, (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z0 + p[2]), m, rz)
def drive(e, f0, f1, p0, p1):
    e.location = p0; kf(e, "location", f0); e.location = p1; kf(e, "location", f1)
    try:
        for fc in e.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
    except Exception: pass

def clouds(kind, n=46, seed=9):
    rnd = random.Random(seed); m = BLK("cloud", "wool_white", None, (1, 0.93, 0.9) if kind == "sunset" else (1, 1, 1), emit=0.0, rough=1.0)
    for i in range(n):
        cx, cy = rnd.uniform(-320, 320), rnd.uniform(-320, 320); z = rnd.uniform(70, 95)
        for k in range(rnd.randint(2, 5)):
            sbox((snap(rnd.uniform(8, 24), 2), snap(rnd.uniform(6, 16), 2), 3), (cx + snap(rnd.uniform(-10, 10), 2), cy + snap(rnd.uniform(-8, 8), 2), z), m)

# ---- building v2: ground-floor shops, awnings, doors, balconies, AC units, rooftop details
def building(loc, w, d, h, seed, lit=0.0, z0=0.0, fronts=(-1, 1)):
    rnd = random.Random(seed); kind = rnd.choice(FACADES[:7] if lit < 2 else FACADES)
    x, y = snap(loc[0], 2), snap(loc[1], 2); w = max(4, snap(w, 2)); d = max(4, snap(d, 2)); h = max(4, snap(h, 4))
    o = box((w, d, h), (x, y, z0 + h / 2), facade_mat("", lit=lit, kind=kind), bevel=False, name="bld")
    tm = BLK("trim_" + TRIM[kind], TRIM[kind], "log_top" if TRIM[kind] == "log" else None)
    for sx in (-1, 1):
        for sy in (-1, 1): sbox((1.04, 1.04, h), (x + sx * (w / 2 - 0.48), y + sy * (d / 2 - 0.48), z0 + h / 2), tm)
    shop = h >= 8 and rnd.random() < 0.75
    for fy in fronts:
        fyp = y + fy * (d / 2)
        sbox((1.4, 0.2, 2.3), (x, fyp + fy * 0.05, z0 + 1.15), BLK("door", "planks_dark"))
        sbox((1.8, 0.3, 0.25), (x, fyp + fy * 0.12, z0 + 2.45), tm)
        if shop:
            col = rnd.choice(WOOL)
            for k in range(int(w - 2)):   # striped awning
                sbox((1.0, 1.4, 0.2), (x - (w - 3) / 2 + k, fyp + fy * 0.7, z0 + 2.9 - 0.0), wool(col) if k % 2 == 0 else BLK("wool_w", "wool_white"))
            sbox((min(w - 2, 4), 0.2, 0.7), (x, fyp + fy * 0.12, z0 + 3.55), EM(f"sign{col}", col, 2.5))
            sbox((w - 2.2, 0.12, 1.2), (x, fyp + fy * 0.05, z0 + 1.0), BLK("shopglass", "glass", rough=0.1, emit=0.6 if lit else 0.15))
        if h >= 12 and rnd.random() < 0.45:   # balconies under the window rows
            for zz in range(4, int(h) - 2, 4):
                for wx in range(int(x - w / 2), int(x + w / 2)):
                    if wx % 4 == 1 and wx + 2 <= x + w / 2 - 1:
                        sbox((2.4, 1.0, 0.2), (wx + 1, fyp + fy * 0.5, z0 + zz + 0.9 - (z0 % 4)), BLK("balc", "smooth"))
                        sbox((2.4, 0.1, 0.6), (wx + 1, fyp + fy * 0.95, z0 + zz + 1.3 - (z0 % 4)), _iron())
        for k in range(rnd.randint(0, 3)):   # AC units
            sbox((0.7, 0.45, 0.5), (x + rnd.uniform(-w / 2 + 1.5, w / 2 - 1.5), fyp + fy * 0.25, z0 + rnd.choice(range(5, int(h), 4)) + 0.2), BLK("acunit", "iron", None, (0.85, 0.85, 0.85)))
    if h <= 8 and kind in ROOFT:
        rm = BLK("rf_" + ROOFT[kind], ROOFT[kind])
        for k in range(int(d / 2) + 1): sbox((w + 1, max(1, d + 1 - 2 * k), 1), (x, y, z0 + h + 0.5 + k), rm)
        sbox((1, 1, 3), (x + w / 4, y + 1, z0 + h + 2.5), BLK("chim", "bricks"))
    else:
        sbox((w + 0.6, d + 0.6, 1), (x, y, z0 + h + 0.5), tm); sbox((w - 1.4, d - 1.4, 0.2), (x, y, z0 + h + 0.95), BLK("roofslab", "smooth"))
        r = rnd.random()
        if r < 0.35:   # water tank
            for (sx, sy) in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)): sbox((0.25, 0.25, 1.5), (x + sx, y + sy, z0 + h + 1.75), BLK("planks_dark", "planks_dark"))
            sbox((2.4, 2.4, 2.2), (x, y, z0 + h + 3.6), BLK("planks", "planks")); sbox((2.6, 2.6, 0.3), (x, y, z0 + h + 4.85), BLK("planks_dark", "planks_dark"))
        elif r < 0.6:  # antenna with red light
            sbox((0.15, 0.15, 5), (x + 1, y - 1, z0 + h + 3.5), _iron()); sbox((0.35, 0.35, 0.35), (x + 1, y - 1, z0 + h + 6.1), EM("redtip", (255, 30, 30), 8))
        elif r < 0.85: # solar panels
            for k in range(-1, 2): sbox((w - 3, 1.2, 0.15), (x, y + k * 1.6, z0 + h + 1.3), BLK("solar", "glass_dark", rough=0.2), 0)
        else: sbox((2, 2, 2), (x + 1, y + 1, z0 + h + 2), BLK("roofbox", "cobble"))
    return o

def tree(loc, seed=0, s=1.0, z0=0.0):
    rnd = random.Random(seed); x, y = snap(loc[0]) + 0.5, snap(loc[1]) + 0.5; th = 4 + rnd.randint(0, 2) + (1 if s > 1.1 else 0)
    lg = BLK("trunk", "log", "log_top"); lv = BLK("leaves", "leaves")
    sbox((1, 1, th), (x, y, z0 + th / 2), lg); sbox((5, 5, 2), (x, y, z0 + th - 1), lv); sbox((3, 3, 1), (x, y, z0 + th + 0.5), lv)
    sbox((1, 3, 1), (x, y, z0 + th + 1.5), lv); sbox((3, 1, 1), (x, y, z0 + th + 1.5), lv)
    for (dx, dy) in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5)):
        if rnd.random() < 0.6: sbox((1, 1, 1), (x + dx * 1.2, y + dy * 1.2, z0 + th - 1 - rnd.choice([0, 1])), lv)

def flowers(x, y, z0, rnd):
    for _ in range(rnd.randint(3, 7)):
        fx, fy = snap(x + rnd.uniform(-2, 2)) + 0.5, snap(y + rnd.uniform(-2, 2)) + 0.5
        c = rnd.choice([(230, 40, 40), (245, 215, 50), (240, 240, 240), (120, 90, 220), (255, 130, 180)])
        sbox((0.12, 0.12, 0.5), (fx, fy, z0 + 0.25), BLK("stem", "leaves")); sbox((0.3, 0.3, 0.3), (fx, fy, z0 + 0.6), wool(c))

def city(center=(0, 0), radius=60, avoid=12, seed=1, lit=0.0, block=14, street_rgb=(85, 85, 92)):
    """voxel city v2: stone roads with lane marks, raised sidewalks, shops, lamps, traffic lights, parked + driving cars"""
    rnd = random.Random(seed); objs = []
    ground(400, street_rgb, name="street")
    lot = block - 4; mark = BLK("roadmark", "wool_white", None, (0.95, 0.95, 0.9)); yel = BLK("roadmarky", "wool_white", None, (0.95, 0.8, 0.2))
    rad = radius - radius % block + block // 2
    xs = list(range(-rad, rad + 1, block))
    for gx in xs:
        for gy in xs:
            x, y = center[0] + gx, center[1] + gy
            if math.hypot(gx, gy) < avoid: continue
            sbox((lot, lot, 1), (x, y, 0.5), BLK("sidewalk", "smooth", None, (1.0, 0.98, 0.95)))
            for (cx, cy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                if rnd.random() < 0.5: streetlamp(x + cx * (lot / 2 - 0.5), y + cy * (lot / 2 - 0.5), 1.0, 90 if cx < 0 else -90)
            if rnd.random() < 0.4: traffic_light(x + lot / 2 - 0.4, y - lot / 2 + 0.4, 1.0)
            if rnd.random() < 0.15:
                sbox((lot - 2, lot - 2, 0.2), (x, y, 1.0), BLK("lot", "grass_side", "grass_top"))
                tree((x, y), rnd.randint(0, 99), 1.2, z0=1.1); flowers(x, y, 1.1, rnd); bench(x, y - lot / 2 + 1.2, 1.0)
                continue
            w = rnd.uniform(6, 8.5); d = rnd.uniform(6, 8.5); h = rnd.choice([8, 8, 12, 12, 16, 20, 24, 28])
            objs.append(building((x, y), w, d, h, rnd.randint(0, 999), lit, z0=1.0))
            r = rnd.random()
            if r < 0.3: planter(x - lot / 2 + 0.9, y - lot / 2 + 0.9, 1.0)
            elif r < 0.5: hydrant(x + lot / 2 - 0.7, y - lot / 2 + 0.7, 1.0)
            elif r < 0.7: trashbin(x - lot / 2 + 0.7, y + lot / 2 - 0.7, 1.0)
    # roads lie on the lines k*block between lots: dashed centre lines, crosswalks, parked cars
    for r_ in range(-rad + block // 2, rad, block):
        for t in range(-rad, rad, 3):
            for (px, py, sx, sy) in ((r_, t, 0.18, 1.6), (t, r_, 1.6, 0.18)):
                if math.hypot(px, py) < avoid - 4: continue
                sbox((sx, sy, 0.04), (center[0] + px, center[1] + py, 0.02), yel)
        for t in xs:
            if math.hypot(r_, t) < avoid: continue
            if rnd.random() < 0.35:
                car(center[0] + r_ + 1.0, center[1] + t + rnd.uniform(-3, 3), 0, 0 if rnd.random() < 0.5 else 180, rnd.choice(WOOL))
            if rnd.random() < 0.5:   # zebra crossing
                for k in range(-1, 2): sbox((0.8, 2.6, 0.04), (center[0] + r_ + k * 1.4, center[1] + t + lot / 2 + 1.4, 0.02), mark)
    # driving cars on outer roads
    for i in range(10):
        r_ = rnd.choice([v for v in range(-rad + block // 2, rad, block) if abs(v) > avoid + 4])
        along = rnd.random() < 0.5; dirn = rnd.choice([-1, 1]); col = rnd.choice(WOOL)
        e = car(0, 0, 0, 0, col, dynamic=True)
        a0, a1 = -dirn * rad, dirn * rad; lane = r_ + dirn * 1.0
        if along: e.rotation_euler.z = R(0 if dirn < 0 else 180); drive(e, 1 - rnd.randint(0, 200), 700, (lane, a0, 0), (lane, a1, 0))
        else: e.rotation_euler.z = R(90 if dirn > 0 else -90); drive(e, 1 - rnd.randint(0, 200), 700, (a0, lane, 0), (a1, lane, 0))
    return objs

def plaza(center=(0, 0), r=12):
    box((2 * r, 2 * r, 0.2), (center[0], center[1], 0.1), BLK("plazastone", "stonebrick", "smooth"), bevel=False)
    box((2 * r + 2, 2 * r + 2, 0.12), (center[0], center[1], 0.06), BLK("plazarim", "smooth", None, (0.8, 0.8, 0.82)), bevel=False)
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * math.pi
        x, y = center[0] + (r + 1) * math.cos(a), center[1] + (r - 1) * math.sin(a)
        sbox((0.3, 0.3, 4), (x, y, 2.2), _iron()); sbox((0.5, 0.5, 0.3), (x, y, 0.35), _iron())
        sbox((0.8, 0.8, 0.8), (x, y, 4.5), BLK("lampglow", "glow", emit=5.0)); sbox((1.0, 1.0, 0.15), (x, y, 4.98), _iron())

# ---- camera depth of field (focus follows the look target)
_cam_init0 = Cam.__init__
def _cam_init(self, lens=35, fstop=2.8):
    _cam_init0(self, lens); self.d.dof.use_dof = True; self.d.dof.aperture_fstop = fstop; self.d.dof.aperture_blades = 6
_cam_at0 = Cam.at
def _cam_at(self, f, loc, look, lens=None):
    _cam_at0(self, f, loc, look, lens)
    self.d.dof.focus_distance = max(0.5, (V(look) - V(loc)).length); self.d.dof.keyframe_insert("focus_distance", frame=f)
Cam.__init__ = _cam_init; Cam.at = _cam_at

# ---- compositor: bloom, grade, slight lens dispersion, vignette
def setup_post():
    s = S(); ng = bpy.data.node_groups.new("post", "CompositorNodeTree"); s.compositing_node_group = ng
    try: ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception: pass
    n = ng.nodes; l = ng.links
    rl = n.new("CompositorNodeRLayers"); out = n.new("NodeGroupOutput")
    gl = n.new("CompositorNodeGlare"); gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "High"
    gl.inputs["Threshold"].default_value = 0.85; gl.inputs["Strength"].default_value = 0.55; gl.inputs["Size"].default_value = 0.6
    cb = n.new("CompositorNodeColorBalance")
    try:
        cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
        lifts = [i for i in cb.inputs if i.name == "Lift"]; gains = [i for i in cb.inputs if i.name == "Gain"]
        for i in lifts:
            if i.type == "RGBA": i.default_value = (0.97, 1.0, 1.04, 1)
        for i in gains:
            if i.type == "RGBA": i.default_value = (1.05, 1.02, 0.97, 1)
    except Exception as ex: print("colorbalance", ex)
    hs = n.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = 1.12
    ld = n.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = 0.008; ld.inputs["Distortion"].default_value = 0.0
    em = n.new("CompositorNodeEllipseMask"); em.inputs["Size"].default_value = (1.25, 1.1)
    bl = n.new("CompositorNodeBlur"); bl.inputs["Size"].default_value = (300, 300)
    try: bl.inputs["Type"].default_value = "Gaussian"
    except Exception: pass
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mr = n.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.55; mr.inputs[4].default_value = 1.0
    l.new(rl.outputs["Image"], gl.inputs["Image"]); l.new(gl.outputs[0], cb.inputs["Image"]); l.new(cb.outputs[0], hs.inputs["Image"])
    l.new(hs.outputs[0], ld.inputs["Image"])
    l.new(em.outputs[0], bl.inputs["Image"]); l.new(bl.outputs[0], mr.inputs[0])
    mx.inputs[0].default_value = 1.0; l.new(ld.outputs[0], mx.inputs[6]); l.new(mr.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], out.inputs[0])

_setup_render0 = setup_render
def setup_render(W, H, spp, end):
    flush_static(); dev = _setup_render0(W, H, spp, end)
    if os.environ.get("EP_COMP_POST") == "1":   # compositor needs a GPU context; default post FX is applied at assembly (VSE)
        try: setup_post()
        except Exception as ex: print("POST FX failed:", ex)
    return dev

# ============================================================ MOTION v2: secondary motion layer, gestures, auras, ambient FX, handheld cam
def fcurves(o, data_path=None):
    """all F-curves of an object's action (Blender 5 layered actions + legacy)"""
    ad = o.animation_data
    if not ad or not ad.action: return []
    a = ad.action; out = []
    if hasattr(a, "fcurves"): out = list(a.fcurves)
    else:
        try:
            for ly in a.layers:
                for st in ly.strips:
                    cb = st.channelbag(ad.action_slot)
                    if cb: out += list(cb.fcurves)
        except Exception: pass
    return [f for f in out if data_path is None or f.data_path == data_path]

def linear(o):
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
def cyclic(o):
    for fc in fcurves(o): fc.modifiers.new("CYCLES")
def add_noise(o, data_path, strength, scale, phase=0.0, idx=None):
    for fc in fcurves(o, data_path):
        if idx is not None and fc.array_index not in idx: continue
        m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = phase + fc.array_index * 7.3

def drive(e, f0, f1, p0, p1):
    e.location = p0; kf(e, "location", f0); e.location = p1; kf(e, "location", f1); linear(e)

CHARS = []
_char_init0 = Char.__init__
def _char_init(self, *a, **k):
    _char_init0(self, *a, **k); CHARS.append(self)
    # insert an fx empty under each joint: joint (keyed by pose) -> fx (gestures/noise) -> meshes & child joints
    self.fx = {}
    for key, j in (("chest", self.chest), ("head", self.head), ("armL", self.arm[-1]), ("armR", self.arm[1])):
        fx = emp(self.kind + "_fx_" + key, (0, 0, 0), parent=j)
        for c in list(j.children):
            if c is not fx: c.parent = fx
        self.fx[key] = fx
    aura(self)
Char.__init__ = _char_init
def _hand(self, s=1, frame=None):
    if frame is not None: S().frame_set(frame)
    bpy.context.view_layer.update()
    return self.fx["armR" if s == 1 else "armL"].matrix_world @ V((0, 0, -1.3))
Char.hand = _hand

def fxkey(ch, part, f, rot):
    o = ch.fx[part]; o.rotation_euler = [R(v) for v in rot]; o.keyframe_insert("rotation_euler", frame=f)

_talk0 = talk
def talk(ch, f0, env, nod=True):
    """lip sync + head nods + hand gestures on the fx layer (does not fight the shot's poses)"""
    _talk0(ch, f0, env, nod)
    rnd = random.Random(f0 * 31 + len(env)); n = len(env)
    side = rnd.choice(["armR", "armL"]); sgn = 1 if side == "armR" else -1
    fxkey(ch, side, max(1, f0 - 4), (0, 0, 0)); fxkey(ch, "head", max(1, f0 - 4), (0, 0, 0))
    i = 0
    while i < n - 6:
        v = max(env[i:i + 6]) if env[i:i + 6] else 0
        g = rnd.choice([(-35, 0, 15), (-50, 0, 25), (-25, 0, 35), (-45, -15, 10)])
        fxkey(ch, side, f0 + i, tuple(max(-110, a * 1.8 * (0.5 + 0.8 * v)) * (sgn if k == 2 else 1) for k, a in enumerate(g)))
        fxkey(ch, "head", f0 + i, (rnd.uniform(-8, 8), rnd.uniform(-12, 12) * v, rnd.uniform(-20, 20)))
        if rnd.random() < 0.6: fxkey(ch, "armL" if side == "armR" else "armR", f0 + i, (-40 * v, 0, -20 * sgn * v))
        i += rnd.randint(7, 12)
    for p in ("armR", "armL", "head"): fxkey(ch, p, f0 + n + 6, (0, 0, 0))

def auto_life(ch, end, seed=0):
    """breathing, look-around, organic noise on every character for the whole shot"""
    rnd = random.Random(seed + len(ch.kind) * 13)
    c = ch.fx["chest"]
    for f in range(1, end + 1, 12):
        c.rotation_euler.x = R(-4.4 * math.sin(f / 40 * 2 * math.pi)); c.rotation_euler.z = R(5 * math.sin(f / 70 * 2 * math.pi)); c.keyframe_insert("rotation_euler", frame=f, index=0); c.keyframe_insert("rotation_euler", frame=f, index=2)
    h = ch.fx["head"]
    if not fcurves(h):
        f = 1 + rnd.randint(0, 20)
        while f < end:
            h.rotation_euler.z = R(rnd.uniform(-28, 28)); h.rotation_euler.x = R(rnd.uniform(-10, 12)); h.rotation_euler.y = R(rnd.uniform(-8, 8)); h.keyframe_insert("rotation_euler", frame=f)
            f += rnd.randint(20, 40)
    for p in ("armL", "armR"):
        if not fcurves(ch.fx[p]): ch.fx[p].keyframe_insert("rotation_euler", frame=1)
    add_noise(c, "rotation_euler", 0.06, 22, rnd.uniform(0, 50))
    add_noise(h, "rotation_euler", 0.10, 18, rnd.uniform(0, 50))
    for p in ("armL", "armR"): add_noise(ch.fx[p], "rotation_euler", 0.12, 16, rnd.uniform(0, 50), idx=(0, 2))

# ---- cyclic particles
def cpart(p0, p1, period, phase, mat, size, parent=None, spin=0.0, grow=False):
    o = box((size,) * 3, p0, mat, parent=parent, bevel=False, name="fxp")
    f0 = 1 + phase
    o.location = p0; o.scale = (0.2,) * 3 if grow else (1,) * 3; o.keyframe_insert("location", frame=f0); o.keyframe_insert("scale", frame=f0)
    o.scale = (1,) * 3; o.keyframe_insert("scale", frame=f0 + period * 0.25)
    o.location = p1; o.scale = (0.01,) * 3; o.keyframe_insert("location", frame=f0 + period); o.keyframe_insert("scale", frame=f0 + period)
    if spin: o.rotation_euler = (0, 0, 0); o.keyframe_insert("rotation_euler", frame=f0); o.rotation_euler = (spin, spin * 0.7, spin * 0.3); o.keyframe_insert("rotation_euler", frame=f0 + period)
    linear(o); cyclic(o); return o

def aura(ch):
    """signature particles per character (follow the body)"""
    k = ch.kind; rnd = random.Random(len(k) * 7)
    if k == "grim":
        m = E("grimwisp", (90, 255, 130), 3.5)
        for i in range(12):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(1.1, 1.7)
            cpart((r * math.cos(a), r * math.sin(a), rnd.uniform(0.2, 1.4)), (r * 1.4 * math.cos(a), r * 1.4 * math.sin(a), rnd.uniform(2.6, 3.6)), rnd.randint(30, 48), rnd.randint(0, 40), m, 0.07, ch.chest, 3.0)
    elif k == "blaze":
        for s in (-1, 1):
            for i in range(6):
                cpart((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), -1.15), (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), -0.2), rnd.randint(14, 22), rnd.randint(0, 20), E("ember", (255, 140, 30), 10), 0.08, ch.fx["armR" if s > 0 else "armL"], 2.0)
        for i in range(6):
            cpart((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1.0), (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 2.0), rnd.randint(16, 26), rnd.randint(0, 24), E("ember2", (255, 200, 60), 8), 0.07, ch.fx["head"], 2.0)
    elif k == "frost":
        for i in range(12):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.7, 1.4)
            cpart((r * math.cos(a), r * math.sin(a), rnd.uniform(2.5, 3.6)), (r * math.cos(a + 0.8), r * math.sin(a + 0.8), 0.0), rnd.randint(40, 60), rnd.randint(0, 50), E("snowfx", (200, 240, 255), 4), 0.07, ch.root, 2.5)
    elif k == "zephyr":
        for i in range(10):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(1.0, 1.5); z = rnd.uniform(0.3, 3.2)
            cpart((r * math.cos(a), r * math.sin(a), z), (r * math.cos(a + 2.5), r * math.sin(a + 2.5), z + 0.6), rnd.randint(18, 28), rnd.randint(0, 24), E("windfx", (225, 210, 255), 2.5), 0.06, ch.root)
    elif k in ("vinn", "oldvinn"):
        for i in range(7):
            cpart((rnd.uniform(-0.3, 0.3), -0.36, 1.15 + rnd.uniform(-0.2, 0.2)), (rnd.uniform(-0.8, 0.8), -0.9, 2.2), rnd.randint(24, 36), rnd.randint(0, 30), E("goldspark", (255, 215, 90), 6), 0.05, ch.chest, 2.0)

# ---- ambient world FX by sky
def birds(n_flocks=3, seed=4):
    rnd = random.Random(seed); body = BLK("birdb", "wool_white", None, (0.15, 0.15, 0.18)); wing = BLK("birdw", "wool_white", None, (0.2, 0.2, 0.22))
    for fl in range(n_flocks):
        piv = emp("flock", (rnd.uniform(-30, 30), rnd.uniform(0, 50), rnd.uniform(24, 38)))
        r = rnd.uniform(25, 45); per = rnd.randint(500, 800)
        for b in range(rnd.randint(5, 8)):
            e = emp("bird", (r + rnd.uniform(-4, 4), rnd.uniform(-4, 4), rnd.uniform(-2, 2)), (0, 0, 0), piv)
            box((0.35, 0.9, 0.25), (0, 0, 0), body, parent=e, bevel=False)
            for s in (-1, 1):
                w = emp("wing", (0.15 * s, 0, 0), parent=e); box((0.9, 0.45, 0.06), (0.45 * s, 0, 0), wing, parent=w, bevel=False)
                ph = rnd.randint(0, 8)
                for f, ang in ((1 + ph, 35), (5 + ph, -30), (9 + ph, 35)): w.rotation_euler.y = R(ang * -s); w.keyframe_insert("rotation_euler", frame=f, index=1)
                cyclic(w)
        piv.rotation_euler.z = 0; piv.keyframe_insert("rotation_euler", frame=1, index=2)
        piv.rotation_euler.z = R(360 * rnd.choice([-1, 1])); piv.keyframe_insert("rotation_euler", frame=1 + per, index=2); linear(piv); cyclic(piv)

def embers(n=90, seed=5, area=45):
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(-area, area), rnd.uniform(-area, area)
        cpart((x, y, rnd.uniform(0, 3)), (x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4), rnd.uniform(14, 24)), rnd.randint(90, 160), rnd.randint(0, 150),
              E("emberamb", (255, 120, 40), 12) if i % 3 else E("ashamb", (120, 255, 150), 8), 0.12, None, 4.0)

def sky_lightning(end=600, seed=6):
    rnd = random.Random(seed); m = E("skybolt", (190, 255, 210), 0.0)
    f = rnd.randint(20, 60)
    while f < end:
        cx, cy = rnd.uniform(-120, 120), rnd.uniform(80, 200); p = V((cx, cy, 110)); pts = [p.copy()]
        for k in range(7): p = p + V((rnd.uniform(-8, 8), rnd.uniform(-4, 4), -rnd.uniform(8, 14))); pts.append(p.copy())
        for a, b in zip(pts, pts[1:]): segbox(a, b, 0.9, m, name="skybolt")
        f += rnd.randint(70, 140)
    f = rnd.randint(20, 60); rnd = random.Random(seed)
    while f < end:
        for df, v in ((-1, 0), (0, 40), (2, 8), (3, 35), (7, 0)): key_emit(m, max(1, f + df), v)
        f += rnd.randint(70, 140)

_world_sky1 = world_sky
def world_sky(kind="day", strength=1.0):
    w = _world_sky1(kind, strength)
    if kind in ("day", "sunset"): birds()
    if kind == "doom": embers(); sky_lightning(int(globals().get("SHOT_N", 600)) + 10)
    if kind == "night": embers(40, 7, 35)
    return w

# ---- handheld camera + finishing pass, applied to every shot right before rendering
_setup_render1 = setup_render
def setup_render(W, H, spp, end):
    for ch in CHARS:
        try: auto_life(ch, end)
        except Exception as ex: print("auto_life", ch.kind, ex)
    cam = S().camera
    if cam:
        for o in [cam] + [c.target for c in cam.constraints if getattr(c, "target", None)]:
            if not fcurves(o): o.keyframe_insert("location", frame=1)
            add_noise(o, "location", 0.05 if o is cam else 0.08, 28, 3.0)
    return _setup_render1(W, H, spp, end)
_reset1 = reset
def reset():
    CHARS.clear(); return _reset1()

_setup_render2 = setup_render
def setup_render(W, H, spp, end):
    dev = _setup_render2(W, H, spp, end)
    r = S().render; r.use_motion_blur = True; r.motion_blur_shutter = 0.45   # cinematic blur on fast moves
    return dev

# ============================================================ RIG v3: knees + elbows
KNEE_Z, ELBOW_Z = -0.8, -0.6
def _zspan(o):
    if o.type != "MESH": return (o.location.z, o.location.z)
    mb = o.matrix_basis; zs = [(mb @ v.co).z for v in o.data.vertices]; return (min(zs), max(zs))

def _split_limb(holder, joint_z, name):
    """create a bend joint at joint_z under `holder`; move parts below it, split boxes that cross it"""
    j = emp(name, (0, 0, joint_z), parent=holder)
    for c in list(holder.children):
        if c is j: continue
        z0, z1 = _zspan(c)
        if z1 <= joint_z + 0.03:                      # entirely below -> lower limb
            c.parent = j; c.location.z -= joint_z
        elif z0 < joint_z - 0.03 and c.type == "MESH" and len(c.data.vertices) == 8 and abs(c.rotation_euler.x) + abs(c.rotation_euler.y) < 1e-3:
            mb = c.matrix_basis; ps = [mb @ v.co for v in c.data.vertices]
            xs = [p.x for p in ps]; ys = [p.y for p in ps]
            sx, sy = max(xs) - min(xs), max(ys) - min(ys); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
            mat = c.data.materials[0]; bev = bool(c.modifiers)
            box((sx, sy, z1 - joint_z), (cx, cy, (z1 + joint_z) / 2), mat, parent=holder, bevel=bev)
            box((sx, sy, joint_z - z0), (cx, cy, (z0 + joint_z) / 2 - joint_z), mat, parent=j, bevel=bev)
            bpy.data.objects.remove(c, do_unlink=True)
            if not j.get("_filled") and min(sx, sy) > 0.3:   # joint filler hides the gap when bent
                box((min(sx, sy) * 0.97,) * 3, (cx, cy, 0), mat, parent=j, bevel=False); j["_filled"] = 1
    return j

_char_init1 = Char.__init__
def _char_init3(self, *a, **k):
    _char_init1(self, *a, **k)
    self.knee = {s: _split_limb(self.leg[s], KNEE_Z, self.kind + "_knee") for s in (-1, 1)}
    self.elbow = {s: _split_limb(self.fx["armR" if s == 1 else "armL"], ELBOW_Z, self.kind + "_elbow") for s in (-1, 1)}
Char.__init__ = _char_init3
def _hand3(self, s=1, frame=None):
    if frame is not None: S().frame_set(frame)
    bpy.context.view_layer.update()
    return self.elbow[s].matrix_world @ V((0, 0, -0.7))
Char.hand = _hand3

_j0 = _j
def _j(ch, n):
    extra = {"kneeL": ("knee", -1), "kneeR": ("knee", 1), "elbowL": ("elbow", -1), "elbowR": ("elbow", 1)}
    if n in extra: a, s = extra[n]; return getattr(ch, a)[s]
    return _j0(ch, n)
REST.update(kneeL=(0, 0, 0), kneeR=(0, 0, 0), elbowL=(0, 0, 0), elbowR=(0, 0, 0))

def locomote(ch, f0, f1, pts, run=False, face=True):
    """walk/run with knee and elbow bends. walk 14f, run 10f."""
    cyc = 10 if run else 14
    amp_l, amp_a = (62, 75) if run else (42, 44)
    seg = [(V(pts[i]), V(pts[i + 1])) for i in range(len(pts) - 1)]
    L = sum((b - a).length for a, b in seg) or 1
    n = f1 - f0
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / n; dist = t * L; acc = 0
        for a, b in seg:
            sl = (b - a).length
            if acc + sl >= dist - 1e-6:
                u = (dist - acc) / sl if sl else 0; pos = a + (b - a) * u; dirv = b - a; break
            acc += sl
        ch.root.location = pos; ch.root.keyframe_insert("location", frame=f)
        if face and dirv.length > 0.01:
            ch.root.rotation_euler.z = math.atan2(dirv.x, -dirv.y); ch.root.keyframe_insert("rotation_euler", frame=f, index=2)
        ph = (f - f0) / cyc * 2 * math.pi; sw = math.sin(ph); cw = math.cos(ph)
        lean = -18 if run else -5; kmax = 95 if run else 55; el = -75 if run else -22
        pose(ch, f, legL=(amp_l * sw, 0, 0), legR=(-amp_l * sw, 0, 0), armL=(-amp_a * sw, 0, 4), armR=(amp_a * sw, 0, -4),
             kneeL=(6 + kmax * max(0.0, cw), 0, 0), kneeR=(6 + kmax * max(0.0, -cw), 0, 0),
             elbowL=(el - 15 * max(0.0, -sw), 0, 0), elbowR=(el - 15 * max(0.0, sw), 0, 0),
             chest=(lean, 0, 8 * sw), head=(0, 0, -4 * sw), z=abs(cw) * (0.32 if run else 0.14) - (0.2 if run else 0.06))

_talk3 = talk
def talk(ch, f0, env, nod=True):
    _talk3(ch, f0, env, nod)
    rnd = random.Random(f0 * 17 + 3); n = len(env); i = 0
    for s in (-1, 1):
        if not fcurves(ch.elbow[s]): ch.elbow[s].keyframe_insert("rotation_euler", frame=1)
    while i < n - 6:
        v = max(env[i:i + 6]) if env[i:i + 6] else 0; s = rnd.choice([-1, 1])
        e = ch.elbow[s]; e.rotation_euler.x = R(-(25 + 70 * v)); e.keyframe_insert("rotation_euler", frame=f0 + i, index=0)
        i += rnd.randint(7, 12)
    for s in (-1, 1): e = ch.elbow[s]; e.rotation_euler.x = R(-10); e.keyframe_insert("rotation_euler", frame=f0 + n + 6, index=0)

_auto_life0 = auto_life
def auto_life(ch, end, seed=0):
    _auto_life0(ch, end, seed)
    rnd = random.Random(seed + 77 + len(ch.kind))
    for s in (-1, 1):
        k = ch.knee[s]; e = ch.elbow[s]
        if not fcurves(k): k.rotation_euler.x = R(5); k.keyframe_insert("rotation_euler", frame=1)
        if not fcurves(e): e.rotation_euler.x = R(-12); e.keyframe_insert("rotation_euler", frame=1)
        add_noise(k, "rotation_euler", 0.06, 26, rnd.uniform(0, 50), idx=(0,))
        add_noise(e, "rotation_euler", 0.16, 18, rnd.uniform(0, 50), idx=(0,))

# ============================================================ RIG v4 (MS34 cartoon style): ONE-PIECE BENDY LIMBS
# Limbs are single subdivided meshes; the lower half follows the knee/elbow empty through a weighted Hook
# modifier, so the bend is smooth and nothing splits apart.
BEND_ZONE = 0.32
def _bendy_box(size, loc, mat, parent, joint_z, joint, cuts=14, name="limb"):
    sx, sy, sz = size; cx, cy, cz = loc; z0, z1 = cz - sz / 2, cz + sz / 2
    me = bpy.data.meshes.new(name); vs = []; fs = []; ring = 4
    zs = [z0 + (z1 - z0) * i / (cuts + 1) for i in range(cuts + 2)]
    for z in zs:
        for (x, y) in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)): vs.append((cx + x, cy + y, z))
    for i in range(len(zs) - 1):
        a = i * ring; b = (i + 1) * ring
        for k in range(ring): fs.append((a + k, a + (k + 1) % ring, b + (k + 1) % ring, b + k))
    fs.append((3, 2, 1, 0)); n = (len(zs) - 1) * ring; fs.append((n, n + 1, n + 2, n + 3))
    me.from_pydata(vs, [], fs); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); S().collection.objects.link(o); o.parent = parent
    vg = o.vertex_groups.new(name="low")
    for i, v in enumerate(vs):
        t = (joint_z + BEND_ZONE / 2 - v[2]) / BEND_ZONE; t = max(0.0, min(1.0, t)); w = t * t * (3 - 2 * t)
        if w > 0: vg.add([i], w, "REPLACE")
    bpy.context.view_layer.update()
    h = o.modifiers.new("bend", "HOOK"); h.object = joint; h.vertex_group = "low"
    h.matrix_inverse = joint.matrix_world.inverted() @ o.matrix_world
    bv = o.modifiers.new("b", "BEVEL"); bv.width = min(sx, sy) * 0.06; bv.segments = 1; bv.limit_method = "ANGLE"
    return o

def _split_limb(holder, joint_z, name):
    j = emp(name, (0, 0, joint_z), parent=holder)
    bpy.context.view_layer.update()
    for c in list(holder.children):
        if c is j: continue
        z0, z1 = _zspan(c)
        if z1 <= joint_z + 0.03:
            mw = c.matrix_world.copy(); c.parent = j; c.matrix_world = mw
        elif z0 < joint_z - 0.03 and c.type == "MESH" and len(c.data.vertices) == 8 and abs(c.rotation_euler.x) + abs(c.rotation_euler.y) < 1e-3:
            mb = c.matrix_basis; ps = [mb @ v.co for v in c.data.vertices]
            xs = [p.x for p in ps]; ys = [p.y for p in ps]
            size = (max(xs) - min(xs), max(ys) - min(ys), z1 - z0); loc = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (z0 + z1) / 2)
            _bendy_box(size, loc, c.data.materials[0], holder, joint_z, j)
            bpy.data.objects.remove(c, do_unlink=True)
    return j

# ---- MS34 cartoon look: Standard view + Medium High Contrast, saturated, warm
_setup_render_v3 = setup_render
def setup_render(W, H, spp, end):
    dev = _setup_render_v3(W, H, spp, end); s = S()
    s.view_settings.view_transform = "Standard"
    try: s.view_settings.look = "Medium High Contrast"
    except Exception: pass
    s.view_settings.exposure = 0.15
    return dev
