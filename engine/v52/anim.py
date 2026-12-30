"""v5 ANIMATION: human-like procedural performance, baked to keys every frame.

Perf(ch, n_frames, pos, yaw) collects actions, bake() writes keys.
 - walk(f0, f1, to, ts=9, run=False)   footstep planner: heel strike, toe-off, planted feet (analytic 2-bone IK, NO sliding),
                                         hip bob, lateral weight shift, pelvis twist/roll, shoulder counter-rotation,
                                         arm swing with overlap (springs), lean from speed/acceleration (anticipation/settle)
 - turn(f0, f1, yaw, steps=True)       turn in place with small re-planting steps (head leads, then chest, then feet)
 - look(f, target)                      target = (x,y,z) | Perf | None ; eyes lead (pupil sheet), head/neck/chest follow w/ springs
 - wave(f0, f1, side="R"), laugh(f0, f1), pose_layer(...) generic arm/body override with ease in/out
 - expr(f, name), blink(f)               pixel sheet swaps (auto blinks added)
Idle life is always on: breathing, slow weight shift, micro head motion, arm sway  -> nobody freezes.
Angles in degrees. Armature space: forward = -Y, +X = character's left. yaw +: turn to own left.
"""
import math, random
from mathutils import Vector as V, Matrix, Quaternion
from core import *
from rig import ANKLE_Z, HIP_Z, SHOULDER_Z, ELBOW_Z, WRIST_Z

def Rx(d): return Matrix.Rotation(math.radians(d), 3, "X")
def Ry(d): return Matrix.Rotation(math.radians(d), 3, "Y")
def Rz(d): return Matrix.Rotation(math.radians(d), 3, "Z")
def Rzxy(yaw, pitch, roll): return Rz(yaw) @ Rx(pitch) @ Ry(roll)
def angdiff(a, b): return (b - a + 180) % 360 - 180

SIDES = (("L", 1), ("R", -1))


def keyc(keys):
    """pose-to-pose curve: (frame, value) keys, eased (smoothstep) between keys, held outside"""
    keys = sorted(keys)
    def f(x):
        if x <= keys[0][0]: return keys[0][1]
        for (a, va), (b, vb) in zip(keys, keys[1:]):
            if x <= b: return lerp(va, vb, smooth((x - a) / max(1e-6, b - a)))
        return keys[-1][1]
    return f


def spring(arr, freq, zeta, sub=4):
    """critically/under-damped follower over a per-frame array -> overlap & follow-through"""
    out = list(arr); x = arr[0]; v = 0.0; w = 2 * math.pi * freq; dt = 1.0 / FPS / sub
    for i, tgt in enumerate(arr):
        for _ in range(sub):
            a = w * w * (tgt - x) - 2 * zeta * w * v; v += a * dt; x += v * dt
        out[i] = x
    return out


class Noise:
    def __init__(self, seed, n=3):
        r = random.Random(seed); self.p = [(r.uniform(0.15, 0.6), r.uniform(0, 6.283), r.uniform(0.5, 1)) for _ in range(n)]
    def __call__(self, t):
        return sum(a * math.sin(t * f * 6.283 + ph) for (f, ph, a) in self.p) / sum(a for (_, _, a) in self.p)


