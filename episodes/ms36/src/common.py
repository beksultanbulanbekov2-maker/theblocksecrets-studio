"""MS36 "The Enderman Who Was Afraid of Water" - production framework (copy-and-adapt of ms35/common.py).

DAYTIME cartoon, horizontal 1920x1080, 24 fps, 55 shots / 3564 frames (timeline.json from /home/user/mc_build/STORYBOARD_MS36.md).
NO colour grade / vignette / grain / DOF: weather changes the LIGHT only (vfx36.Daylight presets), plus rain, lightning, river
speed/flood, wetness. ms35's horror grade was removed; B.grade() is a no-op kept for compatibility.

  * timeline.json (mktimeline.py) = global 0-based frame range of every storyboard shot.
  * act_<SEQ>.py registers BLOCKS (one Blender scene = consecutive shots sharing a set). Local frames 1..n, local 1 = global B.start.
  * A block build function receives a Block `B`:
        I = B.set("meadow_hut" | "riverbank" | "waterfall", weather="sunny")   -> sets36 SetInfo (marks, paths, cams, props, ...)
        ch, p = B.cast("ender" | "puff" | core cast, (x, y), yaw)              -> quad.cast36 for ender/puff (other agent), else rig.Char
        B.bake()
        B.cam.<move>(shot, ...)                                               -> static / move / push / orbit / follow / handheld / shake
        B.weather(shot, preset="storm", to=None, rain=1.0, wind=0.6, lightning=[0.8], wet=None, river=None, t0=None, t1=None)
        B.fx  -> the vfx36 module (FX.sizzle(...), FX.teleport(...), FX.splash(...), ...) - create effects AFTER B.bake()
    B.finish() is called by the framework (keys the camera, rain, set vfx/daylight keys, frame range).
  * Captions are NOT rendered in 3D: assemble.py draws the storyboard "Caption:" values (+ caption() overrides).
"""
import os, sys, json, math, random, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
ENGINE = os.environ.get("MS36_ENGINE", os.path.join(SCR, "v52"))
for p in (HERE, ENGINE):
    if p not in sys.path: sys.path.insert(0, p)
FPS = 24
TIMELINE = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOT = {s["id"]: s for s in TIMELINE["shots"]}
SEQ = {q["id"]: q for q in TIMELINE["sequences"]}

# ------------------------------------------------------------------ registry (no bpy needed)
BLOCKS = []          # dict(shots=[ids], build=fn, kind="scene"|"black"|"hook", name, act)


def sid(x):
    return "%03d" % int(x)


def expand(spec):
    """'001-007' | '012' | ['001','002'] | 'H' (whole sequence) -> list of shot ids"""
    if isinstance(spec, (list, tuple)): return [sid(x) for x in spec]
    spec = str(spec)
    if spec in SEQ: a, b = SEQ[spec]["shots"]; return [sid(i) for i in range(int(a), int(b) + 1)]
    out = []
    for part in spec.split(","):
        if "-" in part: a, b = part.split("-"); out += [sid(i) for i in range(int(a), int(b) + 1)]
        else: out.append(sid(part))
    return out


def block(shots, kind="scene", name=None, setup=None):
    """decorator: @block("012-015") def build(B): ...
    kind="scene": built with the Block API (B.set/cast/cam/weather/grade).
    kind="hook":  a self-contained scene module builds everything incl. camera + grade; pass setup(w, h, spp) for render setup."""
    ids = expand(shots)
    for a, b in zip(ids, ids[1:]): assert int(b) == int(a) + 1, "a block must cover consecutive shots: %s" % ids
    def deco(fn):
        BLOCKS.append(dict(shots=ids, build=fn, kind=kind, name=name or fn.__name__, act=SHOT[ids[0]]["seq"], setup=setup))
        return fn
    return deco


def black(shots):
    BLOCKS.append(dict(shots=expand(shots), build=None, kind="black", name="black_" + expand(shots)[0], act=SHOT[expand(shots)[0]]["seq"]))


FADES = []           # dict(shot, mode "in"|"out", frames) - fade from/to black, applied by assemble.py


def fade(shot, mode="in", frames=14):
    FADES.append(dict(shot=sid(shot), mode=mode, frames=frames))


CAPTIONS = {}        # shot id -> dict(text, t0, t1 (s, relative to the shot), pos) overrides the storyboard caption


