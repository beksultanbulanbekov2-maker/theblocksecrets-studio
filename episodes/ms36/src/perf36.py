"""EnderPerf: anim.Perf for characters with NON-standard proportions (ch.J joint table, e.g. the 2.9-block Enderman).
The Perf API is unchanged (walk / turn / look / expr / blink / pose_layer / add / jump / crouch / take / grab / hold /
laugh_big / laugh_relief / impact / exhale / accent / bake). Only the methods that hard-code the 32-px player skeleton
are re-implemented here with the joint table; every other behaviour comes from anim.Perf.

Extra Enderman acting helpers (additive layers, eased, with anticipation / overshoot):
  flinch(f, side="R", amt=1)        water-contact recoil: hand snaps back to the chest, body twists away, head ducks
  shake_hand(f0, f1, side="R")      shakes the stung hand (decaying), used after a sizzle
  hug_knees(f0, f1)                 curled sitting-hug pose (use after a crouch/sit; pelvis drop handled)
  slump(f0, f1, amt=1)              sad posture: chest caves, head drops, arms hang
  reach(f0, f1, target, side="R")   arm IK reach to a world point with a hesitant wobble near the end
  teleport_pop(f)                   squash-stretch pop used on the out/in frames of a teleport (pair with a cut / VFX)
"""
import math
from mathutils import Vector as V, Matrix
from core import FPS, lerp, smooth, smoother
import anim
from anim import Perf, Rx, Ry, Rz, Rzxy, angdiff, keyc, SIDES


def _J(ch):
    J = getattr(ch, "J", None)
    if J is None:                                   # standard player skeleton (so EnderPerf also works on steve etc.)
        from rig import HIP_Z, KNEE_Z, ANKLE_Z, SHOULDER_Z, ELBOW_Z, WRIST_Z, NECK_Z
        J = dict(HEAD_C=28.0, NECK=NECK_Z, CHEST=19.0, SPINE=15.0, HIP=HIP_Z, KNEE=KNEE_Z, ANKLE=ANKLE_Z, SHOULDER=SHOULDER_Z,
                 ELBOW=ELBOW_Z, WRIST=WRIST_Z, TIP=12.0, SH_X=6.0, HIP_X=2.0, LIMB=4.0, FOOT=2.0)
    return J


