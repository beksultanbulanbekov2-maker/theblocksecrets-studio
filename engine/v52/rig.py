"""v5 RIG: Minecraft-proportion characters with a real Armature and ONE skinned body mesh.
Limbs are ring-subdivided 4x12x4 px tubes skinned with smooth weights -> elbows/knees/spine BEND smoothly
(dual-quaternion, no gaps, no segment seams). Clean flat colours (no noise). 16x16 friendly pixel face sheets.

Proportions (px, 32 px = character height): legs 4x12x4, torso 8x12x4, arms 4x12x4, head 8x8x8.
Armature space: character faces -Y, +X = character's LEFT. Bones:
 hips, spine, chest, neck, head, upperarm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R
"""
import bpy, math, os
from mathutils import Vector as V, Matrix, Quaternion
from core import *

# ------------------------------------------------------------------ identities (same as shb/cast.py)
SPEC = {
    "pip": dict(h=1.5, skin=(242, 200, 160), hair=(110, 66, 34),
                torso=[(12, 13, (36, 104, 196)), (13, 24, (40, 120, 215))],
                arm=[(12, 14.2, "skin"), (14.2, 15, (36, 108, 200)), (15, 24, (40, 120, 215))],
                leg=[(0, 1.7, (236, 236, 240)), (1.7, 12, (42, 52, 120))]),
    "rocky": dict(h=2.15, skin=(170, 96, 52), hair=(34, 24, 18),
                  torso=[(12, 13, (40, 40, 46)), (13, 18.6, (70, 92, 125)), (18.6, 19.8, (250, 205, 40)), (19.8, 24, (70, 92, 125))],
                  arm=[(12, 14.2, "skin"), (14.2, 15.4, (250, 205, 40)), (15.4, 24, (70, 92, 125))],
                  leg=[(0, 1.9, (60, 40, 25)), (1.9, 12, (58, 62, 74))]),
    "grandpa": dict(h=1.8, skin=(240, 204, 172), hair=(236, 236, 230),
                    torso=[(12, 13, (70, 50, 35)), (13, 24, "check")],
                    arm=[(12, 14.2, "skin"), (14.2, 24, "check")],
                    leg=[(0, 1.8, (70, 50, 35)), (1.8, 12, (112, 88, 66))]),
    "kai": dict(h=1.6, skin=(226, 170, 120), hair=(235, 120, 30),
                torso=[(12, 17, (130, 80, 40)), (17, 24, (250, 200, 40))],
                arm=[(12, 14.2, "skin"), (14.2, 24, (250, 200, 40))],
                leg=[(0, 1.8, (90, 55, 30)), (1.8, 12, (130, 80, 40))]),
    "bolt": dict(h=1.7, skin=(250, 236, 190), hair=(70, 40, 30),
                 torso=[(12, 13, (100, 30, 165)), (13, 24, (118, 38, 190))],
                 arm=[(12, 14.2, "skin"), (14.2, 15, (100, 30, 165)), (15, 24, (118, 38, 190))],
                 leg=[(0, 1.7, (240, 240, 240)), (1.7, 12, (30, 28, 38))]),
    "steve": dict(h=1.8, skin=(192, 138, 98), hair=(58, 38, 22),
                  torso=[(12, 24, (28, 168, 176))], arm=[(12, 19, "skin"), (19, 24, (28, 168, 176))],
                  leg=[(0, 2, (62, 62, 68)), (2, 12, (52, 48, 150))]),
    "herobrine": dict(h=1.8, skin=(164, 128, 106), hair=(48, 32, 19),
                      torso=[(12, 24, (12, 110, 116))], arm=[(12, 19, "skin"), (19, 24, (12, 110, 116))],
                      leg=[(0, 2, (52, 52, 56)), (2, 12, (42, 39, 122))]),
}
# v5.1 cartoon: brighter, more saturated albedo (MS34-like warmth); expression -> (mouth, brow, eyes, brow lift in face px)
SPEC51 = {
    "pip": dict(skin=(250, 206, 164), hair=(120, 70, 34), cap=(70, 196, 64),
                torso=[(12, 13, (30, 110, 220)), (13, 24, (44, 132, 240))],
                arm=[(12, 14.2, "skin"), (14.2, 15, (30, 112, 224)), (15, 24, (44, 132, 240))],
                leg=[(0, 1.7, (245, 245, 250)), (1.7, 12, (46, 60, 150))]),
    "rocky": dict(skin=(184, 104, 56), hair=(40, 26, 18), cap=(255, 132, 24),
                  torso=[(12, 13, (44, 44, 52)), (13, 18.6, (72, 104, 150)), (18.6, 19.8, (255, 212, 40)), (19.8, 24, (72, 104, 150))],
                  arm=[(12, 14.2, "skin"), (14.2, 15.4, (255, 212, 40)), (15.4, 24, (72, 104, 150))],
                  leg=[(0, 1.9, (70, 46, 28)), (1.9, 12, (62, 68, 84))]),
}
EX51 = {"neutral": ("neutral", "neutral", "open", 0.0), "smile": ("smile", "neutral", "open", 0.15),
        "happy": ("happy", "up", "open", 0.3), "grin": ("grin", "up", "open", 0.45), "laugh": ("laugh", "up", "happy", 0.5),
        "laugh2": ("laugh2", "up", "happy", 0.35), "oh": ("oh", "up", "open", 0.7), "shock": ("shock", "up", "open", 1.1),
        "worried": ("worried", "sad", "open", 0.45), "sad": ("sad", "sad", "open", 0.2), "smirk": ("smirk", "arch", "open", 0.2),
        "talk": ("talk", "neutral", "open", 0.1), "focus": ("focus", "angry", "open", -0.2), "angry": ("angry", "angry", "open", -0.4)}
