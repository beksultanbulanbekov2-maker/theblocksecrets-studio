"""MS36 act helpers (shared by act_H / act_A / later acts). Needs bpy (import only from block build functions / acts).

  SitEnder            EnderPerf + seated intervals (pelvis drop so the thighs rest on a seat, feet planted in front)
  to_sit(p)           turn an EnderPerf into a SitEnder
  bone_world(ch, bone, f, t=1.0)   evaluated world point along a pose bone at local frame f (frame_set!)
  key_follow(ob, frames, fn)       key location+rotation of an object from fn(f) -> Matrix (every frame, LINEAR)
  cut_constant(B)                  every key at a shot's last local frame -> CONSTANT (no smear across cuts)
  raindrop_hit(target_fn, f_hit)   one raindrop falling onto a moving point (e.g. a hand tip), gone at the impact
"""
import math
import bpy
from mathutils import Vector as V, Matrix
from core import FPS, R, smoother, fcurves, link, S
from anim import Perf, Rz
from perf36 import EnderPerf
import vfx36 as FX


class SitEnder(EnderPerf):
    """sit(f0, f1, f2, f3, seat_top): ramps 0->1 over f0..f1, seated until f2, stands f2..f3.
    The root (feet reference) stands `off` m in front of the seat centre; hips drop (hips.dz) so the hip joint sits
    seat_top + 1 px above the ground; ankles are planted thigh-length in front of the root (thighs level, shins vertical)."""
    def sit(self, f0, f1, f2=None, f3=None, seat_top=0.7, fwd=None):
        if not hasattr(self, "sits"):
            self.sits = []
            self.add(lambda f: {"hips.dz": -self.sitw(f) * self.sit_drop(f)} if self.sitw(f) > 0 else {})
        self.sits.append((f0, f1, f2 if f2 is not None else 10 ** 6, f3 if f3 is not None else 10 ** 6, seat_top, fwd))

    def sitw(self, f):
        w = 0.0
        for (a, b, c, d, *_r) in getattr(self, "sits", []):
            if f <= a or f >= d: continue
            if f < b: w = max(w, smoother((f - a) / max(1, b - a)))
            elif f <= c: w = 1.0
            else: w = max(w, 1 - smoother((f - c) / max(1, d - c)))
        return w

    def _sitpar(self, f):
        ss = getattr(self, "sits", [])
        for s in ss:
            if s[0] < f < s[3]: return s
        return ss[-1] if ss else (0, 0, 0, 0, 0.7, None)

    def sit_drop(self, f):
        """pelvis drop (px) when fully seated"""
        px = self.ch.px; J = self.J; st = self._sitpar(f)
        want = st[4] + 1.2 * px
        return max(0.0, (J["HIP"] * px - want) / px)

    def foot_state(self, sd, f):
        base = Perf.foot_state(self, sd, f); w = self.sitw(f)
        if w <= 1e-4: return base
        px = self.ch.px; J = self.J; s = 1 if sd == "L" else -1
        p = self.P(f); yw = self.Y(f)
        hipz = J["HIP"] * px - self.sit_drop(f) * px
        fw = V((math.sin(R(yw)), -math.cos(R(yw)), 0)); side = Rz(yw) @ V((s * (J["HIP_X"] + 0.6) * px, 0, 0))
        st = self._sitpar(f); fwd = st[5] if st[5] is not None else self.ch.L_thigh * 0.92
        az = max(J["ANKLE"] * px + 0.002, hipz - self.ch.L_shin * 0.985)
        a = V((p.x, p.y, 0)) + fw * fwd + side; a.z = az
        return base[0].lerp(a, w), base[1], base[2] * (1 - w), False


def to_sit(p):
    p.__class__ = SitEnder; return p


def bone_world(ch, bone, f, t=1.0, off=(0, 0, 0)):
    sc = S()
    if sc.frame_current != f: sc.frame_set(f)
    pb = ch.arm.pose.bones[bone]; m = ch.arm.matrix_world @ pb.matrix
    return m @ V((0, ch.arm.data.bones[bone].length * t, 0)) + V(off)


def bone_matrix(ch, bone, f):
    sc = S()
    if sc.frame_current != f: sc.frame_set(f)
    return ch.arm.matrix_world @ ch.arm.pose.bones[bone].matrix


def key_follow(ob, frames, fn):
    """fn(f) -> 4x4 world Matrix; keys location + rotation_euler (continuous) on every frame"""
    ob.rotation_mode = "XYZ"; prev = None
    locs, rots = [], []
    for f in frames:
        M = fn(f); loc, rot, _s = M.decompose(); e = rot.to_euler("XYZ", prev) if prev is not None else rot.to_euler("XYZ")
        prev = e; locs.append(tuple(loc)); rots.append((e.x, e.y, e.z))
    FX.key_vec(ob, "location", frames, locs); FX.key_vec(ob, "rotation_euler", frames, rots)


