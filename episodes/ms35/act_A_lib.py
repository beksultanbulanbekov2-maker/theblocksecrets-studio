"""MS35 acts A1-A3 shared helpers (act_A_lib.py: imported by act_A1/A2/A3; registers no blocks).
Wrappers only - common.py / sets35.py / rig.py / anim.py are not edited."""
import os, math, random, types
import common as C
from common import FPS, SHOT, SCR

TEX = os.path.join(C.HERE, "assets", "actA")

if C.bpy is not None:
    import bpy
    from mathutils import Vector as V, Matrix, Quaternion, Euler
    from core import S, R, c8, link, FLAT, fcurves, smooth, smoother, lerp
    from anim import keyc, Prop, angdiff, Rz
    import world as W
    from rig import ANKLE_Z
    from h35 import plight, spot

    # ------------------------------------------------------------------ teleport with a clean feet re-plant
    def _foot_state_tele(self, sd, f):
        """anim.Perf.foot_state + teleport steps (jump entries with h < 0): feet jump from p0 to p1 exactly at land."""
        ft = self.feet[sd]; steps = ft["steps"]
        plant = V(steps[0]["p0"]) if steps else V(ft["plant"]); fyaw = steps[0]["y0"] if steps else ft["fyaw"]
        k0 = 0                                       # start after the last teleport already passed (older steps are void)
        for i, st in enumerate(steps):
            if st.get("kind") == "jump" and st["h"] < 0 and f >= st["land"]: k0 = i
        if k0: plant, fyaw = steps[k0]["p1"], steps[k0]["y1"]
        for st in steps[k0:]:
            if st.get("kind") == "jump" and st["h"] < 0:
                if f < st["land"]: return self._ankle_contact(st["p0"], st["y0"], 0.0), st["y0"], 0.0, False
                plant, fyaw = st["p1"], st["y1"]; continue
            if st.get("kind") == "jump":
                if f < st["lift"] - 2: return self._ankle_contact(st["p0"], st["y0"], 0.0), st["y0"], 0.0, False
                if f < st["lift"]:
                    pt = -st["toe"] * smooth((f - (st["lift"] - 2)) / 2)
                    return self._ankle_contact(st["p0"], st["y0"], pt), st["y0"], pt, False
                if f < st["land"]:
                    u = (f - st["lift"]) / (st["land"] - st["lift"])
                    a0 = self._ankle_contact(st["p0"], st["y0"], -st["toe"]); a1 = self._ankle_contact(st["p1"], st["y1"], 0.0)
                    a = a0.lerp(a1, self._trap(u, 0.6 / max(1.0, st["land"] - st["lift"])))
                    a.z += self.Z(f) + 0.22 * st["h"] * math.sin(math.pi * u)
                    pt = -st["toe"] * (1 - smooth(u * 1.1)); fy = st["y0"] + angdiff(st["y0"], st["y1"]) * smooth(u)
                    return a, fy, pt, True
                plant, fyaw = st["p1"], st["y1"]; continue
            roll = min(4.0, st["ts"] * 0.4); flat = min(3.5, st["ts"] * 0.35)
            if f < st["lift"] - roll: return self._ankle_contact(st["p0"], st["y0"], 0.0), st["y0"], 0.0, False
            if f < st["lift"]:
                pt = -st["toe"] * smooth((f - (st["lift"] - roll)) / roll)
                return self._ankle_contact(st["p0"], st["y0"], pt), st["y0"], pt, False
            if f < st["land"]:
                u = (f - st["lift"]) / (st["land"] - st["lift"])
                a0 = self._ankle_contact(st["p0"], st["y0"], -st["toe"]); a1 = self._ankle_contact(st["p1"], st["y1"], st["heel"])
                hu = u - math.sin(2 * math.pi * u) / (2 * math.pi)
                a = a0.lerp(a1, hu); a.z += st["h"] * math.sin(math.pi * u ** 0.8)
                pt = lerp(-st["toe"], st["heel"], smooth(u * 1.15)); fy = st["y0"] + angdiff(st["y0"], st["y1"]) * smooth(u)
                return a, fy, pt, True
            if f < st["land"] + flat:
                pt = st["heel"] * (1 - smooth((f - st["land"]) / flat))
                return self._ankle_contact(st["p1"], st["y1"], pt), st["y1"], pt, False
            plant, fyaw = st["p1"], st["y1"]
        return self._ankle_contact(plant, fyaw, 0.0), fyaw, 0.0, False

    def tele(p, f, pos, yaw=None):
        """move a performer instantly at local frame f (use exactly the first frame of a shot = a cut)"""
        pos = V((pos[0], pos[1])); yaw = p.cur_yaw if yaw is None else p.cur_yaw + angdiff(p.cur_yaw, yaw)
        p.moves.append((f - 1, f, V(p.cur_pos), pos, 0.0))
        p.yawkeys += [(f - 1, p.cur_yaw), (f, yaw)]
        p.jumps.append(dict(f0=f - 1, off=f - 1, land=f, f1=f, h=-1.0, p0=V(p.cur_pos), p1=V(pos)))
        if not hasattr(p, "_teles"):
            p._teles = []
            p.foot_state = types.MethodType(_foot_state_tele, p)
            p._plan_steps = types.MethodType(_plan_steps_tele, p)
            p.gait = types.MethodType(_gait_tele, p)
        p._teles.append((f, pos - p.cur_pos))
        p.cur_pos = pos; p.cur_yaw = yaw

    def _plan_steps_tele(self):
        """after planning: while bake() measures speed/acceleration, P() is continuous (teleport jumps removed),
        so a teleport does not read as a huge acceleration (spine lean spike)."""
        type(self)._plan_steps(self)
        P0 = type(self).P
        def P_cont(f, _s=self):
            q = P0(_s, f)
            for (ft, d) in _s._teles:
                if f >= ft: q = q - d
            return q
        self.P = P_cont

    def _gait_tele(self, f):
        if "P" in self.__dict__: del self.__dict__["P"]          # speed pass is over -> real positions again
        return type(self).gait(self, f)

    def walk_to(p, f0, to, speed=1.45, run=False, ts=None, face=True):
        """walk at a human speed (m/s); returns the end frame. walk ~1.2-1.6, brisk 1.8, jog 2.6 (run=True), run 3.5+"""
        d = (V((to[0], to[1])) - p.cur_pos).length
        n = max(8, int(round(d / speed * FPS)))
        if ts is None:
            stride = 0.62 if not run else 1.05                 # metres per step (Steve-size); steps/s follow from speed
            sc = p.ch.px / (1.8 / 32.0)
            ts = max(5.0, min(13.0, FPS * stride * sc / max(0.3, speed)))
        p.walk(f0, f0 + n, to, ts=ts, run=run, face=face)
        return f0 + n

    def face_to(p, f0, f1, target):
        """turn in place to face a point"""
        a = p.cur_pos; yaw = math.degrees(math.atan2(target[0] - a.x, -(target[1] - a.y)))
        p.turn(f0, f1, yaw)

    def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

    # ------------------------------------------------------------------ attach props (armature REST space, independent of where the char stands)
    def attach(ob, ch, bone, loc=(0, 0, 0), rot=(0, 0, 0)):
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        bl = ch.arm.data.bones[bone]
        ob.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        ob.location = loc; ob.rotation_mode = "XYZ"; ob.rotation_euler = tuple(R(a) for a in rot)
        return ob

    def hand_tip(ch, side="R"):
        return tuple(ch.arm.data.bones["hand." + side].tail_local)

    def follow_hand(ob, ch, side="R", off=(0, 0, 0)):
        """object stays upright (lantern/torch/umbrella) and follows the hand tip (Copy Location, offset)"""
        c = ob.constraints.new("COPY_LOCATION"); c.target = ch.arm; c.subtarget = "hand." + side; c.head_tail = 1.0
        c.use_offset = True; ob.location = off
        return c

    # ------------------------------------------------------------------ keys
    def key_vis(B, obs, f_on, f_off=None):
        """show from local f_on until f_off (exclusive), CONSTANT; viewport too (ray QC). f_off >= B.n = to the end"""
        if f_off is not None and f_off >= B.n: f_off = None
        for o in obs:
            for (f, v) in ((1, True), (f_on - 1, True), (f_on, False)) + (((f_off, True),) if f_off else ()):
                if f < 1: continue
                o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
            for fc in fcurves(o):
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"

    def key_val(idb, path, keys, index=-1, interp="BEZIER"):
        """keys [(frame, value)] on idb.path (eased)"""
        for f, v in keys:
            if index >= 0:
                getattr(idb, path)[index] = v; idb.keyframe_insert(path, index=index, frame=f)
            else:
                setattr(idb, path, v); idb.keyframe_insert(path, frame=f)
        for fc in fcurves(idb):
            if fc.data_path == path:
                for k in fc.keyframe_points: k.interpolation = interp

    def key_sock(sock, keys, interp="LINEAR"):
        for f, v in keys:
            sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
        nt = sock.id_data
        for fc in fcurves(nt):
            for k in fc.keyframe_points: k.interpolation = interp

    def key_energy(lt, keys, interp="LINEAR"):
        """lt = light object or data; keys [(f, W)]"""
        L = lt.data if hasattr(lt, "data") and lt.type == "LIGHT" else lt
        for f, v in keys: L.energy = v; L.keyframe_insert("energy", frame=f)
        for fc in fcurves(L):
            for k in fc.keyframe_points: k.interpolation = interp

    def by_shot(B, values, default=0.0):
        """{shot: value} -> CONSTANT step keys over the block [(f, v)] (value held through each shot)"""
        out = []
        for s in B.shots:
            a, b = B.range(s); v = values.get(s, default); out += [(a, v), (b, v)]
        return out

    def hardcuts(B, extra=()):
        """CONSTANT interpolation at the last frame of every shot for every animated ID except the camera
        (no motion-blur smear of characters/props across a cut). extra = more local frames (cuts inside a shot)."""
        last = {B.range(s)[1] for s in B.shots} | set(extra)
        ids = list(bpy.data.objects) + list(bpy.data.lights) + [m.node_tree for m in bpy.data.materials if m.node_tree]
        cam = B.cam.ob if B.cam else None; camd = B.cam.data if B.cam else None
        for idb in ids:
            if idb is cam or idb is camd: continue
            for fc in fcurves(idb):
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) in last: k.interpolation = "CONSTANT"

    def cam_cuts(B, frames):
        """camera cuts INSIDE a shot (montage): the camera keys at these local frames get CONSTANT too
        (wraps B.cam.finish, which only knows the shot ends)."""
        orig = B.cam.finish; fr = set(frames)
        def fin():
            orig()
            for idb in (B.cam.ob, B.cam.data):
                for fc in fcurves(idb):
                    for k in fc.keyframe_points:
                        if int(round(k.co.x)) in fr: k.interpolation = "CONSTANT"
        B.cam.finish = fin

    # ------------------------------------------------------------------ lighting helpers
    def keylight(B, ch, energy, side=1, rgb=(255, 232, 210), fwd=17, up=33, out=11, radius=0.3, name=None):
        """soft face key light riding with the head (rest-space offset in px). energy: number or {shot: W}"""
        px = ch.px; L = bpy.data.lights.new(name or ch.name + "_key", "POINT"); L.color = c8(rgb); L.shadow_soft_size = radius
        lo = link(bpy.data.objects.new(L.name, L)); attach(lo, ch, "head", (side * out * px, -fwd * px, up * px))
        try: lo.visible_shadow = False; lo.visible_glossy = False          # no light-sphere highlights on wet ground
        except Exception: pass
        if isinstance(energy, dict): key_energy(L, by_shot(B, energy), "CONSTANT")
        else: L.energy = energy
        return lo

    def area(name, loc, look, energy, size=1.5, rgb=(200, 215, 240)):
        A = bpy.data.lights.new(name, "AREA"); A.energy = energy; A.size = size; A.color = c8(rgb)
        o = link(bpy.data.objects.new(name, A)); o.location = loc
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(look) - V(loc)).to_track_quat("-Z", "Y")
        return o

    def shot_light(B, name, loc, energy_by_shot, rgb=(255, 236, 214), radius=0.4, kind="POINT", look=None, size=1.0):
        if kind == "AREA": o = area(name, loc, look, 0, size, rgb)
        else: o = plight(loc, 0, rgb, radius, name)
        try: o.visible_glossy = False; o.visible_camera = False
        except Exception: pass
        key_energy(o.data, by_shot(B, energy_by_shot), "CONSTANT")
        return o

    # ------------------------------------------------------------------ props
    def boxes(name, items, shadow=True):
        d = W.Decor()
        for it in items: d.box(*it)
        o = d.build(name); o.visible_shadow = shadow
        return o

    def emis(name, rgb, strength):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
        b.inputs["Emission Strength"].default_value = strength
        return m

    def torch(name="steve_torch", light=22.0):
        """wooden torch, origin = grip, burning end up; returns (obj, light obj, flame material)"""
        wd = FLAT("actA_torch_wood", (112, 78, 44), 0.8); coal = FLAT("actA_torch_coal", (40, 30, 24), 0.7)
        fm = emis(name + "_flame", (255, 150, 40), 9.0); core = emis(name + "_core", (255, 224, 140), 14.0)
        ob = boxes(name, [((0, 0, 0.12), (0.055, 0.055, 0.46), wd), ((0, 0, 0.37), (0.075, 0.075, 0.07), coal),
                          ((0, 0, 0.43), (0.07, 0.07, 0.09), fm), ((0, 0, 0.44), (0.035, 0.035, 0.07), core),
                          ((0.0, 0, 0.495), (0.035, 0.035, 0.05), fm)], shadow=False)
        L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = light; L.color = c8((255, 150, 60)); L.shadow_soft_size = 0.05
        lo = link(bpy.data.objects.new(name + "_L", L)); lo.parent = ob; lo.location = (0, 0, 0.47)
        return ob, lo, fm

    def flicker(lo, f0, f1, base, amp=0.18, seed=1):
        r = random.Random(seed); keys = []
        for f in range(f0, f1 + 1, 2): keys.append((f, base * (1 + amp * (r.random() * 2 - 1))))
        key_energy(lo.data, keys, "LINEAR")

    def umbrella(name="rocky_umbrella"):
        """origin = grip; pole up, a blocky navy canopy on top"""
        pole = FLAT("actA_umb_pole", (40, 40, 44), 0.4); cn = FLAT("actA_umb_cloth", (34, 44, 78), 0.7)
        it = [((0, 0, 0.62), (0.035, 0.035, 1.3), pole), ((0, 0, -0.04), (0.06, 0.06, 0.14), pole)]
        for k, (w, z) in enumerate(((1.2, 1.24), (0.95, 1.31), (0.62, 1.37), (0.28, 1.42))):
            it.append(((0, 0, z), (w, w, 0.07), cn))
        return boxes(name, it)

    def kai_camera_prop(name="kai_cam"):
        """Kai's small camera with a flip-out screen (screen = list of emissive planes, switched by visibility).
        origin = body centre; lens faces -y, screen on +x side facing -y when open."""
        body = FLAT("actA_kcam_body", (85, 86, 94), 0.4); grey = FLAT("actA_kcam_grey", (60, 62, 70), 0.4)
        glass = FLAT("actA_kcam_glass", (20, 30, 40), 0.05, 0.9)
        ob = boxes(name, [((0, 0, 0), (0.15, 0.07, 0.10), body), ((0, -0.05, 0), (0.065, 0.04, 0.065), grey),
                          ((0, -0.072, 0), (0.05, 0.006, 0.05), glass), ((0.0, 0.0, 0.06), (0.05, 0.05, 0.02), grey)])
        rec = emis(name + "_rec", (255, 20, 20), 6.0)
        ro = boxes(name + "_recdot", [((0.055, -0.037, 0.035), (0.014, 0.006, 0.014), rec)], shadow=False); ro.parent = ob
        return ob, rec

    def screen_planes(name, files, size=(0.16, 0.12)):
        """stack of emissive image planes (same place). returns list of objects; key visibility to switch frames"""
        obs = []
        for i, fn in enumerate(files):
            m = bpy.data.materials.new("%s_%d" % (name, i)); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
            b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
            t.interpolation = "Closest"; t.extension = "CLIP"
            l.new(t.outputs["Color"], b.inputs["Base Color"]); l.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 1.6; b.inputs["Roughness"].default_value = 0.3
            me = bpy.data.meshes.new("%s_%d" % (name, i)); w, h = size
            me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for li, lp in enumerate(me.loops): uv.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][lp.vertex_index]
            me.materials.append(m); o = link(bpy.data.objects.new("%s_%d" % (name, i), me)); o.visible_shadow = False
            obs.append(o)
        return obs

    def image_plane(name, file, size, emit=0.0, rough=0.8):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
        b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, file), check_existing=True)
        t.interpolation = "Closest"; t.extension = "CLIP"; l.new(t.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        if emit: l.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        me = bpy.data.meshes.new(name); w, h = size
        me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uv.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][lp.vertex_index]
        me.materials.append(m); return link(bpy.data.objects.new(name, me))

    def switch_frames(B, obs, timeline):
        """timeline [(f, index or None)] -> exactly one (or none) of obs visible (CONSTANT)"""
        for i, o in enumerate(obs):
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            for f, k in timeline:
                o.hide_render = (k != i); o.keyframe_insert("hide_render", frame=f)
            for fc in fcurves(o):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

    def compass_on_chest(B, ch, name="steve_compass"):
        """Steve's iron compass on its cord, hanging on his chest (face forward)"""
        sets = B.sets
        cp = sets.compass_prop(name, 0.11, 0.0, cord=False)
        px = ch.px
        attach(cp["root"], ch, "chest", (0, -2.35 * px, 17.6 * px), (90, 0, 180))
        cord = boxes(name + "_cord", [((sx * 1.6 * px, -2.15 * px, 20.6 * px), (0.012, 0.012, 5.6 * px), FLAT("cmp_cord", (50, 38, 28), 0.8))
                                      for sx in (-1, 1)], shadow=False)
        attach(cord, ch, "chest", (0, 0, 0))
        return cp, cord

    # ------------------------------------------------------------------ acting helpers (all frames LOCAL)
    def knock(p, f0, n=3, side="R", target=None, gap=6):
        """knock on a door: raise the fist (IK to target if given) + n quick knock pulses"""
        f1 = f0 + 6 + n * gap + 6
        if target is not None:
            T = V(target)
            def tg(f):
                k = f - f0 - 6
                pulse = 0.0
                if 0 <= k < n * gap:
                    u = (k % gap) / gap; pulse = 0.07 * (1 - math.sin(math.pi * u))
                fw = V((math.sin(R(p.Y(f))), -math.cos(R(p.Y(f))), 0))
                return T - fw * pulse
            p.grab([(f0, 0), (f0 + 6, 1), (f1 - 6, 1), (f1, 0)], side, tg, pole=(0.7 if side == "L" else -0.7, 0.3, -1.0))
        p.accent({"chest.pitch": [(f0, 0), (f0 + 6, 3), (f1, 0)], "head.pitch": [(f0, 0), (f0 + 6, -2), (f1, 0)]})
        return f1

    def point_at(p, f0, f1, target, side="R", ease=6, lift=0.0):
        """straight-arm point toward a world point (IK beyond reach = straight arm)"""
        T = V(target)
        def tg(f):
            P = p.P(f); sh = V((P.x, P.y, 22 * p.ch.px * 0.96 + p.Z(f)))
            d = (T - sh).normalized(); return sh + d * 2.0 + V((0, 0, lift))
        p.grab([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)], side, tg, pole=(0.0, 0.8, -0.6), tip=True)
        p.accent({"chest.pitch": [(f0, 0), (f0 + ease, -2), (f1, 0)]})

    def hand_to(p, keys, side, target_fn, pole=None, tip=True):
        p.grab(keys, side, target_fn, pole, tip)

    def chest_pt(p, f, x, y, z):
        """world point in a performer's facing frame: x = to his right, y = forward, z = height (m)"""
        P = p.P(f); yw = R(p.Y(f)); fw = V((math.sin(yw), -math.cos(yw), 0)); rt = V((-math.cos(yw), -math.sin(yw), 0))
        return V((P.x, P.y, p.Z(f))) + rt * x + fw * y + V((0, 0, z))

    def hands_in_front(p, keys, z=None, fwd=0.32, sep=0.12, rt=0.0):
        """both hands together in front of the chest (holding a small object): returns target fn for the object centre"""
        px = p.ch.px; zz = z if z is not None else 17 * px
        p.grab(keys, "R", lambda f: chest_pt(p, f, rt + sep, fwd, zz), pole=(-0.7, 0.3, -1.0))
        p.grab(keys, "L", lambda f: chest_pt(p, f, rt - sep, fwd, zz), pole=(0.7, 0.3, -1.0))
        return lambda f: chest_pt(p, f, rt, fwd + 0.02, zz)

    def shake_head(p, f0, f1, amp=16, hz=2.6):
        def add(f):
            if f < f0 or f > f1: return {}
            e = smooth((f - f0) / 5) * (1 - smooth((f - f1 + 6) / 6))
            return {"head.yaw": amp * e * math.sin((f - f0) / FPS * hz * 2 * math.pi), "neck.yaw": 0.3 * amp * e * math.sin((f - f0) / FPS * hz * 2 * math.pi - 0.4)}
        p.add(add)

    def nod(p, f0, n=2, amp=9, per=9):
        ks = [(f0, 0)]
        for i in range(n): ks += [(f0 + i * per + per // 2, amp), (f0 + (i + 1) * per, 0)]
        p.accent({"head.pitch": ks})

    def shiver(p, f0, f1, amp=1.4, hz=11):
        def add(f):
            if f < f0 or f > f1: return {}
            e = smooth((f - f0) / 4) * (1 - smooth((f - f1 + 4) / 4)); s = math.sin((f - f0) / FPS * hz * 2 * math.pi)
            return {"chest.roll": amp * e * s, "head.roll": -amp * 0.8 * e * s, "armL.abd": 2 * e * s, "armR.abd": -2 * e * s}
        p.add(add)

    def scared_pose(p, keys, hands_up=True):
        """hunched, arms pulled in, fists near the chin (hands stay BELOW the face)"""
        def ch(f):
            return {"armL.fwd": 58, "armR.fwd": 58, "armL.abd": 8, "armR.abd": 8, "armL.elbow": 118, "armR.elbow": 118,
                    "armL.twist": -20, "armR.twist": 20} if hands_up else {"armL.abd": 14, "armR.abd": 14, "armL.elbow": 30, "armR.elbow": 30}
        p.pose_layer(keys, ch)
        w = p._wfn(keys)
        p.add(lambda f: {"chest.pitch": 7 * w(f), "spine.pitch": 3 * w(f), "head.pitch": -4 * w(f), "hips.dz": -0.5 * w(f)})

    def arms_cross_X(p, f0, f1):
        """Grandpa's 'NEVER!' gesture: forearms crossed in an X in front of the chest"""
        keys = [(f0, 0), (f0 + 5, 1), (f1 - 5, 1), (f1, 0)]
        px = p.ch.px
        p.grab(keys, "R", lambda f: chest_pt(p, f, -0.17, 0.34, 21 * px), pole=(-0.9, 0.2, -0.6))
        p.grab(keys, "L", lambda f: chest_pt(p, f, 0.17, 0.30, 21 * px), pole=(0.9, 0.2, -0.6))
        p.accent({"chest.pitch": [(f0, 0), (f0 + 5, -3), (f1, 0)], "head.pitch": [(f0, 0), (f0 + 5, 4), (f1, 0)]})

    def flex(p, f0, f1):
        """cocky double-arm flex"""
        p.pose_layer([(f0, 0), (f0 + 5, 1), (f1 - 5, 1), (f1, 0)],
                     lambda f: {"armL.abd": 86, "armR.abd": 86, "armL.elbow": 105, "armR.elbow": 105, "armL.twist": -85, "armR.twist": 85,
                                "armL.fwd": 6, "armR.fwd": 6})
        p.accent({"chest.pitch": [(f0, 0), (f0 + 5, -6), (f1, 0)], "head.pitch": [(f0, 0), (f0 + 5, -5), (f1, 0)]})

    def look_around(p, f0, f1, pts, amount=1.0):
        n = len(pts)
        for i, pt in enumerate(pts): p.look(int(f0 + i * (f1 - f0) / n), pt, amount)

    def silhouette(ch, rgb=(14, 16, 20)):
        """villager silhouette: every material of the character -> one flat dark colour (anonymous figure)"""
        m = FLAT("actA_silhouette", rgb, 0.9, 0.05)
        for o in C.char_objects(ch):
            if o.type == "MESH":
                for i in range(len(o.data.materials)): o.data.materials[i] = m

    def cut_faces(ob, lo, hi):
        """delete mesh faces whose centre lies inside the world AABB (lo, hi) (e.g. cut a doorway out of a voxel wall)"""
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data); M = ob.matrix_world
        kill = [f for f in bm.faces if all(lo[i] < (M @ f.calc_center_median())[i] < hi[i] for i in range(3))]
        bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(ob.data); bm.free()
        return len(kill)

    def wx_init(B, center, size, rgb=(150, 160, 180)):
        B.wx = C.Weather(B); B.wx.ensure_fog(center, size, rgb)

    def fog_set_world(B, center, size):
        pass


    # ------------------------------------------------------------------ carried / animated objects (world keys every frame)
    def carry(ob, f0, f1, fn, interp="LINEAR"):
        """fn(f) -> (loc, (rx, ry, rz) degrees) world transform; keyed every frame f0..f1"""
        ob.rotation_mode = "XYZ"
        for f in range(f0, f1 + 1):
            loc, rot = fn(f); ob.location = tuple(loc); ob.rotation_euler = tuple(R(a) for a in rot)
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f)
        for fc in fcurves(ob):
            for k in fc.keyframe_points: k.interpolation = interp

    def held(p, x, y, z, rx=0, ry=0, rz=0):
        """carry() fn: object in front of a performer (facing frame offsets), yaw follows him"""
        return lambda f: (chest_pt(p, f, x, y, z), (rx, ry, p.Y(f) + rz))

    def place_static(ob, loc, rot=(0, 0, 0)):
        ob.location = loc; ob.rotation_mode = "XYZ"; ob.rotation_euler = tuple(R(a) for a in rot)

    def glass_cells(I, x0, x1, y0, y1, z=1):
        """(x, y) world cells holding glass in a box (village windows), for placing actors at windows"""
        o = I["origin"]; out = []
        for (x, y, zz), t in I["vox"].b.items():
            if t == "glass" and zz == z and x0 <= x + o[0] <= x1 and y0 <= y + o[1] <= y1: out.append((x + o[0], y + o[1]))
        return sorted(out)

    def notes_check(B):
        """append IK reach errors > 4 cm to the block notes"""
        for p in B.perfs:
            bad = [e for e in p.ik_err if e[2] > 0.04]
            if bad: B.notes.append("IK %s: %d frames unreachable (max %.2f m) e.g. %s" % (p.ch.name, len(bad), max(e[2] for e in bad), bad[:3]))

    def ground_offset(p, gfn):
        """raise/lower a performer's whole body + planted feet by gfn(f) metres (log bridge, pit). Wraps Perf.Z and foot_state
        on this instance only (chains with the tele wrapper)."""
        zf = p.Z; fs = p.foot_state
        def Z2(f, _z=zf): return _z(f) + gfn(f)
        def fs2(sd, f, _fs=fs):
            a, fy, pt, sw = _fs(sd, f); a = V(a); a.z += gfn(f); return a, fy, pt, sw
        p.Z = Z2; p.foot_state = fs2

    def smoothstep_keys(keys):
        """[(f, v)...] -> f -> eased value (smoother between keys)"""
        keys = sorted(keys)
        def fn(f):
            if f <= keys[0][0]: return keys[0][1]
            for (a, va), (b, vb) in zip(keys, keys[1:]):
                if f <= b: return va + (vb - va) * smoother((f - a) / max(1e-6, b - a))
            return keys[-1][1]
        return fn

    def helmet_lamp(B, ro, keys_on, name="rocky_lamp", energy=260.0):
        """Rocky's WHITE helmet lamp: emissive lens on the helmet front + spot light along his look (head bone).
        keys_on [(f, 0|1)] CONSTANT. Returns (light obj, lens obj, light data)."""
        px = ro.px
        mat = emis(name + "_lens", (235, 240, 255), 0.0)
        lens = boxes(name + "_lensbox", [((0, 0, 0), (2.2 * px, 0.9 * px, 1.6 * px), mat)], shadow=False)
        attach(lens, ro, "head", (0, -4.35 * px, 31.2 * px))
        L = bpy.data.lights.new(name, "SPOT"); L.energy = 0.0; L.spot_size = math.radians(42); L.spot_blend = 0.35
        L.color = (0.82, 0.86, 1.0); L.shadow_soft_size = 0.05
        lo = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(lo)
        attach(lo, ro, "head", (0, -5.2 * px, 32.2 * px), (-90 + 8, 0, 0))
        key_energy(L, [(f, energy * v) for f, v in keys_on], "CONSTANT")
        key_sock(mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(f, 5.0 * v) for f, v in keys_on], "CONSTANT")
        return lo, lens, L

    def track_pair(B, shot, perfs, offset, look_z=1.5, lens=28, lag=0.6, lens1=None):
        """tracking camera on the midpoint of several performers + world offset; looks at the midpoint (smoothed)"""
        l0, l1 = B.range(shot); cache = {}
        def fn(f, u):
            m = V((0, 0, 0))
            for p in perfs: q = p.P(f); m += V((q.x, q.y, 0))
            m /= len(perfs)
            loc = m + V(offset); look = m + V((0, 0, look_z))
            if (f - 1) in cache and f > l0:
                pl = cache[f - 1]; loc = pl[0].lerp(loc, 1 - lag); look = pl[1].lerp(look, 1 - lag * 0.6)
            cache[f] = (loc, look)
            return loc, look, (lens if lens1 is None else lens + (lens1 - lens) * u), 0.0
        B.cam._set(shot, fn)

    def los_clear(I, a, b, step=0.05, zlist=None):
        """True if the straight line a->b (world) crosses no solid voxel"""
        vx = I["vox"]; o = V(I.get("origin", (0, 0, 0))); a = V(a) - o; b = V(b) - o; n = max(2, int((b - a).length / step))
        for k in range(1, n):
            p = a.lerp(b, k / n)
            t = vx.get(math.floor(p.x), math.floor(p.y), math.floor(p.z))
            if t is not None and t not in ("tallgrass", "water"): return False
        return True

    def find_spot(B, I, cam, want, rad=4.0, step=0.5, head=1.8, body=0.35):
        """nearest ground spot to `want` (x,y) whose body column is free and whose head is visible from cam (world)"""
        best = None
        n = int(rad / step)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                p = (want[0] + i * step, want[1] + j * step)
                d = math.hypot(i * step, j * step)
                if best is not None and d >= best[0]: continue
                if B.sets.check_path(I, [(p[0], p[1], 0), (p[0], p[1], 0)], r=body, hmax=2.1): continue
                if not all(los_clear(I, cam, (p[0] + dx, p[1] + dy, z)) for z in (head - 0.25, head, head + 0.1)
                           for (dx, dy) in ((0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2))): continue
                best = (d, p)
        if best is None: print("NOTE find_spot: none near", want); return tuple(want)
        return tuple(best[1])

    def hut_window_lights(I, y=1.35):
        """wick_hut set: winL/winR point lights sit inside the front wall voxel (y 0.9) and leak a hot spot outside;
        move them into the room (wrapper, set file untouched)"""
        for nm in ("winL", "winR"):
            o = I["lights"].get(nm)
            if o is not None:
                o.location.y = y
                try: o.visible_camera = False                               # the light sphere must not show through the glass
                except Exception: pass

    def seg_cuts(B, shot, ts):
        """hard camera cuts inside a shot at times ts (s): CONSTANT camera keys on the last frame before and on the first
        frame after each cut (no motion-blur smear between two camera set-ups)"""
        fr = []
        for t in ts:
            f = B.f(shot, t); fr += [f - 1, f]
        cam_cuts(B, fr)
        return [B.f(shot, t) for t in ts]