class Perf:
    def __init__(self, ch, n, pos, yaw, seed=0):
        self.ch = ch; self.n = n; self.seed = seed
        self.pos0 = V((pos[0], pos[1])); self.yaw0 = yaw
        self.moves = []          # (f0, f1, p0, p1, acc)
        self.yawkeys = [(1, yaw)]
        self.step_iv = []        # (f0, f1, ts, lift, toe, heel, lead)
        self.layers = []         # callables f -> {chan: (value, weight)}
        self.adds = []           # callables f -> {chan: delta}
        self.looks = [(1, None, 1.0)]
        self.exprk = [(0, "neutral")]; self.blinks = []   # frame 0 default: an expr set at frame 1 now wins (sort bug fix)
        self.walk_env_iv = []    # (f0, f1, speed)
        self.cur_pos = V(self.pos0); self.cur_yaw = yaw
        self.jumps = []          # dict(f0, off, land, f1, h, p0, p1)
        self.browpops = []       # (frame, lift face-px) extra brow accents
        self.grabs = []          # v5.2 arm IK: (weight_fn, side, target_fn(f)->world V, pole, tip)
        self.chest_M = {}        # v5.2: world matrix of the chest (rest-space -> world), filled during bake (props anchor to it)
        self.ik_err = []         # (frame, side, metres unreachable)
        self.head_pitch_lim = (-22, 24)

    # ------------------------------------------------------------ authoring
    def walk(self, f0, f1, to, ts=None, run=False, lead=None, face=True):
        to = V(to); d = to - self.cur_pos; dist = d.length
        ts = ts or (6.5 if run else 9.0)
        acc = min(8.0, (f1 - f0) * 0.3)
        self.moves.append((f0, f1, V(self.cur_pos), to, acc))
        if face and dist > 1e-3:
            yaw = math.degrees(math.atan2(d.x, -d.y)); yaw = self.cur_yaw + angdiff(self.cur_yaw, yaw)
            if abs(yaw - self.cur_yaw) > 1:
                self.yawkeys.append((f0 - 3, self.cur_yaw)); self.yawkeys.append((f0 + 5, yaw)); self.cur_yaw = yaw
        if lead is None: lead = "L" if (len(self.step_iv) % 2 == 0) else "R"
        lift, toe, heel = ((0.085, 30, 18) if run else (0.055, 24, 14))
        self.step_iv.append((f0, f1, ts, lift, toe, heel, lead))
        self.walk_env_iv.append((f0, f1, dist / max(1e-3, (f1 - f0) / FPS), run))
        self.cur_pos = to

    def turn(self, f0, f1, yaw, steps=True):
        yaw = self.cur_yaw + angdiff(self.cur_yaw, yaw)
        self.yawkeys.append((f0, self.cur_yaw)); self.yawkeys.append((f1, yaw))
        if steps:
            lead = "L" if yaw > self.cur_yaw else "R"
            self.step_iv.append((f0 + 1, f1 + 2, 7.5, 0.035, 10, 6, lead))
        self.cur_yaw = yaw

    def look(self, f, target, amount=1.0):
        """target: (x,y,z) | Perf | None(forward). amount<1 = only partly turn the head (stage cheat toward camera)"""
        self.looks.append((f, target, amount))

    def expr(self, f, name): self.exprk.append((f, name))
    def blink(self, f): self.blinks.append(f)

    def layer(self, fn): self.layers.append(fn)
    def add(self, fn): self.adds.append(fn)

    def pose_layer(self, keys, chans_fn):
        """keys: list of (frame, weight); chans_fn(f, u) -> dict chan->value; weight eased between keys"""
        keys = sorted(keys)
        def wt(f):
            if f <= keys[0][0]: return keys[0][1]
            for (a, wa), (b, wb) in zip(keys, keys[1:]):
                if f <= b: return lerp(wa, wb, smoother((f - a) / max(1e-6, b - a)))
            return keys[-1][1]
        def fn(f):
            w = wt(f)
            if w <= 1e-4: return {}
            return {k: (v, w) for k, v in chans_fn(f).items()}
        self.layer(fn)

    # ------------------------------------------------------------ canned human actions
    def wave(self, f0, f1, side="R", cycles_hz=2.4, abd=84, fwd=22):
        s = 1 if side == "L" else -1; S_ = side
        ant, up, down = 4, 8, 9
        def ch(f):
            t = f - f0
            raise_ = smoother((t - ant) / up)
            dip = math.sin(math.pi * max(0, min(1, t / ant))) if t < ant else 0
            osc = math.sin(max(0, t - ant - up * 0.6) / FPS * cycles_hz * 6.283) * smooth((t - ant - up * 0.5) / 4) * (1 - smooth((f - (f1 - down)) / 4))
            return {f"arm{S_}.fwd": lerp(-6 * dip, fwd, raise_), f"arm{S_}.abd": lerp(4, abd, raise_),
                    f"arm{S_}.twist": lerp(0, 90 * s, raise_), f"arm{S_}.elbow": lerp(14, 82, raise_) + 24 * osc,
                    f"arm{S_}.wrist": -10 * osc}
        self.pose_layer([(f0, 0), (f0 + ant, 1), (f1 - down, 1), (f1, 0)], ch)
        def body(f):
            w = smooth((f - f0 - 2) / 8) * (1 - smooth((f - f1 + 8) / 8))
            return {"chest.roll": -s * 4 * w, "head.roll": s * 4 * w, "hips.dz": 0.0}
        self.add(body)

    def laugh(self, f0, f1, hz=5.2):
        def chans(f):
            return {"armL.fwd": 24, "armL.abd": 10, "armL.elbow": 82, "armL.twist": -35,
                    "armR.fwd": 24, "armR.abd": 10, "armR.elbow": 82, "armR.twist": 35}
        self.pose_layer([(f0, 0), (f0 + 6, 1), (f1 - 6, 1), (f1, 0)], chans)
        def add(f):
            if f < f0 or f > f1: return {}
            t = (f - f0) / FPS; env = smooth((f - f0) / 5) * (1 - smooth((f - f1 + 8) / 8)); dec = 0.6 + 0.4 * math.exp(-t * 1.2)
            b = math.sin(t * hz * 6.283) * env * dec
            return {"chest.pitch": -7 * env + 3.2 * b, "spine.pitch": -3 * env + 1.2 * b, "head.pitch": -9 * env - 2.5 * b,
                    "hips.dz": 0.28 * abs(b) - 0.25 * env, "armL.elbow": 6 * b, "armR.elbow": -6 * b}
        self.add(add)

    # ------------------------------------------------------------ v5.1 cartoon actions (squash & stretch, hops, takes)
    def jump(self, f0, f1, to, h=0.35, ant=5, rec=7, arms=True):
        """hop: anticipation crouch (f0..off) -> stretch takeoff -> ballistic arc -> squash landing -> settle (..f1).
        Feet leave the ground together (tucked), land planted at `to`. Volume-preserving squash/stretch on the root."""
        to = V(to); off = f0 + ant; land = f1 - rec
        self.moves.append((off, land, V(self.cur_pos), to, 0.6))
        self.jumps.append(dict(f0=f0, off=off, land=land, f1=f1, h=h, p0=V(self.cur_pos), p1=V(to)))
        self.cur_pos = to
        sq = keyc([(f0, 1.0), (off - 1, 0.86), (off + 1, 1.13), (off + 3, 1.07), (0.5 * (off + land), 1.02), (land - 1, 1.1),
                   (land + 1, 0.8), (land + 4, 1.05), (land + 7, 0.98), (f1 + 2, 1.0)])
        dz = keyc([(f0, 0.0), (off - 1, -2.6), (off + 1, 0.2), (land - 1, 0.0), (land + 1, -2.8), (land + 5, -0.4), (f1 + 2, 0.0)])
        lean = keyc([(f0, 0), (off - 1, 16), (off + 2, -6), (land - 1, 4), (land + 1, 14), (land + 6, -3), (f1 + 2, 0)])
        def add(f):
            if f < f0 - 1 or f > f1 + 3: return {}
            d = {"sq.root": sq(f) - 1.0, "hips.dz": dz(f), "spine.pitch": lean(f) * 0.6, "chest.pitch": lean(f) * 0.4,
                 "head.pitch": -lean(f) * 0.5}
            if arms:
                aw = keyc([(f0, 0), (off - 1, -38), (off + 2, 70), (land - 1, 40), (land + 2, 20), (f1 + 2, 0)])(f)
                for sd, s_ in SIDES:
                    d[f"arm{sd}.fwd"] = aw; d[f"arm{sd}.abd"] = max(0.0, aw) * 0.45; d[f"arm{sd}.elbow"] = max(0.0, aw) * 0.4
            return d
        self.add(add)

    def take(self, f, amt=1.0):
        """surprise take: tiny dip, then pop up (stretch, head back, arms flare), settle with overshoot"""
        sq = keyc([(f, 1.0), (f + 2, 1 - 0.07 * amt), (f + 5, 1 + 0.08 * amt), (f + 9, 1 - 0.02 * amt), (f + 14, 1.0)])
        hp = keyc([(f, 0), (f + 2, 6 * amt), (f + 5, -9 * amt), (f + 10, -3 * amt), (f + 16, 0)])
        dz = keyc([(f, 0), (f + 2, -1.2 * amt), (f + 5, 0.4 * amt), (f + 12, 0)])
        fl = keyc([(f, 0), (f + 3, 0), (f + 6, 1 * amt), (f + 14, 0.5 * amt), (f + 22, 0)])
        def add(f_):
            if f_ < f - 1 or f_ > f + 24: return {}
            d = {"sq.root": sq(f_) - 1, "head.pitch": hp(f_), "chest.pitch": hp(f_) * 0.5, "hips.dz": dz(f_)}
            for sd, s_ in SIDES: d[f"arm{sd}.abd"] = 22 * fl(f_); d[f"arm{sd}.elbow"] = 40 * fl(f_); d[f"arm{sd}.fwd"] = 18 * fl(f_)
            return d
        self.add(add); self.browpops.append((f + 4, 0.8 * amt))

    def wave_big(self, f0, f1, hz=2.3):
        """over-enthusiastic two-arm wave: arms up in a wide Y, swinging side to side, whole body bouncing on the beat"""
        w = 2 * math.pi * hz
        def ch(f):
            t = (f - f0) / FPS; osc = math.sin(w * max(0.0, t - 0.25)) * smooth((f - f0 - 5) / 5)
            return {"armL.abd": 148 + 24 * osc, "armR.abd": 148 - 24 * osc, "armL.fwd": 14, "armR.fwd": 14,
                    "armL.elbow": 24 + 22 * max(0, osc), "armR.elbow": 24 + 22 * max(0, -osc),
                    "armL.twist": -70, "armR.twist": 70, "armL.wrist": 10 * osc, "armR.wrist": -10 * osc}
        self.pose_layer([(f0, 0), (f0 + 5, 1), (f1 - 5, 1), (f1, 0)], ch)
        def add(f):
            if f < f0 or f > f1: return {}
            env = smooth((f - f0) / 5) * (1 - smooth((f - f1 + 6) / 6)); t = (f - f0) / FPS
            osc = math.sin(w * max(0.0, t - 0.25)); bnc = 0.5 - 0.5 * math.cos(2 * w * max(0.0, t - 0.25))
            return {"chest.roll": 7 * osc * env, "spine.roll": 3 * osc * env, "head.roll": -5 * osc * env, "hips.roll": -2 * osc * env,
                    "hips.dz": -1.1 * bnc * env, "sq.root": (0.045 * (0.5 - bnc)) * env, "chest.pitch": -4 * env, "head.pitch": -5 * env}
        self.add(add)

    def wave_small(self, f0, f1, side="R"):
        """friendly one-hand wave, hand up beside the head (cheated so the face stays clear)"""
        self.wave(f0, f1, side)

    def stumble(self, f0, f1, hz=2.6):
        """lose balance after a landing: lean forward, arms windmill, wobble back, recover (damped)"""
        lean = keyc([(f0, 0), (f0 + 4, 20), (f0 + 9, -8), (f0 + 14, 9), (f0 + 19, -3), (f1, 0)])
        roll = keyc([(f0, 0), (f0 + 5, 6), (f0 + 10, -7), (f0 + 15, 4), (f1, 0)])
        w = 2 * math.pi * hz
        def ch(f):
            t = (f - f0) / FPS
            return {"armL.fwd": 70 + 80 * math.sin(w * t), "armR.fwd": 70 + 80 * math.sin(w * t + math.pi),
                    "armL.abd": 40, "armR.abd": 40, "armL.elbow": 30, "armR.elbow": 30}
        self.pose_layer([(f0, 0), (f0 + 3, 1), (f1 - 7, 1), (f1, 0)], ch)
        def add(f):
            if f < f0 or f > f1 + 2: return {}
            return {"spine.pitch": lean(f) * 0.55, "chest.pitch": lean(f) * 0.45, "head.pitch": -lean(f) * 0.6,
                    "hips.roll": roll(f) * 0.5, "chest.roll": -roll(f), "head.roll": roll(f) * 0.6}
        self.add(add)

    def laugh_big(self, f0, f1, hz=4.6, hold_belly=True, mouth=True):
        """big cartoon laugh: lean back, head/chest squash-stretch pulses on every 'ha', mouth flaps laugh/laugh2"""
        if hold_belly:
            self.laugh(f0, f1, hz)
        else:
            self.add(lambda f: {} )
        w = 2 * math.pi * hz
        def add(f):
            if f < f0 or f > f1: return {}
            env = smooth((f - f0) / 4) * (1 - smooth((f - f1 + 6) / 6)); b = math.sin(w * (f - f0) / FPS)
            return {"sq.head": 0.05 * b * env, "sq.chest": 0.035 * b * env, "sq.root": 0.02 * abs(b) * env}
        self.add(add)
        if mouth:
            per = FPS / hz; k = 0; f = f0 + 2
            while f < f1 - 4:
                self.exprk.append((int(round(f)), "laugh" if k % 2 == 0 else "laugh2")); f += per / 2; k += 1
            self.exprk.append((int(round(f1 - 3)), "laugh"))

    def brow(self, f, lift):
        self.browpops.append((f, lift))

    # ------------------------------------------------------------ v5.2: arm IK (props / contact), relief & laugh acting
    @staticmethod
    def _wfn(keys):
        keys = sorted(keys)
        def wt(f):
            if f <= keys[0][0]: return keys[0][1]
            for (a, wa), (b, wb) in zip(keys, keys[1:]):
                if f <= b: return lerp(wa, wb, smoother((f - a) / max(1e-6, b - a)))
            return keys[-1][1]
        return wt

    def grab(self, keys, side, target, pole=None, tip=True, contact=None):
        """analytic 2-bone ARM IK, blended over FK with eased weight keys [(f, w), ...].
        target(f) -> world point the hand TIP (tip=True, end of the arm block) or the palm centre touches.
        pole: elbow direction hint in chest rest space (default: out, back, down)."""
        self.grabs.append((self._wfn(keys), side, target, pole, tip, contact))

    def hold(self, keys, prop, pts, half, normals, pole=None, until=None, approach=0.0):
        """hands on a Prop (box-like, half extents `half`): pts = {"L": (x,y,z), "R": ...} in the prop's local frame,
        normals = {"L": (1,0,0), ...} contact face normal per hand. The contact solver pushes the hand block out of the box.
        until: freeze the target at that frame (hand stays where the prop left it).
        approach: metres; while the weight ramps up the hand comes in from outside along the face normal."""
        wfn = self._wfn(keys)
        for sd, lp in pts.items():
            lp = V(lp); nv = V(normals[sd])
            tg = (lambda f, lp=lp, nv=nv: prop.T(min(f, until) if until else f) @ (lp + nv * (approach * (1.0 - wfn(f)))))
            self.grab(keys, sd, tg, pole, True, (prop, normals[sd], tuple(half)))

    def crouch(self, keys, depth=3.0, lean=16):
        """eased crouch/lean layer: keys [(f, amount 0..1)] -> hips drop (px), spine/chest forward lean, head compensates"""
        w = self._wfn(keys)
        self.add(lambda f: {"hips.dz": -depth * w(f), "spine.pitch": lean * 0.6 * w(f), "chest.pitch": lean * 0.4 * w(f),
                            "head.pitch": -lean * 0.55 * w(f)})

    def impact(self, f, amt=1.0):
        """catch / landing impact: squash down 2 frames after f, overshoot up, settle (volume preserving)"""
        sq = keyc([(f - 1, 1.0), (f + 2, 1 - 0.12 * amt), (f + 5, 1 + 0.05 * amt), (f + 9, 1 - 0.015 * amt), (f + 14, 1.0)])
        dz = keyc([(f - 1, 0), (f + 2, -1.8 * amt), (f + 6, 0.3 * amt), (f + 12, 0)])
        hp = keyc([(f - 1, 0), (f + 2, 5 * amt), (f + 6, -2 * amt), (f + 12, 0)])
        self.add(lambda f_: {} if (f_ < f - 2 or f_ > f + 16) else
                 {"sq.root": sq(f_) - 1, "hips.dz": dz(f_), "head.pitch": hp(f_), "chest.pitch": hp(f_) * 0.6})

    def exhale(self, f, amt=1.0, dur=14):
        """relief: inhale (chest up, 6 f) then a big exhale - shoulders/chest drop, head sags, slow recover"""
        a, b, c = f + 6, f + 6 + dur * 0.45, f + 6 + dur
        ch = keyc([(f, 0), (a, -5 * amt), (b, 7 * amt), (c, 2 * amt), (c + 10, 0)])
        dz = keyc([(f, 0), (a, 0.5 * amt), (b, -1.0 * amt), (c + 10, 0)])
        sq = keyc([(f, 1), (a, 1 + 0.04 * amt), (b, 1 - 0.035 * amt), (c + 10, 1)])
        self.add(lambda f_: {} if (f_ < f - 1 or f_ > c + 12) else
                 {"chest.pitch": ch(f_), "spine.pitch": ch(f_) * 0.4, "head.pitch": ch(f_) * 0.15, "hips.dz": dz(f_),
                  "sq.chest": sq(f_) - 1})

    def laugh_relief(self, f0, f1, seed=0, amp=1.0, mouth=True, lean=1.0):
        """relieved laugh: NOT a sine loop - individual 'ha' pulses with growing gaps and decaying size,
        lean back, head/chest squash on each pulse, mouth flaps on the pulses."""
        r = random.Random(seed); t = f0 + 2; gaps = [4.0, 4.3, 4.6, 5.2, 5.8, 6.6, 7.5, 8.6, 9.8, 11.0]
        pulses = []; k = 0
        while t < f1 - 4:
            a = amp * (0.35 + 0.65 * math.exp(-(t - f0) / 40.0)) * r.uniform(0.85, 1.1); pulses.append((t, a))
            t += gaps[min(k, len(gaps) - 1)] * r.uniform(0.9, 1.12); k += 1
        env = lambda f: smooth((f - f0) / 6) * (1 - smooth((f - f1 + 8) / 8))
        def pulse(f):
            v = 0.0
            for (tp, a) in pulses:
                x = f - tp
                if -1 <= x <= 9: v += a * (smooth((x + 1) / 2) if x < 1 else math.exp(-(x - 1) / 2.6))
            return v
        def add(f):
            if f < f0 - 1 or f > f1 + 1: return {}
            e = env(f); p = pulse(f)
            return {"chest.pitch": lean * (-6 * e - 4.5 * p), "spine.pitch": lean * (-2.5 * e - 1.5 * p), "head.pitch": -5 * e - 3.5 * p,
                    "sq.head": 0.045 * p, "sq.chest": 0.03 * p, "hips.dz": -0.25 * e + 0.35 * p, "head.roll": 2.5 * p * (1 if seed % 2 else -1)}
        self.add(add)
        if mouth:
            for i, (tp, a) in enumerate(pulses):
                self.exprk.append((int(round(tp)), "laugh")); self.exprk.append((int(round(tp + 3)), "laugh2"))
            self.exprk.append((int(round(f1 - 3)), "laugh2"))
        self.pulses = pulses

    def accent(self, keys_by_chan):
        """hand-authored eased keys per channel (additive): {"spine.pitch": [(f, v), ...], ...}"""
        fns = {c: keyc(k) for c, k in keys_by_chan.items()}
        rng = (min(k[0][0] for k in keys_by_chan.values()) - 1, max(k[-1][0] for k in keys_by_chan.values()) + 1)
        self.add(lambda f: {} if (f < rng[0] or f > rng[1]) else {c: fn(f) for c, fn in fns.items()})

    def Z(self, f):
        for j in self.jumps:
            if j["off"] <= f <= j["land"]:
                u = (f - j["off"]) / (j["land"] - j["off"]); return 4 * j["h"] * u * (1 - u)
        return 0.0

    # ------------------------------------------------------------ evaluation helpers
    def P(self, f):
        p = V(self.pos0)
        for (f0, f1, p0, p1, acc) in self.moves:
            if f <= f0: break
            u = self._trap((f - f0) / (f1 - f0), acc / max(1e-6, f1 - f0)); p = p0.lerp(p1, u)
        return p

    @staticmethod
    def _trap(u, a):
        """trapezoid velocity profile position (ease in/out over fraction a)"""
        u = max(0.0, min(1.0, u)); a = max(1e-3, min(0.49, a)); vmax = 1.0 / (1.0 - a)
        if u < a: return 0.5 * vmax * u * u / a
        if u > 1 - a: return 1.0 - 0.5 * vmax * (1 - u) ** 2 / a
        return 0.5 * vmax * a + vmax * (u - a)

    def Y(self, f):
        ks = sorted(self.yawkeys)
        if f <= ks[0][0]: return ks[0][1]
        for (a, ya), (b, yb) in zip(ks, ks[1:]):
            if f <= b: return lerp(ya, yb, smoother((f - a) / max(1e-6, b - a)))
        return ks[-1][1]

    # ------------------------------------------------------------ footsteps
    def _plan_steps(self):
        px = self.ch.px; hw = 2.0 * px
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
                ft["steps"].append(dict(lift=liftf, land=land, p0=V(ft["plant"]), p1=V(tgt), y0=ft["fyaw"], y1=tyaw,
                                        h=lift, toe=toe, heel=heel, ts=ts))
                ft["plant"] = V(tgt); ft["fyaw"] = tyaw
        self.feet = feet

    def _ankle_contact(self, plant, fyaw, pitch):
        """ankle world position for a foot touching the ground (pivot on heel if toe up, on toe if heel up)"""
        px = self.ch.px; Rzy = Rz(fyaw); Rp = Rx(-pitch)
        if pitch >= 0:
            pivot = V((plant.x, plant.y, 0)) + Rzy @ V((0, 2 * px, 0)); off = V((0, 2 * px, -ANKLE_Z * px))
        else:
            pivot = V((plant.x, plant.y, 0)) + Rzy @ V((0, -2 * px, 0)); off = V((0, -2 * px, -ANKLE_Z * px))
        return pivot - Rzy @ (Rp @ off)

    def foot_state(self, sd, f):
        ft = self.feet[sd]; steps = ft["steps"]
        plant = V(steps[0]["p0"]) if steps else V(ft["plant"]); fyaw = steps[0]["y0"] if steps else ft["fyaw"]
        for st in steps:
            if st.get("kind") == "jump":
                if f < st["lift"] - 2:
                    return self._ankle_contact(st["p0"], st["y0"], 0.0), st["y0"], 0.0, False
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
            if f < st["lift"] - roll:
                return self._ankle_contact(st["p0"], st["y0"], 0.0), st["y0"], 0.0, False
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

    def gait(self, f):
        """continuous gait phase + envelope; phase 0 = lead foot lands"""
        env = 0.0; phase = 0.0; s0 = 1; spd = 0.0; run = False
        for (f0, f1, ts, lift, toe, heel, lead) in self.step_iv:
            w = smooth((f - f0 + 2) / 7) * (1 - smooth((f - f1 + 3) / 8))
            if w > env:
                env = w; phase = (f - (f0 + ts * 0.82)) / ts; s0 = 1 if lead == "L" else -1
                spd = next((sp for (a, b, sp, r) in self.walk_env_iv if a == f0), 0.6)
                run = next((r for (a, b, sp, r) in self.walk_env_iv if a == f0), False)
                if ts < 8 and not any(a == f0 for (a, *_ ) in self.walk_env_iv): spd = 0.2
        return env, phase, s0, spd, run

    # ------------------------------------------------------------ bake
    def bake(self):
        ch = self.ch; px = ch.px; n = self.n
        self._plan_steps()
        nz = [Noise(self.seed * 7 + i) for i in range(8)]
        CH = ["hips.pitch", "hips.roll", "hips.yaw", "hips.dx", "hips.dy", "hips.dz",
              "spine.pitch", "spine.roll", "spine.yaw", "chest.pitch", "chest.roll", "chest.yaw",
              "neck.pitch", "neck.yaw", "head.pitch", "head.yaw", "head.roll", "sq.root", "sq.chest", "sq.head",
              "hat.pitch", "hat.roll", "hat.lift"]
        for sd, _ in SIDES: CH += [f"arm{sd}.fwd", f"arm{sd}.abd", f"arm{sd}.twist", f"arm{sd}.elbow", f"arm{sd}.wrist"]
        T = {c: [0.0] * (n + 1) for c in CH}
        speeds = []
        for f in range(1, n + 1):
            speeds.append((self.P(min(n, f + 1)) - self.P(max(1, f - 1))).length / (2.0 / FPS))
        acc = [0.0] + [(speeds[min(n - 1, i + 1)] - speeds[max(0, i - 1)]) * FPS / 2 for i in range(n)]
        acc_s = spring(acc, 1.6, 0.9)
        for f in range(1, n + 1):
            t = f / FPS; env, ph, s0, spd, run = self.gait(f)
            idle = 1 - env
            br = math.sin(t * 6.283 / 3.3)                      # breathing
            d = {c: 0.0 for c in CH}
            # --- idle life
            d["chest.pitch"] += -1.1 * br; d["spine.pitch"] += -0.4 * br
            d["hips.dx"] += idle * 0.45 * nz[0](t * 0.6); d["hips.roll"] += idle * 1.2 * nz[0](t * 0.6)
            d["spine.roll"] += -idle * 0.8 * nz[0](t * 0.6); d["hips.dz"] += -0.22
            d["head.yaw"] += 2.0 * nz[1](t); d["head.pitch"] += 1.5 * nz[2](t); d["head.roll"] += 1.0 * nz[3](t)
            d["chest.yaw"] += 1.2 * nz[4](t * 0.8)
            for sd, s in SIDES:
                d[f"arm{sd}.abd"] += 4 + 1.4 * br * idle + 1.0 * nz[5](t + s)
                d[f"arm{sd}.fwd"] += 2 + 2.0 * nz[6](t * 0.9 + s * 2)
                d[f"arm{sd}.elbow"] += 12 + 2.5 * nz[7](t * 0.8 + s)
                d[f"arm{sd}.wrist"] += 6
            # --- gait
            if env > 1e-3:
                k = env * min(1.3, 0.55 + spd * 0.35)
                bob = -math.cos(2 * math.pi * ph)
                d["hips.dz"] += env * (-0.3 if not run else -1.1) + k * (0.32 if not run else 0.7) * bob
                d["hips.dx"] += k * 0.38 * s0 * math.cos(math.pi * (ph - 0.5))
                d["hips.yaw"] += -s0 * k * 7 * math.cos(math.pi * ph)
                d["hips.roll"] += -s0 * k * 3.2 * math.sin(math.pi * ph)
                d["spine.roll"] += s0 * k * 2.2 * math.sin(math.pi * ph)
                d["spine.yaw"] += s0 * k * 4.5 * math.cos(math.pi * (ph - 0.08))
                d["chest.yaw"] += s0 * k * 6.5 * math.cos(math.pi * (ph - 0.12))
                d["neck.yaw"] += -s0 * k * 2.5 * math.cos(math.pi * (ph - 0.12))
                lean = env * (3.5 if not run else 11) + 2.2 * acc_s[f]
                d["spine.pitch"] += lean * 0.6; d["chest.pitch"] += lean * 0.4; d["head.pitch"] += -lean * 0.6
                d["head.pitch"] += -k * 1.2 * bob
                for sd, s in SIDES:
                    sw = k * (24 if not run else 40) * (1 if s == -s0 else -1) * math.cos(math.pi * (ph - 0.18))
                    d[f"arm{sd}.fwd"] += sw
                    d[f"arm{sd}.elbow"] += env * (6 if not run else 70) + max(0.0, sw) * 0.55
                    d[f"arm{sd}.abd"] += env * 2
            else:
                d["spine.pitch"] += 2.2 * acc_s[f]
            # --- override layers then additive layers
            for fn in self.layers:
                for c, (v, w) in fn(f).items():
                    if c in d: d[c] = lerp(d[c], v, w)
            for fn in self.adds:
                for c, v in fn(f).items():
                    if c in d: d[c] += v
            for c in CH: T[c][f] = d[c]
        # --- look-at (head leads chest; eyes lead head)
        tgt_yaw = [0.0] * (n + 1); tgt_pitch = [0.0] * (n + 1)
        looks = sorted(self.looks, key=lambda x: x[0])
        for f in range(1, n + 1):
            cur = None; amt = 1.0
            for (lf, tg, am) in looks:
                if lf <= f: cur = tg; amt = am
            if cur is None: continue
            if hasattr(cur, "head_world"): tp = cur.head_world(f)
            elif callable(cur): tp = V(cur(f))
            else: tp = V(cur)
            me = self.head_world_est(f)
            dv = tp - me; yaw_w = math.degrees(math.atan2(dv.x, -dv.y))
            rel = angdiff(self.Y(f), yaw_w); rel = max(-120, min(120, rel))
            tgt_yaw[f] = rel * amt; tgt_pitch[f] = -math.degrees(math.atan2(dv.z, max(0.1, dv.xy.length)))
        tgt_yaw[0] = tgt_yaw[1]; tgt_pitch[0] = tgt_pitch[1]
        hy = spring(tgt_yaw, 2.6, 0.72); cy = spring(tgt_yaw, 1.5, 0.95); hp = spring(tgt_pitch, 2.4, 0.8)
        self.eye = [None] * (n + 1)
        for f in range(1, n + 1):
            chest_part = max(-35, min(35, cy[f] * 0.3))
            T["chest.yaw"][f] += chest_part * 0.6; T["spine.yaw"][f] += chest_part * 0.4
            rest = hy[f] - chest_part
            T["neck.yaw"][f] += rest * 0.35; T["head.yaw"][f] += rest * 0.65
            T["head.pitch"][f] += max(self.head_pitch_lim[0], min(self.head_pitch_lim[1], hp[f] * 0.8))
            resid = tgt_yaw[f] - hy[f]
            self.eye[f] = "R" if resid > 9 else ("L" if resid < -9 else ("U" if tgt_pitch[f] < -18 else "C"))
        # --- overlap / follow-through on arms & head
        for sd, _ in SIDES:
            for c, fr, z in ((".fwd", 3.6, 0.7), (".abd", 3.6, 0.75), (".twist", 3.6, 0.8), (".elbow", 3.0, 0.62), (".wrist", 2.6, 0.55)):
                arr = T["arm" + sd + c]; arr[0] = arr[1]; T["arm" + sd + c] = spring(arr, fr, z)
        for c in ("head.pitch", "head.roll", "chest.pitch"):
            arr = T[c]; arr[0] = arr[1]; T[c] = spring(arr, 4.0, 0.7)
        # --- hat / cap overlap: lags behind head rotation and vertical motion (spring follow-through)
        xp = [T["head.pitch"][f] + T["chest.pitch"][f] + T["spine.pitch"][f] for f in range(n + 1)]; xp[0] = xp[1]
        xr = [T["head.roll"][f] + T["chest.roll"][f] for f in range(n + 1)]; xr[0] = xr[1]
        yv = [self.Z(max(1, f)) / px + T["hips.dz"][max(1, f)] for f in range(n + 1)]
        sp_p = spring(xp, 3.0, 0.32); sp_r = spring(xr, 3.0, 0.32); sp_v = spring(yv, 3.4, 0.3)
        for f in range(1, n + 1):
            lagv = sp_v[f] - yv[f]
            T["hat.pitch"][f] = max(-12, min(12, (sp_p[f] - xp[f]) * 0.7 - lagv * 2.5))
            T["hat.roll"][f] = max(-10, min(10, (sp_r[f] - xr[f]) * 0.7))
            T["hat.lift"][f] = max(-0.15, min(1.1, lagv * 0.3))
        self.T = T
        # --- write keys
        arm = ch.arm
        for f in range(1, n + 1):
            p = self.P(f); yw = self.Y(f); zr = self.Z(f); sq = 1.0 + T["sq.root"][f]; kq = 1.0 / math.sqrt(sq)
            arm.location = (p.x, p.y, zr); arm.rotation_euler = (0, 0, math.radians(yw)); arm.scale = (kq, kq, sq)
            arm.keyframe_insert("location", frame=f); arm.keyframe_insert("rotation_euler", frame=f); arm.keyframe_insert("scale", frame=f)
            self._apply(f, p, yw)
            for pb in arm.pose.bones:
                pb.keyframe_insert("rotation_quaternion", frame=f)
                if pb.name in ("hips", "hat"): pb.keyframe_insert("location", frame=f)
                if pb.name in ("chest", "head"): pb.keyframe_insert("scale", frame=f)
        for o in [arm]:
            for fc in fcurves(o):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        self._bake_face()

    def head_world_est(self, f):
        p = self.P(f); return V((p.x, p.y, 28 * self.ch.px + self.Z(f)))

    def head_world(self, f):
        return self.head_world_est(f)

    def _apply(self, f, p, yw):
        ch = self.ch; px = ch.px; T = self.T; g = lambda c: T[c][f]
        Rroot = Rz(yw); Rinv = Rroot.transposed(); zr = self.Z(f); sq = 1.0 + g("sq.root"); kq = 1.0 / math.sqrt(sq)
        def to_local(w):
            l = Rinv @ (V((w.x, w.y, w.z)) - V((p.x, p.y, zr))); return V((l.x / kq, l.y / kq, l.z / sq))
        Rh = Rzxy(g("hips.yaw"), g("hips.pitch"), g("hips.roll"))
        dh = V((g("hips.dx") * px, g("hips.dy") * px, g("hips.dz") * px))
        Ph = V((0, 0, HIP_Z * px))
        # feet + reach constraint (lower pelvis if a leg can't reach)
        feet = {}
        for sd, s in SIDES:
            a, fy, pt, swing = self.foot_state(sd, f); feet[sd] = (to_local(a), fy - yw, pt)
        Lmax = (ch.L_thigh + ch.L_shin) * 0.996
        for _ in range(3):
            worst = 0.0
            for sd, s in SIDES:
                H = Ph + dh + Rh @ V((2 * s * px, 0, 0)); A_ = feet[sd][0]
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
        # v5.2: chest rest-space -> world matrix (props anchor to it; arm IK is solved in this space = exact under squash)
        Hh = V((0, 0, HIP_Z * px)); Sh0 = V((0, 0, 15 * px)); Ch0 = V((0, 0, 19 * px))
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
                if contact is not None:          # push the (blended) hand block out of the prop surface, re-solve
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
            # legs: analytic two-bone IK
            A_, fyl, pt = feet[sd]
            H = Ph + dh + Rh @ V((2 * s * px, 0, 0))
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
            M0 = Matrix(((0, 0, -1), (0, -1, 0), (0, 0, -1)))
            d0 = V((0, 0, -1)); n0 = V((0, -1, 0)); M0 = Matrix((d0, n0, d0.cross(n0))).transposed()
            Rt = frame(K - H) @ M0.transposed()
            Rsh = frame(A_ - K) @ M0.transposed()
            Rf = Rz(fyl) @ Rx(-pt)
            ch.set_bone("thigh." + sd, Rh.transposed() @ Rt)
            ch.set_bone("shin." + sd, Rt.transposed() @ Rsh)
            ch.set_bone("foot." + sd, Rsh.transposed() @ Rf)

    def _solve_arm(self, q, s, pole, tip):
        """2-bone arm IK in chest rest space. Returns (R_upperarm_rel, elbow_deg, dist, reach, hand-block corner points)."""
        px = self.ch.px
        Sj = V((6 * s * px, 0, SHOULDER_Z * px))
        a = (SHOULDER_Z - ELBOW_Z) * px; bf = (ELBOW_Z - WRIST_Z) * px; b = bf + ((WRIST_Z - 12.0) if tip else 1.2) * px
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
        # hand block (wrist -> tip, 4x4 px section) corners for contact tests
        Rfo = Rik @ Rx(-el); e1 = Rfo @ V((0, -1, 0)); e2 = Rfo @ V((1, 0, 0)); W_ = E + df * bf; tipp = E + df * (bf + (WRIST_Z - 12.0) * px)
        corners = [P + (e1 * i + e2 * j) * 2 * px for P in (W_, (W_ + tipp) * 0.5, tipp) for i in (-1, 1) for j in (-1, 1)]
        return Rik, el, L, reach, corners

    def _hand_corners(self, Rua, el, s):
        """hand block corners (chest rest space) for an upper-arm rotation + elbow angle (FK chain)"""
        px = self.ch.px; Sj = V((6 * s * px, 0, SHOULDER_Z * px))
        E = Sj + Rua @ V((0, 0, -1)) * ((SHOULDER_Z - ELBOW_Z) * px); Rf = Rua @ Rx(-el); df = Rf @ V((0, 0, -1))
        W_ = E + df * ((ELBOW_Z - WRIST_Z) * px); tp = W_ + df * ((WRIST_Z - 12.0) * px)
        e1 = Rf @ V((0, -1, 0)); e2 = Rf @ V((1, 0, 0))
        return [P + (e1 * i + e2 * j) * 2 * px for P in (E.lerp(W_, 0.35), E.lerp(W_, 0.7), W_, (W_ + tp) * 0.5, tp) for i in (-1, 1) for j in (-1, 1)]

    def _bake_face(self):
        ch = self.ch; n = self.n
        def keyswitch(objs, timeline):
            for o in objs.values():
                o.keyframe_insert("scale", frame=1)
            for (f, k) in timeline:
                for kk, o in objs.items():
                    o.scale = (1, 1, 1) if kk == k else (0.001, 0.001, 0.001); o.keyframe_insert("scale", frame=f)
            for o in objs.values():
                for fc in fcurves(o):
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        ex = sorted(self.exprk)
        happy_iv = []
        if getattr(ch, "style", "v5") in ("v51", "v52"):
            from rig import EX51, EX52
            if ch.style == "v52": EX51 = EX52
            keyswitch(ch.mouths, [(f, EX51[e][0]) for f, e in ex])
            keyswitch(ch.brows, [(f, EX51[e][1]) for f, e in ex])
            o = ch.happyp; o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1)
            for f, e in ex:
                on = EX51[e][2] == "happy"
                o.scale = (1, 1, 1) if on else (0.001,) * 3; o.keyframe_insert("scale", frame=f)
            for fc in fcurves(o):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
            cur = "neutral"; tgt = [0.0] * (n + 1); j = 0
            for f in range(1, n + 1):
                while j < len(ex) and ex[j][0] <= f: cur = ex[j][1]; j += 1
                tgt[f] = EX51[cur][3]
                if EX51[cur][2] == "happy": happy_iv.append(f)
                for (pf, amt) in self.browpops:
                    if pf <= f < pf + 3: tgt[f] += amt
            tgt[0] = tgt[1]; lift = spring(tgt, 4.2, 0.36)
            self.brow_lift = lift
            for o in ch.brows.values():
                z0 = o.location.z
                for f in range(1, n + 1):
                    o.location.z = z0 + lift[f] * 0.5 * ch.px; o.keyframe_insert("location", index=2, frame=f)
        else:
            keyswitch(ch.exprs, ex)
        pt = []; last = None
        for f in range(1, n + 1):
            e = self.eye[f]
            if e != last: pt.append((f, e)); last = e
        keyswitch(ch.pupils, pt)
        # blinks: authored + auto every 2.2-4 s + on big head turns
        r = random.Random(self.seed * 13 + 5); bl = list(self.blinks)
        f = r.randint(10, 40)
        while f < n - 3:
            bl.append(f); f += r.randint(55, 95)
        hy = self.T["head.yaw"]
        for f in range(3, n - 3):
            if abs(hy[f] - hy[f - 3]) > 10 and all(abs(f - b) > 14 for b in bl): bl.append(f)
        hs = set(happy_iv); bl = [b for b in sorted(set(bl)) if not any((b + k) in hs for k in range(4))]; o = ch.blinkp
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1)
        for b in bl:
            o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=b); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=b + 3)
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


