"""DOOMSDAY episode engine (Blender 5.x). Characters with rigs, sets, effects, camera, render."""
import bpy, math, random, os, sys, json, mathutils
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
    """pixel-noise material (cached)"""
    if name in MATS: return MATS[name]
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
    amp_l, amp_a = (48, 55) if run else (30, 28)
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
        lean = -14 if run else -3
        pose(ch, f, legL=(amp_l * sw, 0, 0), legR=(-amp_l * sw, 0, 0), armL=(-amp_a * sw, 0, 4), armR=(amp_a * sw, 0, -4),
             chest=(lean, 0, 4 * sw), z=abs(math.cos(ph)) * (0.16 if run else 0.07) - (0.1 if run else 0.03))

def idle(ch, f0, f1, seed=0):
    rnd = random.Random(seed + hash(ch.kind) % 100)
    for f in range(f0, f1 + 1, 24):
        b = math.sin((f - f0) / 48 * 2 * math.pi)
        ch.chest.rotation_euler.x = R(-1.5 * b); ch.chest.keyframe_insert("rotation_euler", frame=f, index=0)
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
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler() if d.length > 1e-4 else (0, 0, 0)
            o.scale = (w if g > 0 else 1e-4, w if g > 0 else 1e-4, max(d.length, 1e-4))
            for pth in ("location", "rotation_euler", "scale"): o.keyframe_insert(pth, frame=f)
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

def facade_mat(name, wall, win, lit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); br = n.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*c8(win), 1); br.inputs["Color2"].default_value = (*c8(tuple(int(v * 0.8) for v in win)), 1)
    br.inputs["Mortar"].default_value = (*c8(wall), 1); br.inputs["Scale"].default_value = 0.55; br.inputs["Mortar Size"].default_value = 0.35
    br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.4; br.offset = 0.0
    l.new(tc.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    if lit:
        mt = n.new("ShaderNodeMath"); mt.operation = "SUBTRACT"; mt.inputs[0].default_value = 1.0; l.new(br.outputs["Fac"], mt.inputs[1])
        mm = n.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = lit; l.new(mt.outputs[0], mm.inputs[0])
        b.inputs["Emission Color"].default_value = (*c8((255, 210, 140)), 1); l.new(mm.outputs[0], b.inputs["Emission Strength"])
    MATS[name] = m; return m

BWALLS = [(200, 190, 170), (170, 120, 100), (150, 160, 175), (220, 210, 190), (120, 110, 105), (190, 150, 120)]
def building(loc, w, d, h, seed, lit=0.0):
    rnd = random.Random(seed); wall = rnd.choice(BWALLS)
    fm = facade_mat(f"fac{wall}{lit}", wall, (70, 100, 140), lit)
    o = box((w, d, h), (loc[0], loc[1], h / 2), fm, bevel=False, name="bld")
    box((w + 0.3, d + 0.3, 0.4), (loc[0], loc[1], h + 0.2), M(f"roof{wall}", tuple(int(v * 0.6) for v in wall)), bevel=False)
    if rnd.random() < 0.5: box((1.2, 1.2, 1.0), (loc[0] + rnd.uniform(-w / 4, w / 4), loc[1] + rnd.uniform(-d / 4, d / 4), h + 0.9), M("roofbox", (90, 90, 95)), bevel=False)
    return o

def ground(size=200, rgb=(95, 95, 100), z=0.0, scale=1.0, name="ground"):
    return box((size, size, 1), (0, 0, z - 0.5), M(name, rgb, 0.12, scale, 0.85), bevel=False)

def tree(loc, seed=0, s=1.0):
    rnd = random.Random(seed)
    box((0.5 * s, 0.5 * s, 2.4 * s), (loc[0], loc[1], 1.2 * s), M("trunk", (110, 75, 45)), bevel=False)
    for i in range(4):
        box((2.4 * s, 2.4 * s, 1.0 * s), (loc[0] + rnd.uniform(-0.3, 0.3), loc[1] + rnd.uniform(-0.3, 0.3), (2.6 + i * 0.75) * s), M("leaves", (60, 150, 60), 0.2), bevel=False)

def city(center=(0, 0), radius=60, avoid=12, seed=1, lit=0.0, block=11, street_rgb=(85, 85, 92)):
    """grid city around center, keeping a clear plaza of radius `avoid`."""
    rnd = random.Random(seed); objs = []
    ground(400, street_rgb, name="street")
    for gx in range(-radius, radius + 1, block):
        for gy in range(-radius, radius + 1, block):
            x, y = center[0] + gx, center[1] + gy
            if math.hypot(gx, gy) < avoid: continue
            if rnd.random() < 0.08: tree((x, y), rnd.randint(0, 99), 1.2); continue
            w = rnd.uniform(6, 8.5); d = rnd.uniform(6, 8.5); h = rnd.choice([8, 10, 12, 14, 18, 22, 26])
            objs.append(building((x, y), w, d, h, rnd.randint(0, 999), lit))
    return objs

def plaza(center=(0, 0), r=12):
    box((2 * r, 2 * r, 0.2), (center[0], center[1], 0.1), M("plazastone", (175, 170, 160), 0.18, 2, 0.8), bevel=False)
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * math.pi
        x, y = center[0] + (r + 1) * math.cos(a), center[1] + (r - 1) * math.sin(a)
        box((0.25, 0.25, 4), (x, y, 2.2), M("lamp", (40, 40, 45)), bevel=False)
        box((0.6, 0.6, 0.5), (x, y, 4.3), E("lampglow", (255, 220, 160), 3), bevel=False)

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