# v5.2 CARTOON: flat, saturated, brighter albedo; bigger head (HEAD52) and big 4x5 eyes (mkassets52.py)
SPEC52 = {
    "pip": dict(skin=(255, 210, 166), hair=(124, 70, 30), cap=(64, 210, 60), hood=(26, 110, 235), pocket=(30, 104, 222),
                torso=[(12, 13, (26, 112, 238)), (13, 24, (40, 140, 255))],
                arm=[(12, 14.2, "skin"), (14.2, 15, (26, 114, 240)), (15, 24, (40, 140, 255))],
                leg=[(0, 1.7, (250, 250, 255)), (1.7, 12, (44, 62, 170))]),
    "rocky": dict(skin=(190, 106, 56), hair=(42, 26, 16), cap=(255, 136, 20), lamp=(255, 240, 150), zip=(50, 72, 112),
                  torso=[(12, 13, (44, 44, 54)), (13, 18.6, (70, 112, 172)), (18.6, 19.8, (255, 214, 30)), (19.8, 24, (70, 112, 172))],
                  arm=[(12, 14.2, "skin"), (14.2, 15.4, (255, 214, 30)), (15.4, 24, (70, 112, 172))],
                  leg=[(0, 1.9, (76, 48, 26)), (1.9, 12, (60, 70, 92))]),
}
HEAD52 = 1.12          # cartoon head scale (pivot at the neck; face planes + hat follow the bone)
MOUTHS51 = ("neutral", "smile", "happy", "grin", "laugh", "laugh2", "oh", "shock", "worried", "sad", "smirk", "talk", "focus", "angry")
BROWS51 = ("neutral", "up", "sad", "angry", "arch")
EX52 = dict(EX51); EX52.update({"eek": ("eek", "sad", "open", 0.9), "phew": ("phew", "up", "happy", 0.25),
                                "relief": ("smile", "up", "happy", 0.2)})
MOUTHS52 = MOUTHS51 + ("eek", "phew")
EXPRS = ("neutral", "happy", "laugh", "smirk", "sad", "worried", "angry", "shock", "focus", "talk", "oh")
PUPILS = ("C", "L", "R", "U")

# joints (px)
HIP_Z, KNEE_Z, ANKLE_Z = 12.0, 6.2, 2.0
SHOULDER_Z, ELBOW_Z, WRIST_Z = 22.0, 17.6, 14.2
NECK_Z = 24.0


def _ss(e0, e1, x):
    if e0 == e1: return 1.0 if x >= e0 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)


