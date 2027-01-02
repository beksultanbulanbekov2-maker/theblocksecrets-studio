"""MS36 quadruped: PUFF, the grey-white wolf puppy (Minecraft-style, own pixels) + QuadPerf animation layer.

Puppy faces -Y like the humanoid cast (yaw 0 faces a camera at -Y, +X = his LEFT). 1 px = PX m, head top ~0.8 block.
Rig (real Armature, ONE skinned mesh, ring-subdivided bendy tubes for the body / legs / tail):
  body (pivot at the body centre) -> chest / pelvis (spine flex + bend), neck -> head -> jaw, mouth (stick socket), ear.L/R,
  pelvis -> tail1 -> tail2 -> tail3, chest -> fleg_up.L/R -> fleg_lo -> fpaw, pelvis -> rleg_up.L/R -> rleg_lo -> rpaw.
  Legs: analytic 2-bone IK (front elbow points back, hind stifle points forward) + a paw bone kept level while planted,
  so the pad never rotates on the ground (no sliding).

QuadPerf(q, n, pos, yaw, seed) — authoring API (frames are scene frames 1..n), bake() writes keys on every frame:
  walk(f0, f1, to, gait="walk"|"trot"|"run", face=True)   footstep planner per leg (planted, no sliding), gait cycles
  turn(f0, f1, yaw)                      turn in place, re-planting the paws
  look(f, target, amount=1.0)            target (x,y,z) | Perf/QuadPerf (head) | callable(f) | None
  expr(f, name), blink(f)                face sheets: neutral happy excited sad scared worried shock proud sleepy love determined
  wag(f0, f1, speed=1.0, amp=1.0)        tail wag + happy rear-end wiggle (speed 0.5 slow .. 2 frantic)
  tilt(f0, f1, deg=22)                   curious head tilt (+deg = towards his left), one ear flops
  sit(f0, f1, ease=9)                    sit down at f0, hold, stand up ending at f1 (f1=None: stay seated)
  lie(f0, f1, ease=12)                   lie down (belly on the ground, front paws forward)
  jump(f0, f1, to, h=0.5, pounce=False)  anticipation crouch (+ butt wiggle if pounce) -> arc -> front-first landing + squash
  shake(f0, f1)                          wet-dog shake: rolling wave head->tail, ears/tail overlap, eyes shut
  whimper(f0, f1)                        ears back, head low, tail tucked, small trembles + whimper head pulses
  bark(f, n=1, gap=8)                    anticipation -> snap (jaw open, head up, front bounce) -> recover; frames in .barks
  carry(f0, f1)                          stick-in-mouth posture (jaw slightly open, head up); socket bone "mouth"
  cling(f0, f1)                          scared cling on a floating log (wide braced paws, low body, tremble)
  paddle(f0, f1, hz=2.2)                 dog-paddle leg cycles (use with ride() to move him through water)
  ride(f0, f1, fn)                       root follows fn(f) -> ((x, y, z), yaw_deg); paws stay in body-local positions
  pose_layer(keys, fn) / add(fn) / accent({chan: [(f, v)...]})   same semantics as anim.Perf
  bake()
After bake: .steps (list of (frame, leg) paw touchdowns, for foley), .barks, .mouth_M[f] (world matrix of the stick
socket; .chest_M is an alias so anim.Prop.anchor(f0, f1, quadperf, local) works for a stick in the mouth).
Channels (deg unless noted): body.dx/dy/dz (px) body.pitch(+ = nose down) body.roll body.yaw, chest.pitch/yaw/roll,
pelvis.pitch/yaw/roll, neck.pitch/yaw, head.pitch/yaw/roll, jaw, ear.L/R.back, ear.L/R.out, tail.up, tail.wag, tail.curl,
sq (squash/stretch), and per leg FL FR RL RR: <leg>.w (0 planted .. 1 body-local), <leg>.dx/dy/dz (px, body-local offsets).
"""
import math, os, random

HIDSHARP = False
FOLD_MIN = float(os.environ.get("PUFF_FOLD_MIN", "0.9"))   # min hip-ankle distance / leg length (limits knee fold ~70 deg)
PX = 0.05                     # m per puppy px  (head top 15.5 px = 0.78 m, ear tips 0.9 m)
HIP_Z = 6.5; KNEE_Z = 3.6; ANKLE_Z = 0.8
LEGS = {"FL": (1.6, -2.1, "f", 1), "FR": (-1.6, -2.1, "f", -1), "RL": (1.6, 2.3, "r", 1), "RR": (-1.6, 2.3, "r", -1)}
LEGN = {"FL": ("fleg", "L"), "FR": ("fleg", "R"), "RL": ("rleg", "L"), "RR": ("rleg", "R")}
BODY_C = (0.0, 0.0, 7.75); CHEST_P = (0.0, -0.5, 7.75); PELVIS_P = (0.0, 0.5, 7.75)
HEAD_C = (0.0, -6.0, 12.0)

# ------------------------------------------------------------------ boxes: name -> (bounds px, bone-weight key, kind)
#   kind "tube:<axis>" = ring-subdivided along that axis (bendy), else plain box
P_BOXES = [
    ("body", (-3.0, 3.0, -3.5, 3.5, 5.0, 10.5), "body", "tube:y"),
    ("ruff", (-2.7, 2.7, -4.1, -2.9, 5.4, 8.4), "chest", "box"),
    ("collar", (-2.5, 2.5, -4.9, -3.5, 8.0, 9.4), "neck", "box"),
    ("tag", (-0.5, 0.5, -5.15, -4.85, 7.2, 8.0), "neck", "box"),
    ("head", (-3.0, 3.0, -9.0, -3.0, 9.0, 15.0), "head", "box"),
    ("snout", (-2.0, 2.0, -11.5, -9.0, 9.6, 11.6), "head", "box"),
    ("tongue", (-1.3, 1.3, -11.0, -9.0, 9.3, 9.6), "jaw", "box"),
    ("jaw", (-1.7, 1.7, -11.3, -8.9, 8.7, 9.35), "jaw", "box"),
    ("earL", (1.0, 3.0, -6.6, -5.6, 14.6, 16.8), "ear.L", "box"),
    ("earLt", (2.0, 3.0, -6.5, -5.7, 16.8, 17.8), "ear.L", "box"),
    ("earR", (-3.0, -1.0, -6.6, -5.6, 14.6, 16.8), "ear.R", "box"),
    ("earRt", (-3.0, -2.0, -6.5, -5.7, 16.8, 17.8), "ear.R", "box"),
    ("tail", (-1.3, 1.3, 3.2, 8.2, 8.9, 11.5), "tail", "tube:y"),
] + [("leg" + k, (x - 1.25, x + 1.25, y - 1.25, y + 1.25, 0.0, HIP_Z), "leg" + k, "tube:z") for k, (x, y, _, _) in LEGS.items()]

ATLAS = 128


def _sizes(b):
    x0, x1, y0, y1, z0, z1 = b
    W, D, H = max(1, int(math.ceil(x1 - x0 - 1e-6))), max(1, int(math.ceil(y1 - y0 - 1e-6))), max(1, int(math.ceil(z1 - z0 - 1e-6)))
    return W, D, H


def layout():
    """shelf-pack every box (MC cross layout: w = 2D + 2W, h = D + H) -> {name: {side: (x, y, w, h)}}"""
    out = {}; x = y = 0; row_h = 0
    for (name, b, _, _) in P_BOXES:
        W, D, H = _sizes(b); bw, bh = 2 * D + 2 * W, D + H
        if x + bw > ATLAS: x = 0; y += row_h + 1; row_h = 0
        out[name] = {"top": (x + D, y, W, D), "bottom": (x + D + W, y, W, D), "right": (x, y + D, D, H),
                     "front": (x + D, y + D, W, H), "left": (x + D + W, y + D, D, H), "back": (x + D + W + D, y + D, W, H)}
        x += bw + 1; row_h = max(row_h, bh)
    assert y + row_h <= ATLAS, "puff atlas overflow"
    return out


# ------------------------------------------------------------------ painting (designed flat shading, no noise)
def _pal():
    import mkskin_ms36 as M
    return M.PC