class Prop:
    """v5.2 prop (e.g. a cake) whose world matrix is piecewise: anchored to a Perf's chest, or a free authored path.
    anchor(f0, f1, perf, local): local = 4x4 Matrix chest-rest-space -> prop (bake that perf FIRST).
    free(f0, f1, fn): fn(f, M0) -> world Matrix, M0 = prop matrix at f0 (continuity).
    T(f) exact (cached), est(f) pose-free estimate (usable for look-at before baking), bake() writes keys."""
    def __init__(self, ob, n):
        self.ob = ob; self.n = n; self.segs = []; self.M = {}

    def anchor(self, f0, f1, perf, local): self.segs.append(("a", f0, f1, perf, local))
    def free(self, f0, f1, fn): self.segs.append(("f", f0, f1, fn, None))

    def _seg(self, f):
        for sg in self.segs:
            if sg[1] <= f <= sg[2]: return sg
        return self.segs[0] if f < self.segs[0][1] else self.segs[-1]

    @staticmethod
    def _ortho(M):
        loc, rot, sc = M.decompose(); return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()

    def T(self, f):
        f = int(round(f))
        if f in self.M: return self.M[f]
        sg = self._seg(f)
        if sg[0] == "a":
            perf = sg[3]
            if f not in perf.chest_M: raise RuntimeError("Prop.T(%d): bake the anchoring Perf first" % f)
            M = self._ortho(perf.chest_M[f] @ sg[4])
        else:
            M = sg[3](f, self.T(sg[1] - 1) if sg[1] > 1 else None)
        self.M[f] = M; return M

    def est(self, f):
        sg = self._seg(f)
        if sg[0] == "a":
            pf = sg[3]; p = pf.P(f)
            return self._ortho(Matrix.Translation((p.x, p.y, pf.Z(f))) @ Rz(pf.Y(f)).to_4x4() @ sg[4])
        return sg[3](f, self.est(sg[1] - 1))

    def bake(self):
        ob = self.ob; ob.rotation_mode = "QUATERNION"; prev = None
        for f in range(1, self.n + 1):
            loc, rot, sc = self.T(f).decompose()
            if prev is not None and prev.dot(rot) < 0: rot.negate()
            prev = rot
            ob.location = loc; ob.rotation_quaternion = rot; ob.scale = sc
            for dp in ("location", "rotation_quaternion", "scale"): ob.keyframe_insert(dp, frame=f)
        for fc in fcurves(ob):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