class EnderPerf(Perf):
    def __init__(self, ch, n, pos, yaw, seed=0):
        super().__init__(ch, n, pos, yaw, seed)
        self.J = _J(ch)
        self.arm_swing = 0.75          # long arms: scale the walk arm swing (set 1.0 for the full human swing)

    def jump(self, f0, f1, to, h=0.35, ant=5, rec=7, arms=True):
        """Perf.jump tuned for the long Ender body: milder landing squash and a smaller arm throw
        (the human 70-degree throw makes the 30-px arms stick out horizontally)"""
        super().jump(f0, f1, to, h=h, ant=ant, rec=rec, arms=False)
        off = f0 + ant; land = f1 - rec
        fix = keyc([(f0, 0), (off - 1, 0.05), (off + 1, -0.05), (land - 1, -0.04), (land + 1, 0.09), (land + 4, -0.02), (f1 + 2, 0)])
        dzf = keyc([(f0, 0), (land - 1, 0), (land + 1, 1.2), (land + 5, 0), (f1 + 2, 0)])
        aw = keyc([(f0, 0), (off - 1, -22), (off + 2, 36), (land - 1, 22), (land + 2, 8), (f1 + 2, 0)])
        def add(f):
            if f < f0 - 1 or f > f1 + 3: return {}
            d = {"sq.root": fix(f), "hips.dz": dzf(f)}
            if arms:
                a_ = aw(f)
                for sd, s_ in SIDES:
                    d[f"arm{sd}.fwd"] = a_; d[f"arm{sd}.abd"] = 6 + max(0.0, a_) * 0.35; d[f"arm{sd}.elbow"] = 8 + max(0.0, a_) * 0.5
            return d
        self.add(add)

    def walk(self, f0, f1, to, ts=None, run=False, lead=None, face=True):
        """same as Perf.walk; when ts is not given the step period adapts to the speed so one stride stays within
        what the long legs cover (walk <= 0.55 x leg length per step, run <= 0.8 x)"""
        if ts is None:
            dist = (V(to) - self.cur_pos).length; dur = max(1.0, f1 - f0)
            leg = self.ch.L_thigh + self.ch.L_shin; smax = leg * (0.8 if run else 0.55)
            ts = 6.5 if run else 9.0
            if dist / dur * ts > smax: ts = max(5.0, smax * dur / max(1e-3, dist))
        return super().walk(f0, f1, to, ts=ts, run=run, lead=lead, face=face)

    # ------------------------------------------------------------------ geometry-dependent overrides
    def _plan_steps(self):
        J = self.J; px = self.ch.px; hw = J["HIP_X"] * px
        feet = {}
        y0 = self.Y(1)
        for sd, s in SIDES:
            c = self.P(1) + (Rz(y0) @ V((s * hw, 0, 0))).xy
            feet[sd] = dict(steps=[], plant=V(c), fyaw=y0 + s * 3)
        evs = [(iv[0], "walk", iv) for iv in self.step_iv] + [(j["f0"], "jump", j) for j in self.jumps]
        for (_, kind, ev) in sorted(evs, key=lambda e: e[0]):
            if kind == "jump":
                j = ev; yw = self.Y(j["land"])
                for sd, s in SIDES:
                    tgt = j["p1"] + (Rz(yw) @ V((s * hw, 0, 0))).xy; ft = feet[sd]
                    ft["steps"].append(dict(kind="jump", lift=j["off"], land=j["land"], p0=V(ft["plant"]), p1=V(tgt),
                                            y0=ft["fyaw"], y1=yw + s * 3, h=j["h"], toe=16, heel=0, ts=8.0))
                    ft["plant"] = V(tgt); ft["fyaw"] = yw + s * 3
                continue
            (f0, f1, ts, lift, toe, heel, lead) = ev
            sw = ts * 0.82
            n = max(2, int(math.ceil((f1 - f0 - sw) / ts)) + 1)
            order = [lead, "R" if lead == "L" else "L"]
            for k in range(n):
                sd = order[k % 2]; s = 1 if sd == "L" else -1
                land = f0 + sw + k * ts; liftf = land - sw
                tp = min(land + 0.5 * ts, f1); yw = self.Y(tp)
                tgt = self.P(tp) + (Rz(yw) @ V((s * hw, 0, 0))).xy; tyaw = yw + s * 3
                ft = feet[sd]
                if (tgt - ft["plant"]).length < 0.35 * px and abs(angdiff(ft["fyaw"], tyaw)) < 4: continue
                if ft["steps"] and liftf < ft["steps"][-1]["land"] + 1:      # never overlap this foot's previous step
                    dl = ft["steps"][-1]["land"] + 1 - liftf; liftf += dl; land += dl
                ft["steps"].append(dict(lift=liftf, land=land, p0=V(ft["plant"]), p1=V(tgt), y0=ft["fyaw"], y1=tyaw,
                                        h=lift * (1.5 if J["HIP"] > 20 else 1.0), toe=toe, heel=heel, ts=ts))
                ft["plant"] = V(tgt); ft["fyaw"] = tyaw
        self.feet = feet

    def _ankle_contact(self, plant, fyaw, pitch):
        J = self.J; px = self.ch.px; Rzy = Rz(fyaw); Rp = Rx(-pitch); fl = J["FOOT"] * px
        if pitch >= 0:
            pivot = V((plant.x, plant.y, 0)) + Rzy @ V((0, fl, 0)); off = V((0, fl, -J["ANKLE"] * px))
        else:
            pivot = V((plant.x, plant.y, 0)) + Rzy @ V((0, -fl, 0)); off = V((0, -fl, -J["ANKLE"] * px))
        return pivot - Rzy @ (Rp @ off)

    def head_world_est(self, f):
        p = self.P(f); return V((p.x, p.y, self.J["HEAD_C"] * self.ch.px + self.Z(f)))

    def bake(self):
        if self.arm_swing != 1.0:                    # damp the gait arm swing for long arms (additive correction)
            k = self.arm_swing
            def damp(f):
                env, ph, s0, spd, run = self.gait(f)
                if env <= 1e-3: return {}
                kk = env * min(1.3, 0.55 + spd * 0.35); d = {}
                for sd, s in SIDES:
                    sw = kk * (24 if not run else 40) * (1 if s == -s0 else -1) * math.cos(math.pi * (ph - 0.18))
                    d[f"arm{sd}.fwd"] = -(1 - k) * sw
                    if run: d[f"arm{sd}.elbow"] = -env * 45 - (1 - k) * max(0.0, sw) * 0.55   # long forearms: less bend
                return d
            self.add(damp)
        super().bake()

    def _apply(self, f, p, yw):
        ch = self.ch; px = ch.px; T = self.T; g = lambda c: T[c][f]; J = self.J
        Rroot = Rz(yw); Rinv = Rroot.transposed(); zr = self.Z(f); sq = 1.0 + g("sq.root"); kq = 1.0 / math.sqrt(sq)
        def to_local(w):
            l = Rinv @ (V((w.x, w.y, w.z)) - V((p.x, p.y, zr))); return V((l.x / kq, l.y / kq, l.z / sq))
        Rh = Rzxy(g("hips.yaw"), g("hips.pitch"), g("hips.roll"))
        dh = V((g("hips.dx") * px, g("hips.dy") * px, g("hips.dz") * px))
        Ph = V((0, 0, J["HIP"] * px)); HX = J["HIP_X"]
        feet = {}
        for sd, s in SIDES:
            a, fy, pt, swing = self.foot_state(sd, f); feet[sd] = (to_local(a), fy - yw, pt)
        Lmax = (ch.L_thigh + ch.L_shin) * 0.996
        for _ in range(3):
            worst = 0.0
            for sd, s in SIDES:
                H = Ph + dh + Rh @ V((HX * s * px, 0, 0)); A_ = feet[sd][0]
                dvec = A_ - H; dhz = math.hypot(dvec.x, dvec.y)
                if dvec.length > Lmax:
                    need = A_.z + math.sqrt(max(0.0, Lmax * Lmax - dhz * dhz)); worst = min(worst, need - H.z)
            if worst >= -1e-6: break
            dh.z += worst
        ch.set_bone("hips", Rh, loc=dh)
        Rs = Rzxy(g("spine.yaw"), g("spine.pitch"), g("spine.roll")); ch.set_bone("spine", Rs)
        Rc = Rzxy(g("chest.yaw"), g("chest.pitch"), g("chest.roll")); ch.set_bone("chest", Rc, sq=1.0 + g("sq.chest"))
        ch.set_bone("neck", Rzxy(g("neck.yaw"), g("neck.pitch") * 0.4, 0))
        ch.set_bone("head", Rzxy(g("head.yaw"), g("head.pitch"), g("head.roll")), sq=1.0 + g("sq.head"))
        ch.set_bone("hat", Rzxy(0, g("hat.pitch"), g("hat.roll")), loc=(0, 0, g("hat.lift") * px))
        Hh = V((0, 0, J["HIP"] * px)); Sh0 = V((0, 0, J["SPINE"] * px)); Ch0 = V((0, 0, J["CHEST"] * px))
        Shp = Hh + dh + Rh @ (Sh0 - Hh); Racc = Rh @ Rs @ Rc; Chp = Shp + (Rh @ Rs) @ (Ch0 - Sh0)
        sqc = 1.0 + g("sq.chest"); kc = 1.0 / math.sqrt(max(0.2, sqc)); Sc = Matrix.Diagonal((kc, kc, sqc))
        Mobj = Matrix.Translation((p.x, p.y, zr)) @ Rz(yw).to_4x4() @ Matrix.Diagonal((kq, kq, sq, 1.0))
        self.chest_M[f] = Mobj @ Matrix.Translation(Chp) @ (Racc @ Sc).to_4x4() @ Matrix.Translation(-Ch0)
        for sd, s in SIDES:
            fwd, abd, tw, el, wr = (g(f"arm{sd}.fwd"), g(f"arm{sd}.abd"), g(f"arm{sd}.twist"), g(f"arm{sd}.elbow"), g(f"arm{sd}.wrist"))
            Rua = Rx(-fwd) @ Ry(-s * abd) @ Rz(tw); el = max(0.0, el)
            best = None
            for gr in self.grabs:
                wfn, gs, tgt, pole, tip = gr[:5]
                if gs != sd: continue
                w = wfn(f)
                if w > 1e-4 and (best is None or w > best[0]): best = (w, tgt, pole, tip, gr[5] if len(gr) > 5 else None)
            if best is not None:
                w, tgt, pole, tip, contact = best
                toC = lambda pw: Ch0 + Sc.inverted() @ (Racc.transposed() @ ((Mobj.inverted() @ pw) - Chp))
                tw_ = V(tgt(f)); q = toC(tw_)
                Rik, el_ik, L, reach, corners = self._solve_arm(q, s, pole, tip)
                q0 = Rua.to_quaternion()
                def blend(Rik, el_ik):
                    q1 = Rik.to_quaternion()
                    if q0.dot(q1) < 0: q1.negate()
                    return q0.slerp(q1, w).to_matrix(), lerp(el, el_ik, w)
                Rb, eb = blend(Rik, el_ik)
                if contact is not None:
                    prop, nrm, half = contact; Pm = prop.T(f); Pi = Pm.inverted(); nrm = V(nrm)
                    Mc = self.chest_M[f]; ax = max(range(3), key=lambda i: abs(nrm[i]))
                    for _ in range(5):
                        depth = 0.0
                        for cpt in self._hand_corners(Rb, eb, s):
                            l = Pi @ (Mc @ cpt)
                            if all(abs(l[i]) < half[i] for i in range(3)): depth = max(depth, half[ax] - l.dot(nrm))
                        if depth <= 0.002: break
                        tw_ = tw_ + (Pm.to_3x3().normalized() @ nrm) * ((depth + 0.003) / max(0.35, w)); q = toC(tw_)
                        Rik, el_ik, L, reach, corners = self._solve_arm(q, s, pole, tip); Rb, eb = blend(Rik, el_ik)
                if L > reach and w > 0.5: self.ik_err.append((f, sd, round(L - reach, 3)))
                Rua, el = Rb, eb; wr = lerp(wr, 0.0, w)
            ch.set_bone("upperarm." + sd, Rua)
            ch.set_bone("forearm." + sd, Rx(-el))
            ch.set_bone("hand." + sd, Rx(-wr))
            A_, fyl, pt = feet[sd]
            H = Ph + dh + Rh @ V((HX * s * px, 0, 0))
            a, b = ch.L_thigh, ch.L_shin
            dv = A_ - H; c = max(abs(a - b) + 1e-4, min((a + b) * 0.9995, dv.length)); u = dv.normalized()
            hint = (Rz(fyl) @ V((0, -1, 0)) + V((0, -1, 0))).normalized()
            v = hint - u * hint.dot(u)
            if v.length < 1e-6: v = V((0, -1, 0))
            v.normalize()
            ca = max(-1.0, min(1.0, (a * a + c * c - b * b) / (2 * a * c))); sa = math.sqrt(1 - ca * ca)
            K = H + (u * ca + v * sa) * a
            def frame(dvec):
                d1 = dvec.normalized(); n1 = (v - d1 * v.dot(d1)).normalized(); return Matrix((d1, n1, d1.cross(n1))).transposed()
            d0 = V((0, 0, -1)); n0 = V((0, -1, 0)); M0 = Matrix((d0, n0, d0.cross(n0))).transposed()
            Rt = frame(K - H) @ M0.transposed()
            Rsh = frame(A_ - K) @ M0.transposed()
            Rf = Rz(fyl) @ Rx(-pt)
            ch.set_bone("thigh." + sd, Rh.transposed() @ Rt)
            ch.set_bone("shin." + sd, Rt.transposed() @ Rsh)
            ch.set_bone("foot." + sd, Rsh.transposed() @ Rf)

    def _arm_geo(self, s):
        J = self.J; px = self.ch.px
        Sj = V((J["SH_X"] * s * px, 0, J["SHOULDER"] * px))
        return Sj, (J["SHOULDER"] - J["ELBOW"]) * px, (J["ELBOW"] - J["WRIST"]) * px, (J["WRIST"] - J["TIP"]) * px, J["LIMB"] / 2 * px

    def _solve_arm(self, q, s, pole, tip):
        Sj, a, bf, hl, hh = self._arm_geo(s)
        b = bf + (hl if tip else 0.3 * hl)
        dv = q - Sj; L = dv.length; reach = (a + b) * 0.999
        c = max(abs(a - b) + 1e-4, min(reach, L)); u = dv.normalized()
        pv = V(pole if pole else (0.6 * s, 0.45, -1.0)).normalized()
        vv = pv - u * pv.dot(u)
        if vv.length < 1e-6: vv = V((0, 1, 0)) - u * u.y
        vv.normalize()
        ca = max(-1.0, min(1.0, (a * a + c * c - b * b) / (2 * a * c))); sa = math.sqrt(1 - ca * ca)
        E = Sj + (u * ca + vv * sa) * a; du = (E - Sj).normalized(); T_ = Sj + u * c; df = (T_ - E).normalized()
        nn = df - du * df.dot(du)
        if nn.length < 1e-5: nn = -(vv - du * vv.dot(du))
        nn.normalize()
        Mw = Matrix((du, nn, du.cross(nn))).transposed(); Ml = Matrix(((0, 0, -1), (0, -1, 0), (-1, 0, 0))).transposed()
        Rik = Mw @ Ml.transposed(); el = math.degrees(math.acos(max(-1.0, min(1.0, du.dot(df)))))
        Rfo = Rik @ Rx(-el); e1 = Rfo @ V((0, -1, 0)); e2 = Rfo @ V((1, 0, 0)); W_ = E + df * bf; tipp = E + df * (bf + hl)
        corners = [P + (e1 * i + e2 * j) * hh for P in (W_, (W_ + tipp) * 0.5, tipp) for i in (-1, 1) for j in (-1, 1)]
        return Rik, el, L, reach, corners

    def _hand_corners(self, Rua, el, s):
        Sj, a, bf, hl, hh = self._arm_geo(s)
        E = Sj + Rua @ V((0, 0, -1)) * a; Rf = Rua @ Rx(-el); df = Rf @ V((0, 0, -1))
        W_ = E + df * bf; tp = W_ + df * hl
        e1 = Rf @ V((0, -1, 0)); e2 = Rf @ V((1, 0, 0))
        return [P + (e1 * i + e2 * j) * hh for P in (E.lerp(W_, 0.35), E.lerp(W_, 0.7), W_, (W_ + tp) * 0.5, tp) for i in (-1, 1) for j in (-1, 1)]

    # ------------------------------------------------------------------ MS36 acting helpers
    def flinch(self, f, side="R", amt=1.0):
        """water sting: 1-frame freeze, hand snaps back toward the chest (elbow closes), shoulders hunch, body twists
        away from the hand, head ducks + turns away; slow settle with overshoot. Pair with expr(f, 'pain')."""
        s = 1 if side == "L" else -1
        k = lambda kv: keyc([(f + a, v * amt) for (a, v) in kv])
        el = k([(-1, 0), (1, 0), (3, 95), (6, 80), (14, 70), (26, 0)])
        fw = k([(-1, 0), (1, 0), (3, -10), (6, 35), (14, 30), (26, 0)])
        ab = k([(-1, 0), (3, 20), (8, 12), (26, 0)])
        yw = k([(-1, 0), (1, 0), (4, 14), (9, 10), (18, 3), (30, 0)])
        hp = k([(-1, 0), (2, 6), (5, 14), (12, 8), (28, 0)])
        dz = k([(-1, 0), (2, 0.6), (5, -2.0), (10, -1.2), (24, 0)])
        sqv = k([(-1, 0), (2, 0.03), (5, -0.04), (10, 0.01), (18, 0)])
        def add(f_):
            if f_ < f - 2 or f_ > f + 32: return {}
            return {f"arm{side}.elbow": el(f_), f"arm{side}.fwd": fw(f_), f"arm{side}.abd": ab(f_),
                    "chest.yaw": s * yw(f_), "spine.yaw": s * 0.5 * yw(f_), "head.yaw": s * 0.8 * yw(f_),
                    "head.pitch": hp(f_), "chest.pitch": 0.5 * hp(f_), "hips.dz": dz(f_), "sq.root": sqv(f_)}
        self.add(add)
        self.browpops.append((f + 2, -0.6 * amt))

    def shake_hand(self, f0, f1, side="R", hz=7.0):
        w = 2 * math.pi * hz
        def add(f):
            if f < f0 or f > f1: return {}
            e = smooth((f - f0) / 3) * math.exp(-(f - f0) / max(6.0, (f1 - f0) * 0.6)) * (1 - smooth((f - f1 + 4) / 4))
            o = math.sin(w * (f - f0) / FPS)
            return {f"arm{side}.elbow": 60 * e + 25 * o * e, f"arm{side}.fwd": 35 * e, f"arm{side}.wrist": 40 * o * e,
                    f"arm{side}.twist": 20 * o * e}
        self.add(add)

    def slump(self, f0, f1, amt=1.0, ease=10):
        w = self._wfn([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)])
        self.add(lambda f: {"chest.pitch": 14 * amt * w(f), "spine.pitch": 6 * amt * w(f), "head.pitch": 14 * amt * w(f),
                            "hips.dz": -0.6 * amt * w(f), "armL.abd": -2 * w(f), "armR.abd": -2 * w(f),
                            "armL.fwd": 4 * w(f), "armR.fwd": 4 * w(f)})

    def hug_knees(self, f0, f1, ease=10):
        """sitting curled up: big pelvis drop + arms wrapped forward around the knees (use with feet planted)"""
        w = self._wfn([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)])
        def ch(f):
            return {"armL.fwd": 62, "armR.fwd": 62, "armL.abd": -14, "armR.abd": -14, "armL.elbow": 96, "armR.elbow": 96,
                    "armL.twist": 30, "armR.twist": -30}
        self.pose_layer([(f0, 0), (f0 + ease, 1), (f1 - ease, 1), (f1, 0)], ch)
        self.add(lambda f: {"hips.dz": -22 * w(f), "spine.pitch": 24 * w(f), "chest.pitch": 14 * w(f), "head.pitch": 4 * w(f)})

    def reach(self, f0, f1, target, side="R", hesitate=True):
        """IK reach toward a world point (target tuple or callable). Hesitant: stops short, wobbles, then commits."""
        tg = target if callable(target) else (lambda f, t=V(target): t)
        keys = [(f0, 0), (f0 + 0.55 * (f1 - f0), 0.75), (f0 + 0.7 * (f1 - f0), 0.68), (f1, 1.0)] if hesitate else [(f0, 0), (f1, 1.0)]
        self.grab(keys, side, tg)
        if hesitate:
            self.accent({f"arm{side}.wrist": [(f0, 0), (f0 + 0.6 * (f1 - f0), 12), (f0 + 0.72 * (f1 - f0), -8), (f1, 0)]})

    def teleport_pop(self, f):
        """squash-stretch 'pop' around a teleport frame f (out: stretch up; in: squash settle)"""
        sq = keyc([(f - 3, 1.0), (f - 1, 0.92), (f, 1.11), (f + 2, 0.95), (f + 5, 1.02), (f + 9, 1.0)])
        self.add(lambda f_: {} if (f_ < f - 4 or f_ > f + 10) else {"sq.root": sq(f_) - 1.0})