def paint_px(name, side, i, j, w, h):
    """clean flat pixel art (no bands along limbs): light warm grey body, darker saddle on back / head top, off-white chest,
    muzzle, belly and paws, red collar"""
    C = _pal(); wh, gr, dk = C["white"], C["grey"], C["dark"]
    top_row = j == 0; bot_row = j == h - 1
    if name == "body":
        if side == "top": return dk[1] if 1 <= i <= w - 2 else gr[2]                     # saddle
        if side in ("left", "right"): return dk[1] if j == 0 else (wh[1] if j == h - 1 else gr[1])
        if side == "bottom": return wh[1]
        if side == "front": return wh[1]
        if side == "back": return dk[1] if j == 0 else gr[1]
    if name == "ruff":
        return wh[1]
    if name == "collar":
        r = C["red"]; return r[0] if top_row else (r[2] if bot_row else r[1])
    if name == "tag":
        g = C["gold"]; return g[0] if top_row else g[1]
    if name == "head":
        if side == "top": return dk[1]
        if side in ("left", "right"): return dk[1] if j == 0 else (wh[1] if j >= h - 2 else gr[1])
        if side == "back": return dk[1] if j <= 1 else gr[1]
        if side == "bottom": return wh[1]
        return wh[1]
    if name == "snout":
        if side == "front": return C["nose"] if (j == 0 and 1 <= i <= w - 2) else wh[1]
        if side == "top": return C["nose"] if (j == h - 1 and 1 <= i <= w - 2) else wh[1]
        if side == "bottom": return C["mouth"]
        return wh[1]
    if name == "tongue":
        t = C["tongue"]; return t[0] if side == "top" else t[1]
    if name == "jaw":
        if side == "top": return C["mouth"]
        return wh[1]
    if name.startswith("ear"):
        if side == "front": return C["ear_in"][0] if (not name.endswith("t") and j >= 1) else gr[1]
        return dk[1]
    if name == "tail":
        if side in ("front", "back"): return wh[1]
        along, ln = (i, w) if side in ("left", "right") else (j, h)
        if along >= ln - 2: return wh[1]                                                 # white tip
        return dk[1] if side == "top" else gr[1]
    if name.startswith("leg"):
        return wh[1] if j >= h - 2 else gr[1]                                            # one clean grey, white paw
    return wh[1]


def paint_atlas(path):
    from PIL import Image
    im = Image.new("RGBA", (ATLAS, ATLAS), (0, 0, 0, 0)); L = layout()
    for (name, b, _, kind) in P_BOXES:
        for side, (x, y, w, h) in L[name].items():
            # tubes along y: for the 4 long faces the texture 'height' runs along the length -> repaint with swapped dims
            for jj in range(h):
                for ii in range(w):
                    im.putpixel((x + ii, y + jj), tuple(paint_px(name, side, ii, jj, w, h)) + (255,))
    im.save(path)
    im.resize((ATLAS * 4, ATLAS * 4), Image.NEAREST).save(path.replace(".png", "_x4.png"))


# ================================================================== Blender side
try:
    import bpy
    from mathutils import Vector as V, Matrix, Quaternion
except ImportError:
    bpy = None

