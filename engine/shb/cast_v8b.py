"""TheBlockSecrets cast in the OLD MS15-MS34 style (Pip, Rocky, Grandpa, Bolt, Kai).
- Minecraft scale: 1 block = 1 unit; Pip ~1.5, Rocky ~2.1 units tall (UNIT factor below).
- 8x8 chunky pixel face; mouth = swappable 8x8 pixel sheet per expression; blink sheet; thick 3D brows.
expr(ch, frame, "neutral"|"happy"|"laugh"|"smirk"|"sad"|"worried"|"angry"|"shock"|"focus"|"talk")"""
from eng import *
import eng

UNIT = 0.46   # Minecraft ratio: 1 block = 1 unit; Pip ~1.5, Rocky ~2.15 blocks tall
eng.PAL.update({
    "pip":     dict(suit=(40, 120, 215), arm=(40, 120, 215), leg=(42, 52, 120), boot=(225, 225, 230), glove=(238, 190, 150), belt=(42, 52, 120)),
    "rocky":   dict(suit=(210, 36, 30), arm=(165, 98, 58), leg=(92, 52, 30), boot=(52, 32, 20), glove=(165, 98, 58), belt=(70, 40, 24)),
    "grandpa": dict(suit=(84, 168, 60), arm=(84, 168, 60), leg=(112, 88, 66), boot=(70, 50, 35), glove=(236, 200, 168), belt=(70, 50, 35)),
    "bolt":    dict(suit=(118, 38, 190), arm=(118, 38, 190), leg=(30, 28, 38), boot=(240, 240, 240), glove=(246, 226, 186), belt=(30, 28, 38)),
    "kai":     dict(suit=(250, 200, 40), arm=(250, 200, 40), leg=(130, 80, 40), boot=(90, 55, 30), glove=(226, 172, 124), belt=(130, 80, 40)),
})
eng.SKINS.update({"pip": (238, 190, 150), "rocky": (165, 98, 58), "grandpa": (236, 200, 168), "bolt": (246, 226, 186), "kai": (226, 172, 124)})
HAIR = {"pip": (110, 66, 34), "rocky": (34, 24, 18), "grandpa": (236, 236, 230), "bolt": (70, 40, 30), "kai": (235, 120, 30)}
CAST_SCALE = {"pip": 0.78, "rocky": 1.12, "grandpa": 0.95, "bolt": 0.95, "kai": 0.9}
EXPRS = ("neutral", "happy", "laugh", "smirk", "sad", "worried", "angry", "shock", "focus", "talk")

def _swap_mat(holder, old, new):
    for o in holder.children_recursive:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == old: o.data.materials[0] = new

def PLAID(name):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(A + f"plaid_{name}.png"); t.interpolation = "Closest"; t.projection = "BOX"
    l.new(tc.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs[0]); l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7; MATS[name] = m; return m

def _sheet(name, file):
    m = IMG(name, file, alpha=True)
    try: m.blend_method = "CLIP"
    except Exception: pass
    return m

def _face2(ch, tex, hair_back=True, hair_top=True):
    h = ch.head; skin = eng.SKINS[tex]; sk = M("skin_" + tex, skin, 0.06, 8, 0.6)
    box((0.9, 0.9, 0.9), (0, 0, 0.45), sk, parent=h)
    plane(0.9, 0.9, (0, -0.452, 0.45), IMG("face_" + tex, f"face_{tex}.png"), parent=h)
    hm = M("hair_" + tex, HAIR[tex], 0.18, 8, 0.7)
    if hair_top: box((0.96, 0.96, 0.14), (0, 0.02, 0.88), hm, parent=h)
    if hair_back: box((0.96, 0.2, 0.8), (0, 0.39, 0.5), hm, parent=h)
    if hair_top:
        for s in (-1, 1): box((0.05, 0.75, 0.3), (0.465 * s, 0.08, 0.72), hm, parent=h, bevel=False)
    ch.mouths = {}
    for k in EXPRS:
        p = plane(0.9, 0.9, (0, -0.4545, 0.45), _sheet(f"mouth_{tex}_{k}", f"mouth_{tex}_{k}.png"), parent=h)
        p.scale = (1, 1, 1) if k == "neutral" else (0.001, 0.001, 0.001); ch.mouths[k] = p
    ch.blinkp = plane(0.9, 0.9, (0, -0.4555, 0.45), _sheet("blink_" + tex, f"blink_{tex}.png"), parent=h); ch.blinkp.scale = (0.001,) * 3
    bm = M("brow_" + tex, dk3(HAIR[tex]) if tex != "grandpa" else (215, 215, 210), 0.1, 8, 0.6)
    ch.brows = {}   # Minecraft-skin style: brows are pixels in the expression sheet (no 3D brows)
    for s in ():
        piv = emp(tex + "_brow", (0.17 * s, -0.47, 0.545), parent=h)
        box((0.19, 0.05, 0.05), (0, 0, 0), bm, parent=piv, bevel=False); ch.brows[s] = piv
    ch.mouth = None; ch.lids = []; ch.cur_expr = "neutral"