def caption(shot, text, t0=0.25, t1=None, pos="center"):
    CAPTIONS[sid(shot)] = dict(text=text, t0=t0, t1=t1, pos=pos)


def overlay_captions():
    """every caption assemble.py draws: storyboard 'Caption:' (non-diegetic ones; '(poster) X' = in-world prop, skipped)
    + act overrides. -> list of dict(shot, start, end (global, inclusive), text, pos)"""
    out = []
    for s in TIMELINE["shots"]:
        c = CAPTIONS.get(s["id"])
        if c is None:
            t = s.get("caption", "")
            if not t or t.startswith("("): continue
            c = dict(text=t, t0=0.25, t1=None, pos="center")
        a = s["start"] + int(round(c["t0"] * FPS)); b = s["end"] if c["t1"] is None else s["start"] + int(round(c["t1"] * FPS))
        out.append(dict(shot=s["id"], start=a, end=b, text=c["text"], pos=c["pos"]))
    return out


def load_acts():
    """import every act_*.py in ms36/ (they register blocks); returns the registry sorted by start frame"""
    for fn in sorted(os.listdir(HERE)):
        if fn.startswith("act_") and fn.endswith(".py"):
            importlib.import_module(fn[:-3])
    BLOCKS.sort(key=lambda b: SHOT[b["shots"][0]]["start"])
    return BLOCKS


def find_blocks(gstart, gend):
    return [b for b in BLOCKS if SHOT[b["shots"][0]]["start"] <= gend and SHOT[b["shots"][-1]]["end"] >= gstart]


# ================================================================== everything below needs bpy
try:
    import bpy
    from mathutils import Vector as V, Quaternion, Matrix, Euler
except ImportError:          # registry-only use (system python: captions, checks)
    bpy = None