def cut_constant(B):
    last = {B.range(sh)[1] for sh in B.shots}
    for idb in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.materials) + list(bpy.data.cameras):
        for fc in fcurves(idb):
            for k in fc.keyframe_points:
                if int(round(k.co.x)) in last: k.interpolation = "CONSTANT"


def raindrop_hit(target_fn, f_hit, fall=1.3, frames=5, size=0.075, name="hitdrop"):
    """a single water drop that falls `fall` m onto target_fn(f) and vanishes at f_hit (impact)"""
    m = FX.mat_particle("vfx_dripmat", (150, 200, 255), emit=0.15, alpha=0.92, rough=0.03, fade=False, transmission=0.4)
    ob = bpy.data.objects.new(name, FX.mesh_drop()); link(ob)
    if not ob.data.materials: ob.data.materials.append(m)
    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = m; ob.visible_shadow = False
    fr, locs, scs = [f_hit - frames - 1], [], []
    tg0 = V(target_fn(f_hit - frames)); locs.append(tg0 + V((0, 0, fall))); scs.append((0, 0, 0))
    for k in range(frames + 1):
        f = f_hit - frames + k; u = k / frames; tg = V(target_fn(f))
        fr.append(f); locs.append(tg + V((0, 0, fall * (1 - u * u) + 0.03))); scs.append((size * 0.8, size * 0.8, size * 1.7))
    fr.append(f_hit + 1); locs.append(V(target_fn(f_hit)) + V((0, 0, 0.03))); scs.append((0, 0, 0))
    FX.key_vec(ob, "location", fr, locs); FX.key_vec(ob, "scale", fr, scs)
    for fc in fcurves(ob):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT" if int(round(k.co.x)) >= f_hit else "LINEAR"
    return ob


def register_faces():
    """extra Ender faces painted by mkface_extra.py (files in assets/skin36). Call BEFORE B.cast('ender')."""
    import mkskin_ms36 as M
    M.E_EXPRS.setdefault("brave", ("brave", "brave", "flat", 0))


def cam_seg(B, g0, g1, fn):
    """camera for GLOBAL frames g0..g1 (may cross timeline shot ids inside one block): fn(f_local, u) -> loc, look, lens, roll"""
    a, b = B.lf(g0), B.lf(g1)
    for f in range(a, b + 1): B.cam.fn[f] = (fn, a, b)


def cam_move(B, g0, g1, loc0, loc1, look0, look1, lens0, lens1=None, ease="smooth", roll=0.0):
    from mathutils import Vector as V
    e = {"linear": lambda u: u, "in": lambda u: u * u, "out": lambda u: 1 - (1 - u) ** 2,
         "snap": lambda u: 1 - (1 - u) ** 4}.get(ease, smoother)
    lens1 = lens0 if lens1 is None else lens1
    cam_seg(B, g0, g1, lambda f, u: (V(loc0).lerp(V(loc1), e(u)), V(look0).lerp(V(look1), e(u)), lens0 + (lens1 - lens0) * e(u), roll))


def cam_noise(B, g0, g1, amp=0.01, rot=0.4, seed=1):
    import random
    from mathutils import Vector as V
    a, b = B.lf(g0), B.lf(g1); r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    def add(f):
        if not (a <= f <= b): return V((0, 0, 0)), 0.0
        t = f / 24.0
        o = V((math.sin(t * 1.3 + ph[0]) + 0.5 * math.sin(t * 2.9 + ph[1]), 0.6 * math.sin(t * 1.1 + ph[2]),
               math.sin(t * 1.7 + ph[3]) + 0.4 * math.sin(t * 3.3 + ph[4]))) * amp
        return o, rot * math.sin(t * 1.5 + ph[5])
    B.cam.adds.append(add)


def cam_jolt(B, g, amp=0.02, dur=8, rot=0.8, seed=3):
    import random
    from mathutils import Vector as V
    f0 = B.lf(g); r = random.Random(seed)
    js = [(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))), r.uniform(-1, 1)) for _ in range(dur + 1)]
    def add(f):
        k = f - f0
        if not (0 <= k <= dur): return V((0, 0, 0)), 0.0
        d = (1 - k / dur) ** 2
        return js[k][0] * amp * d, js[k][1] * rot * d
    B.cam.adds.append(add)


def extra_cuts(B, last_globals):
    """make the camera keys at these GLOBAL last-frames-of-a-camera-segment CONSTANT (cuts inside a timeline shot)"""
    orig = B.cam.finish
    cuts = {B.lf(g) for g in last_globals}
    def fin():
        orig()
        for idb in (B.cam.ob, B.cam.data):
            for fc in fcurves(idb):
                for k in fc.keyframe_points:
                    if int(round(k.co.x)) in cuts: k.interpolation = "CONSTANT"
    B.cam.finish = fin