def dk3(c): return tuple(int(v * 0.8) for v in c)

def _pip(self):
    _face2(self, "pip", hair_top=False)
    for s in (-1, 1): box((0.04, 0.6, 0.25), (0.465 * s, 0.12, 0.7), M("hair_pip", HAIR["pip"], 0.18, 8, 0.7), parent=self.head, bevel=False)
    cap = M("pip_cap", (60, 175, 60), 0.12, 8, 0.5)
    box((0.98, 0.98, 0.24), (0, 0.01, 0.92), cap, parent=self.head); box((0.7, 0.36, 0.07), (0, -0.62, 0.83), cap, parent=self.head)
    for s in (-1, 1): box((0.06, 0.06, 0.5), (0.18 * s, -0.33, 1.25), M("pip_string", (245, 245, 245)), parent=self.chest, bevel=False)
    box((0.7, 0.06, 0.3), (0, -0.33, 0.45), M("pip_pocket", (30, 100, 190)), parent=self.chest, bevel=False)
    box((1.26, 0.7, 0.3), (0, 0.05, 1.62), M("pip_hood", (30, 104, 195)), parent=self.chest, bevel=False)

def _rocky(self):
    _face2(self, "rocky")
    pl = PLAID("rocky")
    _swap_mat(self.chest, self.p["suit"], pl)
    for s in (-1, 1): box((0.46, 0.46, 0.55), (0, 0, -0.2), pl, parent=self.arm[s])   # short plaid sleeves, skin forearms
    box((0.3, 0.06, 0.25), (0, -0.33, 1.55), M("rocky_neck", (165, 98, 58)), parent=self.chest, bevel=False)

def _grandpa(self):
    _face2(self, "grandpa")
    pl = PLAID("grandpa")
    _swap_mat(self.chest, self.p["suit"], pl)
    for s in (-1, 1): _swap_mat(self.arm[s], self.p["arm"], pl)
    st = M("straw", (236, 200, 90), 0.2, 10, 0.8); band = M("hatband", (200, 40, 35))
    box((1.5, 1.5, 0.07), (0, 0, 0.97), st, parent=self.head); box((0.96, 0.96, 0.32), (0, 0, 1.13), st, parent=self.head)
    box((0.98, 0.98, 0.09), (0, 0, 1.02), band, parent=self.head, bevel=False)

def _bolt(self):
    _face2(self, "bolt")
    for s in (-1, 1): box((0.06, 0.06, 0.55), (0.18 * s, -0.33, 1.22), M("bolt_string", (245, 245, 245)), parent=self.chest, bevel=False)
    box((1.26, 0.7, 0.3), (0, 0.05, 1.62), M("bolt_hood", (100, 30, 165)), parent=self.chest, bevel=False)

def _kai(self):
    _face2(self, "kai")
    ov = M("kai_overall", (130, 80, 40), 0.12, 8, 0.6)
    box((1.24, 0.66, 0.32), (0, 0, 0.16), ov, parent=self.chest, bevel=False)
    box((0.62, 0.04, 0.6), (0, -0.33, 0.55), ov, parent=self.chest, bevel=False)
    for x in (-0.3, 0.3):
        box((0.14, 0.04, 0.75), (x, -0.33, 1.2), ov, parent=self.chest, bevel=False); box((0.14, 0.04, 1.1), (x, 0.33, 1.0), ov, parent=self.chest, bevel=False)
    box((0.98, 0.98, 0.14), (0, 0, 0.83), M("kai_goggle_band", (190, 60, 30)), parent=self.head, bevel=False)
    for s in (-1, 1): box((0.26, 0.1, 0.2), (0.22 * s, -0.5, 0.83), M("kai_goggle", (120, 225, 240), 0.05, 4, 0.2), parent=self.head, bevel=False)

for _k, _fn in (("pip", _pip), ("rocky", _rocky), ("grandpa", _grandpa), ("bolt", _bolt), ("kai", _kai)):
    setattr(Char, "_" + _k, _fn)

def cast(kind, loc=(0, 0, 0), rotz=0):
    c = Char(kind, loc, rotz, CAST_SCALE.get(kind, 1.0) * UNIT); rest(c, 1); return c

