"""MS35 "We Went Looking for HEROBRINE" - production framework: shot API shared by every act.

Concepts (see README.md):
  * timeline.json (mktimeline.py) = global 0-based frame range of every storyboard shot (12,516 frames, 24 fps).
  * An act file act_<SEQ>.py registers BLOCKS. A block = one Blender scene that covers one or more consecutive shots
    (continuous action / one set). Inside a block, Blender frames are LOCAL: 1 .. n (n = sum of its shots' frames);
    local frame 1 = global frame block.start. render.py names the PNGs by GLOBAL frame (g00000.png).
  * A block build function receives a Block `B`:
        B.set("forest_night", **kw)          -> sets35.forest_night(B, **kw) if ms35/sets35.py has it, else a placeholder set
        ch, p = B.cast("steve", (x, y), yaw)  -> rig.Char (v5.3 skin) + anim.Perf with n = B.n (author with p.walk/expr/look...)
        B.bake()                              -> bakes every Perf (call before camera moves that follow a character)
        B.cam.<move>(shot, ...)               -> static / move (dolly, crane) / push / orbit / follow / handheld / shake
        B.weather(shot, rain=0.6, fog=0.05, lightning=[1.2], wind=0.3)
        B.grade("night")                      -> horror grade in Blender's compositor (cold teal, sat 0.65, bloom, vignette)
        B.f(shot, t_sec) / B.lf(global)        -> local frame helpers;  B.range(shot) -> (l0, l1) local, inclusive
    B.finish() is called by the framework (keys the camera, closes weather keys, sets frame range).
  * Captions are NOT rendered in 3D: the storyboard "Caption:" field (+ act overrides) is put on top by assemble.py.
Kid-safe horror rules of the storyboard apply to everything built with this API.
"""
import os, sys, json, math, random, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
ENGINE = os.environ.get("MS35_ENGINE", os.path.join(SCR, "v52"))
for p in (HERE, ENGINE):
    if p not in sys.path: sys.path.insert(0, p)
