"""ACT B2 - THE AMBER CAVERN (shots 109-119, global 8382-9275): the missing kids asleep on the stones, Wick seats Steve,
Rocky tries to wake him, Wick melts into the LANTERN MAN, the moths take Rocky.
Also holds the small helper library shared by act_C / act_D / act_E (same agent): sitting, sleeping eyes, moths,
per-shot lights, Rocky's helmet lamp, chest compass, cut-constant keys, prop growth."""
import os, sys, math, random
from common import block, black, caption, fade, SHOT, FPS, SCR, HERE
import common as C

try:
    import bpy
    from mathutils import Vector as V, Matrix, Euler, Quaternion
except ImportError:
    bpy = None

if bpy is not None:
    from core import S, R, c8, link, FLAT, fcurves, smooth, smoother, lerp, SHEET
    from anim import Perf, keyc, SIDES, Rz
    from rig import ANKLE_Z, HIP_Z, SHOULDER_Z
    import mkskin_ms35 as MK
    import world as W

    SKIN = os.path.join(C.ENGINE, "assets", "skin53") + os.sep

    # ================================================================== sitting / riding performer
    class SitPerf(Perf):
        """Perf + seated intervals. sit(f0, f1, f2, f3, seat_top, drop_extra): ramps 0->1 over f0..f1, seated until f2,
        stands up f2..f3. Root lifted (small cast) or pelvis dropped (tall cast) so the thighs rest on a seat of height
        seat_top; feet hang/plant in front of the seat (no shin inside the stone: stand the root ~0.25 m in front of
        the seat centre). Works with walk/turn before/after."""
        def sit(self, f0, f1, f2=None, f3=None, seat_top=0.54, fwd=None, extra=0.0):
            self.__dict__.setdefault("sits", []).append((f0, f1, f2 if f2 is not None else 10 ** 6, f3 if f3 is not None else 10 ** 6,
                                                         seat_top, fwd, extra))

        def sitw(self, f):
            w = 0.0
            for (a, b, c, d, *_r) in getattr(self, "sits", []):
                if f <= a or f >= d: continue
                if f < b: w = max(w, smoother((f - a) / max(1, b - a)))
                elif f <= c: w = 1.0
                else: w = max(w, 1 - smoother((f - c) / max(1, d - c)))
            return w

        def _sitpar(self, f):
            for s in getattr(self, "sits", []):
                if s[0] < f < s[3]: return s
            ss = getattr(self, "sits", [])
            return ss[-1] if ss else (0, 0, 0, 0, 0.54, None, 0.0)

        def sit_geom(self, f):
            """(root lift m, pelvis drop px) when fully seated"""
            px = self.ch.px; st = self._sitpar(f)
            want = st[4] + 2.1 * px + st[6]                     # hip joint height over the seat (half thigh thickness)
            d = want - HIP_Z * px
            return (d, 0.0) if d > 0 else (0.0, -d / px)

        def Z(self, f):
            z = Perf.Z(self, f); w = self.sitw(f)
            if w > 0: z += w * self.sit_geom(f)[0]
            return z

        def foot_state(self, sd, f):
            base = Perf.foot_state(self, sd, f); w = self.sitw(f)
            if w <= 1e-4: return base
            px = self.ch.px; s = 1 if sd == "L" else -1
            p = self.P(f); yw = self.Y(f); lift, drop = self.sit_geom(f)
            hipz = HIP_Z * px + lift - drop * px
            fw = V((math.sin(R(yw)), -math.cos(R(yw)), 0)); side = (Rz(yw) @ V((s * 2.1 * px, 0, 0)))
            st = self._sitpar(f); fwd = st[5] if st[5] is not None else self.ch.L_thigh * 0.98
            az = max(ANKLE_Z * px + 0.002, hipz - self.ch.L_shin * 0.985)
            a = V((p.x, p.y, 0)) + fw * fwd + side; a.z = az
            return base[0].lerp(a, w), base[1], base[2] * (1 - w), False

        def shoulder_est(self, f, sd="R"):
            """estimated world position of a shoulder top (sitting aware) - for hands of other characters"""
            px = self.ch.px; s = 1 if sd == "L" else -1; p = self.P(f); yw = self.Y(f); w = self.sitw(f)
            lift, drop = self.sit_geom(f) if w > 0 else (0, 0)
            z = self.Z(f) - w * lift * 0 + (SHOULDER_Z + 1.2) * px - w * drop * px + (w * lift if False else 0)
            z = (SHOULDER_Z + 1.0) * px + w * (lift - drop * px) + Perf.Z(self, f)
            return V((p.x, p.y, 0)) + Rz(yw) @ V((s * 5.2 * px, 0.4 * px, 0)) + V((0, 0, z))

        def head_est(self, f, up=0.0):
            px = self.ch.px; p = self.P(f); w = self.sitw(f); lift, drop = self.sit_geom(f) if w > 0 else (0, 0)
            return V((p.x, p.y, 28 * px + up + w * (lift - drop * px) + Perf.Z(self, f)))

    def sitter(B, kind, seat_mark, name=None, off=0.25, var="B", extra=0.0):
        """cast a character already seated on a set seat (whole block)"""
        I = B.setinfo; sx, sy, sz = I["marks"][seat_mark]; yw = I["facing"][seat_mark]
        fw = (math.sin(R(yw)), -math.cos(R(yw)))
        pos = (sx + fw[0] * off, sy + fw[1] * off)
        ch, p = B.cast(kind, pos, yw, name=name, var=var)
        p.__class__ = SitPerf; p.sit(-10, -5, seat_top=sz, extra=extra)
        return ch, p

    def to_sit(p):
        p.__class__ = SitPerf; return p

    # ================================================================== poses
    def sleep_pose(p, keys, bow=20, seed=0):
        """seated sleeper: slumped chest, bowed head, hands resting on the thighs, slow deep breathing.
        keys = [(f, weight)] eased"""
        wf = Perf._wfn(keys); ph = seed * 1.7
        def ch(f):
            return {"armL.fwd": 38, "armR.fwd": 38, "armL.abd": 9, "armR.abd": 9, "armL.elbow": 46, "armR.elbow": 46,
                    "armL.twist": -8, "armR.twist": 8}
        p.pose_layer(keys, ch)
        def add(f):
            w = wf(f)
            if w <= 1e-4: return {}
            b = math.sin(f / FPS * 2 * math.pi / 4.2 + ph)
            return {"chest.pitch": w * (9 + 1.6 * b), "spine.pitch": w * 5, "head.pitch": w * (bow + 1.5 * b), "head.roll": w * 6 * math.sin(ph),
                    "sq.chest": w * 0.012 * b}
        p.add(add)

    def eyes_closed(ch, ranges, keep_blinks=True):
        """key the closed-eye overlay ON for the local frame ranges [(a, b)] (after bake); outside, keep the auto blinks"""
        o = ch.blinkp; old = []
        for fc in fcurves(o):
            if fc.data_path == "scale" and fc.array_index == 0:
                old = [(int(round(k.co.x)), k.co.y) for k in fc.keyframe_points]
        o.animation_data_clear()
        inside = lambda f: any(a - 4 <= f <= b + 4 for a, b in ranges)
        keys = {}
        if keep_blinks:
            for f, v in old:
                if not inside(f): keys[f] = v
        keys[1] = keys.get(1, 0.001)
        for a, b in ranges:
            keys[max(1, a)] = 1.0; keys[b + 1] = 0.001
        for f in sorted(keys):
            if inside(f) and not any(f in (max(1, a), b + 1) for a, b in ranges): continue
            v = keys[f]; o.scale = (v, v, v); o.keyframe_insert("scale", frame=f)
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"

    def hide_char(B, ch, f_on, f_off=None):
        """character visible only in local frames [f_on, f_off) (incl. bone-parented props/lights)"""
        vis(B, C.char_objects(ch), f_on, f_off)

    def vis(B, obs, f_on, f_off=None):
        """B.visible + children (lantern lights etc.); lights are hidden via hide_render too"""
        allo = []
        for o in obs:
            allo.append(o); allo += [c for c in o.children_recursive]
        B.visible(list({o.name: o for o in allo}.values()), f_on, f_off)

    # ================================================================== cuts: CONSTANT keys on every animated object
    def mirror_hide(B):
        """copy hide_render keys to hide_viewport (so the framework's ray-cast OCCLUSION QC ignores hidden objects).
        Render visibility is unchanged (renders use hide_render)."""
        for o in list(bpy.data.objects):
            ad = o.animation_data
            if not ad or not ad.action: continue
            fcs = [fc for fc in fcurves(o) if fc.data_path == "hide_render"]
            if not fcs: continue
            for k in list(fcs[0].keyframe_points):
                o.hide_viewport = bool(k.co.y > 0.5); o.keyframe_insert("hide_viewport", frame=int(round(k.co.x)))
            for fc in fcurves(o):
                if fc.data_path == "hide_viewport":
                    for k in fc.keyframe_points: k.interpolation = "CONSTANT"

    def cut_constant(B, extra_frames=()):
        """every keyframe at a shot's last local frame -> CONSTANT (no motion-blur smear into the next shot).
        Also mirrors hide_render -> hide_viewport (mirror_hide)."""
        mirror_hide(B)
        last = {B.range(sh)[1] for sh in B.shots} | set(extra_frames)
        for ob in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.materials):
            for fc in fcurves(ob):
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) in last: k.interpolation = "CONSTANT"

    # ================================================================== rest-space bone parenting
    def bone_parent_rest(ob, ch, bone, loc=(0, 0, 0)):
        """= common.bone_parent, but the parent inverse is built from the bone's REST pose only (common.bone_parent also
        bakes in arm.matrix_world at call time, which is not identity once the rig has been posed/moved -> the prop
        lands metres away, e.g. wick_coatglow at (36, 41)). `loc` = rest armature space, as in common.bone_parent."""
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        bl = ch.arm.data.bones[bone]
        ob.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        ob.location = loc

    # ================================================================== lights
    def area_light(name, loc, look, energy, rgb=(255, 230, 200), size=1.5, shadow=True):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = c8(rgb)
        o = link(bpy.data.objects.new(name, L)); o.location = loc
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(look) - V(loc)).to_track_quat("-Z", "Y")
        o.visible_camera = False
        try: o.visible_shadow = shadow
        except Exception: pass
        return o

    def point_light(name, loc, energy, rgb=(255, 160, 60), radius=0.2):
        L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = c8(rgb); L.shadow_soft_size = radius
        o = link(bpy.data.objects.new(name, L)); o.location = loc; return o

    def spot_light(name, loc, look, energy, rgb=(235, 242, 255), angle=40, blend=0.4, radius=0.05):
        L = bpy.data.lights.new(name, "SPOT"); L.energy = energy; L.color = c8(rgb); L.spot_size = R(angle); L.spot_blend = blend
        L.shadow_soft_size = radius
        o = link(bpy.data.objects.new(name, L)); o.location = loc
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(look) - V(loc)).to_track_quat("-Z", "Y")
        return o

    def key_energy(lo, keys, interp="LINEAR"):
        """keys [(local frame, energy)]"""
        L = lo.data if hasattr(lo, "data") and lo.type == "LIGHT" else lo
        for f, e in sorted(keys):
            L.energy = e; L.keyframe_insert("energy", frame=f)
        for fc in fcurves(L):
            for k in fc.keyframe_points: k.interpolation = interp

    def shot_energy(B, lo, shots, energy, ramp=0):
        """light on only during the given shots (CONSTANT on/off at the cuts)"""
        ks = [(1, 0.0)]
        for sh in shots:
            a, b = B.range(sh); ks += [(a, energy), (b, energy), (b + 1, 0.0)]
        key_energy(lo, ks, "CONSTANT")

    def key_val(sock, keys, interp="LINEAR"):
        for f, v in sorted(keys):
            sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

    # ================================================================== Rocky's helmet lamp / glowing bits
    def rocky_lamp(ch, energy=60.0, emit=6.0):
        """white spot from Rocky's helmet lamp + an emissive lens box (bone-parented to the head). returns (spot, lens material)"""
        px = ch.px
        m = bpy.data.materials.new(ch.name + "_lampglass"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c8((255, 248, 220)), 1); b.inputs["Emission Color"].default_value = (*c8((240, 246, 255)), 1)
        b.inputs["Emission Strength"].default_value = emit
        d = W.Decor(); d.box((0, 0, 0), (1.7 * px, 0.3 * px, 1.3 * px), m); lens = d.build(ch.name + "_lamplens")
        bone_parent_rest(lens, ch, "head", (0, -5.05 * px, 32.8 * px)); lens.visible_shadow = False
        L = bpy.data.lights.new(ch.name + "_lamp", "SPOT"); L.energy = energy; L.color = c8((235, 242, 255)); L.spot_size = R(38); L.spot_blend = 0.5
        L.shadow_soft_size = 0.02
        so = link(bpy.data.objects.new(ch.name + "_lamp", L))
        bone_parent_rest(so, ch, "head", (0, -5.3 * px, 32.8 * px))
        so.rotation_mode = "XYZ"; so.rotation_euler = (R(90), 0, 0)          # spot -Z -> character forward (-Y), slightly down below
        return so, b.inputs["Emission Strength"]

    def chest_compass(ch, name=None, d=None):
        """the iron compass worn on a cord, hanging on the chest (face forward). returns compass dict (needle rotates .z)"""
        import sets35 as S35
        px = ch.px; d = d or 3.2 * px
        cp = S35.compass_prop(name or ch.name + "_compass", d=d, open_lid=0.0, cord=True)
        root = cp["root"]
        bone_parent_rest(root, ch, "chest", (0, -2.2 * px, 20.6 * px))
        root.rotation_mode = "XYZ"; root.rotation_euler = (R(90), 0, 0)
        if cp.get("cord"): cp["cord"].scale = (0.55 * px / 0.056, 0.55 * px / 0.056, 1)
        return cp

    def hand_prop(ob, ch, side="R", loc=(0, 0, 0)):
        bone_parent_rest(ob, ch, "hand." + side, loc)
        return ob

    # ================================================================== moths
    _MOTH = {}

    def moth_mesh(scale=1.0):
        if scale in _MOTH:
            try:
                _MOTH[scale].name; return _MOTH[scale]          # still valid in this scene
            except ReferenceError:
                del _MOTH[scale]                                 # removed when a previous block was cleared
        m = bpy.data.materials.get("ms35_moth")
        if m is None:
            m = bpy.data.materials.new("ms35_moth"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*c8((255, 170, 60)), 1); b.inputs["Emission Color"].default_value = (*c8((255, 150, 40)), 1)
            b.inputs["Emission Strength"].default_value = 9.0
        s = 0.06 * scale
        vs = [(-0.12 * s, -0.5 * s, 0), (0.12 * s, -0.5 * s, 0), (0.12 * s, 0.5 * s, 0), (-0.12 * s, 0.5 * s, 0),       # body
              (0.1 * s, -0.25 * s, 0), (0.95 * s, -0.55 * s, 0.1 * s), (0.85 * s, 0.45 * s, 0.1 * s), (0.1 * s, 0.25 * s, 0),
              (-0.1 * s, -0.25 * s, 0), (-0.95 * s, -0.55 * s, 0.1 * s), (-0.85 * s, 0.45 * s, 0.1 * s), (-0.1 * s, 0.25 * s, 0)]
        me = bpy.data.meshes.new("moth"); me.from_pydata(vs, [], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 11, 10, 9)]); me.materials.append(m)
        _MOTH[scale] = me; return me

    class Moths:
        """a set of fluttering amber moths. path(f, i) -> world position for moth i at local frame f (or None = hidden)"""
        def __init__(self, name, n, path, frames, scale=1.0, seed=1):
            self.obs = []; r = random.Random(seed); me = moth_mesh(scale)
            f0, f1 = frames
            for i in range(n):
                o = link(bpy.data.objects.new("%s_%02d" % (name, i), me)); o.visible_shadow = False; self.obs.append(o)
                ph = r.randint(0, 3); prev = None; vis_prev = None
                for f in range(f0, f1 + 1):
                    p = path(f, i)
                    vis = p is not None
                    if vis != vis_prev:
                        o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f); vis_prev = vis
                    if not vis: continue
                    p = V(p)
                    if prev is not None and (p - prev).length > 1e-4:
                        d = p - prev; o.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
                    o.location = p; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
                    k = (f + ph) % 4
                    sx = (1.0, 0.55, 0.15, 0.55)[k]
                    o.scale = (sx, 1, 1); o.keyframe_insert("scale", frame=f)
                    prev = p
                if f0 > 1:
                    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
                o.hide_render = True; o.keyframe_insert("hide_render", frame=f1 + 1)
                for fc in fcurves(o):
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT" if fc.data_path in ("hide_render", "scale") else "LINEAR"

    def orbit_path(center_fn, r=0.32, h=0.12, speed=1.6, n=3, seed=0, wob=0.06):
        """moths circling a head: center_fn(f) -> V"""
        rr = random.Random(seed); ph = [rr.uniform(0, 6.28) for _ in range(n)]; sp = [speed * rr.uniform(0.8, 1.25) for _ in range(n)]
        rad = [r * rr.uniform(0.8, 1.2) for _ in range(n)]
        def fn(f, i):
            c = center_fn(f)
            if c is None: return None
            t = f / FPS; a = ph[i] + sp[i] * t * (1 if i % 2 == 0 else -1)
            return V(c) + V((rad[i] * math.cos(a), rad[i] * math.sin(a), h * math.sin(t * 2.3 + ph[i]) + wob * math.sin(t * 7 + i)))
        return fn

    # ================================================================== misc
    def scale_root(ch, gfn, f0, f1):
        """multiply the baked armature scale by g(f) on [f0, f1] (growth / shrink)"""
        arm = ch.arm
        for fc in fcurves(arm):
            if fc.data_path != "scale": continue
            for k in fc.keyframe_points:
                f = int(round(k.co.x))
                if f0 <= f <= f1: k.co.y *= gfn(f)

    def override_root(ch, fn, f0, f1):
        """after bake: armature location = fn(f) (world) on [f0, f1] (being carried)"""
        arm = ch.arm
        for f in range(f0, f1 + 1):
            S().frame_set(f); arm.location = fn(f); arm.keyframe_insert("location", frame=f)

    def emis_mat(name, rgb, strength):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
        b.inputs["Emission Strength"].default_value = strength
        return m, b.inputs["Emission Strength"]

    def add_face_plane(ch, key, png, ypx=-4.031):
        """extra face sheet (e.g. Wick melt frames) usable with p.expr(f, key)"""
        o = ch._plane(f"{ch.kind}_{key}", SHEET(f"f53_{ch.kind}_{key}", png, opaque=True), ypx, False)
        ch.exprs[key] = o; return o

    def herobrine_glow(ch, keys_strength, keys_light):
        for n in ch.eye_nodes: key_val(n.inputs[1], keys_strength)
        key_energy(ch.eye_light, keys_light)

    def look_at_cam(B, p, shot, amount=0.6):
        pass


    # ================================================================== exact posed points (after bake)
    def bone_pt(ch, bone, q_px):
        """world point of a rest-space point q (px units) carried by `bone`, at the CURRENT frame (after bake)"""
        pb = ch.arm.pose.bones[bone]; bl = ch.arm.data.bones[bone]; px = ch.px
        q = V((q_px[0] * px, q_px[1] * px, q_px[2] * px))
        return ch.arm.matrix_world @ (pb.matrix @ (bl.matrix_local.inverted() @ q))

    def sample(B, specs, f0=1, f1=None):
        """specs: dict key -> (ch, bone, q_px). returns dict key -> {f: V} for local frames f0..f1 (one frame_set per frame)"""
        f1 = f1 or B.n; out = {k: {} for k in specs}
        for f in range(f0, f1 + 1):
            S().frame_set(f)
            for k, (ch, bone, q) in specs.items(): out[k][f] = bone_pt(ch, bone, q)
        return out

    # ================================================================== simple collision QC (characters vs set solids / each other)
    def collqc(B, perfs, every=2, allow=(), r_k=3.0, tag=""):
        """perfs: dict name -> Perf. allow: [(nameA, nameB, f0, f1)] contact allowed (hugs, hand-offs).
        Each body = vertical cylinder r = r_k px at P(f), z in [Z, Z + h]. Set solids (I['solids']) tested with z overlap;
        a seated character ignores boxes whose top is below its seat (+2 cm). Notes appended to B.notes."""
        I = B.setinfo or {}; sol = I.get("solids", [])
        bad = {}
        def allowed(a, b, f):
            for (x, y, f0, f1) in allow:
                if {x, y} == {a, b} and f0 <= f <= f1: return True
            return False
        hid = getattr(B, "_hidden", {})
        def vis(nm, f):
            for (a, b) in hid.get(nm, []):
                if a <= f < b: return True
            return nm not in hid
        names = list(perfs)
        for f in range(1, B.n + 1, every):
            for nm in names:
                p = perfs[nm]
                if not vis(nm, f): continue
                P = p.P(f); px = p.ch.px; r = r_k * px * MK.DIMS.get(p.ch.kind, {}).get("w", 1.0)
                z0 = p.Z(f) + 0.06; z1 = p.Z(f) + p.ch.sp["h"] * 0.97
                sw = p.sitw(f) if hasattr(p, "sitw") else 0.0
                for (a, b) in sol:
                    if b[2] <= z0 + 0.05 or a[2] >= z1: continue
                    if sw > 0.12 and b[2] <= 0.6: continue
                    if a[0] - r < P.x < b[0] + r and a[1] - r < P.y < b[1] + r:
                        cx = min(max(P.x, a[0]), b[0]); cy = min(max(P.y, a[1]), b[1])
                        if math.hypot(P.x - cx, P.y - cy) < r:
                            bad.setdefault((nm, "set"), []).append(f)
                            if len(bad[(nm, "set")]) == 1: B.notes.append("  first box %s at P=(%.2f,%.2f)" % (str((a, b)), P.x, P.y))
                            break
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    if not (vis(a, f) and vis(b, f)) or allowed(a, b, f): continue
                    pa, pb_ = perfs[a], perfs[b]
                    d = (pa.P(f) - pb_.P(f)).length
                    if d < r_k * (pa.ch.px + pb_.ch.px) * 0.95: bad.setdefault((a, b), []).append(f)
        for k, fs in bad.items():
            msg = "COLLQC %s%s %s-%s local frames %s (n=%d)" % (B.name, tag, k[0], k[1], fs[:10], len(fs))
            print("[ms35]", msg); B.notes.append(msg)
        if not bad: B.notes.append("COLLQC %s%s: 0" % (B.name, tag))
        return bad

    def hide_char2(B, name, ch, f_on, f_off=None):
        hide_char(B, ch, f_on, f_off)
        B.__dict__.setdefault("_hidden", {}).setdefault(name, []).append((f_on, f_off or 10 ** 6))

    # ================================================================== framing QC (projected heads per shot subject)
    def frameqc(B, subjects, every=4, min_h=0.10):
        """subjects: {shot: [char names]} -> notes: FRAMEQC head cut / face off-frame / too small. Call at the END of the
        build (after camera functions are registered): keys the camera temporarily via B.cam.fn"""
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc = S(); cam = B.cam.ob; bad = {}
        for sh, names in subjects.items():
            a, b = B.range(sh)
            for f in list(range(a, b + 1, every)) + [b]:
                if f not in B.cam.fn: continue
                fn, fa, fb = B.cam.fn[f]; u = (f - fa) / max(1, fb - fa); sc.frame_set(f)
                loc, look, lens, roll = fn(f, u)
                cam.location = V(loc); cam.rotation_quaternion = C.look_q(V(loc), look, roll); B.cam.data.lens = lens
                bpy.context.view_layer.update()
                for nm in names:
                    ch = B.chars[nm]
                    top = w2c(sc, cam, bone_pt(ch, "head", (0, 0, 32.2))); face = w2c(sc, cam, bone_pt(ch, "head", (0, -4.2, 28)))
                    foot = w2c(sc, cam, ch.arm.matrix_world.to_translation())
                    hfrac = abs(top.y - foot.y)
                    why = None
                    if face.z <= 0: why = "behind camera"
                    elif not (0.02 < face.x < 0.98 and 0.02 < face.y < 0.98): why = "face off-frame (%.2f,%.2f)" % (face.x, face.y)
                    elif top.y > 1.0 and face.y < 0.9: why = "head cut (top %.2f)" % top.y
                    elif hfrac < min_h and top.y < 1.0: why = "small (%.2f)" % hfrac
                    if why: bad.setdefault((sh, nm, why.split(" (")[0]), []).append((f, why))
        for (sh, nm, w), v in bad.items():
            msg = "FRAMEQC %s shot %s %s: %s at %s" % (B.name, sh, nm, v[0][1], [x[0] for x in v][:6])
            print("[ms35]", msg); B.notes.append(msg)
        return bad

    def arc_pts(center, r, a0, a1, step=5):
        n = max(1, int(abs(a1 - a0) / step)); out = []
        for k in range(n + 1):
            a = R(a0 + (a1 - a0) * k / n); out.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a)))
        return out

    def walk_pts(p, f0, f1, pts, ts=9.0, run=False):
        """walk through waypoints, time split by length"""
        cur = p.cur_pos; segs = []; tot = 0.0
        for q in pts:
            d = (V(q) - cur).length; segs.append((q, d)); tot += d; cur = V(q)
        f = f0
        for q, d in segs:
            g = f + max(3, int(round((f1 - f0) * d / max(1e-6, tot))))
            if q is segs[-1][0]: g = f1
            p.walk(f, g, q, ts=ts, run=run); f = g