# ---------------------------------------------------------------- expressions (pixel mouth swap + 3D brows)
BROW = {  # (rot_y deg for left brow; right mirrored, dz)
    "neutral": (0, 0.0), "happy": (-4, 0.02), "laugh": (-5, 0.03), "smirk": (6, 0.0), "sad": (-16, 0.02),
    "worried": (-14, 0.03), "angry": (16, -0.015), "shock": (-2, 0.05), "focus": (9, -0.01), "talk": (0, 0.01)}
def _keyconst(o, path, f):
    o.keyframe_insert(path, frame=f)
def expr(ch, f, name, ease_in=3):
    if not hasattr(ch, "mouths"): return
    for k, p in ch.mouths.items():
        if not (p.animation_data and p.animation_data.action): p.keyframe_insert("scale", frame=1)
        p.scale = (1, 1, 1) if k == name else (0.001, 0.001, 0.001); p.keyframe_insert("scale", frame=f)
    by, bz = BROW[name]
    for s, b in ch.brows.items():
        if not (b.animation_data and b.animation_data.action): b.keyframe_insert("location", frame=1); b.keyframe_insert("rotation_euler", frame=1)
        if f - ease_in > 1: b.keyframe_insert("location", frame=f - ease_in); b.keyframe_insert("rotation_euler", frame=f - ease_in)
        b.rotation_euler.y = R(by * (1 if s < 0 else -1)); b.location.z = 0.545 + bz
        b.keyframe_insert("rotation_euler", frame=f); b.keyframe_insert("location", frame=f)

def emote(ch, f, name, dur, after="neutral"):
    expr(ch, f, name); expr(ch, f + dur, after)

def blink(ch, frames):
    if not hasattr(ch, "blinkp"): return
    p = ch.blinkp
    if not (p.animation_data and p.animation_data.action): p.keyframe_insert("scale", frame=1)
    for f in frames:
        p.scale = (1, 1, 1); p.keyframe_insert("scale", frame=f); p.scale = (0.001,) * 3; p.keyframe_insert("scale", frame=f + 3)
eng.blink = blink

def _const_all(ch):
    for p in list(getattr(ch, "mouths", {}).values()) + ([ch.blinkp] if hasattr(ch, "blinkp") else []):
        for fc in eng.fcurves(p):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

_auto_life_prev = eng.auto_life
def _auto_life_cast(ch, end, seed=0):
    _auto_life_prev(ch, end, seed)
    if hasattr(ch, "blinkp"):
        rnd = random.Random(len(ch.kind) * 11 + seed)
        have = [kp.co[0] for fc in eng.fcurves(ch.blinkp) for kp in fc.keyframe_points if kp.co[0] > 1]
        if not have:
            blink(ch, list(range(rnd.randint(8, 30), max(9, end - 4), rnd.randint(55, 85))))
        _const_all(ch)
eng.auto_life = _auto_life_cast


def PLANKS(name="planks_w", tint=(1.45, 1.12, 0.7)):
    """MS34 floor/wall planks: golden oak with per-block light/dark variation (the old look)"""
    if name in MATS: return MATS[name]
    m = BLK(name, "planks", tint=tint); n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    g = n.new("ShaderNodeNewGeometry"); sn = n.new("ShaderNodeVectorMath"); sn.operation = "SNAP"; sn.inputs[1].default_value = (1, 1, 1)
    l.new(g.outputs["Position"], sn.inputs[0]); wn = n.new("ShaderNodeTexWhiteNoise"); l.new(sn.outputs[0], wn.inputs[0])
    mr = n.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.72; mr.inputs[4].default_value = 1.18; l.new(wn.outputs["Value"], mr.inputs[0])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    l.new(src, mx.inputs[6]); cr = n.new("ShaderNodeCombineXYZ")
    for i in range(3): l.new(mr.outputs[0], cr.inputs[i])
    l.new(cr.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs["Base Color"])
    return m

# ---- MS34 day sky: pale cyan zenith -> warm white horizon (no birds); other kinds unchanged
_world_sky_eng = eng.world_sky
def world_sky(kind="day", strength=1.0):
    if kind != "day": return _world_sky_eng(kind, strength)
    w = bpy.data.worlds.new("ms34sky"); S().world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    bg = n["Background"]; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0])
    nv = n.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"; l.new(tc.outputs["Generated"], nv.inputs[0])
    sz = n.new("ShaderNodeSeparateXYZ"); l.new(nv.outputs[0], sz.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*c8((246, 240, 222)), 1)
    cr.elements[1].position = 0.55; cr.elements[1].color = (*c8((110, 185, 235)), 1)
    l.new(sz.outputs[2], ramp.inputs[0]); l.new(ramp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w
eng.world_sky = world_sky