os.environ.setdefault("HOOK_COLDSAT", "0.65")          # MS35 default cold-grade saturation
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
    """import every act_*.py in ms35/ (they register blocks); returns the registry sorted by start frame"""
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
    from anim import Perf, keyc
    import world as W
    W.STYLE53 = True
    from h35 import fog as _fog_box, plight, spot, night_sky, moonlight, moon_disc, god_rays, spruce

    # -------------------------------------------------------------- cast
    CORE_CAST = ("steve", "herobrine", "rocky", "kai", "grandpa")
    EXTRA_CAST = ("wick", "lanternman", "brick", "fuse", "mo")          # v52/mkskin_ms35.py (installed into rig)
    ALIAS = {"lantern_man": "lanternman", "lantern": "lanternman"}
    PLACEHOLDER = {"brick": "rocky", "fuse": "kai", "mo": "kai", "wick": "grandpa", "lanternman": "grandpa"}
    _extra_loaded = [False]

    def _load_extra():
        """v52/mkskin_ms35.py (another agent) may add SPEC entries + skin atlases for the extra cast"""
        if _extra_loaded[0]: return
        _extra_loaded[0] = True
        try:
            mk = importlib.import_module("mkskin_ms35")
        except Exception as ex:
            print("[ms35] mkskin_ms35 not available (%s) -> placeholders for %s" % (type(ex).__name__, ", ".join(EXTRA_CAST)))
            return
        if hasattr(mk, "install"):
            try: mk.install(rig)                  # idempotent (rig.py also calls it on import)
            except Exception as ex: print("[ms35] mkskin_ms35.install failed:", ex)

    def _skin_ok(kind, var):
        d = os.path.join(ENGINE, "assets", "skin53")
        return kind in rig.SPEC and os.path.exists(os.path.join(d, f"{kind}_atlas.png"))

    def herobrine_eyes(ch, strength=16.0, light=0.35):
        """emissive white eyes (eye-mask texture on every face sheet) + a tiny cold eye light parented to the head.
        returns (multiply nodes [key inputs[1] to open/flare the eyes], light data)"""
        mfile = os.path.join(ENGINE, "assets", "skin53", f"herobrine_{ch.skinvar}_eyemask.png")
        nodes = []
        for o in list(ch.exprs.values()):
            m = o.data.materials[0]; nt = m.node_tree; n = nt.nodes; l = nt.links
            if "eyemul" in n: nodes.append(n["eyemul"]); continue
            b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.name = "eyemask"
            t.image = bpy.data.images.load(mfile, check_existing=True); t.interpolation = "Closest"; t.extension = "CLIP"
            try: t.image.colorspace_settings.name = "Non-Color"
            except Exception: pass
            mu = n.new("ShaderNodeMath"); mu.name = "eyemul"; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength
            l.new(t.outputs["Color"], mu.inputs[0]); l.new(mu.outputs[0], b.inputs["Emission Strength"])
            b.inputs["Emission Color"].default_value = (0.92, 0.96, 1.0, 1)
            nodes.append(mu)
        L = bpy.data.lights.new(ch.name + "_eyeglow", "POINT"); L.energy = light; L.color = (0.85, 0.92, 1.0); L.shadow_soft_size = 0.05
        lo = link(bpy.data.objects.new(ch.name + "_eyeglow", L))
        bone_parent(lo, ch, "head", (0, -14.0 * ch.px, 29 * ch.px))
        return nodes, L

    def bone_parent(ob, ch, bone, loc=(0, 0, 0)):
        """parent an object to a bone so that `loc` is in the character's REST space (px coordinates * ch.px)"""
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        bl = ch.arm.data.bones[bone]
        ob.matrix_parent_inverse = (ch.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        ob.location = loc

    def _wick_placeholder(name, pos):
        d = W.Decor(); m = FLAT(name + "_ph", (255, 150, 40)); d.box((0, 0, 0.25), (0.35, 0.35, 0.35), m)
        ob = d.build(name); ob.location = (pos[0], pos[1], 0)
        L = bpy.data.lights.new(name + "_glow", "POINT"); L.energy = 30; L.color = c8((255, 150, 50)); L.shadow_soft_size = 0.2
        lo = link(bpy.data.objects.new(name + "_glow", L)); lo.parent = ob; lo.location = (0, 0, 0.3)
        return ob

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
            if os.environ.get("MS35_OCCQC", "1") == "1": self.occlusion_qc()

        def qc(self):
            """camera-inside-geometry check against the set's voxels/solids (sets35.check_cam), every 6th frame"""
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
                print("[ms35]", msg); B.notes.append(msg)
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
                print("[ms35]", msg); B.notes.append(msg)
            return out

    # -------------------------------------------------------------- weather
    class Weather:
        """fog density, rain, wind, lightning - keyed per shot. Volumetric fog box follows the set size given to B.fog_box()."""
        def __init__(self, B):
            self.B = B; self.fog_ob = None; self.fog_node = None; self.fog_keys = {}; self.rain_ob = None
            self.rain_keys = {}; self.flashes = []; self.wind = {}

        def ensure_fog(self, center=(0, 10, 6), size=(90, 90, 14), rgb=(150, 165, 190), aniso=0.5):
            if self.fog_ob: return
            self.fog_ob = _fog_box(center, size, 0.0, rgb, aniso, "ms35_fog")
            self.fog_node = self.fog_ob.data.materials[0].node_tree.nodes["Principled Volume"]

        def ensure_rain(self):
            if self.rain_ob: return
            # streak field around the camera: 900 thin pale quads in a 16x16x10 m box, falling (CONSTANT keys, wraps)
            r = random.Random(11); me = bpy.data.meshes.new("ms35_rain"); vs, fs = [], []
            for i in range(900):
                x, y, z = r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(0, 10); ln = r.uniform(0.35, 0.6); w = 0.006
                if math.hypot(x, y) < 1.6: continue               # no giant streaks right in front of the lens
                k = len(vs); vs += [(x - w, y, z), (x + w, y, z), (x + w, y + 0.012, z + ln), (x - w, y + 0.012, z + ln)]
                fs.append((k, k + 1, k + 2, k + 3))
                k = len(vs); vs += [(x, y - w, z), (x, y + w, z), (x + 0.012, y + w, z + ln), (x + 0.012, y - w, z + ln)]
                fs.append((k, k + 1, k + 2, k + 3))
            me.from_pydata(vs, [], fs)
            m = bpy.data.materials.new("ms35_rain"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*c8((190, 205, 225)), 1); b.inputs["Roughness"].default_value = 0.2
            b.inputs["Alpha"].default_value = 0.0; b.inputs["Emission Color"].default_value = (*c8((170, 190, 220)), 1)
            b.inputs["Emission Strength"].default_value = 0.15
            try: m.surface_render_method = "BLENDED"
            except Exception: pass
            me.materials.append(m)
            self.rain_ob = link(bpy.data.objects.new("ms35_rain", me)); self.rain_ob.visible_shadow = False
            self.rain_alpha = b.inputs["Alpha"]

        def set(self, shot, rain=None, fog=None, lightning=(), wind=None, fog_to=None):
            l0, l1 = self.B.range(shot)
            if fog is not None:
                self.ensure_fog(); self.fog_keys[l0] = fog; self.fog_keys[l1] = fog if fog_to is None else fog_to
            if rain is not None:
                if rain > 0 or self.rain_ob: self.ensure_rain()
                self.rain_keys[l0] = rain; self.rain_keys[l1] = rain
            for t in lightning: self.flashes.append(self.B.f(shot, t))
            if wind is not None:
                for f in range(l0, l1 + 1): self.wind[f] = wind

        def finish(self, cam):
            B = self.B
            if self.fog_ob:
                for f, v in sorted(self.fog_keys.items()):
                    self.fog_node.inputs["Density"].default_value = v
                    self.fog_node.inputs["Density"].keyframe_insert("default_value", frame=f)
            if self.rain_ob:
                for f, v in sorted(self.rain_keys.items()):
                    self.rain_alpha.default_value = 0.55 * max(0.0, min(1.0, v))
                    self.rain_alpha.keyframe_insert("default_value", frame=f)
                for f in range(1, B.n + 1):                      # follow the camera, fall 9 m/s, wrap every 10 m
                    S().frame_set(f); c = cam.ob.matrix_world.to_translation()
                    w = self.wind.get(f, 0.0)
                    self.rain_ob.location = (c.x, c.y, c.z - 5 - ((f * 9.0 / FPS) % 10.0))
                    self.rain_ob.rotation_euler = (R(-12 * w), 0, 0)
                    self.rain_ob.keyframe_insert("location", frame=f); self.rain_ob.keyframe_insert("rotation_euler", frame=f)
                for fc in fcurves(self.rain_ob):
                    for k in fc.keyframe_points: k.interpolation = "CONSTANT"
            if self.flashes:
                L = bpy.data.lights.new("ms35_lightning", "SUN"); L.color = c8((200, 210, 255)); L.angle = R(4)
                lo = link(bpy.data.objects.new("ms35_lightning", L)); lo.rotation_euler = (R(35), 0, R(150))
                keys = {1: 0.0}
                for f0 in self.flashes:                          # double flicker: 2 f bright, 2 f off, 3 f bright, decay
                    for k, v in ((-1, 0.0), (0, 9.0), (1, 6.0), (2, 0.4), (3, 0.0), (4, 7.0), (6, 3.0), (9, 0.6), (13, 0.0)):
                        keys[f0 + k] = max(keys.get(f0 + k, 0.0), v)
                for f, v in sorted(keys.items()):
                    if 1 <= f <= B.n: L.energy = v; L.keyframe_insert("energy", frame=f)
                for fc in fcurves(L):
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"

    # -------------------------------------------------------------- horror grade (Blender compositor)
    GRADES = {
        "night": dict(sat=float(os.environ.get("HOOK_COLDSAT", "0.65")), tint=(0.70, 0.92, 1.14), gamma=1.15, contrast=0.12, vig=0.78, bloom=0.5),
        "storm": dict(sat=0.55, tint=(0.66, 0.88, 1.15), gamma=1.18, contrast=0.16, vig=0.74, bloom=0.6),
        "cave":  dict(sat=0.75, tint=(0.80, 0.92, 1.05), gamma=1.12, contrast=0.12, vig=0.70, bloom=0.7),
        "dawn":  dict(sat=0.6, tint=(0.82, 0.92, 1.05), gamma=1.08, contrast=0.08, vig=0.82, bloom=0.4),
    }

    def setup_grade(preset="night", **over):
        """cold horror grade (= the approved hook stills): bloom -> desaturate + teal multiply (warm/amber pixels keep
        their colour) -> gamma crush -> contrast -> vignette. Blender 4.2 and 5.x node APIs."""
        g = dict(GRADES[preset]); g.update(over)
        s = S(); s.render.use_compositing = True
        v5 = hasattr(s, "compositing_node_group")
        if v5:
            ng = bpy.data.node_groups.new("ms35_grade", "CompositorNodeTree"); s.compositing_node_group = ng
            ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out_in = ng.nodes.new("NodeGroupOutput").inputs[0]
        else:
            s.use_nodes = True; ng = s.node_tree; ng.nodes.clear()
            out_in = ng.nodes.new("CompositorNodeComposite").inputs["Image"]
        n = ng.nodes; l = ng.links; rl = n.new("CompositorNodeRLayers")
        MATH = "ShaderNodeMath" if v5 else "CompositorNodeMath"

        def inp(node, names):
            for nm in names:
                if nm in node.inputs: return node.inputs[nm]
            return node.inputs[0]

        def setv(node, names, val):
            try: inp(node, names).default_value = val
            except Exception as ex: print("grade:", node.bl_idname, names, ex)

        def mix(blend, fac, a, b):
            if v5:
                m = n.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend; ia, ib, o = m.inputs[6], m.inputs[7], m.outputs[2]
            else:
                m = n.new("CompositorNodeMixRGB"); m.blend_type = blend; ia, ib, o = m.inputs[1], m.inputs[2], m.outputs[0]
            if isinstance(fac, float): m.inputs[0].default_value = fac
            else: l.new(fac, m.inputs[0])
            (l.new(a, ia) if not isinstance(a, tuple) else setattr(ia, "default_value", a))
            (l.new(b, ib) if not isinstance(b, tuple) else setattr(ib, "default_value", b))
            return o

        gl = n.new("CompositorNodeGlare")
        if v5:
            setv(gl, ["Type"], "Bloom"); setv(gl, ["Quality"], "High"); setv(gl, ["Threshold"], 1.0)
            setv(gl, ["Strength"], g["bloom"]); setv(gl, ["Size"], 0.6)
        else:
            gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 1.0; gl.size = 7; gl.mix = -0.5
        l.new(rl.outputs["Image"], inp(gl, ["Image"])); img = gl.outputs[0]
        sep = n.new("CompositorNodeSeparateColor"); l.new(img, inp(sep, ["Image"]))
        sub = n.new(MATH); sub.operation = "SUBTRACT"; l.new(sep.outputs[0], sub.inputs[0]); l.new(sep.outputs[2], sub.inputs[1])
        add = n.new(MATH); add.operation = "ADD"; l.new(sep.outputs[0], add.inputs[0]); add.inputs[1].default_value = 0.03
        div = n.new(MATH); div.operation = "DIVIDE"; l.new(sub.outputs[0], div.inputs[0]); l.new(add.outputs[0], div.inputs[1])
        mr = n.new(MATH); mr.operation = "MULTIPLY_ADD"; mr.use_clamp = True
        l.new(div.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 1.6; mr.inputs[2].default_value = -0.4
        hs = n.new("CompositorNodeHueSat"); l.new(img, inp(hs, ["Image"])); setv(hs, ["Saturation"], g["sat"])
        cold = mix("MULTIPLY", 1.0, hs.outputs[0], (*g["tint"], 1))
        hs2 = n.new("CompositorNodeHueSat"); l.new(img, inp(hs2, ["Image"])); setv(hs2, ["Saturation"], 0.9)
        graded = mix("MIX", mr.outputs[0], cold, hs2.outputs[0])
        gm = n.new("ShaderNodeGamma" if v5 else "CompositorNodeGamma"); l.new(graded, inp(gm, ["Image", "Color"])); setv(gm, ["Gamma"], g["gamma"])
        bc = n.new("CompositorNodeBrightContrast"); l.new(gm.outputs[0], inp(bc, ["Image"]))
        setv(bc, ["Contrast"], g["contrast"] if v5 else g["contrast"] * 100); setv(bc, ["Bright", "Brightness"], 0.0)
        em = n.new("CompositorNodeEllipseMask")
        if v5: setv(em, ["Size"], (1.2, 1.05))
        else: em.width = 1.2; em.height = 1.05
        bl = n.new("CompositorNodeBlur"); bw = int(0.13 * s.render.resolution_x * s.render.resolution_percentage / 100)
        if v5:
            setv(bl, ["Size"], (bw, bw))
            try: inp(bl, ["Type"]).default_value = "Gaussian"
            except Exception: pass
        else:
            bl.size_x = bw; bl.size_y = bw; bl.filter_type = "GAUSS"; bl.use_relative = False
        l.new(em.outputs[0], inp(bl, ["Image", "Mask"]))
        vm = n.new(MATH); vm.operation = "MULTIPLY_ADD"; l.new(bl.outputs[0], vm.inputs[0])
        vm.inputs[1].default_value = g["vig"]; vm.inputs[2].default_value = 1 - g["vig"]
        l.new(mix("MULTIPLY", 1.0, bc.outputs[0], vm.outputs[0]), out_in)
        return ng

    # -------------------------------------------------------------- default night lighting + placeholder set
    def night_base(moon=2.6, ambient=200, sky=((3, 5, 10), (12, 16, 24)), stars=False):
        night_sky(zen=sky[0], hor=sky[1], light=0.2, stars=stars)
        moonlight((38, 0, 160), moon, (140, 165, 225), 1.5)
        plight((0.5, 6.0, 6.0), ambient, (120, 140, 200), 4.0, "coldamb")
        plight((3.0, -3.0, 6.0), ambient * 0.8, (120, 140, 200), 4.0, "coldamb2")

    def placeholder_set(B, name="placeholder", size=40, trees=40, seed=3):
        """STYLE53 grass field + spruces (used when sets35.<name> does not exist yet)"""
        print("[ms35] PLACEHOLDER set for '%s' (ms35/sets35.py has no such function yet)" % name)
        vx = W.Vox(); r = random.Random(seed); W.ground(vx, -size, size, -size, size)
        for _ in range(trees):
            x, y = r.randint(-size + 4, size - 4), r.randint(-size + 4, size - 4)
            if abs(x) < 6 and abs(y) < 12: continue
            spruce(vx, x, y, r.randint(9, 15), 0, seed=r.randint(0, 999))
        vx.build("placeholder_world"); night_base()
        return vx

    # -------------------------------------------------------------- block context
    class Block:
        def __init__(self, reg, spp=None):
            self.reg = reg; self.shots = reg["shots"]; self.name = reg["name"]
            self.start = SHOT[self.shots[0]]["start"]; self.end = SHOT[self.shots[-1]]["end"]
            self.n = self.end - self.start + 1
            self.perfs = []; self.chars = {}; self.cam = None; self.wx = None; self.graded = False; self.baked = False
            self.custom_camera = False; self.setinfo = None
            self.notes = []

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
            """build a location from ms35/sets35.py (village, dark_forest, fog_forest, mine_entrance, mine_tunnels,
            amber_cavern, wick_hut, steve_interior, forest_edge_end ...) -> SetInfo dict (marks, paths, cams, lights,
            props, solids, ...). Stored in B.setinfo. Missing function -> placeholder field + night lights."""
            try:
                sets = importlib.import_module("sets35")
            except ImportError as ex:
                print("[ms35] sets35 import failed:", ex); sets = None
            fn = getattr(sets, name, None) if sets else None
            if fn is None: self.setinfo = None; return placeholder_set(self, name)
            self.setinfo = fn(**kw); self.sets = sets
            for w in (self.setinfo or {}).get("qc", []): print("[ms35] set QC:", w)
            return self.setinfo

        def mark(self, name):
            """character spot from the set: (x, y) and suggested yaw"""
            I = self.setinfo; p = I["marks"][name]; return (p[0], p[1]), I.get("facing", {}).get(name, 0.0)

        def setcam(self, shot, name, **over):
            """static camera from the set's checked camera list (override loc/look/lens/roll)"""
            c = dict(self.setinfo["cams"][name]); c.update(over)
            self.cam.static(shot, c["loc"], c["look"], c.get("lens", 30), c.get("roll", 0.0))

        def cast(self, kind, pos, yaw=0.0, name=None, var="B", eyes=None):
            """-> (Char, Perf). Herobrine gets glowing eyes (B.chars[name].eyes = multiply nodes) unless eyes=False."""
            kind = ALIAS.get(kind, kind); name = name or kind
            if kind in EXTRA_CAST: _load_extra()
            if kind in EXTRA_CAST and not _skin_ok(kind, var):
                print("[ms35] PLACEHOLDER cast for '%s'" % kind)
                if kind not in PLACEHOLDER:
                    ob = _wick_placeholder(name, pos); self.chars[name] = ob; return ob, None
                kind_ph = PLACEHOLDER[kind]
                ch = Char(kind_ph, pos, yaw, name=name, style="v53", skinvar=var)
            else:
                ch = Char(kind, pos, yaw, name=name, style="v53", skinvar=var)
            p = Perf(ch, self.n, pos, yaw, seed=len(self.perfs) * 13 + 5)
            if kind == "herobrine" and eyes is not False:
                ch.eye_nodes, ch.eye_light = herobrine_eyes(ch)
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

        def grade(self, preset="night", **kw):
            self.graded = (preset, kw)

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
        if B.reg["kind"] == "hook":                 # the scene module does its own render + grade setup
            B.reg["setup"](m["w"], m["h"], m["spp"]); return m
        setup_render(m["w"], m["h"], m["spp"], 1, B.n, motion_blur=m["mb"], persistent=False)
        s = S()
        try: s.render.motion_blur_position = "START"
        except Exception: pass
        s.cycles.volume_step_rate = 4.0 if m["w"] < 1000 else 1.5
        s.cycles.volume_max_steps = 256
        s.render.fps = FPS
        if B.graded and os.environ.get("MS35_NOGRADE") != "1":
            setup_grade(B.graded[0], **B.graded[1])
        return m

    def build_block(reg):
        """fresh scene -> run the act's build function -> finish. Returns the Block."""
        reset()
        B = Block(reg)
        if reg["kind"] == "hook":                 # self-contained scene module (frames already local 1..n, own camera)
            reg["build"](B); B.custom_camera = True; return B
        B.camera(); reg["build"](B); B.finish()
        return B