if bpy is not None:
    import core
    from core import S, R, c8, smoother, link, FLAT, fcurves, reset, setup_render
    import rig
    from rig import Char
    from anim import Perf
    import world as W
    W.STYLE53 = True
    import vfx36 as FX

    _cast_mod = [None]

    def _cast36():
        """quad.cast36 (ms36 cast agent: 'ender' = rig.Char + perf36.EnderPerf, 'puff' = quad.Quad + QuadPerf) if available"""
        if _cast_mod[0] is None:
            try:
                _cast_mod[0] = importlib.import_module("quad")
            except Exception as ex:
                print("[ms36] quad.py not importable (%s) -> ender/puff stand-ins" % ex); _cast_mod[0] = False
        return _cast_mod[0] if _cast_mod[0] else None

    def bone_parent(ob, ch, bone, loc=(0, 0, 0)):
        """parent an object to a bone; `loc` = point in the character (armature-object) REST space that then follows the bone (REST matrix, valid before/after
        animation; see the ms35 lesson: never read arm.matrix_world during the build)"""
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        bl = ch.arm.data.bones[bone]
        ob.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        ob.location = loc

    def bone_spot(ch, bone, t=0.5, off=(0, 0, 0), radius=0.0, bones=None):
        """spawn-point dict for vfx36 effects (sizzle at a hand, steam from the head ...)"""
        return dict(arm=ch.arm, bone=bone, t=t, off=off, radius=radius, bones=bones)

    # -------------------------------------------------------------- camera
    def ease_fn(kind):
        if kind == "linear": return lambda u: u
        if kind == "in": return lambda u: u * u
        if kind == "out": return lambda u: 1 - (1 - u) * (1 - u)
        if kind == "snap": return lambda u: 1 - (1 - u) ** 4
        return smoother

    def _lerp(a, b, u):
        if b is None: return a
        if isinstance(a, (int, float)): return a + (b - a) * u
        return V(a).lerp(V(b), u)

    def look_q(loc, look, roll=0.0):
        q = (V(look) - V(loc)).to_track_quat("-Z", "Y")
        return q @ Quaternion((0, 0, 1), R(roll))

    class Cam:
        """per-shot camera moves; every frame is keyed by finish() (CONSTANT across cuts -> no smear at a cut)"""
        def __init__(self, B):
            self.B = B; self.fn = {}; self.adds = []
            c = bpy.data.cameras.new("cam"); c.lens = 30; c.clip_start = 0.03; c.clip_end = 600; c.sensor_width = 36
            c.sensor_fit = "HORIZONTAL"; c.dof.use_dof = False
            self.data = c; self.ob = link(bpy.data.objects.new("cam", c)); self.ob.rotation_mode = "QUATERNION"; S().camera = self.ob

        def _set(self, shot, fn, t0=None, t1=None):
            l0, l1 = self.B.range(shot)
            a = l0 if t0 is None else self.B.f(shot, t0); b = l1 if t1 is None else self.B.f(shot, t1)
            for f in range(a, b + 1): self.fn[f] = (fn, a, b)

        def static(self, shot, loc, look, lens=30, roll=0.0, t0=None, t1=None):
            self._set(shot, lambda f, u: (V(loc), V(look), lens, roll), t0, t1)

        def move(self, shot, loc0, loc1=None, look0=None, look1=None, lens0=30, lens1=None, roll0=0.0, roll1=None,
                 ease="smooth", t0=None, t1=None):
            """dolly / crane / truck: any of loc, look, lens, roll interpolated over the shot (or t0..t1 s inside it)"""
            e = ease_fn(ease)
            self._set(shot, lambda f, u: (_lerp(loc0, loc1, e(u)), _lerp(look0, look1, e(u)), _lerp(lens0, lens1, e(u)),
                                          _lerp(roll0, roll1, e(u))), t0, t1)
        dolly = move
        crane = move

        def push(self, shot, loc, look, dist=1.0, lens0=30, lens1=None, roll=0.0, ease="smooth", t0=None, t1=None):
            """push-in toward the subject by `dist` metres (negative = pull-out), optional zoom"""
            d = (V(look) - V(loc)).normalized() * dist
            self.move(shot, loc, V(loc) + d, look, look, lens0, lens1, roll, None, ease, t0, t1)

        def orbit(self, shot, center, radius, a0, a1, z, lens=30, look_z=None, roll=0.0, ease="smooth", t0=None, t1=None):
            """arc around `center` (angles in degrees, 0 = camera on -y side looking +y)"""
            e = ease_fn(ease); c = V(center)
            def fn(f, u):
                a = R(_lerp(a0, a1, e(u)))
                return (V((c.x + radius * math.sin(a), c.y - radius * math.cos(a), z)),
                        V((c.x, c.y, c.z if look_z is None else look_z)), lens, roll)
            self._set(shot, fn, t0, t1)

        def follow(self, shot, perf, offset=(1.5, -2.5, 1.5), look_off=(0, 0, 1.2), lens=30, roll=0.0, local=True,
                   lag=0.0, t0=None, t1=None):
            """tracking shot: camera at perf position + offset (in the character's facing frame if local), looks at it.
            lag (0..1) smooths the camera behind the move. needs B.bake() first."""
            def at(f):
                P = perf.P(f); yw = R(perf.Y(f)) if local else 0.0
                fw = V((math.sin(yw), -math.cos(yw), 0)); rt = V((math.cos(yw), math.sin(yw), 0))
                o = V(offset); loc = V((P.x, P.y, 0)) + rt * o.x + fw * (-o.y) + V((0, 0, o.z)) if local else V((P.x, P.y, 0)) + o
                return loc, V((P.x, P.y, perf.Z(f))) + V(look_off)
            cache = {}
            def fn(f, u):
                loc, look = at(f)
                if lag > 0 and (f - 1) in cache:
                    pl = cache[f - 1]; loc = pl[0].lerp(loc, 1 - lag); look = pl[1].lerp(look, 1 - lag * 0.5)
                cache[f] = (loc, look)
                return loc, look, lens, roll
            self._set(shot, fn, t0, t1)

        def handheld(self, shot, amp=0.01, rot=0.4, seed=1, t0=None, t1=None):
            """breathing handheld noise on top of the shot's move (amp metres, rot degrees)"""
            a, b = self.B.range(shot)
            if t0 is not None: a = self.B.f(shot, t0)
            if t1 is not None: b = self.B.f(shot, t1)
            r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
            def add(f):
                if not (a <= f <= b): return V((0, 0, 0)), 0.0
                t = f / FPS
                o = V((math.sin(t * 1.3 + ph[0]) + 0.5 * math.sin(t * 2.9 + ph[1]), 0.6 * math.sin(t * 1.1 + ph[2]),
                       math.sin(t * 1.7 + ph[3]) + 0.4 * math.sin(t * 3.3 + ph[4]))) * amp
                return o, rot * math.sin(t * 1.5 + ph[5])
            self.adds.append(add)

        def shake(self, shot, t, amp=0.03, dur=0.5, rot=1.5, seed=3):
            """impact / thunder shake starting at t seconds into the shot, decaying over dur seconds"""
            f0 = self.B.f(shot, t); n = max(1, int(dur * FPS)); r = random.Random(seed)
            js = [(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))), r.uniform(-1, 1)) for _ in range(n + 1)]
            def add(f):
                k = f - f0
                if not (0 <= k <= n): return V((0, 0, 0)), 0.0
                d = (1 - k / n) ** 2
                return js[k][0] * amp * d, js[k][1] * rot * d
            self.adds.append(add)

        def finish(self):
            B = self.B; last = set()
            for sh in B.shots: last.add(B.range(sh)[1])
            prev = None
            for f in range(1, B.n + 1):
                if f in self.fn:
                    fn, a, b = self.fn[f]; u = (f - a) / max(1, b - a)
                    S().frame_set(f); loc, look, lens, roll = fn(f, u); prev = (loc, look, lens, roll)
                elif prev is not None: loc, look, lens, roll = prev
                else: raise RuntimeError("block %s: no camera for local frame %d (shot %s)" % (B.name, f, B.shot_at(f)))
                lo = V(loc)
                for add in self.adds:
                    o, rr = add(f); lo = lo + o; roll = roll + rr
                self.ob.location = lo; self.ob.rotation_quaternion = look_q(lo, look, roll); self.data.lens = lens
                self.ob.keyframe_insert("location", frame=f); self.ob.keyframe_insert("rotation_quaternion", frame=f)
                self.data.keyframe_insert("lens", frame=f)
            for idb in (self.ob, self.data):
                for fc in fcurves(idb):
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT" if int(round(k.co.x)) in last else "LINEAR"
            self.qc()
            if os.environ.get("MS36_OCCQC", "1") == "1": self.occlusion_qc()

        def qc(self):
            """camera-inside-geometry check against the set's voxels/solids (sets36.check_cam), every 6th frame"""
            B = self.B; I = B.setinfo; sets = getattr(B, "sets", None)
            if not I or sets is None or not hasattr(sets, "check_cam"): return []
            bad = {}
            for f in range(1, B.n + 1, 6):
                S().frame_set(f); loc = tuple(self.ob.matrix_world.to_translation())
                try: free = sets.check_cam(I, loc)
                except Exception: return []
                if not free: bad.setdefault(B.shot_at(f), []).append(f)
            for sh, fs in bad.items():
                msg = "CAMQC block %s shot %s: camera inside set geometry at local frames %s" % (B.name, sh, fs[:8])
                print("[ms36]", msg); B.notes.append(msg)
            return bad

        def occlusion_qc(self, every=6, ignore=("grass", "sprite", "plant", "flower", "rain", "fog")):
            """ray camera -> each character's head (if in front of the camera): report what blocks it (per shot).
            Volume boxes are hidden while testing. Warnings only (a foreground silhouette can be intended)."""
            B = self.B; sc = S(); out = {}
            vols = [o for o in sc.objects if o.type == "MESH" and o.data.materials and all(
                m and m.node_tree and not m.node_tree.nodes.get("Material Output").inputs["Surface"].is_linked
                for m in o.data.materials if m and m.use_nodes)]
            for o in vols: o.hide_viewport = True
            chars = [(nm, c) for nm, c in B.chars.items() if hasattr(c, "arm")]
            try:
                for f in range(1, B.n + 1, every):
                    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
                    cm = self.ob.matrix_world; co = cm.to_translation(); fwd = (cm.to_quaternion() @ V((0, 0, -1)))
                    for nm, ch in chars:
                        if ch.arm.hide_render: continue
                        hd = ch.arm.matrix_world @ ch.arm.pose.bones["head"].matrix @ V((0, ch.arm.data.bones["head"].length * 0.5, 0))
                        d = hd - co; dist = d.length
                        if dist < 0.05 or d.normalized().dot(fwd) < 0.6: continue
                        hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, co, d.normalized(), distance=dist - 0.35)
                        if hit and ob is not None and not any(k in ob.name.lower() for k in ignore) and ob not in char_objects(ch):
                            out.setdefault((B.shot_at(f), nm), []).append((f, ob.name))
            finally:
                for o in vols: o.hide_viewport = False
            for (sh, nm), v in out.items():
                msg = "OCCLUSION block %s shot %s: %s's head blocked by %s at local frames %s" % (
                    B.name, sh, nm, sorted({x[1] for x in v})[:3], [x[0] for x in v][:6])
                print("[ms36]", msg); B.notes.append(msg)
            return out

    # -------------------------------------------------------------- weather (daytime: light presets + rain + river)
    RAIN_DEFAULT = {"sunny": 0.0, "overcast": 0.0, "drizzle": 0.35, "storm": 1.0, "golden": 0.0, "post_storm": 0.0}

    class Weather:
        """per-shot weather keys -> the set's vfx36.Daylight (+ river looks + wetness) and a camera-bound vfx36.Rain."""
        def __init__(self, B):
            self.B = B; self.rain = None; self._rain_keys = {}; self._wind = {}

        def set(self, shot, preset=None, to=None, rain=None, wind=None, lightning=(), wet=None, river=None, t0=None, t1=None):
            """preset: sunny|overcast|drizzle|storm|golden|post_storm held over the shot (or t0..t1 s), `to` = transition target
            reached at the end. rain 0..1 (default from the preset: drizzle 0.35, storm 1.0), wind 0..1, lightning = [seconds],
            wet 0..1 override, river = dict(speed=, fast=, flood=, foam=, waves=) override for every set river."""
            B = self.B; I = B.setinfo; l0, l1 = B.range(shot)
            a = l0 if t0 is None else B.f(shot, t0); b = l1 if t1 is None else B.f(shot, t1)
            if preset and I and I.get("daylight"):
                B.sets.weather_preset(I, a, preset); B.sets.weather_preset(I, b, to or preset)
            if wet is not None and I and I.get("daylight"): I["daylight"].wet(a, wet); I["daylight"].wet(b, wet)
            if river and I:
                for nm, rv in I["rivers"].items():
                    if nm.startswith("puddle"): continue
                    for f in (a, b):
                        if "speed" in river: rv.speed(f, river["speed"])
                        rv.look(f, fast=river.get("fast"), flood=river.get("flood"), foam=river.get("foam"))
                        if "waves" in river: rv.waves(f, river["waves"])
            rr = rain if rain is not None else (RAIN_DEFAULT.get(to or preset, None) if preset else None)
            if rr is not None:
                r0 = rain if rain is not None else RAIN_DEFAULT.get(preset, 0.0)
                self._rain_keys[a] = r0; self._rain_keys[b] = rr
            if wind is not None:
                self._wind[a] = wind; self._wind[b] = wind
            if lightning and I and I.get("daylight"):
                I["daylight"].lightning([B.f(shot, t) for t in lightning])

        def finish(self, cam):
            B = self.B
            if any(v > 0 for v in self._rain_keys.values()):
                self.rain = FX.Rain(cam.ob)
                for (lo, hi) in ((B.setinfo or {}).get("rain_exclude") or []): self.rain.exclude_box(lo, hi)
                for f, v in self._rain_keys.items(): self.rain.key(f, v)
                for f, v in self._wind.items(): self.rain.wind(f, v)
                self.rain.finish(B.n)

    # -------------------------------------------------------------- block context
    class Block:
        def __init__(self, reg, spp=None):
            self.reg = reg; self.shots = reg["shots"]; self.name = reg["name"]
            self.start = SHOT[self.shots[0]]["start"]; self.end = SHOT[self.shots[-1]]["end"]
            self.n = self.end - self.start + 1
            self.perfs = []; self.chars = {}; self.cam = None; self.wx = None; self.baked = False
            self.custom_camera = False; self.setinfo = None; self.sets = None
            self.notes = []; self.fx = FX

        # ---- time
        def range(self, shot):
            s = SHOT[sid(shot)]; assert s["id"] in self.shots, "shot %s is not in block %s" % (s["id"], self.name)
            return s["start"] - self.start + 1, s["end"] - self.start + 1

        def f(self, shot, t):
            """local frame at t seconds into the shot (clamped to the shot)"""
            a, b = self.range(shot); return max(a, min(b, a + int(round(t * FPS))))

        def lf(self, g): return g - self.start + 1
        def gf(self, f): return f + self.start - 1

        def shot_at(self, f):
            g = self.gf(f)
            for s in self.shots:
                if SHOT[s]["start"] <= g <= SHOT[s]["end"]: return s

        # ---- world
        def set(self, name, **kw):
            """build a location from ms36/sets36.py (meadow_hut, riverbank, waterfall) -> SetInfo (stored in B.setinfo)"""
            sets = importlib.import_module("sets36")
            fn = getattr(sets, name)
            self.setinfo = fn(**kw); self.sets = sets
            for w in (self.setinfo or {}).get("qc", []): print("[ms36] set QC:", w)
            return self.setinfo

        def mark(self, name):
            I = self.setinfo; p = I["marks"][name]; return (p[0], p[1]), I.get("facing", {}).get(name, 0.0)

        def setcam(self, shot, name, **over):
            c = dict(self.setinfo["cams"][name]); c.update(over)
            self.cam.static(shot, c["loc"], c["look"], c.get("lens", 30), c.get("roll", 0.0))

        def cast(self, kind, pos, yaw=0.0, name=None, var="B", **kw):
            """-> (character, perf). 'ender' / 'puff' come from ms36/quad.cast36 (cast agent); others = rig.Char + anim.Perf"""
            name = name or kind
            if kind in ("ender", "puff"):
                q = _cast36()
                if q is not None and hasattr(q, "cast36"): return q.cast36(self, kind, pos, yaw, name=name, **kw)
                print("[ms36] PLACEHOLDER cast for '%s'" % kind); kind = "steve" if kind == "ender" else "kai"
            ch = Char(kind, pos, yaw, name=name, style="v53", skinvar=var)
            p = Perf(ch, self.n, pos, yaw, seed=len(self.perfs) * 13 + 5)
            self.perfs.append(p); self.chars[name] = ch
            return ch, p

        def bake(self):
            if self.baked: return
            for p in self.perfs: p.bake()
            self.baked = True

        def camera(self):
            if self.cam is None: self.cam = Cam(self)
            return self.cam

        def weather(self, shot, **kw):
            if self.wx is None: self.wx = Weather(self)
            self.wx.set(shot, **kw)

        def grade(self, *a, **kw):
            print("[ms36] B.grade() ignored: MS36 is a daytime cartoon without colour grade (use B.weather)")

        def visible(self, obs, f_on, f_off=None):
            """show objects from local frame f_on (until f_off, exclusive); CONSTANT keys"""
            for o in obs:
                o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
                if f_on > 1: o.hide_render = True; o.keyframe_insert("hide_render", frame=f_on - 1)
                o.hide_render = False; o.keyframe_insert("hide_render", frame=f_on)
                if f_off: o.hide_render = True; o.keyframe_insert("hide_render", frame=f_off)
                for fc in fcurves(o):
                    if fc.data_path == "hide_render":
                        for k in fc.keyframe_points: k.interpolation = "CONSTANT"

        def finish(self):
            self.bake()
            if not self.custom_camera:
                self.cam.finish()
                if self.wx: self.wx.finish(self.cam)
            if self.setinfo is not None: self.sets.finish_fx(self.setinfo, self.n)

    def char_objects(ch):
        """every object belonging to a Char (armature, skinned mesh, face planes, bone-parented props)"""
        return list({o for o in bpy.data.objects if o == ch.arm or o.parent == ch.arm or
                     (o.type == "MESH" and any(m.type == "ARMATURE" and m.object == ch.arm for m in o.modifiers))})

    # -------------------------------------------------------------- render setup
    MODES = {"preview": dict(w=640, h=360, spp=4, mb=0.3), "final": dict(w=1920, h=1080, spp=64, mb=0.3),
             "check": dict(w=960, h=540, spp=8, mb=0.3)}

    def setup_block_render(B, mode="preview", w=None, h=None, spp=None):
        m = dict(MODES[mode])
        if w: m["w"] = w
        if h: m["h"] = h
        if spp: m["spp"] = spp
        if B.reg["kind"] == "hook":
            B.reg["setup"](m["w"], m["h"], m["spp"]); return m
        setup_render(m["w"], m["h"], m["spp"], 1, B.n, motion_blur=m["mb"], persistent=False)
        s = S()
        try: s.render.motion_blur_position = "START"
        except Exception: pass
        s.cycles.volume_step_rate = 4.0 if m["w"] < 1000 else 2.0
        s.cycles.volume_max_steps = 128
        s.render.fps = FPS
        s.render.use_compositing = False                 # no grade / filters (STYLE53 daytime look)
        return m

    def build_block(reg):
        """fresh scene -> run the act's build function -> finish. Returns the Block."""
        reset(); FX._MATS.clear(); FX._MESH.clear()
        B = Block(reg)
        if reg["kind"] == "hook":
            reg["build"](B); B.custom_camera = True; return B
        B.camera(); reg["build"](B); B.finish()
        return B