class MeshBuilder:
    def __init__(self, px):
        self.px = px; self.verts = []; self.faces = []; self.fmat = []; self.w = []; self.mats = []; self.ftag = []; self.tag = None

    def mat(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)

    def _v(self, p, wfn):
        self.verts.append(V(p) * self.px); self.w.append(wfn(p)); return len(self.verts) - 1

    def tube(self, x0, x1, y0, y1, zs, mat_at, wfn, cap_top=True, cap_bot=True):
        rings = []
        for z in zs:
            rings.append([self._v((x0, y0, z), wfn), self._v((x1, y0, z), wfn), self._v((x1, y1, z), wfn), self._v((x0, y1, z), wfn)])
        for i in range(len(rings) - 1):
            a, b = rings[i], rings[i + 1]; mi = self.mat(mat_at(0.5 * (zs[i] + zs[i + 1])))
            for k in range(4):
                k2 = (k + 1) % 4
                self.faces.append((a[k], a[k2], b[k2], b[k])); self.fmat.append(mi); self.ftag.append(self.tag)
        if cap_bot: self.faces.append(tuple(reversed(rings[0]))); self.fmat.append(self.mat(mat_at(zs[0] + 1e-3))); self.ftag.append(self.tag)
        if cap_top: self.faces.append(tuple(rings[-1])); self.fmat.append(self.mat(mat_at(zs[-1] - 1e-3))); self.ftag.append(self.tag)

    def box(self, c, s, mat, wfn):
        x0, x1 = c[0] - s[0] / 2, c[0] + s[0] / 2; y0, y1 = c[1] - s[1] / 2, c[1] + s[1] / 2
        self.tube(x0, x1, y0, y1, [c[2] - s[2] / 2, c[2] + s[2] / 2], lambda z: mat, wfn)

    def build(self, name, bones):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in self.verts], [], self.faces); me.update()
        for m in self.mats: me.materials.append(m)
        for i, p in enumerate(me.polygons): p.material_index = self.fmat[i]; p.use_smooth = False
        ob = link(bpy.data.objects.new(name, me))
        groups = {b: ob.vertex_groups.new(name=b) for b in bones}
        for i, wd in enumerate(self.w):
            tot = sum(wd.values()) or 1.0
            for b, wv in wd.items():
                if wv > 1e-4: groups[b].add([i], wv / tot, "REPLACE")
        return ob


def zs_for(z0, z1, joints, bands, dense=2.2, step=0.45, coarse=1.5):
    s = {z0, z1}
    for (a, b, _) in bands: s.add(a); s.add(b)
    for j in joints:
        k = -dense
        while k <= dense + 1e-6:
            if z0 < j + k < z1: s.add(round(j + k, 4))
            k += step
    out = sorted(s); fin = [out[0]]
    for z in out[1:]:
        while z - fin[-1] > coarse + 1e-6: fin.append(fin[-1] + coarse)
        if z - fin[-1] > 0.05: fin.append(z)
    return fin