if bpy is not None:
    from core import link, MATS, SHEET, _img, FPS, lerp, smooth, smoother, fcurves, c8
    from anim import keyc, spring, Noise, angdiff

    SKIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "skin36")

    def Rx(d): return Matrix.Rotation(math.radians(d), 3, "X")
    def Ry(d): return Matrix.Rotation(math.radians(d), 3, "Y")
    def Rz(d): return Matrix.Rotation(math.radians(d), 3, "Z")
    def Rzxy(yaw, pitch, roll): return Rz(yaw) @ Rx(pitch) @ Ry(roll)

    def _ss(e0, e1, x):
        if e0 == e1: return 1.0 if x >= e0 else 0.0
        t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)

    def _samples(a, b, joints, dense=1.2, step=0.4, coarse=1.0):
        s = {a, b}
        for j in joints:
            k = -dense
            while k <= dense + 1e-6:
                if a < j + k < b: s.add(round(j + k, 4))
                k += step
        out = sorted(s); fin = [out[0]]
        for z in out[1:]:
            while z - fin[-1] > coarse + 1e-6: fin.append(fin[-1] + coarse)
            if z - fin[-1] > 0.05: fin.append(z)
        return fin

    class Quad:
        """Quad(kind="puff", loc=(x, y), yaw, name) -> armature .arm, skinned mesh .body, face planes .exprs, .blinkp"""
        kind_default = "puff"

        def __init__(self, kind="puff", loc=(0, 0), yaw=0.0, name=None, scale=1.0):
            self.kind = kind; self.name = name or kind; self.px = PX * scale; self.scale = scale
            self._armature(); self._mesh(); self._face()
            self.arm.location = (loc[0], loc[1], 0); self.arm.rotation_euler = (0, 0, math.radians(yaw))
            self.style = "quad"

        # ---------------------------------------------------------- armature
        def _armature(self):
            px = self.px
            ad = bpy.data.armatures.new(self.name + "_rig"); ad.display_type = "STICK"
            self.arm = arm = link(bpy.data.objects.new(self.name, ad))
            bpy.context.view_layer.objects.active = arm; arm.select_set(True)
            bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
            def B(n, h, t, parent=None):
                b = eb.new(n); b.head = V(h) * px; b.tail = V(t) * px
                if parent: b.parent = eb[parent]; b.use_connect = False
            B("body", BODY_C, (0, -1.0, 7.75))
            B("chest", CHEST_P, (0, -3.5, 7.75), "body")
            B("pelvis", PELVIS_P, (0, 3.5, 7.75), "body")
            B("neck", (0, -3.4, 9.0), (0, -5.0, 10.8), "chest")
            B("head", (0, -5.0, 10.8), (0, -5.0, 14.0), "neck")
            B("jaw", (0, -8.9, 9.5), (0, -11.0, 9.5), "head")
            B("mouth", (0, -10.4, 9.5), (0, -10.4, 10.3), "head")
            B("ear.L", (2.0, -6.1, 14.6), (2.0, -6.1, 17.6), "head")
            B("ear.R", (-2.0, -6.1, 14.6), (-2.0, -6.1, 17.6), "head")
            B("tail1", (0, 3.2, 10.2), (0, 4.9, 10.2), "pelvis")
            B("tail2", (0, 4.9, 10.2), (0, 6.6, 10.2), "tail1")
            B("tail3", (0, 6.6, 10.2), (0, 8.2, 10.2), "tail2")
            for k, (x, y, fr, s) in LEGS.items():
                base, sd = LEGN[k]; par = "chest" if fr == "f" else "pelvis"
                B(f"{base}_up.{sd}", (x, y, HIP_Z), (x, y, KNEE_Z), par)
                B(f"{base}_lo.{sd}", (x, y, KNEE_Z), (x, y, ANKLE_Z), f"{base}_up.{sd}")
                B(f"{base[0]}paw.{sd}", (x, y, ANKLE_Z), (x, y - 1.0, ANKLE_Z), f"{base}_lo.{sd}")
            bpy.ops.object.mode_set(mode="OBJECT")
            self.bones = [b.name for b in ad.bones]
            self.rest = {b.name: b.matrix_local.copy() for b in ad.bones}
            for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
            self.L_up = (HIP_Z - KNEE_Z) * px; self.L_lo = (KNEE_Z - ANKLE_Z) * px

        def set_bone(self, name, Rc, loc=None):
            Bm = self.rest[name].to_3x3(); Bi = Bm.inverted()
            Lq = (Bi @ Rc @ Bm).to_quaternion(); pb = self.arm.pose.bones[name]
            prev = pb.get("_q")
            if prev is not None and Quaternion(prev).dot(Lq) < 0: Lq.negate()
            pb.rotation_quaternion = Lq; pb["_q"] = list(Lq)
            pb.location = (Bi @ V(loc)) if loc is not None else (0, 0, 0)

        # ---------------------------------------------------------- mesh
        def _weights(self, key):
            if key == "body":
                return lambda p: (lambda s: {"pelvis": s, "chest": 1 - s})(_ss(-1.8, 1.8, p[1]))
            if key == "tail":
                def f(p):
                    y = p[1]; a = _ss(4.2, 5.6, y); b = _ss(5.9, 7.3, y)
                    return {"tail1": 1 - a, "tail2": a * (1 - b), "tail3": a * b}
                return f
            if key.startswith("leg"):
                k = key[3:]; base, sd = LEGN[k]
                def f(p, base=base, sd=sd):
                    z = p[2]; a = _ss(KNEE_Z + 0.35, KNEE_Z - 0.35, z); b = _ss(ANKLE_Z + 0.25, ANKLE_Z - 0.25, z)
                    return {f"{base}_up.{sd}": 1 - a, f"{base}_lo.{sd}": a * (1 - b), f"{base[0]}paw.{sd}": a * b}
                return f
            return lambda p, k=key: {k: 1.0}

        def _mesh(self):
            px = self.px; L = layout()
            verts, faces, fuv, wts = [], [], [], []
            name = "skin36_puff"
            if name in MATS: mat = MATS[name]
            else:
                mat = bpy.data.materials.new(name); mat.use_nodes = True; n = mat.node_tree.nodes; l = mat.node_tree.links
                b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _img(os.path.join(SKIN, "puff_atlas.png"))
                t.interpolation = "Closest"; l.new(t.outputs["Color"], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.85
                try: b.inputs["Specular IOR Level"].default_value = 0.1
                except Exception: pass
                MATS[name] = mat
            self.mat = mat
            ftag = []
            for (nm, bnd, wkey, kind) in P_BOXES:
                x0, x1, y0, y1, z0, z1 = bnd; wfn = self._weights(wkey)
                if kind.startswith("tube"):
                    ax = "xyz".index(kind[-1])
                    if nm == "body": ts = _samples(y0, y1, [0.0], dense=2.4, step=0.6, coarse=1.0)
                    elif nm == "tail": ts = _samples(y0, y1, [4.9, 6.6], dense=1.0, step=0.5, coarse=0.6)
                    else: ts = _samples(z0, z1, [KNEE_Z, ANKLE_Z], dense=0.35, step=0.35, coarse=1.5)   # short hinge: folds stay clean blocks
                else:
                    ax = 2; ts = [z0, z1]
                lo = [x0, y0, z0]; hi = [x1, y1, z1]; o1, o2 = [i for i in range(3) if i != ax]
                rings = []
                for t in ts:
                    ring = []
                    for (a, b) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0, 0, 0]; p[ax] = t; p[o1] = hi[o1] if a else lo[o1]; p[o2] = hi[o2] if b else lo[o2]
                        verts.append(V(p) * px); wts.append(wfn(p)); ring.append(len(verts) - 1)
                    rings.append(ring)
                def add(f):
                    faces.append(f); ftag.append((nm, bnd))
                for i in range(len(rings) - 1):
                    a, b = rings[i], rings[i + 1]
                    for k in range(4):
                        k2 = (k + 1) % 4; add((a[k], a[k2], b[k2], b[k]))
                add(tuple(reversed(rings[0]))); add(tuple(rings[-1]))
            me = bpy.data.meshes.new(self.name + "_body"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
            # make every face point outward (ring winding differs per axis)
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            for fc in bm.faces:
                nm, (x0, x1, y0, y1, z0, z1) = ftag[fc.index]
                c = V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) * px
                if (fc.calc_center_median() - c).dot(fc.normal) < 0: fc.normal_flip()
            bm.to_mesh(me); bm.free(); me.update()
            me.materials.append(mat)
            # smooth shading ACROSS ring loops (no banding when a limb bends / twists), crisp MC corners: every edge whose two
            # faces point to different box sides is marked sharp (split normals are recomputed on the deformed mesh)
            for p in me.polygons: p.use_smooth = True
            fn = [p.normal.copy() for p in me.polygons]; ef = {}
            for p in me.polygons:
                for ek in p.edge_keys: ef.setdefault(ek, []).append(p.index)
            zin = 4.6 * px                                   # leg tops hidden inside the body fold when the hip bends: keep them
            legf = {i for i, t in enumerate(ftag) if t[0].startswith("leg")}   # out of the smoothing so they never darken visible faces
            for e in me.edges:
                fs = ef.get(e.key, [])
                hid = any(f in legf for f in fs) and min(me.vertices[e.vertices[0]].co.z, me.vertices[e.vertices[1]].co.z) >= zin
                e.use_edge_sharp = len(fs) != 2 or fn[fs[0]].dot(fn[fs[1]]) < 0.5 or (hid and HIDSHARP)
            ob = link(bpy.data.objects.new(self.name + "_body", me)); ob.parent = self.arm
            groups = {b: ob.vertex_groups.new(name=b) for b in self.bones}
            for i, wd in enumerate(wts):
                tot = sum(wd.values()) or 1.0
                for b, wv in wd.items():
                    if wv > 1e-4: groups[b].add([i], wv / tot, "REPLACE")
            uvl = me.uv_layers.new(name="skin")
            for pi, poly in enumerate(me.polygons):
                nm, (x0, x1, y0, y1, z0, z1) = ftag[pi]; regs = L[nm]
                nrm = poly.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
                side = {(0, -1): "right", (0, 1): "left", (1, -1): "front", (1, 1): "back", (2, 1): "top", (2, -1): "bottom"}[(ax, 1 if nrm[ax] > 0 else -1)]
                rx, ry, rw, rh = regs[side]
                W_, D_, H_ = max(1e-6, x1 - x0), max(1e-6, y1 - y0), max(1e-6, z1 - z0)
                cl = lambda t: min(0.999, max(0.001, t))
                along_y = nm in ("body", "tail")
                for li in poly.loop_indices:
                    p = me.vertices[me.loops[li].vertex_index].co / px
                    if side == "front": u, v = (p.x - x0) / W_, (z1 - p.z) / H_
                    elif side == "back": u, v = (x1 - p.x) / W_, (z1 - p.z) / H_
                    elif side == "right": u, v = (y1 - p.y) / D_, (z1 - p.z) / H_
                    elif side == "left": u, v = (p.y - y0) / D_, (z1 - p.z) / H_
                    elif side == "top": u, v = (p.x - x0) / W_, (y1 - p.y) / D_
                    else: u, v = (p.x - x0) / W_, (p.y - y0) / D_
                    if nm == "tail" and side in ("left", "right", "top", "bottom"):   # painter: rows run along the tail
                        if side in ("left", "right"):
                            u, v = (z1 - p.z) / H_, (p.y - y0) / D_
                            uvl.data[li].uv = ((rx + cl(v) * rw) / ATLAS, 1.0 - (ry + cl(u) * rh) / ATLAS)
                            continue
                        v = (p.y - y0) / D_
                    uvl.data[li].uv = ((rx + cl(u) * rw) / ATLAS, 1.0 - (ry + cl(v) * rh) / ATLAS)
            am = ob.modifiers.new("rig", "ARMATURE"); am.object = self.arm; am.use_deform_preserve_volume = True   # DQ: hinge rings rotate about the joint (no dent)
            self.body = ob

        # ---------------------------------------------------------- face planes (head front, behind the snout)
        def _plane(self, name, mat, y_px, on):
            px = self.px; s = 3.0 * px
            me = bpy.data.meshes.new(name)
            me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
            me.materials.append(mat)
            ob = link(bpy.data.objects.new(name, me))
            ob.parent = self.arm; ob.parent_type = "BONE"; ob.parent_bone = "head"
            bl = self.arm.data.bones["head"]
            ob.matrix_parent_inverse = (self.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
            ob.location = (0, y_px * px, 12.0 * px)
            if not on: ob.scale = (0.001,) * 3
            return ob

        def _face(self):
            import mkskin_ms36 as M
            self.exprs = {e: self._plane(f"{self.name}_f{e}", SHEET(f"puff_face_{e}", os.path.join(SKIN, f"puff_{e}.png"), opaque=True),
                                         -9.02, e == "neutral") for e in M.P_EXPRS}
            for o in self.exprs.values():
                b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
                try: b.inputs["Specular IOR Level"].default_value = 0.1
                except Exception: pass
            self.blinkp = self._plane(self.name + "_blink", SHEET("puff_blink", os.path.join(SKIN, "puff_blink.png")), -9.06, False)

        def objects(self):
            return [self.arm, self.body] + list(self.exprs.values()) + [self.blinkp]

    # ============================================================== performance layer
    GAITS = {   # period (frames), duty factor, phase offsets, swing height (px), body bob (px), spine flex (deg)
        "walk": dict(T=13.0, duty=0.64, off={"RL": 0.0, "FL": 0.25, "RR": 0.5, "FR": 0.75}, h=1.3, bob=0.22, flex=2.0),
        "trot": dict(T=9.0, duty=0.5, off={"FL": 0.0, "RR": 0.0, "FR": 0.5, "RL": 0.5}, h=1.7, bob=0.35, flex=3.0),
        "run": dict(T=8.0, duty=0.38, off={"RL": 0.0, "RR": 0.09, "FL": 0.46, "FR": 0.55}, h=2.2, bob=0.8, flex=13.0),
        "shuffle": dict(T=9.0, duty=0.6, off={"RL": 0.0, "FR": 0.25, "RR": 0.5, "FL": 0.75}, h=0.9, bob=0.1, flex=0.0),
    }
    CH = ["body.dx", "body.dy", "body.dz", "body.pitch", "body.roll", "body.yaw", "chest.pitch", "chest.yaw", "chest.roll",
          "pelvis.pitch", "pelvis.yaw", "pelvis.roll", "neck.pitch", "neck.yaw", "head.pitch", "head.yaw", "head.roll", "jaw",
          "ear.L.back", "ear.R.back", "ear.L.out", "ear.R.out", "tail.up", "tail.wag", "tail.curl", "sq"]
    for _k in LEGS: CH += [f"{_k}.w", f"{_k}.dx", f"{_k}.dy", f"{_k}.dz"]

    class QuadPerf:
        def __init__(self, q, n, pos, yaw, seed=0):
            self.q = self.ch = q; self.n = n; self.seed = seed
            self.pos0 = V((pos[0], pos[1])); self.yaw0 = yaw
            self.moves = []; self.yawkeys = [(1, yaw)]; self.cur_pos = V(self.pos0); self.cur_yaw = yaw
            self.step_iv = []            # (f0, f1, gait)
            self.jumps = []; self.rides = []
            self.layers = []; self.adds = []
            self.looks = [(1, None, 1.0)]
            self.exprk = [(0, "neutral")]; self.blinks = []
            self.barks = []; self.steps = []
            self.mouth_M = {}; self.chest_M = self.mouth_M
            self.ground = lambda x, y: 0.0
            self.wag_base = 0.35         # idle tail sway amount (0 = still)

        # ---------------------------------------------------------- authoring
        def walk(self, f0, f1, to, gait="walk", face=True):
            to = V(to); d = to - self.cur_pos; dist = d.length
            self.moves.append((f0, f1, V(self.cur_pos), to, min(8.0, (f1 - f0) * 0.3)))
            if face and dist > 1e-3:
                yw = math.degrees(math.atan2(d.x, -d.y)); yw = self.cur_yaw + angdiff(self.cur_yaw, yw)
                if abs(yw - self.cur_yaw) > 1:
                    self.yawkeys.append((f0 - 2, self.cur_yaw)); self.yawkeys.append((f0 + 5, yw)); self.cur_yaw = yw
            G = GAITS[gait]; v = dist / max(1e-3, (f1 - f0) / FPS)
            cap = 3.6 * self.q.px                                   # max stance stride the 5.7-px legs cover cleanly
            Tg = G["T"]
            if v * G["duty"] * Tg / FPS > cap: Tg = max(5.0, cap * FPS / max(1e-3, v * G["duty"]))
            self.step_iv.append((f0, f1, gait, Tg)); self.cur_pos = to

        def turn(self, f0, f1, yaw):
            yaw = self.cur_yaw + angdiff(self.cur_yaw, yaw)
            self.yawkeys.append((f0, self.cur_yaw)); self.yawkeys.append((f1, yaw)); self.cur_yaw = yaw
            self.step_iv.append((f0, f1 + 3, "shuffle", GAITS["shuffle"]["T"]))

        def look(self, f, target, amount=1.0): self.looks.append((f, target, amount))
        def expr(self, f, name): self.exprk.append((f, name))
        def blink(self, f): self.blinks.append(f)
        def layer(self, fn): self.layers.append(fn)
        def add(self, fn): self.adds.append(fn)

        @staticmethod
        def _wfn(keys):
            keys = sorted(keys)
            def wt(f):
                if f <= keys[0][0]: return keys[0][1]
                for (a, wa), (b, wb) in zip(keys, keys[1:]):
                    if f <= b: return lerp(wa, wb, smoother((f - a) / max(1e-6, b - a)))
                return keys[-1][1]
            return wt

        def pose_layer(self, keys, chans_fn):
            wt = self._wfn(keys)
            def fn(f):
                w = wt(f)
                if w <= 1e-4: return {}
                return {k: (v, w) for k, v in chans_fn(f).items()}
            self.layer(fn)

        def accent(self, keys_by_chan):
            fns = {c: keyc(k) for c, k in keys_by_chan.items()}
            rng = (min(k[0][0] for k in keys_by_chan.values()) - 1, max(k[-1][0] for k in keys_by_chan.values()) + 1)
            self.add(lambda f: {} if (f < rng[0] or f > rng[1]) else {c: fn(f) for c, fn in fns.items()})

        def _hold(self, f0, f1, ease):
            ks = [(f0, 0), (f0 + ease, 1)]
            if f1 is not None: ks += [(f1 - ease, 1), (f1, 0)]
            return ks

        # ---------------------------------------------------------- canned actions
        def wag(self, f0, f1, speed=1.0, amp=1.0):
            hz = 3.2 * speed; w = 2 * math.pi * hz
            env = self._wfn([(f0, 0), (f0 + 5, 1), (f1 - 6, 1), (f1, 0)])
            def add(f):
                e = env(f)
                if e <= 1e-4: return {}
                o = math.sin(w * (f - f0) / FPS)
                return {"tail.wag": 38 * amp * o * e, "tail.up": 18 * e, "pelvis.yaw": -5 * amp * o * e, "body.yaw": 1.5 * amp * o * e,
                        "pelvis.roll": 3 * amp * o * e, "ear.L.back": -6 * e, "ear.R.back": -6 * e}
            self.add(add)

        def tilt(self, f0, f1, deg=22):
            r = keyc([(f0, 0), (f0 + 5, deg * 1.12), (f0 + 9, deg * 0.95), (f0 + 12, deg), (f1 - 6, deg), (f1, 0)])
            side = "L" if deg > 0 else "R"
            self.add(lambda f: {} if (f < f0 - 1 or f > f1 + 1) else
                     {"head.roll": r(f), "neck.yaw": 0.0, f"ear.{side}.out": abs(r(f)) * 1.3, f"ear.{side}.back": -abs(r(f)) * 0.4})

        def sit(self, f0, f1=None, ease=9):
            ks = self._hold(f0, f1, ease)
            def ch(f):
                return {"body.pitch": -34.0, "pelvis.pitch": -16.0, "chest.pitch": 0.0, "body.dz": -1.1, "head.pitch": 26.0,
                        "neck.pitch": 6.0, "tail.up": -46.0, "tail.curl": 24.0,
                        "RL.w": 1.0, "RR.w": 1.0, "RL.dy": -2.6, "RR.dy": -2.6, "RL.dx": 0.3, "RR.dx": -0.3, "RL.dz": 0.0, "RR.dz": 0.0}
            self.pose_layer(ks, ch); self._lift_arc(ks, ("RL", "RR"))

        def lie(self, f0, f1=None, ease=12):
            ks = self._hold(f0, f1, ease)
            def ch(f):
                return {"body.dz": -4.4, "body.pitch": 2.0, "head.pitch": -4.0, "neck.pitch": 10.0, "tail.up": -20.0, "tail.curl": 10,
                        "FL.w": 1.0, "FR.w": 1.0, "FL.dy": -3.2, "FR.dy": -3.2, "FL.dz": 0.45, "FR.dz": 0.45,
                        "RL.w": 1.0, "RR.w": 1.0, "RL.dy": -2.0, "RR.dy": -2.0, "RL.dx": 0.35, "RR.dx": -0.35, "RL.dz": 0.2, "RR.dz": 0.2}
            self.pose_layer(ks, ch); self._lift_arc(ks, tuple(LEGS))

        def _lift_arc(self, ks, legs):
            """paws lift on an arc while they move between planted and pose positions (a little step, not a slide)"""
            wf = self._wfn(ks)
            def add(f):
                w = wf(f)
                if w <= 0.01 or w >= 0.99: return {}
                h = 1.2 * math.sin(math.pi * w)
                return {f"{k}.dz": h for k in legs}
            self.add(add)

        def jump(self, f0, f1, to, h=0.5, pounce=False):
            ant = 9 if pounce else 5; rec = 8
            off = f0 + ant; land = f1 - rec; to = V(to)
            self.moves.append((off, land, V(self.cur_pos), to, 0.6))
            d = to - self.cur_pos
            if d.length > 1e-3:
                yw = math.degrees(math.atan2(d.x, -d.y)); yw = self.cur_yaw + angdiff(self.cur_yaw, yw)
                if abs(yw - self.cur_yaw) > 1: self.yawkeys.append((f0, self.cur_yaw)); self.yawkeys.append((off, yw)); self.cur_yaw = yw
            self.jumps.append(dict(f0=f0, off=off, land=land, f1=f1, h=h, p0=V(self.cur_pos), p1=V(to)))
            self.cur_pos = to
            dz = keyc([(f0, 0), (off - 1, -2.2 if pounce else -1.6), (off + 1, 0.6), (land - 1, 0.4), (land + 2, -1.8), (land + 6, 0.2), (f1, 0)])
            pit = keyc([(f0, 0), (off - 1, 8 if pounce else 4), (off + 2, -14), (0.5 * (off + land), 0), (land - 1, 12), (land + 2, 4),
                        (land + 6, -2), (f1, 0)])
            sq = keyc([(f0, 1), (off - 1, 0.86), (off + 1, 1.14), (off + 4, 1.04), (land - 1, 1.06), (land + 1, 0.84), (land + 5, 1.04), (f1, 1)])
            def add(f):
                if f < f0 - 1 or f > f1 + 2: return {}
                d = {"body.dz": dz(f), "body.pitch": pit(f), "head.pitch": -0.6 * pit(f), "sq": sq(f) - 1,
                     "ear.L.back": 25 * max(0, (f - off) / 3.0) * (1 - smooth((f - land) / 6)) if f > off else 0.0,
                     "tail.up": 10 * (1 if off < f < land else 0)}
                d["ear.R.back"] = d["ear.L.back"]
                if pounce and f < off:                                   # butt wiggle before the pounce
                    wig = math.sin((f - f0) / FPS * 2 * math.pi * 4.0) * smooth((f - f0) / 3)
                    d["pelvis.yaw"] = 9 * wig; d["pelvis.roll"] = -4 * wig; d["pelvis.pitch"] = 8 * smooth((f - f0) / 4)
                    d["chest.pitch"] = 6 * smooth((f - f0) / 4)
                return d
            self.add(add)
            if pounce: self.exprk.append((f0, "determined")); self.exprk.append((land + 2, "excited"))

        def shake(self, f0, f1, hz=7.5):
            w = 2 * math.pi * hz
            env = self._wfn([(f0, 0), (f0 + 4, 1), (f0 + (f1 - f0) * 0.6, 0.85), (f1, 0)])
            def add(f):
                e = env(f)
                if e <= 1e-4: return {}
                t = (f - f0) / FPS
                r = lambda lag: math.sin(w * (t - lag))
                return {"body.roll": 14 * r(0.0) * e, "chest.roll": 12 * r(-0.02) * e, "pelvis.roll": 14 * r(0.035) * e,
                        "head.roll": 20 * r(-0.04) * e, "head.yaw": 18 * r(-0.05) * e, "neck.yaw": 10 * r(-0.03) * e,
                        "chest.yaw": 8 * r(0.01) * e, "pelvis.yaw": -10 * r(0.05) * e,
                        "tail.wag": 45 * r(0.08) * e, "ear.L.out": 35 * (0.5 + 0.5 * r(-0.06)) * e, "ear.R.out": 35 * (0.5 - 0.5 * r(-0.06)) * e,
                        "ear.L.back": 20 * e, "ear.R.back": 20 * e, "jaw": 8 * e, "body.dz": -0.6 * e, "sq": 0.03 * r(0.0) * e}
            self.add(add)
            self.exprk.append((f0 + 1, "happy")); self.exprk.append((f1, "excited"))

        def whimper(self, f0, f1, ease=8):
            ks = [(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)]
            self.pose_layer(ks, lambda f: {"ear.L.back": 62, "ear.R.back": 62, "ear.L.out": 18, "ear.R.out": 18, "tail.up": -42,
                                           "tail.curl": 30, "head.pitch": 16, "neck.pitch": 10})
            wf = self._wfn(ks)
            def add(f):
                e = wf(f)
                if e <= 1e-4: return {}
                t = (f - f0) / FPS; pulse = max(0.0, math.sin(t * 2 * math.pi * 1.6)) ** 3
                return {"body.dz": -0.9 * e, "body.roll": 0.8 * math.sin(t * 2 * math.pi * 11) * e, "head.pitch": -6 * pulse * e,
                        "jaw": 5 * pulse * e}
            self.add(add)
            self.exprk.append((f0, "sad"))

        def bark(self, f, n=1, gap=8):
            for i in range(n):
                b = f + i * gap; self.barks.append(b)
                jw = keyc([(b - 3, 0), (b - 1, 0), (b + 1, 34), (b + 3, 26), (b + 6, 0)])
                hp = keyc([(b - 4, 0), (b - 2, 7), (b + 1, -14), (b + 4, -6), (b + 9, 0)])
                bp = keyc([(b - 4, 0), (b - 2, 2), (b + 1, -6), (b + 4, -2), (b + 9, 0)])
                dz = keyc([(b - 4, 0), (b - 2, -0.6), (b + 1, 0.5), (b + 5, 0), (b + 9, 0)])
                self.add(lambda f_, jw=jw, hp=hp, bp=bp, dz=dz, b=b: {} if (f_ < b - 5 or f_ > b + 10) else
                         {"jaw": jw(f_), "head.pitch": hp(f_), "body.pitch": bp(f_), "body.dz": dz(f_),
                          "ear.L.back": -12 * smooth((f_ - b + 2) / 3) * (1 - smooth((f_ - b - 4) / 5)),
                          "ear.R.back": -12 * smooth((f_ - b + 2) / 3) * (1 - smooth((f_ - b - 4) / 5))})

        def carry(self, f0, f1, ease=5):
            self.pose_layer([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)], lambda f: {"jaw": 9.0})
            wf = self._wfn([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)])
            self.add(lambda f: {"head.pitch": -8 * wf(f), "tail.up": 12 * wf(f)})

        def cling(self, f0, f1, ease=6):
            ks = [(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)]
            self.pose_layer(ks, lambda f: {"body.dz": -2.6, "head.pitch": -14, "neck.pitch": -10, "ear.L.back": 58, "ear.R.back": 58,
                                           "tail.up": -30, "tail.curl": 25,
                                           "FL.w": 1, "FR.w": 1, "RL.w": 1, "RR.w": 1, "FL.dx": 0.35, "FR.dx": -0.35, "RL.dx": 0.4, "RR.dx": -0.4,
                                           "FL.dy": -1.0, "FR.dy": -1.0, "RL.dy": 0.8, "RR.dy": 0.8})
            wf = self._wfn(ks)
            self.add(lambda f: {"body.roll": 1.2 * math.sin(f / FPS * 2 * math.pi * 9.0) * wf(f),
                                "head.yaw": 3 * math.sin(f / FPS * 2 * math.pi * 0.7) * wf(f)})
            self.exprk.append((f0, "scared"))

        def paddle(self, f0, f1, hz=2.2, ease=5):
            w = 2 * math.pi * hz; ks = [(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)]
            ph = {"FL": 0.0, "FR": math.pi, "RL": math.pi, "RR": 0.0}
            def ch(f):
                t = (f - f0) / FPS; d = {"body.pitch": -12, "head.pitch": -16, "neck.pitch": -12, "tail.up": -6,
                                         "ear.L.back": 40, "ear.R.back": 40}
                for k in LEGS:
                    a = w * t + ph[k]; rear = k[0] == "R"
                    d[f"{k}.w"] = 1.0; d[f"{k}.dy"] = (-1.8 if not rear else 0.6) + 1.6 * math.cos(a); d[f"{k}.dz"] = 1.6 + 1.3 * math.sin(a)
                return d
            self.pose_layer(ks, ch)

        def ride(self, f0, f1, fn):
            self.rides.append((f0, f1, fn))

        # ---------------------------------------------------------- evaluation
        @staticmethod
        def _trap(u, a):
            u = max(0.0, min(1.0, u)); a = max(1e-3, min(0.49, a)); vmax = 1.0 / (1.0 - a)
            if u < a: return 0.5 * vmax * u * u / a
            if u > 1 - a: return 1.0 - 0.5 * vmax * (1 - u) ** 2 / a
            return 0.5 * vmax * a + vmax * (u - a)

        def P(self, f):
            p = V(self.pos0)
            for (f0, f1, p0, p1, acc) in sorted(self.moves, key=lambda m: m[0]):
                if f <= f0: break
                p = p0.lerp(p1, self._trap((f - f0) / (f1 - f0), acc / max(1e-6, f1 - f0)))
            r = self._ride(f)
            if r is not None: return V((r[0][0], r[0][1]))
            return p

        def Y(self, f):
            r = self._ride(f)
            if r is not None: return r[1]
            ks = sorted(self.yawkeys)
            if f <= ks[0][0]: return ks[0][1]
            for (a, ya), (b, yb) in zip(ks, ks[1:]):
                if f <= b: return lerp(ya, yb, smoother((f - a) / max(1e-6, b - a)))
            return ks[-1][1]

        def _ride(self, f):
            for (f0, f1, fn) in self.rides:
                if f0 <= f <= f1: return fn(f)
            return None

        def Z(self, f):
            r = self._ride(f)
            if r is not None: return r[0][2]
            for j in self.jumps:
                if j["off"] <= f <= j["land"]:
                    u = (f - j["off"]) / (j["land"] - j["off"]); return 4 * j["h"] * u * (1 - u)
            p = self.P(f); return self.ground(p.x, p.y)

        def anchor(self, k, f):
            x, y, _, _ = LEGS[k]; p = self.P(f); yw = self.Y(f)
            v = Rz(yw) @ V((x * self.q.px, y * self.q.px, 0)); return V((p.x + v.x, p.y + v.y))

        def head_world(self, f):
            p = self.P(f); yw = self.Y(f); v = Rz(yw) @ V((0, HEAD_C[1] * self.q.px, 0))
            return V((p.x + v.x, p.y + v.y, self.Z(f) + HEAD_C[2] * self.q.px))

        def _plan(self):
            feet = {k: dict(steps=[], plant=self.anchor(k, 1), fy=self.Y(1)) for k in LEGS}
            evs = [(iv[0], "walk", iv) for iv in self.step_iv] + [(j["f0"], "jump", j) for j in self.jumps]
            for (_, kind, ev) in sorted(evs, key=lambda e: e[0]):
                if kind == "jump":
                    j = ev
                    for k in LEGS:
                        fr = k[0] == "F"; lift = j["off"] - (1 if fr else 0); land = j["land"] + (0 if fr else 2)
                        tgt = self.anchor(k, j["land"] + 3)
                        feet[k]["steps"].append(dict(kind="jump", lift=lift, land=land, p0=V(feet[k]["plant"]), p1=tgt, h=0.0,
                                                     y0=feet[k]["fy"], y1=self.Y(j["land"] + 3)))
                        feet[k]["plant"] = tgt; feet[k]["fy"] = self.Y(j["land"] + 3)
                    continue
                f0, f1, gname, T = ev; G = GAITS[gname]; Tsw = (1 - G["duty"]) * T
                for k in LEGS:
                    kk = 0
                    while True:
                        s = f0 + (G["off"][k] + kk) * T; kk += 1
                        if s >= f1: break
                        land = s + Tsw; tp = min(f1, land + G["duty"] * T * 0.5)
                        tgt = self.anchor(k, tp); ty = self.Y(tp)
                        if (tgt - feet[k]["plant"]).length < 0.35 * self.q.px and abs(angdiff(feet[k]["fy"], ty)) < 5: continue
                        if feet[k]["steps"] and s < feet[k]["steps"][-1]["land"] + 1:
                            dl = feet[k]["steps"][-1]["land"] + 1 - s; s += dl; land += dl
                        feet[k]["steps"].append(dict(lift=s, land=land, p0=V(feet[k]["plant"]), p1=tgt, h=G["h"], y0=feet[k]["fy"], y1=ty))
                        feet[k]["plant"] = tgt; feet[k]["fy"] = ty
                    fin = self.anchor(k, f1 + 4); fy = self.Y(f1 + 4)   # settle step if the paw ended off its rest spot
                    if (fin - feet[k]["plant"]).length > 0.6 * self.q.px or abs(angdiff(feet[k]["fy"], fy)) > 8:
                        s = max(f1 + 1 + "RL FL RR FR".split().index(k) * 2, feet[k]["steps"][-1]["land"] + 1 if feet[k]["steps"] else 0)
                        feet[k]["steps"].append(dict(lift=s, land=s + 5, p0=V(feet[k]["plant"]), p1=fin, h=0.9, y0=feet[k]["fy"], y1=fy))
                        feet[k]["plant"] = fin; feet[k]["fy"] = fy
            self.feet = feet
            self.steps = sorted((int(round(st["land"])), k) for k in LEGS for st in feet[k]["steps"])

        def foot(self, k, f):
            """world paw target (x, y, z) + swing flag + toe pitch"""
            ft = self.feet[k]
            plant = ft["steps"][0]["p0"] if ft["steps"] else ft["plant"]; fy = ft["steps"][0]["y0"] if ft["steps"] else ft["fy"]
            for st in ft["steps"]:
                if f < st["lift"]: return V((plant.x, plant.y, 0)), False, 0.0, fy
                if f < st["land"]:
                    u = (f - st["lift"]) / max(1e-6, st["land"] - st["lift"])
                    yy = st["y0"] + angdiff(st["y0"], st["y1"]) * smooth(u)
                    if st.get("kind") == "jump":
                        a = st["p0"].lerp(st["p1"], self._trap(u, 0.3)); return V((a.x, a.y, self.Z(f) + 1.0 * self.q.px * math.sin(math.pi * u))), "air", 0.0, yy
                    hu = u - math.sin(2 * math.pi * u) / (2 * math.pi); a = st["p0"].lerp(st["p1"], hu)
                    return V((a.x, a.y, st["h"] * self.q.px * math.sin(math.pi * u ** 0.8))), True, -25 * math.sin(math.pi * u), yy
                plant = st["p1"]; fy = st["y1"]
            return V((plant.x, plant.y, 0)), False, 0.0, fy

        def gait(self, f):
            env, ph, G = 0.0, 0.0, None
            for (f0, f1, g, Tg) in self.step_iv:
                w = smooth((f - f0 + 2) / 6) * (1 - smooth((f - f1 + 3) / 7))
                if w > env: env, ph, G = w, (f - f0) / Tg, GAITS[g]
            return env, ph, G

        def bake(self):
            q = self.q; px = q.px; n = self.n
            self._plan()
            nz = [Noise(self.seed * 11 + i) for i in range(8)]
            T = {c: [0.0] * (n + 1) for c in CH}
            speeds = [0.0] + [(self.P(min(n, f + 1)) - self.P(max(1, f - 1))).length * FPS / 2 for f in range(1, n + 1)]
            for f in range(1, n + 1):
                t = f / FPS; env, ph, G = self.gait(f); idle = 1 - env
                d = {c: 0.0 for c in CH}
                br = math.sin(t * 2 * math.pi / 2.2)
                d["body.dz"] += -0.3 + 0.12 * br; d["chest.pitch"] += -0.8 * br
                d["head.yaw"] += 5 * nz[0](t * 0.7) * idle; d["head.pitch"] += 3 * nz[1](t * 0.8); d["head.roll"] += 2 * nz[2](t * 0.6) * idle
                d["tail.up"] += 30; d["tail.curl"] += 14; d["tail.wag"] += self.wag_base * 14 * math.sin(t * 2 * math.pi * 0.9)
                d["ear.L.back"] += 4 * nz[3](t); d["ear.R.back"] += 4 * nz[4](t + 3)
                if env > 1e-3:
                    a = 2 * math.pi * ph; k = env
                    d["body.dz"] += -G["bob"] * k * 0.6 + G["bob"] * k * math.cos(2 * a)
                    d["chest.pitch"] += G["flex"] * k * math.sin(a); d["pelvis.pitch"] += -G["flex"] * k * math.sin(a)
                    d["body.pitch"] += (3 if G is GAITS["run"] else 1) * k * math.sin(a + 0.6)
                    d["body.roll"] += 1.5 * k * math.sin(a); d["chest.yaw"] += 2.5 * k * math.sin(a); d["pelvis.yaw"] += -2.5 * k * math.sin(a)
                    d["head.pitch"] += -0.6 * d["body.pitch"] - 0.5 * G["flex"] * k * math.sin(a)
                    d["tail.up"] += -14 * k if G is GAITS["run"] else 0
                    d["tail.wag"] += 10 * k * math.sin(a + 1.0)
                    d["ear.L.back"] += 10 * k * (1.5 if G is GAITS["run"] else 0.5); d["ear.R.back"] += 10 * k * (1.5 if G is GAITS["run"] else 0.5)
                for fn in self.layers:
                    for c, (v, w) in fn(f).items():
                        if c in d: d[c] = lerp(d[c], v, w)
                for fn in self.adds:
                    for c, v in fn(f).items():
                        if c in d: d[c] += v
                for c in CH: T[c][f] = d[c]
            # ---- look-at (neck 40 % / head 60 %, springs)
            ty = [0.0] * (n + 1); tp = [0.0] * (n + 1)
            looks = sorted(self.looks, key=lambda x: x[0])
            for f in range(1, n + 1):
                cur = None; amt = 1.0
                for (lf, tg, am) in looks:
                    if lf <= f: cur, amt = tg, am
                if cur is None: continue
                if hasattr(cur, "head_world"): tpos = cur.head_world(f)
                elif callable(cur): tpos = V(cur(f))
                else: tpos = V(cur)
                me = self.head_world(f); dv = tpos - me
                yw = math.degrees(math.atan2(dv.x, -dv.y))
                ty[f] = max(-110, min(110, angdiff(self.Y(f), yw))) * amt
                tp[f] = max(-35, min(40, -math.degrees(math.atan2(dv.z, max(0.1, dv.xy.length)))))
            ty[0] = ty[1]; tp[0] = tp[1]
            hy = spring(ty, 2.8, 0.7); hp = spring(tp, 2.6, 0.75)
            for f in range(1, n + 1):
                T["neck.yaw"][f] += 0.4 * hy[f]; T["head.yaw"][f] += 0.6 * hy[f]
                T["chest.yaw"][f] += 0.12 * hy[f]
                T["neck.pitch"][f] += 0.4 * hp[f]; T["head.pitch"][f] += 0.6 * hp[f]
            # ---- overlap: ears lag head motion + vertical motion; tail chain phase lag; head follow-through
            zv = [self.Z(max(1, f)) / px + T["body.dz"][max(1, f)] for f in range(n + 1)]
            zs = spring(zv, 3.2, 0.35)
            hpitch = [T["head.pitch"][f] + T["body.pitch"][f] for f in range(n + 1)]; hpitch[0] = hpitch[1]
            hps = spring(hpitch, 3.0, 0.4)
            for c in ("head.pitch", "head.roll", "head.yaw", "jaw"):
                arr = T[c]; arr[0] = arr[1]; T[c] = spring(arr, 5.0, 0.7)
            for sd in "LR":
                for c, fr, z in (("back", 4.0, 0.42), ("out", 4.0, 0.4)):
                    arr = T[f"ear.{sd}.{c}"]; arr[0] = arr[1]; T[f"ear.{sd}.{c}"] = spring(arr, fr, z)
            for f in range(1, n + 1):
                lag = (zs[f] - zv[f]); plag = hps[f] - hpitch[f]
                for sd in "LR":
                    T[f"ear.{sd}.back"][f] += max(-25, min(40, lag * 14 + plag * 0.8))
                    T[f"ear.{sd}.out"][f] += max(0.0, min(20, abs(lag) * 6))
            tw = T["tail.wag"]; tw[0] = tw[1]; tu = T["tail.up"]; tu[0] = tu[1]
            self.tw = [tw, spring(tw, 3.5, 0.45), spring(spring(tw, 3.5, 0.45), 3.5, 0.45)]
            self.tu = [spring(tu, 4.0, 0.6), spring(tu, 3.0, 0.5)]
            for c in CH:
                if c.endswith(".w") or c.endswith(".dx") or c.endswith(".dy") or c.endswith(".dz"): T[c][0] = T[c][1]
            self.T = T
            arm = q.arm
            for f in range(1, n + 1):
                p = self.P(f); yw = self.Y(f); z = self.Z(f); sq = 1.0 + T["sq"][f]; kq = 1.0 / math.sqrt(sq)
                arm.location = (p.x, p.y, z); arm.rotation_euler = (0, 0, math.radians(yw)); arm.scale = (kq, kq, sq)
                for dp in ("location", "rotation_euler", "scale"): arm.keyframe_insert(dp, frame=f)
                self._apply(f, p, yw, z, sq, kq)
                for pb in arm.pose.bones:
                    pb.keyframe_insert("rotation_quaternion", frame=f)
                    if pb.name == "body": pb.keyframe_insert("location", frame=f)
            for fc in fcurves(arm):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            self._bake_face()

        def _apply(self, f, p, yw, z, sq, kq):
            q = self.q; px = q.px; T = self.T; g = lambda c: T[c][f]
            Rinv = Rz(yw).transposed()
            def to_local(w):
                l = Rinv @ (V(w) - V((p.x, p.y, z))); return V((l.x / kq, l.y / kq, l.z / sq))
            Pb = V(BODY_C) * px; db = V((g("body.dx"), g("body.dy"), g("body.dz"))) * px
            Rb = Rzxy(g("body.yaw"), g("body.pitch"), g("body.roll"))
            Mbody = lambda v: Pb + db + Rb @ (V(v) - Pb)
            Rc = Rzxy(g("chest.yaw"), g("chest.pitch"), g("chest.roll")); Rp = Rzxy(g("pelvis.yaw"), g("pelvis.pitch"), g("pelvis.roll"))
            Pc = V(CHEST_P) * px; Pp = V(PELVIS_P) * px
            Mchest = lambda v: Mbody(Pc + Rc @ (V(v) - Pc)); Mpelvis = lambda v: Mbody(Pp + Rp @ (V(v) - Pp))
            q.set_bone("body", Rb, loc=db); q.set_bone("chest", Rc); q.set_bone("pelvis", Rp)
            Rn = Rzxy(g("neck.yaw"), g("neck.pitch"), 0); Rh = Rzxy(g("head.yaw"), g("head.pitch"), g("head.roll"))
            q.set_bone("neck", Rn); q.set_bone("head", Rh); q.set_bone("jaw", Rx(max(0.0, g("jaw")))); q.set_bone("mouth", Matrix.Identity(3))
            q.set_bone("ear.L", Ry(g("ear.L.out")) @ Rx(-g("ear.L.back"))); q.set_bone("ear.R", Ry(-g("ear.R.out")) @ Rx(-g("ear.R.back")))
            cu = g("tail.curl")
            q.set_bone("tail1", Rz(self.tw[0][f] * 0.45) @ Rx(self.tu[0][f]))
            q.set_bone("tail2", Rz(self.tw[1][f] * 0.35) @ Rx(cu * 0.5 + (self.tu[1][f] - self.tu[0][f]) * 0.5))
            q.set_bone("tail3", Rz(self.tw[2][f] * 0.35) @ Rx(cu * 0.8))
            # stick socket world matrix (armature -> world), for anim.Prop.anchor
            Mobj = Matrix.Translation((p.x, p.y, z)) @ Rz(yw).to_4x4() @ Matrix.Diagonal((kq, kq, sq, 1.0))
            Pn = V((0, -3.4, 9.0)) * px; Ph_ = V((0, -5.0, 10.8)) * px
            Racc = Rb @ Rc @ Rn @ Rh
            Pneck = Mchest(Pn); Phead = Pneck + (Rb @ Rc @ Rn) @ (Ph_ - Pn)
            Pm = V((0, -10.4, 9.5)) * px
            self.mouth_M[f] = Mobj @ Matrix.Translation(Phead + Racc @ (Pm - Ph_)) @ Racc.to_4x4()
            # legs
            for k, (x, y, fr, s) in LEGS.items():
                base, sd = LEGN[k]
                H = (Mchest if fr == "f" else Mpelvis)(V((x, y, HIP_Z)) * px)
                Rpar = Rb @ (Rc if fr == "f" else Rp)
                wpos, swing, toe, fyw = self.foot(k, f)
                A = to_local(wpos)
                w = max(0.0, min(1.0, g(f"{k}.w")))
                if self._ride(f) is not None: w = 1.0
                loc = V((x + g(f"{k}.dx"), y + g(f"{k}.dy"), g(f"{k}.dz"))) * px
                if swing == "air":                                           # tuck in the air (body-local)
                    j = next(j for j in self.jumps if j["off"] - 1 <= f <= j["land"] + 2)
                    u = (f - j["off"]) / max(1.0, j["land"] - j["off"])
                    if fr == "f": tuck = V((0, -1.6 * smooth(u * 1.6 - 0.4), 2.4 * math.sin(math.pi * min(1, u * 1.3)) + 0.4)) * px
                    else: tuck = V((0, 1.6 * (1 - smooth(u * 1.5)), 2.6 * smooth(u * 2.0) * (1 - smooth(u * 1.4 - 0.4)) + 0.4)) * px
                    lt = V((x * px, y * px, 0)) + tuck
                    ww = min(1.0, (f - j["off"] + 1) / 2.0, (j["land"] + 1 - f) / 2.0) if True else 1.0
                    A = A.lerp(lt, max(0.0, ww))
                A = A.lerp(loc, w)
                A = A + V((0, 0, ANKLE_Z * px))                               # IK target = ankle (paw top)
                a, b = q.L_up, q.L_lo
                cmin = FOLD_MIN * (a + b); dv = A - H                           # never fold a leg tighter than ~95 deg: the box limb
                hz0 = (A.z / px - ANKLE_Z - 0.3) / 1.2                          # 0 = paw on the ground .. 1 = clearly lifted
                aloft = smooth(max(0.0, min(1.0, hz0))) if (swing == "air" or w > 0.05) else 0.0   # grounded paws never move
                if dv.length < cmin and aloft > 0:
                    hz = dv.z; hd = V((dv.x, dv.y, 0))
                    if hd.length < 1e-5: hd = V((0, -1, 0))
                    hd.normalize(); r = math.sqrt(max(0.0, cmin * cmin - hz * hz)) if abs(hz) < cmin else 0.0
                    A = A.lerp(V((H.x + hd.x * r, H.y + hd.y * r, A.z)), aloft)
                dv = A - H; c = max(abs(a - b) + 1e-4, min((a + b) * 0.9995, dv.length)); u = dv.normalized()
                hint = V((0, 1, 0)) if fr == "f" else V((0, -1, 0))
                v = hint - u * hint.dot(u)
                if v.length < 1e-6: v = hint.copy()
                v.normalize()
                ca = max(-1.0, min(1.0, (a * a + c * c - b * b) / (2 * a * c))); sa = math.sqrt(1 - ca * ca)
                K = H + (u * ca + v * sa) * a
                d0 = V((0, 0, -1)); n0 = hint.copy(); M0 = Matrix((d0, n0, d0.cross(n0))).transposed()
                def frame(dvec):
                    d1 = dvec.normalized(); n1 = (v - d1 * v.dot(d1)).normalized(); return Matrix((d1, n1, d1.cross(n1))).transposed()
                Rt = frame(K - H) @ M0.transposed(); Rsh = frame(A - K) @ M0.transposed()
                Rpaw = Rz(0.0 if (w > 0.5) else angdiff(yw, fyw)) @ Rx(-toe * (0.8 if fr == "r" else 0.6))
                q.set_bone(f"{base}_up.{sd}", Rpar.transposed() @ Rt)
                q.set_bone(f"{base}_lo.{sd}", Rt.transposed() @ Rsh)
                Rrel = (Rsh.transposed() @ Rpaw).to_quaternion(); lim = math.radians(38.0)   # paw level, but the ankle hinge never
                lim = lim + (math.pi - lim) * (1.0 - aloft)                                    # grounded: paw stays level
                if Rrel.angle > lim: Rrel = Quaternion().slerp(Rrel, lim / Rrel.angle)         # folds past ~38 deg (no crumpled ankle)
                q.set_bone(f"{base[0]}paw.{sd}", Rrel.to_matrix())

        def _bake_face(self):
            q = self.q; n = self.n
            def keyswitch(objs, timeline):
                for o in objs.values(): o.keyframe_insert("scale", frame=1)
                for (f, k) in timeline:
                    for kk, o in objs.items():
                        o.scale = (1, 1, 1) if kk == k else (0.001,) * 3; o.keyframe_insert("scale", frame=max(1, f))
                for o in objs.values():
                    for fc in fcurves(o):
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
            ex = sorted(self.exprk, key=lambda x: x[0])
            keyswitch(q.exprs, ex)
            closed = set()
            cur = "neutral"; j = 0
            for f in range(1, n + 1):
                while j < len(ex) and ex[j][0] <= f: cur = ex[j][1]; j += 1
                if cur in ("happy", "love", "proud", "sleepy"): closed.add(f)
            r = random.Random(self.seed * 17 + 3); bl = list(self.blinks); f = r.randint(8, 30)
            while f < n - 3: bl.append(f); f += r.randint(50, 90)
            hy = self.T["head.yaw"]
            for f in range(3, n - 3):
                if abs(hy[f] - hy[f - 3]) > 14 and all(abs(f - b) > 12 for b in bl): bl.append(f)
            bl = [b for b in sorted(set(bl)) if not any((b + k) in closed for k in range(4))]
            o = q.blinkp; o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1)
            for b in bl:
                o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=b); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=b + 3)
            for fc in fcurves(o):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def cast36(B, kind, pos, yaw=0.0, name=None, **kw):
    """helper for the ms36 Block framework: 'puff' -> (Quad, QuadPerf), 'ender' -> (Char, EnderPerf). Appends the perf to
    B.perfs so B.bake() bakes it (bake order = cast order: cast the look-at targets FIRST is not required)."""
    name = name or kind
    if kind == "puff":
        q = Quad("puff", pos, yaw, name=name); p = QuadPerf(q, B.n, pos, yaw, seed=len(B.perfs) * 13 + 7)
    elif kind == "ender":
        import rig, mkskin_ms36 as M36
        M36.install(rig)
        from perf36 import EnderPerf
        q = rig.Char("ender", pos, yaw, name=name, style="v53", skinvar="B"); p = EnderPerf(q, B.n, pos, yaw, seed=len(B.perfs) * 13 + 5)
    else:
        return B.cast(kind, pos, yaw, name=name, **kw)
    B.perfs.append(p); B.chars[name] = q
    return q, p