# ======================================================================== in-shot camera cuts
# Minimal framework wrapper (act-local): after Cam.finish keys the camera, frames listed in B._extra_cuts get CONSTANT
# interpolation too, so an in-shot cut does not smear (motion blur START) on the frame before it. Other blocks: no-op.
if bpy is not None and not getattr(C, "_ms35_cut_wrap", False):
    C._ms35_cut_wrap = True
    _orig_cam_finish = C.Cam.finish
    def _cam_finish_cuts(self, *a, **k):
        r = _orig_cam_finish(self, *a, **k)
        cuts = set(getattr(self.B, "_extra_cuts", ()) or ())
        if cuts:
            for idb in (self.ob, self.data):
                for fc in fcurves(idb):
                    for kp in fc.keyframe_points:
                        if int(round(kp.co.x)) in cuts: kp.interpolation = "CONSTANT"
        return r
    C.Cam.finish = _cam_finish_cuts


# ======================================================================== B2 BLOCK
SEATS = ("mo", "brick", "fuse", "kai", "steve", "empty")


def cavern_base(B, sleepers=("mo", "brick", "fuse", "kai"), awake_from=None):
    """amber cavern + set fog + the seated sleepers (with closed eyes + orbiting moths unless awake). returns dict"""
    I = B.set("amber_cavern")
    B.sets.add_fog(I, density=0.010, ground=True)
    out = dict(I=I, ch={}, p={})
    for k, kind in enumerate(sleepers):
        ch, p = sitter(B, kind, "seat_" + kind, off=0.22)
        out["ch"][kind] = ch; out["p"][kind] = p
    return out