class Char:
    """Char(kind, loc=(x,y), yaw_deg). Root = armature object (location/yaw keyed by anim.bake)."""
    def __init__(self, kind, loc=(0, 0), yaw=0.0, name=None, style="v5", skinvar="B"):
        self.kind = kind; self.style = style; self.skinvar = skinvar
        sp = dict(SPEC[kind])
        if style == "v51": sp.update(SPEC51.get(kind, {}))
        if style in ("v52", "v53"): sp.update(SPEC52.get(kind, {}))
        self.sp = sp; self.head_s = HEAD52 if style == "v52" else 1.0
        self.rough, self.spec = (0.78, 0.12) if style == "v52" else (0.62, 0.25)
        self.px = px = sp["h"] / 32.0; self.name = name or kind
        self.skin = FLAT(f"{kind}_{style}_skin", sp["skin"], 0.6 if style != "v52" else 0.8, 0.25 if style != "v52" else 0.1)
        self._mats = {}
        self._build_armature()
        if style == "v53": self._build_body53(); self._build_face53()
        else: self._build_body()
        if style == "v53": pass
        elif style == "v52": self._build_face52()
        elif style == "v51": self._build_face51()
        else: self._build_face()
        self.arm.location = (loc[0], loc[1], 0); self.arm.rotation_euler = (0, 0, R(yaw))
        self.cur = {"expr": "neutral", "pupil": "C"}

    # ---------------------------------------------------------- materials
    def m(self, c):
        if c == "skin": return self.skin
        if c == "check": return FLAT("grandpa_flat", (76, 156, 56))  # no pattern (user rule)
        key = f"{self.kind}_{c[0]}_{c[1]}_{c[2]}" + ("_52" if self.style == "v52" else "")
        return FLAT(key, c, self.rough, self.spec)

    # ---------------------------------------------------------- armature
    def _build_armature(self):
        px = self.px
        ad = bpy.data.armatures.new(self.name + "_rig"); ad.display_type = "STICK"
        self.arm = arm = link(bpy.data.objects.new(self.name, ad))
        bpy.context.view_layer.objects.active = arm; arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        eb = ad.edit_bones
        def B(n, h, t, parent=None):
            b = eb.new(n); b.head = V(h) * px; b.tail = V(t) * px
            if parent: b.parent = eb[parent]; b.use_connect = False
            return b
        B("hips", (0, 0, HIP_Z), (0, 0, 15))
        B("spine", (0, 0, 15), (0, 0, 19), "hips")
        B("chest", (0, 0, 19), (0, 0, NECK_Z), "spine")
        B("neck", (0, 0, NECK_Z - 0.6), (0, 0, NECK_Z + 0.4), "chest")
        B("head", (0, 0, NECK_Z), (0, 0, 32), "neck")
        B("hat", (0, 0, 31), (0, 0, 34), "head")
        for s, sd in ((1, "L"), (-1, "R")):
            B("upperarm." + sd, (6 * s, 0, SHOULDER_Z), (6 * s, 0.05, ELBOW_Z), "chest")
            B("forearm." + sd, (6 * s, 0.05, ELBOW_Z), (6 * s, 0, WRIST_Z), "upperarm." + sd)
            B("hand." + sd, (6 * s, 0, WRIST_Z), (6 * s, 0, 12), "forearm." + sd)
            B("thigh." + sd, (2 * s, 0, HIP_Z), (2 * s, 0, KNEE_Z), "hips")
            B("shin." + sd, (2 * s, 0, KNEE_Z), (2 * s, 0, ANKLE_Z), "thigh." + sd)
            B("foot." + sd, (2 * s, 0, ANKLE_Z), (2 * s, -2, ANKLE_Z), "shin." + sd)
        bpy.ops.object.mode_set(mode="OBJECT")
        self.bones = [b.name for b in ad.bones]
        self.rest = {b.name: b.matrix_local.copy() for b in ad.bones}
        for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
        # lengths (blocks) for IK
        self.L_thigh = (HIP_Z - KNEE_Z) * px; self.L_shin = (KNEE_Z - ANKLE_Z) * px

    # ---------------------------------------------------------- body (ONE skinned mesh)
    def _build_body(self):
        sp = self.sp; px = self.px; mb = MeshBuilder(px)
        band = lambda bands: (lambda z: self.m(next((c for (a, b, c) in bands if a - 1e-6 <= z <= b + 1e-6), bands[-1][2])))

        def leg_w(sd):
            def f(p):
                z = p[2]; s1 = _ss(KNEE_Z + 1.3, KNEE_Z - 1.3, z); s2 = _ss(ANKLE_Z + 0.25, ANKLE_Z - 0.25, z)
                return {"thigh." + sd: 1 - s1, "shin." + sd: s1 * (1 - s2), "foot." + sd: s1 * s2}
            return f

        def arm_w(sd):
            def f(p):
                z = p[2]; s1 = _ss(ELBOW_Z + 1.3, ELBOW_Z - 1.3, z); s2 = _ss(WRIST_Z + 0.35, WRIST_Z - 0.35, z)
                return {"upperarm." + sd: 1 - s1, "forearm." + sd: s1 * (1 - s2), "hand." + sd: s1 * s2}
            return f

        def torso_w(p):
            z = p[2]; s1 = _ss(15 - 1.6, 15 + 1.6, z); s2 = _ss(19 - 1.6, 19 + 1.6, z)
            return {"hips": 1 - s1, "spine": s1 * (1 - s2), "chest": s1 * s2}
        self.torso_w, self.arm_w, self.leg_w = torso_w, arm_w, leg_w
        head_w = lambda p: {"head": 1.0}
        self.head_w = head_w
        self.hat_w = lambda p: {"hat": 1.0}

        for s, sd in ((1, "L"), (-1, "R")):
            x0, x1 = (0.0, 4.0) if s > 0 else (-4.0, 0.0)
            mb.tube(x0, x1, -2, 2, zs_for(0, 12, [KNEE_Z, ANKLE_Z], sp["leg"]), band(sp["leg"]), leg_w(sd))
            ax0, ax1 = (4.0, 8.0) if s > 0 else (-8.0, -4.0)
            mb.tube(ax0, ax1, -2, 2, zs_for(12, 24, [ELBOW_Z, WRIST_Z], sp["arm"]), band(sp["arm"]), arm_w(sd))
        mb.tube(-4, 4, -2, 2, zs_for(12, 24, [15, 19], sp["torso"], dense=2.0, step=0.8), band(sp["torso"]), torso_w)
        mb.box((0, 0, 28), (8, 8, 8), self.skin, head_w)
        self.mb = mb
        getattr(self, "_dress_" + self.kind)(mb)
        bones = self.bones
        self.body = ob = mb.build(self.name + "_body", bones)
        ob.parent = self.arm
        bv = ob.modifiers.new("bevel", "BEVEL"); bv.width = 0.22 * px; bv.segments = 2; bv.limit_method = "ANGLE"
        bv.angle_limit = R(40); bv.harden_normals = False
        am = ob.modifiers.new("rig", "ARMATURE"); am.object = self.arm; am.use_deform_preserve_volume = True
        if self.kind == "grandpa": ob.add_rest_position_attribute = True

    # ---------------------------------------------------------- v5.3 Minecraft player skin (mkskin53.py)
    def _build_body53(self):
        """same skinned block body, but ONE pixel-skin material (64x64 atlas, classic layout, Closest) with per-face UVs
        computed from rest-space px coordinates; outfit = textured hat-layer voxels (cap / helmet / brim / lamp). No bevel."""
        import mkskin53 as SK
        px = self.px; mb = MeshBuilder(px); k = self.kind
        img = A + "skin53" + os.sep + f"{k}_atlas.png"
        name = f"skin53_{k}"
        if name in MATS: mat = MATS[name]
        else:
            mat = bpy.data.materials.new(name); mat.use_nodes = True; n = mat.node_tree.nodes; l = mat.node_tree.links
            b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); import core as _cc; t.image = _cc._img(img); t.interpolation = "Closest"
            l.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85
            try: b.inputs["Specular IOR Level"].default_value = 0.08
            except Exception: pass
            MATS[name] = mat
        one = lambda z: mat
        self.build_weights_only = True
        # weights (same as _build_body)
        def leg_w(sd):
            def f(p):
                z = p[2]; s1 = _ss(KNEE_Z + 1.3, KNEE_Z - 1.3, z); s2 = _ss(ANKLE_Z + 0.25, ANKLE_Z - 0.25, z)
                return {"thigh." + sd: 1 - s1, "shin." + sd: s1 * (1 - s2), "foot." + sd: s1 * s2}
            return f
        def arm_w(sd):
            def f(p):
                z = p[2]; s1 = _ss(ELBOW_Z + 1.3, ELBOW_Z - 1.3, z); s2 = _ss(WRIST_Z + 0.35, WRIST_Z - 0.35, z)
                return {"upperarm." + sd: 1 - s1, "forearm." + sd: s1 * (1 - s2), "hand." + sd: s1 * s2}
            return f
        def torso_w(p):
            z = p[2]; s1 = _ss(15 - 1.6, 15 + 1.6, z); s2 = _ss(19 - 1.6, 19 + 1.6, z)
            return {"hips": 1 - s1, "spine": s1 * (1 - s2), "chest": s1 * s2}
        self.torso_w, self.arm_w, self.leg_w = torso_w, arm_w, leg_w
        self.head_w = head_w = lambda p: {"head": 1.0}
        self.hat_w = hat_w = lambda p: {"hat": 1.0}
        F = SK.faces_of
        def tag(part, bounds, regions): mb.tag = (part, bounds, regions)
        for s_, sd in ((1, "L"), (-1, "R")):
            x0, x1 = (0.0, 4.0) if s_ > 0 else (-4.0, 0.0)
            tag("leg" + sd, (x0, x1, -2, 2, 0, 12), F("legL" if s_ > 0 else "legR"))
            mb.tube(x0, x1, -2, 2, zs_for(0, 12, [KNEE_Z, ANKLE_Z], []), one, leg_w(sd))
            ax0, ax1 = (4.0, 8.0) if s_ > 0 else (-8.0, -4.0)
            tag("arm" + sd, (ax0, ax1, -2, 2, 12, 24), F("armL" if s_ > 0 else "armR"))
            mb.tube(ax0, ax1, -2, 2, zs_for(12, 24, [ELBOW_Z, WRIST_Z], []), one, arm_w(sd))
        tag("body", (-4, 4, -2, 2, 12, 24), F("body"))
        mb.tube(-4, 4, -2, 2, zs_for(12, 24, [15, 19], [], dense=2.0, step=0.8), one, torso_w)
        tag("head", (-4, 4, -4, 4, 24, 32), F("head"))
        mb.box((0, 0, 28), (8, 8, 8), mat, head_w)
        hat = F("hat"); rows = 3 if k == "pip" else 4
        hr = {kk: ((v[0], v[1], v[2], rows) if kk in ("front", "back", "left", "right") else v) for kk, v in hat.items()}
        whole = lambda r: {kk: r for kk in ("front", "back", "left", "right", "top", "bottom")}
        if k == "pip":
            tag("hat", (-4.4, 4.4, -4.4, 4.4, 31.0, 34.0), hr); mb.box((0, 0, 32.5), (8.8, 8.8, 3.0), mat, hat_w)
            tag("brim", (-3.4, 3.4, -7.6, -4.4, 31.0, 31.6), whole((0, 32, 16, 6))); mb.box((0, -6.0, 31.3), (6.8, 3.2, 0.6), mat, hat_w)
        elif k == "rocky":
            tag("hat", (-4.4, 4.4, -4.4, 4.4, 30.0, 34.0), hr); mb.box((0, 0, 32.0), (8.8, 8.8, 4.0), mat, hat_w)
            tag("brim", (-4.9, 4.9, -5.8, 4.9, 30.0, 30.5), whole((0, 32, 16, 6))); mb.box((0, -0.45, 30.25), (9.8, 10.7, 0.5), mat, hat_w)
            tag("lamp", (-1.0, 1.0, -5.0, -4.4, 31.0, 33.0), whole((16, 32, 8, 8))); mb.box((0, -4.7, 32.0), (2.0, 0.6, 2.0), mat, hat_w)
        mb.tag = None
        self.mb = mb
        self.body = ob = mb.build(self.name + "_body", self.bones)
        ob.parent = self.arm
        # UVs from rest px coords
        me = ob.data; uvl = me.uv_layers.new(name="skin")
        for pi, poly in enumerate(me.polygons):
            tg = mb.ftag[pi]
            if tg is None: continue
            part, (x0, x1, y0, y1, z0, z1), regs = tg
            P = [me.vertices[i].co / px for i in poly.vertices]
            cx = sum(p.x for p in P) / len(P); cy = sum(p.y for p in P) / len(P); cz = sum(p.z for p in P) / len(P)
            nrm = poly.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
            side = {(0, -1): "right", (0, 1): "left", (1, -1): "front", (1, 1): "back", (2, 1): "top", (2, -1): "bottom"}[(ax, 1 if nrm[ax] > 0 else -1)]
            rx, ry, rw, rh = regs[side]
            W_, D_, H_ = max(1e-6, x1 - x0), max(1e-6, y1 - y0), max(1e-6, z1 - z0)
            for li in poly.loop_indices:
                p = me.vertices[me.loops[li].vertex_index].co / px
                # inset by a hair so Closest never samples the neighbouring region
                cl = lambda t: min(0.999, max(0.001, t))
                if side == "front": u, v = (p.x - x0) / W_, (z1 - p.z) / H_
                elif side == "back": u, v = (x1 - p.x) / W_, (z1 - p.z) / H_
                elif side == "right": u, v = (y1 - p.y) / D_, (z1 - p.z) / H_
                elif side == "left": u, v = (p.y - y0) / D_, (z1 - p.z) / H_
                elif side == "top": u, v = (p.x - x0) / W_, (y1 - p.y) / D_
                else: u, v = (p.x - x0) / W_, (p.y - y0) / D_
                uvl.data[li].uv = ((rx + cl(u) * rw) / 64.0, 1.0 - (ry + cl(v) * rh) / 64.0)
        am = ob.modifiers.new("rig", "ARMATURE"); am.object = self.arm; am.use_deform_preserve_volume = True

    def _build_face53(self):
        """v5.3 MC-skin face: one opaque full 8x8 (A) / 16x16 (B) face sheet per expression + closed-eye overlay"""
        import mkskin53 as SK
        k, v = self.kind, self.skinvar; D = A + "skin53" + os.sep
        self.exprs = {e: self._plane(f"{k}_f53{e}", SHEET(f"f53_{k}_{v}_{e}", D + f"{k}_{v}_{e}.png", opaque=True), -4.03, e == "neutral")
                      for e in SK.EXPRS}
        for o in self.exprs.values():
            b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
            try: b.inputs["Specular IOR Level"].default_value = 0.08
            except Exception: pass
        self.pupils = {}
        self.blinkp = self._plane(k + "_blink53", SHEET(f"f53_{k}_{v}_blink", D + f"{k}_{v}_blink.png"), -4.08, False)

    # ---------------------------------------------------------- outfits (accessories are part of the same skinned mesh)
    def _hair(self, mb, top=True, back=True, sides=True, col=None):
        hm = self.m(col or self.sp["hair"]); hw = self.head_w
        if top: mb.box((0, 0, 32.25), (8.5, 8.5, 0.5), hm, hw)
        if back: mb.box((0, 4.25, 29.5), (8.5, 0.5, 5.5), hm, hw)
        if sides:
            for s in (-1, 1):
                mb.box((4.25 * s, 0.0, 31.25), (0.5, 8.5, 1.5), hm, hw)
                mb.box((4.25 * s, 2.2, 29.2), (0.5, 4.1, 2.6), hm, hw)

    def _dress_pip(self, mb):
        self._hair(mb, top=False)
        cap = self.m(self.sp.get("cap", (60, 175, 60))); hw = self.hat_w
        mb.box((0, 0, 32.4), (8.7, 8.7, 2.0), cap, hw)
        mb.box((0, -5.6, 31.6), (6.6, 3.2, 0.55), cap, hw)
        hood = self.m(self.sp.get("hood", (30, 104, 195))); tw = self.torso_w
        mb.box((0, 2.35, 22.6), (7.4, 0.7, 2.8), hood, tw)
        for x in (-1.4, 1.4): mb.box((x, -2.2, 21.2), (0.45, 0.4, 3.6), self.m((245, 245, 245)), tw)
        mb.box((0, -2.15, 15.6), (5.2, 0.3, 2.4), self.m(self.sp.get("pocket", (32, 100, 188))), tw)

    def _dress_rocky(self, mb):
        self._hair(mb, top=False)
        hat = self.m(self.sp.get("cap", (240, 120, 25))); hw = self.hat_w; tw = self.torso_w
        mb.box((0, 0, 32.6), (8.6, 8.6, 2.6), hat, hw)
        mb.box((0, -0.4, 31.5), (9.6, 10.0, 0.5), hat, hw)
        mb.box((0, -4.55, 32.8), (1.8, 0.5, 1.4), self.m(self.sp.get("lamp", (255, 236, 150))), hw)
        mb.box((0, -2.15, 18.0), (1.2, 0.3, 11.6), self.m(self.sp.get("zip", (52, 70, 98))), tw)

    def _dress_grandpa(self, mb):
        self._hair(mb, top=False)
        st = self.m((236, 200, 90)); hw = self.hat_w; tw = self.torso_w
        mb.box((0, 0, 32.4), (13.0, 13.0, 0.6), st, hw)
        mb.box((0, 0, 34.0), (8.2, 8.2, 2.8), st, hw)
        mb.box((0, 0, 33.0), (8.4, 8.4, 0.8), self.m((200, 40, 35)), hw)
        mb.box((0, -2.15, 23.0), (4.0, 0.3, 1.2), self.m((58, 128, 44)), tw)

    def _dress_kai(self, mb):
        self._hair(mb)
        hw = self.head_w; tw = self.torso_w; ov = self.m((130, 80, 40))
        mb.box((0, -2.15, 19.0), (5.0, 0.3, 4.0), ov, tw)
        for x in (-2.6, 2.6):
            mb.box((x, -2.15, 22.4), (1.0, 0.3, 3.2), ov, tw); mb.box((x, 2.15, 21.0), (1.0, 0.3, 6.0), ov, tw)
        mb.box((0, 0, 30.6), (8.4, 8.4, 1.0), self.m((190, 60, 30)), hw)
        for s in (-1, 1): mb.box((1.8 * s, -4.3, 30.6), (2.0, 0.6, 1.4), self.m((120, 225, 240)), hw)

    def _dress_bolt(self, mb):
        self._hair(mb)
        tw = self.torso_w
        mb.box((0, 2.35, 22.6), (7.4, 0.7, 2.8), self.m((100, 30, 165)), tw)
        for x in (-1.4, 1.4): mb.box((x, -2.2, 21.2), (0.45, 0.4, 3.6), self.m((245, 245, 245)), tw)

    # ---------------------------------------------------------- face sheets (bone-parented planes)
    def _plane(self, name, mat, y_px, scale_on=True):
        px = self.px
        me = bpy.data.meshes.new(name); s = 4.0 * px
        me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new();
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
        me.materials.append(mat)
        ob = link(bpy.data.objects.new(name, me))
        ob.parent = self.arm; ob.parent_type = "BONE"; ob.parent_bone = "head"
        bl = self.arm.data.bones["head"]
        pm = self.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))
        ob.matrix_parent_inverse = pm.inverted()
        ob.location = (0, y_px * px, 28 * px)
        if not scale_on: ob.scale = (0.001, 0.001, 0.001)
        return ob

    def _build_face(self):
        k = self.kind
        self.face = self._plane(k + "_face", SHEET(f"face_{k}", A + f"face_{k}.png", opaque=True), -4.03)
        self.pupils = {p: self._plane(f"{k}_pup{p}", SHEET(f"pupil_{k}_{p}", A + f"pupil_{k}_{p}.png"), -4.06, p == "C") for p in PUPILS}
        self.exprs = {e: self._plane(f"{k}_ex{e}", SHEET(f"expr_{k}_{e}", A + f"expr_{k}_{e}.png"), -4.09, e == "neutral") for e in EXPRS}
        self.blinkp = self._plane(k + "_blink", SHEET(f"blink_{k}", A + f"blink_{k}.png"), -4.12, False)

    def _build_face51(self):
        """v5.1 cartoon face: base / pupils / mouth / brows (own plane, animated z) / happy-eyes + blink overlays"""
        k = self.kind
        self.face = self._plane(k + "_face", SHEET(f"face51_{k}", A + f"face51_{k}.png", opaque=True), -4.03)
        self.pupils = {p: self._plane(f"{k}_pup{p}", SHEET(f"pupil51_{k}_{p}", A + f"pupil51_{k}_{p}.png"), -4.06, p == "C") for p in PUPILS}
        self.mouths = {m: self._plane(f"{k}_mo{m}", SHEET(f"mouth51_{k}_{m}", A + f"mouth51_{k}_{m}.png"), -4.08, m == "neutral") for m in MOUTHS51}
        self.brows = {b: self._plane(f"{k}_br{b}", SHEET(f"brow51_{k}_{b}", A + f"brow51_{k}_{b}.png"), -4.10, b == "neutral") for b in BROWS51}
        self.happyp = self._plane(k + "_happy", SHEET(f"happy51_{k}", A + f"happy51_{k}.png"), -4.12, False)
        self.blinkp = self._plane(k + "_blink", SHEET(f"blink51_{k}", A + f"blink51_{k}.png"), -4.13, False)
        self.exprs = None

    def _build_face52(self):
        """v5.2 cartoon face: big 4x5 eyes, 3x4 irises, no nose; same layer stack as v5.1 (+ eek / phew mouths)"""
        k = self.kind
        self.face = self._plane(k + "_face", SHEET(f"face52_{k}", A + f"face52_{k}.png", opaque=True), -4.03)
        self.pupils = {p: self._plane(f"{k}_pup{p}", SHEET(f"pupil52_{k}_{p}", A + f"pupil52_{k}_{p}.png"), -4.06, p == "C") for p in PUPILS}
        self.mouths = {m: self._plane(f"{k}_mo{m}", SHEET(f"mouth52_{k}_{m}", A + f"mouth52_{k}_{m}.png"), -4.08, m == "neutral") for m in MOUTHS52}
        self.brows = {b: self._plane(f"{k}_br{b}", SHEET(f"brow52_{k}_{b}", A + f"brow52_{k}_{b}.png"), -4.10, b == "neutral") for b in BROWS51}
        self.happyp = self._plane(k + "_happy", SHEET(f"happy52_{k}", A + f"happy52_{k}.png"), -4.12, False)
        self.blinkp = self._plane(k + "_blink", SHEET(f"blink52_{k}", A + f"blink52_{k}.png"), -4.13, False)
        self.exprs = None

    # ---------------------------------------------------------- pose application helpers
    def set_bone(self, name, Rc, loc=None, sq=None):
        """Rc: relative rotation (3x3, armature-space axes, applied in the parent's frame)."""
        B = self.rest[name].to_3x3(); Bi = B.inverted()
        Lq = (Bi @ Rc @ B).to_quaternion()
        pb = self.arm.pose.bones[name]
        prev = pb.get("_q")
        if prev is not None and Quaternion(prev).dot(Lq) < 0: Lq.negate()
        pb.rotation_quaternion = Lq; pb["_q"] = list(Lq)
        if loc is not None: pb.location = Bi @ V(loc)
        else: pb.location = (0, 0, 0)
        if sq is not None:
            k = 1.0 / math.sqrt(max(0.2, sq)); pb.scale = (k, sq, k)   # bone Y = along the bone (volume preserving)
        else: pb.scale = (1, 1, 1)
        if name == "head" and self.head_s != 1.0: pb.scale = tuple(v * self.head_s for v in pb.scale)