def sleepers_finish(B, base, frames_asleep, moth_frames=None, seed=5):
    """after B.bake(): closed eyes + moths on every sleeper (frames_asleep: dict kind -> (a, b) local)"""
    for kind, (a, b) in frames_asleep.items():
        ch = base["ch"][kind]; p = base["p"][kind]
        eyes_closed(ch, [(a, b)])


def cavern_lights(I, dome=0.6, cold=0.35, rows=1.0):
    """tone the set's own lights down (deep black shadows); faces get per-shot lights"""
    L = I["lights"]
    for k in ("dome0", "dome1", "dome2"): L[k].data.energy *= dome
    L["cold_fill"].data.energy *= cold; L["rows"].data.energy *= rows


def wick_path_angle(a, r=8.45):
    return (0.5 + r * math.cos(R(a)), 45.5 + r * math.sin(R(a)))


@block("109-119", name="B2_cavern")
def B2_cavern(B):
    base = cavern_base(B)
    I = base["I"]; M = I["marks"]; chs = base["ch"]; ps = base["p"]
    cavern_lights(I)
    rg = lambda sh: B.range(sh)
    for k, kind in enumerate(("mo", "brick", "fuse", "kai")):
        sleep_pose(ps[kind], [(1, 1.0)], bow=18 + 3 * k, seed=k)
        ps[kind].expr(1, "sleepy")
    # ---------------------------------------------------------------- Steve: sleepwalks, led by Wick, sits on his stone
    sx, sy, sz = M["seat_steve"]; syaw = I["facing"]["seat_steve"]
    fw = V((math.sin(R(syaw)), -math.cos(R(syaw)), 0)); right = V((-math.cos(R(syaw)), -math.sin(R(syaw)), 0))
    seat_root = V((sx, sy, 0)) + fw * 0.22
    st, sp = B.cast("steve", (9.4, 30.0), 195); to_sit(sp)
    sp.walk(2, 190, (7.3, 37.7), ts=12.5)
    sp.walk(190, 222, (6.6, 38.65), ts=12.5)
    sp.walk(222, 246, (5.2, 38.25), ts=12.5)
    sp.turn(246, 260, syaw)
    sp.walk(258, 272, tuple(seat_root.xy), ts=12, face=False)
    sp.sit(256, 276, seat_top=sz)
    sp.expr(1, "sleepy")
    sleep_pose(sp, [(1, 0.3), (256, 0.3), (282, 1.0)], bow=20, seed=7)
    # shaken by Rocky (114) - body wobble
    a114, b114 = rg("114")
    sp.add(lambda f: {} if not (a114 + 40 <= f <= a114 + 72) else
           {"chest.roll": 7 * math.sin((f - a114) * 0.9) * smooth((f - a114 - 40) / 4) * (1 - smooth((f - a114 - 66) / 6)),
            "head.roll": -9 * math.sin((f - a114) * 0.9 - 0.8) * smooth((f - a114 - 40) / 4) * (1 - smooth((f - a114 - 66) / 6))})
    # ---------------------------------------------------------------- Wick
    wk, wp = B.cast("wick", (10.01, 29.85), 195)
    lan = MK.lantern("wick_lantern", 0.75, 22.0, 2.2); MK.hold_lantern(wk, lan, "R")
    wp.walk(3, 190, (7.91, 37.55), ts=11.5)
    wp.walk(190, 222, (7.22, 38.74), ts=11.5)
    wp.walk(222, 250, (6.01, 38.47), ts=11.5)
    wp.turn(250, 262, syaw)
    wp.grab([(2, 0), (10, 1), (262, 1), (276, 0)], "L", lambda f: sp.shoulder_est(f, "R") + V((0, 0, 0.04)))
    wp.expr(1, "smile")
    k1 = wick_path_angle(282); k2 = wick_path_angle(260)
    walk_pts(wp, 274, 380, [(4.65, 38.95), k1, k2], ts=11)        # one unbroken walk past the sleepers (~1.7 m/s)
    kai_sh = ps["kai"].shoulder_est(10, "R")
    wp.grab([(324, 0), (332, 1), (338, 1), (346, 0)], "L", lambda f: kai_sh + V((0, 0, 0.05)))
    wp.look(318, kai_sh + V((0, 0, 0.3)))
    wp.turn(378, 384, -90, steps=False)
    fu_sh = ps["fuse"].shoulder_est(10, "R")
    wp.grab([(380, 0), (388, 1), (396, 1), (404, 0)], "L", lambda f: fu_sh + V((0, 0, 0.05 + 0.03 * math.sin(f * 0.6))))
    wp.look(372, fu_sh + V((0, 0, 0.3)))
    wp.look(406, None)
    k3 = wick_path_angle(252)
    wp.walk(404, 420, k3, ts=11)
    wp.turn(420, 428, -100, steps=True)
    # 115: slowly turns toward Rocky, sniffs, stares
    a115, b115 = rg("115"); a116, b116 = rg("116")
    rocky_hide2 = V((6.6, 37.2, 1.4))
    wp.turn(a115 + 6, a115 + 40, 92)
    wp.accent({"head.pitch": [(a115 + 30, 0), (a115 + 34, -8), (a115 + 38, -3), (a115 + 42, -9), (a115 + 48, -2), (a115 + 56, 0)],
               "chest.pitch": [(a115 + 30, 0), (a115 + 36, -3), (a115 + 50, 0)]})
    wp.look(a115 + 44, rocky_hide2)
    wp.expr(a115 + 46, "smirk")
    # 116: melt
    for k in (1, 2, 3): add_face_plane(wk, "melt%d" % k, SKIN + "wick_B_melt%d.png" % k)
    wp.expr(a116 + 10, "melt1"); wp.expr(a116 + 18, "melt2"); wp.expr(a116 + 26, "melt3")
    wp.accent({"head.pitch": [(a116 + 8, 0), (a116 + 30, 6), (b116, 6)], "chest.pitch": [(a116 + 8, 0), (a116 + 30, -6), (b116, -6)]})
    # ---------------------------------------------------------------- Lantern Man (117+)
    a117, b117 = rg("117"); a118, b118 = rg("118"); a119, b119 = rg("119")
    lm, lp = B.cast("lanternman", k3, 92)
    glow_core, glow_eye = MK.glow_lantern_man(lm, chest=12.0, eye=2.5)
    llan = MK.lantern("lm_lantern", 1.35, 60.0, 1.3); MK.hold_lantern(lm, llan, "R")
    lp.pose_layer([(a117 + 24, 0), (a117 + 44, 1), (b119, 1)],
                  lambda f: {"armR.fwd": 78 + 4 * math.sin(f * 0.15), "armR.abd": 12, "armR.elbow": 10,
                             "armL.abd": 38, "armL.fwd": 20, "armL.elbow": 30})
    lp.look(a117, V((6.6, 37.2, 1.6))); lp.look(a118 + 10, V((7.5, 34.0, 1.8)))
    lp.accent({"chest.pitch": [(a117, 4), (a117 + 30, -4), (b119, -2)], "head.pitch": [(a117, 0), (a117 + 30, 6), (b119, 4)]})
    # ---------------------------------------------------------------- Rocky A (109-113): peeks, then hides behind the boulder
    ra, rap = B.cast("rocky", (-0.9, 23.6), 175, name="rocky_a")
    rap.crouch([(1, 0.55), (60, 0.65)], depth=3.5, lean=14)
    rap.expr(1, "scared"); rap.look(1, sp, 0.9)
    rap.take(70, 0.6)
    a113, b113 = rg("113")
    walk_pts(rap, 130, 330, [(-2.2, 20.6), (-3.6, 17.6), (-4.6, 17.15)], ts=10)
    rap.turn(330, 346, 128)
    rap.crouch([(330, 0.0), (346, 0.4), (b113, 0.45)], depth=3.0, lean=10)
    rap.look(a113, V((2.0, 37.0, 1.4)))
    rap.expr(a113, "shock"); rap.take(a113 + 8, 0.8)
    rap.pose_layer([(a113 + 10, 0), (a113 + 22, 1), (b113, 1)],
                   lambda f: {"armL.fwd": 128, "armR.fwd": 128, "armL.abd": -14, "armR.abd": -14, "armL.elbow": 118, "armR.elbow": 118,
                              "armL.twist": 30, "armR.twist": -30, "armL.wrist": 10, "armR.wrist": 10})
    rap.expr(a113 + 24, "scared")
    # ---------------------------------------------------------------- Rocky B (114-119): sneaks to Steve, shakes him, hides, moths
    rb, rbp = B.cast("rocky", (7.6, 35.9), 0, name="rocky_b")
    lamp_b, lamp_b_em = rocky_lamp(rb, 70.0)
    rbp.crouch([(a114, 0.55), (a114 + 34, 0.55), (a114 + 40, 0.25), (a114 + 70, 0.25), (a114 + 80, 0.9), (a118 + 4, 0.9),
                (a118 + 14, 0.1)], depth=3.2, lean=16)
    rbp.walk(a114 + 2, a114 + 22, (6.7, 38.5), ts=8.5)
    front = seat_root + fw * 0.8
    rbp.walk(a114 + 22, a114 + 36, tuple(front.xy), ts=8.5)
    rbp.turn(a114 + 34, a114 + 42, syaw + 180)
    rbp.expr(a114, "worried")
    shake = lambda f: 0.045 * math.sin((f - a114) * 0.9)
    rbp.grab([(a114 + 38, 0), (a114 + 44, 1), (a114 + 66, 1), (a114 + 70, 0)], "L",
             lambda f: sp.shoulder_est(f, "L") + right * shake(f))
    rbp.grab([(a114 + 38, 0), (a114 + 44, 1), (a114 + 66, 1), (a114 + 70, 0)], "R",
             lambda f: sp.shoulder_est(f, "R") + right * shake(f))
    rbp.expr(a114 + 44, "scared")
    hd = lambda f: sp.head_est(f, 0.0)
    swipe = lambda f: hd(f) + fw * 0.12 + right * (0.32 - 0.64 * smooth((f - (a114 + 72)) / 8)) + V((0, 0, 0.22 - 0.39))
    rbp.grab([(a114 + 68, 0), (a114 + 72, 1), (a114 + 80, 1), (a114 + 84, 0)], "R", swipe)
    rbp.expr(a114 + 82, "worried")
    walk_pts(rbp, a114 + 80, b114 + 8, [(6.75, 38.4), (6.62, 37.2)], ts=8)
    rbp.turn(b114 + 8, b114 + 20, -100)
    rbp.look(a115, wp, 0.9)
    rbp.expr(a115 + 40, "scared")
    rbp.walk(a118 + 6, a118 + 40, (7.5, 34.0), ts=10)
    rbp.turn(a118 + 40, a118 + 52, -111)
    rbp.look(a118 + 6, lp)
    rbp.take(a118 + 2, 0.7); rbp.expr(a118 + 2, "eek")
    rbp.stumble(a118 + 44, a118 + 70, 2.0)
    rbp.expr(a118 + 60, "sleepy")
    rbp.accent({"head.roll": [(a118 + 60, 0), (a118 + 72, 7), (a119 + 10, -5), (a119 + 30, 6), (a119 + 50, -3), (b119, 2)],
                "chest.pitch": [(a119, 0), (b119, 5)]})
    rbp.expr(a119 + 50, "neutral")
    # ---------------------------------------------------------------- bake + post
    B.bake()
    for kind in ("mo", "brick", "fuse", "kai"): eyes_closed(chs[kind], [(1, B.n)])
    eyes_closed(st, [(1, B.n)])
    eyes_closed(rb, [(a119 + 30, a119 + 33), (a119 + 56, a119 + 59)])
    hide_char2(B, "wick", wk, 1, a117); vis(B, [lan], 1, a117)
    hide_char2(B, "lanternman", lm, a117); vis(B, [llan], a117)
    hide_char2(B, "rocky_a", ra, 1, a114)
    hide_char2(B, "rocky_b", rb, a114); vis(B, [lamp_b], a114)
    scale_root(lm, lambda f: 0.68 + 0.32 * smoother((f - a117) / 28.0), a117, B.n)
    # Wick's coat opens on an amber glow (116)
    gm, gs = emis_mat("wick_coatglow", (255, 150, 40), 0.0)
    d = W.Decor(); d.box((0, 0, 0), (3.2 * wk.px, 0.25 * wk.px, 7 * wk.px), gm); cg = d.build("wick_coatglow")
    bone_parent_rest(cg, wk, "chest", (0, -2.2 * wk.px, 19.5 * wk.px)); cg.visible_shadow = False
    key_val(gs, [(1, 0.0), (a116 + 20, 0.0), (a116 + 34, 6.0)])
    cgl = point_light("wick_coreglow", (0, 0, 0), 0.0, (255, 150, 50), 0.1); bone_parent_rest(cgl, wk, "chest", (0, -5 * wk.px, 19.5 * wk.px))
    key_energy(cgl, [(1, 0), (a116 + 20, 0), (a116 + 34, 25)])
    # Rocky's lamp: on until 119, flickers and dies
    fl = [(1, 70), (a119 + 10, 70), (a119 + 12, 8), (a119 + 14, 60), (a119 + 18, 0), (a119 + 21, 50), (a119 + 23, 0),
          (a119 + 30, 30), (a119 + 31, 0), (a119 + 40, 0)]
    key_energy(lamp_b, fl, "CONSTANT"); key_val(lamp_b_em, [(f, 6.0 * e / 70.0) for f, e in fl], "CONSTANT")
    # LM lantern brightens when raised
    key_energy(bpy.data.objects[llan["light"]], [(a117, 10), (a117 + 40, 40), (b119, 45)])
    # ---------------------------------------------------------------- moths
    specs = {k: (chs[k], "head", (0, 0, 33.5)) for k in ("mo", "brick", "fuse", "kai")}
    specs["steve"] = (st, "head", (0, -0.5, 32.4)); specs["rocky"] = (rb, "head", (0, 0, 31))
    specs["lmhand"] = (lm, "hand.R", (-6, 0, 9))
    pts = sample(B, specs)
    for j, k in enumerate(("mo", "brick", "fuse", "kai")):
        Moths("moth_" + k, 3, orbit_path(lambda f, k=k: pts[k][f] + V((0, 0, 0.15)), r=0.34, seed=j), (1, B.n), seed=j)
    land = rg("111")[0] + 62; off_ = a114 + 76; back = a114 + 88
    hov = V((seat_root.x, seat_root.y, 2.6))
    def steve_moth(f, i):
        top = pts["steve"][f]
        if f < land - 40: return None
        if f < land:
            u = (f - (land - 40)) / 40.0; a = u * 9.0
            c = hov.lerp(top, smoother(u)); return c + V((0.35 * (1 - u) * math.cos(a), 0.35 * (1 - u) * math.sin(a), 0.1 * (1 - u)))
        if off_ <= f < back:
            u = (f - off_) / float(back - off_); a = u * 8.0
            return top + V((0.45 * math.sin(math.pi * u) * math.cos(a), 0.45 * math.sin(math.pi * u) * math.sin(a), 0.5 * math.sin(math.pi * u)))
        return top
    Moths("moth_steve", 1, steve_moth, (1, B.n), seed=9)
    def swarm(f, i):
        t0 = a118 + 4 + i * 0.6; t1 = t0 + 18
        if f < t0: return None
        src = pts["lmhand"][f] if f in pts["lmhand"] else pts["lmhand"][B.n]
        hd_ = pts["rocky"][f] + V((0, 0, 0.1))
        rr = random.Random(i); ph = rr.uniform(0, 6.28); rad = rr.uniform(0.35, 0.75); sp_ = rr.uniform(2.5, 4.5) * (1 if i % 2 else -1)
        orb = hd_ + V((0, 0, 0.5)) + V((1.5 * rad * math.cos(ph + sp_ * f / FPS), rad * math.sin(ph + sp_ * f / FPS), rr.uniform(-0.25, 0.35) + 0.08 * math.sin(f * 0.3 + i)))
        if f < t1:
            u = smoother((f - t0) / (t1 - t0)); mid = src.lerp(orb, 0.5) + V((0, 0, 0.8 * math.sin(math.pi * u)))
            return src * (1 - u) ** 2 + mid * 2 * u * (1 - u) + orb * u * u
        return orb
    Moths("swarm", 36, swarm, (a118, B.n), seed=21)
    # ---------------------------------------------------------------- lights per shot (faces)
    kl = area_light("k109", (1.0, 26.0, 3.0), (-1.5, 22.6, 1.6), 60, (255, 190, 130), 2.0); shot_energy(B, kl, ["109"], 60)
    kl = area_light("k110", (0.5, 42.0, 2.0), (-2.0, 37.5, 1.2), 140, (255, 170, 100), 4.0); shot_energy(B, kl, ["110"], 140)
    kl = area_light("k111", (4.4, 40.4, 2.4), (5.6, 37.8, 1.2), 70, (255, 180, 120), 2.0); shot_energy(B, kl, ["111"], 70)
    kl = area_light("k112", (0.5, 40.5, 2.6), (1.0, 37.5, 1.6), 90, (255, 170, 100), 4.0); shot_energy(B, kl, ["112"], 90)
    kl = area_light("k113", (-2.6, 19.4, 2.4), (-4.6, 17.2, 1.8), 30, (255, 175, 110), 1.0); shot_energy(B, kl, ["113"], 30)
    kl = area_light("k114", (3.4, 36.0, 2.4), (5.4, 38.0, 1.3), 50, (255, 180, 120), 1.6); shot_energy(B, kl, ["114"], 50)
    kl = area_light("k115", (-0.4, 39.4, 2.2), (-2.1, 37.5, 1.6), 40, (255, 175, 110), 1.2); shot_energy(B, kl, ["115", "116"], 40)
    kl = area_light("k119", (5.8, 35.2, 2.0), (7.5, 34.0, 1.9), 35, (255, 150, 60), 1.0); shot_energy(B, kl, ["118", "119"], 35)
    kl = area_light("k117", (-0.5, 40.0, 0.7), (-2.1, 37.5, 2.0), 90, (255, 160, 80), 1.5); shot_energy(B, kl, ["117"], 90)
    # ---------------------------------------------------------------- cameras
    # 109a establishing (inside the ring, sleepers' faces), 109b Rocky's face reacting at the entrance
    B.cam.move("109", (0.5, 40.6, 1.85), (0.3, 40.3, 1.7), (-0.9, 36.4, 0.9), (0.9, 36.4, 0.9), 17, 18, t0=0.0, t1=2.29)
    B.cam.move("109", (-0.66, 26.4, 1.85), (-0.68, 26.1, 1.85), (-0.9, 23.6, 1.72), (-0.9, 23.6, 1.72), 30, 32, t0=2.33)
    B.cam.handheld("109", 0.006, 0.2)
    kl = area_light("k109a", (0.5, 39.8, 2.6), (0.5, 36.5, 1.0), 120, (255, 180, 110), 4.0); shot_energy(B, kl, ["109"], 120)
    def cam110(f, u):
        th = R(lerp(212, 286, smooth(u))); tl = R(lerp(214, 288, smooth(u)))
        return (V((0.5 + 5.0 * math.cos(th), 45.5 + 5.0 * math.sin(th), 1.45)), V((0.5 + 9.4 * math.cos(tl), 45.5 + 9.4 * math.sin(tl), 1.0)), 30, 0.0)
    B.cam._set("110", cam110)
    B.cam.move("111", (3.0, 41.3, 1.5), (3.25, 41.0, 1.42), (6.0, 38.0, 1.2), (5.75, 37.8, 1.1), 26, 28)
    def cam112(f, u):
        P = wp.P(f)
        if f < rg("112")[0] + 25:                      # side-tracking while he leaves Steve
            lz = lerp(1.2, 1.5, smooth(min(1.0, u / 0.2)))
            return (V((P.x - 1.8, max(P.y - 0.45, 37.15), lz + 0.12)), V((P.x, P.y, lz)), 26, 0.0)
        # reverse: from between the sleepers (fuse / kai), looking up at his kind face as he pats them
        a_, b_ = rg("112")[0] + 25, rg("112")[1]; w = smooth((f - a_) / max(1, b_ - a_))
        return (V((4.0, 35.6, 2.35)).lerp(V((-0.4, 35.6, 2.3)), w), V((P.x, P.y, 1.42)), 26, 0.0)
    B.cam._set("112", cam112)
    B.cam.push("113", (-2.2, 18.95, 1.95), (-4.55, 17.2, 1.7), 0.3, 27, 29)
    B.cam.move("114", (2.7, 36.6, 1.55), (2.85, 36.8, 1.5), (5.7, 37.7, 1.4), (5.4, 38.1, 1.35), 22, 23)
    B.cam.move("115", (-0.2, 39.2, 1.65), (-0.45, 38.95, 1.62), (-2.11, 37.46, 1.6), None, 32, 34)
    B.cam.push("116", (-0.7, 38.05, 1.66), (-2.11, 37.46, 1.6), 0.2, 36, 38)
    B.cam.shake("116", 1.25, amp=0.012, dur=0.5)
    B.cam.move("117", (0.5, 40.6, 0.8), (0.25, 40.3, 0.9), (-2.1, 37.5, 1.5), (-2.1, 37.5, 2.3), 24, 24)
    # 118a (<=1.4 s): the Lantern Man sends the swarm - over his shoulder toward Rocky; 118b: medium on Rocky as they reach him
    B.cam.move("118", (9.6, 38.6, 2.8), (9.4, 38.5, 2.75), (0.5, 36.4, 1.3), (0.5, 36.2, 1.4), 28, 30, t0=0.0, t1=1.35)
    B.cam._set("118", lambda f, u: (V((5.0, 32.7, 1.8)), V((rbp.P(f).x, rbp.P(f).y, 1.7)), 30, 0.0), t0=1.4)
    B.cam.handheld("118", 0.01, 0.4)
    B.cam.push("119", (5.5, 34.85, 1.8), (7.5, 34.0, 1.62), 0.15, 24, 25)
    B.grade("cave")
    collqc(B, {"steve": sp, "wick": wp, "rocky_a": rap, "rocky_b": rbp, "lanternman": lp,
               "mo": ps["mo"], "brick": ps["brick"], "fuse": ps["fuse"], "kai": ps["kai"]},
           allow=[("steve", "wick", 1, 300), ("rocky_b", "steve", a114 + 30, a114 + 90)])
    frameqc(B, {"109": ["rocky_a"], "110": [], "111": ["steve", "wick"], "112": ["wick"], "113": ["rocky_a"], "114": ["rocky_b", "steve"],
                "115": ["wick"], "116": ["wick"], "117": ["lanternman"], "118": ["rocky_b"], "119": ["rocky_b"]})
    B._extra_cuts = (B.f("109", 2.33) - 1, rg("112")[0] + 24, B.f("118", 1.4) - 1)     # in-shot camera cuts (CONSTANT keys, see _cam_cut_wrap)
    cut_constant(B, extra_frames=B._extra_cuts)
    # 112: shorter shutter so Wick's face reads while he walks past the sleepers
    sc = bpy.context.scene; a112, b112 = rg("112")
    for f_, v_ in ((1, 0.3), (a112, 0.1), (b112 + 1, 0.3)):
        sc.render.motion_blur_shutter = v_; sc.render.keyframe_insert("motion_blur_shutter", frame=f_)
    for fc in fcurves(sc):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"
