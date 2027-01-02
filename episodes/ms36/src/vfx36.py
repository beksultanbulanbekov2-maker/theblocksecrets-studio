"""MS36 "The Enderman Who Was Afraid of Water" - WATER / WEATHER / PARTICLE VFX (Blender 4.2+ and 5.x, CPU Cycles).

DAYTIME cartoon look (STYLE53): weather changes the LIGHT only (no compositor grade / vignette / grain / DOF).

  Daylight(...)        sky + sun + square sun disc + block clouds (+ storm cloud deck); presets keyed over time:
                       sunny | overcast | drizzle | storm | golden | post_storm ; .lightning(frames) ; .wet(f, amount)
  Rain(cam)            camera-following rain streak fields (CONSTANT keys, wrap -> no smear); .key(f, intensity), .wind(f, w)
  RiverSurface(...)    flowing water surface (scrolling 16x16 pixel water, calm/fast/flood mix, foam mask, travelling waves)
  Waterfall(...)       curved falling sheet (scrolling) + lip/bottom foam bands;  FoamPlane(...) pool foam
  mist(...)            soft volumetric spray mist (density keyable)
  PSys / particles     seeded, continuous, non-flickering pixel-cube particles (and camera-facing stars):
                       sizzle, teleport, splash, wave_splash, shake_spray, ripples, rain_ripples, drip, dewdrop, sparkle,
                       sparkle_burst, dizzy_stars, bucket_pour, dust_burst, leaf_burst, spray_loop, foam_churn, glass_rain
  butterfly(...), Rainbow(...), Sunbeams(...)

Conventions: 1 block = 1 m, z up, 24 fps, frames are the Blender (block-local) frames. All particles are 3D cubes (read the same
from every angle -> no edge-on popping) or billboard stars with a Track-To to the camera. Every particle has keys on EVERY frame of
its life, is scaled from/to 0 (no popping), motion is simulated with a fixed seed (deterministic, no frame-to-frame noise).
`at` arguments (spawn points) accept: (x, y, z) | callable(f) -> Vector | dict(arm=armature_obj, bone="hand.R", t=0.5, off=(0,0,0),
radius=0.0, bones=[...]) -> evaluated at the spawn frame (animate/bake the character BEFORE creating the effect).
"""
import os, sys, math, random
import bpy
from mathutils import Vector as V, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(HERE)
ENGINE = os.environ.get("MS36_ENGINE", os.path.join(SCR, "v52"))
for p in (ENGINE, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import core
from core import S, R, c8, link, fcurves, FPS

BLK36 = os.path.join(HERE, "assets", "blk36") + os.sep
_MATS = {}


# ====================================================================== small helpers
def _img(path):
    nm = os.path.basename(path)
    im = bpy.data.images.get(nm)
    if im is None: im = bpy.data.images.load(path, check_existing=True)
    return im


def tex_path(name):
    p = BLK36 + name + ".png"
    return p if os.path.exists(p) else os.path.join(ENGINE, "assets", "blk4", name + ".png")


def set_interp(idb, interp="LINEAR", path=None):
    for fc in fcurves(idb):
        if path is None or fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = interp


def key_series(idb, path, index, frames, values, interp="LINEAR"):
    """fast keyframes: first via keyframe_insert (creates the fcurve, 4.x + 5.x layered actions), the rest via keyframe_points.add"""
    if not frames: return None
    def put(v):
        if index is None or index < 0: setattr(idb, path, v) if "." not in path else None
        else:
            arr = getattr(idb, path); arr[index] = v
    put(values[0])
    idb.keyframe_insert(path, index=-1 if index is None else index, frame=frames[0])
    fc = None
    owner = getattr(idb, "id_data", idb) or idb
    try: full = path if owner == idb else idb.path_from_id(path)
    except Exception: full = path
    for c in fcurves(owner):
        if c.data_path == full and (index is None or c.array_index == index): fc = c; break
    if fc is None or len(frames) == 1:
        if fc is None:
            for f, v in zip(frames[1:], values[1:]): put(v); idb.keyframe_insert(path, index=-1 if index is None else index, frame=f)
        return fc
    n0 = len(fc.keyframe_points); fc.keyframe_points.add(len(frames) - 1)
    co = []
    for f, v in zip(frames[1:], values[1:]): co += [float(f), float(v)]
    kp = fc.keyframe_points
    for i in range(len(frames) - 1):
        k = kp[n0 + i]; k.co = (co[2 * i], co[2 * i + 1]); k.handle_left = k.co; k.handle_right = k.co
    for k in kp: k.interpolation = interp
    fc.update()
    return fc


def key_vec(ob, path, frames, vecs, interp="LINEAR"):
    for i in range(3): key_series(ob, path, i, frames, [v[i] for v in vecs], interp)


def socket_keys(sock, frames, values, interp="BEZIER"):
    for f, v in zip(frames, values):
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)


def curve(pts, u):
    """piecewise linear curve [(u, v), ...] sampled at u (0..1)"""
    if u <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if u <= b: return va + (vb - va) * (u - a) / max(1e-9, b - a)
    return pts[-1][1]


def path_at(pts, u):
    """point at fraction u (0..1, by arc length) along a polyline [(x, y, z), ...] (e.g. a sets36 path) -> Vector"""
    P = [V(p) for p in pts]; L = [0.0]
    for i in range(1, len(P)): L.append(L[-1] + (P[i] - P[i - 1]).length)
    t = max(0.0, min(1.0, u)) * L[-1]
    for i in range(1, len(P)):
        if t <= L[i] or i == len(P) - 1:
            k = (t - L[i - 1]) / max(1e-9, L[i] - L[i - 1]); return P[i - 1].lerp(P[i], min(1.0, k))
    return P[-1]


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / max(1e-9, b - a))); return t * t * (3 - 2 * t)


def cam_obj(cam=None):
    if cam is not None: return getattr(cam, "ob", cam)
    return S().camera


def _evalpos(at, f, rng=None):
    """resolve a spawn point at frame f (see module doc)"""
    if callable(at): return V(at(f))
    if isinstance(at, dict):
        arm = at["arm"]; sc = S()
        if sc.frame_current != f: sc.frame_set(f)
        bones = at.get("bones") or [at.get("bone", "head")]
        b = bones[rng.randrange(len(bones))] if (rng and len(bones) > 1) else bones[0]
        pb = arm.pose.bones[b]; t = at.get("t", 0.5)
        m = arm.matrix_world @ pb.matrix
        p = m @ V((0, arm.data.bones[b].length * t, 0)) + V(at.get("off", (0, 0, 0)))
        rad = at.get("radius", 0.0)
        if rad and rng: p += V((rng.uniform(-rad, rad), rng.uniform(-rad, rad), rng.uniform(-rad, rad)))
        return p
    return V(at)


# ====================================================================== materials
def _alive(idb):
    """a cached datablock survives core.reset()/read_factory_settings? (stale RNA raises ReferenceError)"""
    try: return idb.name is not None and (idb.name in bpy.data.meshes or idb.name in bpy.data.materials)
    except ReferenceError: return False


def mat_particle(name, rgb, emit=0.0, alpha=1.0, rough=0.4, fade=True, emit_rgb=None, transmission=0.0):
    """particle material; per-object fade = Object Info Color.R (keyed on ob.color[0]): scales alpha and emission"""
    key = name
    if key in _MATS and _alive(_MATS[key]): return _MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; out = n["Material Output"]
    b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = 0.4
    except Exception: pass
    if transmission > 0:
        try: b.inputs["Transmission Weight"].default_value = transmission
        except Exception:
            try: b.inputs["Transmission"].default_value = transmission
            except Exception: pass
        b.inputs["IOR"].default_value = 1.33
    b.inputs["Emission Color"].default_value = (*c8(emit_rgb or rgb), 1)
    oi = n.new("ShaderNodeObjectInfo"); sp = n.new("ShaderNodeSeparateColor"); l.new(oi.outputs["Color"], sp.inputs[0])
    fd = sp.outputs[0] if fade else None
    em = n.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = emit
    if fd: l.new(fd, em.inputs[0])
    else: em.inputs[0].default_value = 1.0
    l.new(em.outputs[0], b.inputs["Emission Strength"])
    if alpha < 1.0 or fade:
        al = n.new("ShaderNodeMath"); al.operation = "MULTIPLY"; al.inputs[1].default_value = alpha; al.use_clamp = True
        if fd: l.new(fd, al.inputs[0])
        else: al.inputs[0].default_value = 1.0
        tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
        l.new(al.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], out.inputs["Surface"])
        try: m.surface_render_method = "BLENDED"
        except Exception:
            try: m.blend_method = "BLEND"
            except Exception: pass
    _MATS[key] = m
    return m


def mat_emit_alpha(name, rgb, strength, alpha):
    """emissive + transparent (flash / rainbow-like); returns (mat, strength_socket, alpha_socket)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    out = n["Material Output"]
    for x in list(n):
        if x.type == "BSDF_PRINCIPLED": n.remove(x)
    em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*c8(rgb), 1); em.inputs["Strength"].default_value = strength
    tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
    l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m, em.inputs["Strength"], mx.inputs[0]


# ====================================================================== shared meshes
_MESH = {}


def mesh_cube(name="px_cube", s=1.0):
    if name in _MESH and _alive(_MESH[name]): return _MESH[name]
    h = s / 2
    vs = [(-h, -h, -h), (h, -h, -h), (h, h, -h), (-h, h, -h), (-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h)]
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); _MESH[name] = me; return me


def mesh_star(name="px_star"):
    """flat 4-point pixel star in the XY plane (used as a camera-facing billboard; local +Z must face the camera)"""
    if name in _MESH and _alive(_MESH[name]): return _MESH[name]
    cells = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)]
    vs, fs = [], []
    u = 0.2
    for (cx, cy) in cells:
        i = len(vs); x0, y0 = (cx - 0.5) * u, (cy - 0.5) * u
        vs += [(x0, y0, 0), (x0 + u, y0, 0), (x0 + u, y0 + u, 0), (x0, y0 + u, 0)]; fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); _MESH[name] = me; return me


def mesh_ring(name="px_ring", r0=0.42, r1=0.5, seg=24):
    """flat annulus in XY (radius 0.5) for water ripples"""
    if name in _MESH and _alive(_MESH[name]): return _MESH[name]
    vs, fs = [], []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        vs += [(r0 * math.cos(a), r0 * math.sin(a), 0), (r1 * math.cos(a), r1 * math.sin(a), 0)]
    for k in range(seg):
        a, b = 2 * k, 2 * ((k + 1) % seg); fs.append((a, b, b + 1, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); _MESH[name] = me; return me


def mesh_drop(name="px_drop", seg=16, ring=10):
    """smooth water drop (teardrop, tip +Z), height 1, radius 0.38"""
    if name in _MESH and _alive(_MESH[name]): return _MESH[name]
    vs, fs = [(0, 0, 0.0)], []
    for j in range(1, ring):
        t = j / ring; z = t
        r = 0.38 * math.sin(math.pi * min(1.0, t * 1.55)) if t < 0.645 else 0.38 * (1 - t) / (1 - 0.645) * math.sin(math.pi * 0.9998)
        r = max(0.0, r) if t < 0.645 else 0.38 * ((1 - t) / 0.355) ** 1.3
        for k in range(seg):
            a = 2 * math.pi * k / seg; vs.append((r * math.cos(a), r * math.sin(a), z))
    top = len(vs); vs.append((0, 0, 1.0))
    for k in range(seg): fs.append((0, 1 + (k + 1) % seg, 1 + k))
    for j in range(ring - 2):
        for k in range(seg):
            a = 1 + j * seg + k; b = 1 + j * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    base = 1 + (ring - 2) * seg
    for k in range(seg): fs.append((base + k, base + (k + 1) % seg, top))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for p in me.polygons: p.use_smooth = True
    _MESH[name] = me; return me


# ====================================================================== particle engine
class PSys:
    """a group of particles sharing mesh + material. Each particle = one object (linked mesh) keyed EVERY frame of its life."""
    def __init__(self, name, mat, mesh=None, billboard=False, cam=None, shadow=False):
        self.name = name; self.mat = mat; self.mesh = mesh or mesh_cube(); self.billboard = billboard
        self.cam = cam_obj(cam); self.shadow = shadow; self.objs = []
        self.root = link(bpy.data.objects.new("PS_" + name, None))

    def _new(self):
        ob = bpy.data.objects.new("%s_%03d" % (self.name, len(self.objs)), self.mesh)
        link(ob); ob.parent = self.root
        if not ob.data.materials: ob.data.materials.append(self.mat)
        else:
            ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = self.mat
        ob.visible_shadow = self.shadow
        try: ob.visible_volume_scatter = False
        except Exception: pass
        if self.billboard and self.cam is not None:
            c = ob.constraints.new("TRACK_TO"); c.target = self.cam; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
        self.objs.append(ob); return ob

    def particle(self, f0, pts, size, scurve=((0, 0.0), (0.12, 1.0), (0.7, 0.9), (1, 0.0)), fcurve_=((0, 1.0), (1, 1.0)),
                 spin=None, loop=None, stretch=None):
        """pts = positions for frames f0 .. f0+len-1. size (m); scurve/fcurve_ = (u, value) scale/fade curves over life.
        spin = (axis Vector, deg per frame) slow tumble; loop = period (frames) -> CYCLES modifier (ambient loops);
        stretch = factor: scale along the velocity (z-aligned cubes only) for drops."""
        ob = self._new(); n = len(pts); fr = list(range(f0 - 1, f0 + n + 1))
        locs = [pts[0]] + list(pts) + [pts[-1]]
        sc, fd = [], []
        for i, f in enumerate(fr):
            u = (i - 1) / max(1, n - 1)
            s = 0.0 if i == 0 or i == len(fr) - 1 else max(0.0, curve(scurve, u)) * size
            sc.append(s); fd.append(curve(fcurve_, u))
        if stretch:
            scv = []
            for i in range(len(fr)):
                a = locs[max(0, i - 1)]; b = locs[min(len(locs) - 1, i + 1)]; sp = (b - a).length * FPS / 2
                k = 1.0 + stretch * min(2.5, sp / 4.0); scv.append((sc[i] / math.sqrt(k), sc[i] / math.sqrt(k), sc[i] * k))
        else: scv = [(s, s, s) for s in sc]
        if loop:
            fr.append(f0 - 1 + loop); locs.append(locs[-1]); scv.append((0, 0, 0)); fd.append(fd[-1])
        key_vec(ob, "location", fr, locs); key_vec(ob, "scale", fr, scv)
        ob.color = (1, 1, 1, 1); key_series(ob, "color", 0, fr, fd)
        if spin:
            ax, deg = spin; q0 = Euler((0, 0, 0)).to_quaternion(); rots = []
            for i in range(len(fr)):
                m = Matrix.Rotation(R(deg * i), 3, V(ax)).to_euler(); rots.append((m.x, m.y, m.z))
            key_vec(ob, "rotation_euler", fr, rots)
        if loop:
            for fc in fcurves(ob):
                try: fc.modifiers.new("CYCLES")
                except Exception: pass
        return ob


def sim(p0, v0, n, g=-9.8, drag=0.0, swirl=None, ground=None, bounce=0.0, rng=None, turb=0.0, upforce=0.0):
    """deterministic particle path (n frames). swirl=(center Vector, omega rad/s, radial m/s) spins around the z axis."""
    p = V(p0); v = V(v0); dt = 1.0 / FPS; out = []
    tv = V((0, 0, 0)); ph = [rng.uniform(0, 6.28) for _ in range(3)] if (rng and turb) else (0, 0, 0)
    for k in range(n):
        out.append(p.copy())
        v.z += (g + upforce) * dt
        if drag: v *= max(0.0, 1.0 - drag * dt)
        if turb:
            t = k * dt; tv = V((math.sin(t * 3.1 + ph[0]), math.sin(t * 2.7 + ph[1]), 0.3 * math.sin(t * 3.7 + ph[2]))) * turb
        step = (v + tv) * dt
        if swirl:
            c, om, rad = swirl; d = V((p.x - c.x, p.y - c.y, 0)); a = om * dt
            rot = V((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), 0))
            rl = rot.length
            if rl > 1e-6: rot = rot * ((rl + rad * dt) / rl)
            step += rot - d
        p = p + step
        if ground is not None and p.z < ground:
            p.z = ground; v.z = -v.z * bounce; v.x *= 0.4; v.y *= 0.4
    return out


def _rv(rng, spread):
    while True:
        d = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.05 < d.length <= 1: return d.normalized() * spread


# ----------------------------------------------------------------------------- colours
PURPLE = (150, 40, 255); MAGENTA = (255, 60, 205); STEAM = (240, 244, 250); WATERC = (120, 180, 255); FOAM = (240, 248, 255)


def sizzle(at, f0, dur=0.6, rate=40, strength=1.0, seed=1, steam=True, sparks=True, light=True, name="sizzle", spread=0.9,
           steam_scale=1.0):
    """purple-magenta sparks + white steam wisps rising, emitted from `at` during [f0, f0+dur*24].
    strength scales count/size/light (0.4 = tiny finger sizzle, 1 = normal, 2.5 = whole-body river sizzle).
    Returns dict(sparks=PSys, steam=PSys, light=obj, frames=(f0, f1))."""
    rng = random.Random(seed); n_fr = max(1, int(dur * FPS)); f1 = f0 + n_fr
    ps = PSys(name + "_spark", mat_particle("vfx_spark", PURPLE, emit=1.7, alpha=1.0, emit_rgb=PURPLE)) if sparks else None
    ps2 = PSys(name + "_spark2", mat_particle("vfx_spark_m", MAGENTA, emit=1.5, alpha=1.0, emit_rgb=MAGENTA)) if sparks else None
    st = PSys(name + "_steam", mat_particle("vfx_steam", STEAM, emit=0.35, alpha=0.62, rough=0.9)) if steam else None
    acc_s = acc_t = 0.0
    for f in range(f0, f1):
        acc_s += rate * strength / FPS; acc_t += rate * 0.35 * min(1.6, strength) * steam_scale / FPS
        while sparks and acc_s >= 1:
            acc_s -= 1; p = _evalpos(at, f, rng)
            v = V((rng.uniform(-1, 1) * spread, rng.uniform(-1, 1) * spread, rng.uniform(0.8, 2.0))) * (0.9 + 0.3 * strength)
            life = rng.randint(7, 14); pts = sim(p, v, life, g=-3.0, drag=1.5, rng=rng, turb=0.25)
            (ps if rng.random() < 0.6 else ps2).particle(f, pts, rng.uniform(0.035, 0.06) * (0.8 + 0.2 * strength),
                                                        ((0, 0.6), (0.1, 1.0), (0.6, 0.8), (1, 0.0)), ((0, 1), (0.7, 1), (1, 0.4)),
                                                        spin=(V((rng.random(), rng.random(), 1)).normalized(), rng.uniform(4, 12)))
        while steam and acc_t >= 1:
            acc_t -= 1; p = _evalpos(at, f, rng) + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0))
            v = V((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0.45, 0.9)))
            life = rng.randint(18, 32); pts = sim(p, v, life, g=0.0, drag=0.6, rng=rng, turb=0.18, upforce=0.3)
            s0 = rng.uniform(0.07, 0.11) * (0.8 + 0.3 * min(2.0, strength))
            st.particle(f, pts, s0, ((0, 0.4), (0.25, 1.0), (1, 1.8)), ((0, 0.0), (0.18, 1.0), (0.6, 0.7), (1, 0.0)),
                        spin=(V((rng.random(), rng.random(), 1)).normalized(), rng.uniform(1.5, 4)))
    L = None
    if light and sparks:
        ld = bpy.data.lights.new(name + "_L", "POINT"); ld.color = c8((200, 90, 255)); ld.shadow_soft_size = 0.15
        L = link(bpy.data.objects.new(name + "_L", ld))
        E = 6.0 * strength; fr = list(range(f0 - 1, f1 + 5))
        vals = []
        for f in fr:
            u = (f - f0) / max(1, n_fr)
            e = 0 if f < f0 else (E * (0.75 + 0.25 * math.sin(f * 1.7)) if f < f1 else E * max(0.0, 1 - (f - f1) / 5))
            vals.append(e)
        key_series(ld, "energy", None, fr, vals)
        locs = [_evalpos(at, max(f0, min(f1, f)), rng) + V((0, 0, 0.1)) for f in fr]
        key_vec(L, "location", fr, locs)
    return dict(sparks=ps, steam=st, light=L, frames=(f0, f1))


def steam_wisp(at, f0, dur=1.0, rate=6, seed=2, name="wisp", scale=1.0):
    """soft steam only (after-sizzle wisps, drying off)"""
    return sizzle(at, f0, dur, rate=rate / 0.35, strength=0.8, seed=seed, steam=True, sparks=False, light=False, name=name,
                  steam_scale=scale)


def teleport(A=None, B=None, f_out=None, f_in=None, height=2.9, n=44, seed=7, flash=True, name="tp", scale=1.0):
    """purple particle swirl OUT at A (frame f_out) and IN at B (arrives at frame f_in), 2-frame flash at each.
    A/B = floor point under the character ((x, y, z) or callable(f)). Either side may be None. Returns dict of parts."""
    rng = random.Random(seed); out = {}
    ps = PSys(name + "_p", mat_particle("vfx_tp", PURPLE, emit=1.8, emit_rgb=PURPLE))
    ps2 = PSys(name + "_p2", mat_particle("vfx_tp2", (205, 120, 255), emit=1.6, emit_rgb=(200, 110, 255)))
    H = height * scale
    if A is not None and f_out is not None:
        a = _evalpos(A, f_out, rng)
        for i in range(int(n * scale)):
            ang = rng.uniform(0, 6.28); r0 = rng.uniform(0.2, 0.45) * scale; z = a.z + rng.uniform(0.05, H)
            p = V((a.x + r0 * math.cos(ang), a.y + r0 * math.sin(ang), z))
            fb = f_out + rng.randint(-2, 2); life = rng.randint(14, 24)
            pts = sim(p, V((0, 0, rng.uniform(0.2, 1.2))), life, g=0.0, drag=0.8, swirl=(V((a.x, a.y, 0)), rng.choice((-1, 1)) * rng.uniform(5, 9), rng.uniform(0.8, 1.8)))
            (ps if i % 3 else ps2).particle(fb, pts, rng.uniform(0.05, 0.09) * scale, ((0, 0.3), (0.1, 1), (0.6, 0.8), (1, 0)), ((0, 1), (1, 0.5)))
        if flash: out["flash_out"] = _flash(a, f_out, H, name + "_fo", scale)
    if B is not None and f_in is not None:
        b = _evalpos(B, f_in, rng)
        for i in range(int(n * scale)):
            ang = rng.uniform(0, 6.28); r0 = rng.uniform(0.9, 1.6) * scale; z = b.z + rng.uniform(0.05, H)
            span = 8 if f_out is None else max(4, min(10, f_in - f_out + 3))      # converge only after he vanished at A
            life = max(3, span + rng.randint(-1, 1)); fb = f_in - life + 1
            c = V((b.x, b.y, 0)); pts = []
            om = rng.choice((-1, 1)) * rng.uniform(3, 6)
            for k in range(life):
                u = k / max(1, life - 1); uu = u * u
                rr = r0 * (1 - uu) + 0.25 * scale * uu; aa = ang + om * k / FPS
                pts.append(V((c.x + rr * math.cos(aa), c.y + rr * math.sin(aa), z + (1 - u) * 0.3)))
            (ps if i % 3 else ps2).particle(fb, pts, rng.uniform(0.05, 0.09) * scale, ((0, 0.0), (0.3, 1), (0.9, 1), (1, 0)), ((0, 0.6), (1, 1)))
        # a few lingering sparkles after arrival
        for i in range(int(14 * scale)):
            ang = rng.uniform(0, 6.28); r0 = rng.uniform(0.2, 0.5) * scale
            p = V((b.x + r0 * math.cos(ang), b.y + r0 * math.sin(ang), b.z + rng.uniform(0.1, H)))
            pts = sim(p, V((0, 0, 0.5)), rng.randint(12, 20), g=0.0, drag=1.0, swirl=(V((b.x, b.y, 0)), 4.0, 0.6))
            ps2.particle(f_in + 1 + rng.randint(0, 3), pts, 0.05 * scale, ((0, 0.5), (0.2, 1), (1, 0)), ((0, 1), (1, 0.3)))
        if flash: out["flash_in"] = _flash(b, f_in, H, name + "_fi", scale)
    out["ps"] = (ps, ps2); return out


def _flash(p, f, H, name, scale=1.0):
    """2-frame purple flash: emissive column (scaled in/out over 2 frames) + point light burst"""
    m, st, al = mat_emit_alpha(name + "_m", (165, 70, 255), 2.4, 0.55)
    # soft glow column: alpha fades toward the sides and the top/bottom (view-facing falloff via the normal . incoming)
    n_ = m.node_tree.nodes; l_ = m.node_tree.links
    lw = n_.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    iv = n_.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1.0; l_.new(lw.outputs["Facing"], iv.inputs[1])
    tc = n_.new("ShaderNodeTexCoord"); sp = n_.new("ShaderNodeSeparateXYZ"); l_.new(tc.outputs["Generated"], sp.inputs[0])
    pp = n_.new("ShaderNodeMath"); pp.operation = "PINGPONG"; l_.new(sp.outputs[2], pp.inputs[0]); pp.inputs[1].default_value = 0.5
    mr = n_.new("ShaderNodeMapRange"); l_.new(pp.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.22
    mu = n_.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l_.new(iv.outputs[0], mu.inputs[0]); l_.new(mr.outputs[0], mu.inputs[1])
    mu2 = n_.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.use_clamp = True; l_.new(mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = 0.75
    l_.new(mu2.outputs[0], al)
    ob = bpy.data.objects.new(name, mesh_cube()); link(ob); ob.data.materials.append(m) if not ob.data.materials else None
    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = m
    ob.visible_shadow = False
    try: ob.visible_diffuse = False; ob.visible_glossy = False
    except Exception: pass
    ob.location = (p.x, p.y, p.z + H / 2)
    w = 0.5 * scale
    fr = [f - 1, f, f + 1, f + 2]; sc = [(0, 0, 0), (w, w, H * 1.05), (w * 0.35, w * 0.35, H * 1.2), (0, 0, 0)]
    key_vec(ob, "scale", fr, sc, "CONSTANT")
    ld = bpy.data.lights.new(name + "_L", "POINT"); ld.color = c8((200, 110, 255)); ld.shadow_soft_size = 0.4
    L = link(bpy.data.objects.new(name + "_L", ld)); L.location = (p.x, p.y, p.z + H * 0.55)
    key_series(ld, "energy", None, [f - 1, f, f + 1, f + 2, f + 5], [0, 220 * scale, 120 * scale, 30 * scale, 0])
    return dict(obj=ob, light=L)


def splash(p, f, n=26, speed=2.2, up=3.2, size=(0.05, 0.1), seed=3, ground=None, ripple=True, name="splash", direction=None,
           color=WATERC, life=(12, 22)):
    """water splash burst (droplet cubes, ballistic, stretched along velocity) + optional ripple ring.
    direction = (x, y, z) biases the spray (wave splashes)."""
    rng = random.Random(seed); p = V(p); g0 = p.z if ground is None else ground
    ps = PSys(name, mat_particle("vfx_drop", color, emit=0.25, alpha=0.9, rough=0.08, emit_rgb=(170, 210, 255)))
    dv = V(direction) if direction else None
    for i in range(n):
        a = rng.uniform(0, 6.28); sp = rng.uniform(0.3, 1.0) * speed
        v = V((sp * math.cos(a), sp * math.sin(a), rng.uniform(0.5, 1.0) * up))
        if dv: v = v * 0.45 + dv * rng.uniform(0.6, 1.2)
        L = rng.randint(*life); pts = sim(p + V((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 0.02)), v, L, g=-9.8, ground=g0 - 0.05)
        ps.particle(f + rng.randint(0, 2), pts, rng.uniform(*size), ((0, 0.5), (0.1, 1), (0.85, 0.9), (1, 0)), ((0, 1), (1, 1)), stretch=0.8)
    out = dict(drops=ps)
    if ripple: out["ripple"] = ripples(V((p.x, p.y, g0 + 0.01)), [f, f + 5], r_max=0.9 + speed * 0.2, seed=seed + 1, name=name + "_rip")
    return out


def wave_splash(p, f, direction, n=70, size=(0.07, 0.14), seed=4, name="wave"):
    """big directional wave of water (Puff's jump hitting Ender): many drops + a white crest"""
    o = splash(p, f, n=n, speed=1.5, up=2.2, size=size, seed=seed, ripple=True, name=name, direction=direction, life=(14, 24))
    o["crest"] = splash(p, f, n=int(n * 0.4), speed=1.2, up=1.8, size=(0.08, 0.16), seed=seed + 7, ripple=False, name=name + "_crest",
                        direction=V(direction) * 0.8, color=FOAM)
    return o


def shake_spray(at, f0, dur=0.8, rate=70, seed=5, name="shake"):
    """dog shaking water: drops flung out horizontally around `at` (callable/bone dict ok)"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_drop", WATERC, emit=0.25, alpha=0.9, rough=0.08, emit_rgb=(170, 210, 255)))
    acc = 0.0
    for f in range(f0, f0 + int(dur * FPS)):
        acc += rate / FPS
        while acc >= 1:
            acc -= 1; c = _evalpos(at, f, rng); a = rng.uniform(0, 6.28); sp = rng.uniform(2.0, 3.8)
            v = V((sp * math.cos(a), sp * math.sin(a), rng.uniform(0.3, 1.6)))
            pts = sim(c + V((0.15 * math.cos(a), 0.15 * math.sin(a), 0)), v, rng.randint(10, 16), g=-9.8, ground=0.0)
            ps.particle(f, pts, rng.uniform(0.035, 0.065), ((0, 0.6), (0.1, 1), (0.85, 0.9), (1, 0)), stretch=0.8)
    return ps


def ripples(p, frames, r_max=0.8, life=18, seed=6, name="ripple", color=(225, 240, 255)):
    """expanding flat rings on a water surface at p (z = surface) starting at each frame in `frames`"""
    ps = PSys(name, mat_particle("vfx_ripple", color, emit=0.3, alpha=0.75, rough=0.1), mesh=mesh_ring())
    rng = random.Random(seed); p = V(p)
    for f in frames:
        pts = [p] * life
        ps.particle(f, pts, 2 * r_max, ((0, 0.1), (1, 1.0)), ((0, 0.0), (0.1, 1.0), (1, 0.0)))
    return ps


def rain_ripples(cells_or_rect, z, f0, f1, rate=6, seed=8, name="rainrip", r_max=0.35):
    """random small rings on a surface while it rains. cells_or_rect = (x0, x1, y0, y1) or list of (x, y) unit cells"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_ripple", (225, 240, 255), emit=0.3, alpha=0.75, rough=0.1), mesh=mesh_ring())
    acc = 0.0
    for f in range(f0, f1):
        acc += rate / FPS
        while acc >= 1:
            acc -= 1
            if isinstance(cells_or_rect, (list, set)):
                cx, cy = rng.choice(list(cells_or_rect)); x, y = cx + rng.uniform(0.15, 0.85), cy + rng.uniform(0.15, 0.85)
            else:
                x0, x1, y0, y1 = cells_or_rect; x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            L = rng.randint(10, 16); ps.particle(f, [V((x, y, z))] * L, 2 * r_max * rng.uniform(0.6, 1.0), ((0, 0.1), (1, 1)), ((0, 0), (0.1, 1), (1, 0)))
    return ps


def drip(p_start, p_hang, f_start, slide=18, hang=12, fall_to=0.0, size=0.07, name="drip", swell=1.35):
    """one drop: slides from p_start to p_hang (leaf tip), swells while hanging, then falls with gravity to z=fall_to.
    Returns dict(obj, f_release, f_impact, p_impact)."""
    m = mat_particle("vfx_dripmat", (150, 200, 255), emit=0.15, alpha=0.92, rough=0.03, fade=False, transmission=0.4)
    ob = bpy.data.objects.new(name, mesh_drop()); link(ob); ob.data.materials.append(m) if not ob.data.materials else None
    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = m
    ob.visible_shadow = False
    a, b = V(p_start), V(p_hang); fr, locs, scs = [f_start - 1], [a], [(0, 0, 0)]
    for k in range(slide + 1):
        u = k / max(1, slide); u = u * u * (3 - 2 * u); fr.append(f_start + k); locs.append(a.lerp(b, u)); s = size * (0.7 + 0.3 * u)
        scs.append((s, s, s * 0.8))
    f_rel = f_start + slide + hang
    for k in range(1, hang + 1):
        u = k / hang; s = size * (1 + (swell - 1) * u); fr.append(f_start + slide + k); locs.append(b - V((0, 0, 0.3 * s * u)))
        scs.append((s * (1 - 0.1 * u), s * (1 - 0.1 * u), s * (1 + 0.35 * u)))
    p = b - V((0, 0, 0.3 * size * swell)); v = 0.0; k = 0; f_imp = f_rel
    while p.z > fall_to:
        k += 1; v += 9.8 / FPS; p = p - V((0, 0, v / FPS))
        if p.z < fall_to: p.z = fall_to
        s = size * swell; fr.append(f_rel + k); locs.append(p.copy()); scs.append((s * 0.85, s * 0.85, s * (1.2 + min(0.8, v * 0.12))))
        f_imp = f_rel + k
    fr.append(f_imp + 1); locs.append(p.copy()); scs.append((0, 0, 0))
    key_vec(ob, "location", fr, locs); key_vec(ob, "scale", fr, scs)
    set_interp(ob, "LINEAR")
    return dict(obj=ob, f_release=f_rel, f_impact=f_imp, p_impact=p.copy())


def dewdrop(p, size=0.09, name="dewdrop"):
    """a single static round dew drop sitting on a leaf (close-up hero drop). Returns the object (animate/hide as needed)."""
    m = mat_particle("vfx_dewmat", (170, 215, 255), emit=0.1, alpha=0.95, rough=0.02, fade=False, transmission=0.55)
    ob = bpy.data.objects.new(name, mesh_drop()); link(ob)
    ob.data.materials.append(m) if not ob.data.materials else None
    ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = m
    ob.location = p; ob.scale = (size, size, size * 0.62); ob.visible_shadow = False
    return ob


def sparkle(p, f0, f1, period=18, n=2, size=0.09, seed=9, cam=None, name="sparkle", color=(255, 255, 240)):
    """gentle twinkle (billboard stars fading in/out, never popping) around p during [f0, f1]"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_star", color, emit=6.0, emit_rgb=color), mesh=mesh_star(), billboard=True, cam=cam)
    p = V(p)
    for i in range(n):
        f = f0 + rng.randint(0, period)
        while f < f1:
            q = p + V((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), rng.uniform(0, 0.03)))
            L = rng.randint(10, 16); ps.particle(f, [q] * L, size * rng.uniform(0.7, 1.1), ((0, 0), (0.5, 1), (1, 0)), ((0, 1), (1, 1)))
            f += period + rng.randint(0, 8)
    return ps


def sparkle_burst(p, f, n=18, speed=1.6, seed=10, cam=None, name="burst", colors=((255, 240, 120), (190, 110, 255), (255, 255, 255))):
    """celebration burst of camera-facing pixel stars (victory dance)"""
    rng = random.Random(seed); out = []
    for ci, col in enumerate(colors):
        ps = PSys("%s%d" % (name, ci), mat_particle("vfx_star%d" % ci, col, emit=5.0, emit_rgb=col), mesh=mesh_star(), billboard=True, cam=cam)
        for i in range(n // len(colors) + 1):
            v = _rv(rng, speed) + V((0, 0, speed * 0.6)); L = rng.randint(16, 26)
            pts = sim(V(p), v, L, g=-1.5, drag=1.6)
            ps.particle(f + rng.randint(0, 3), pts, rng.uniform(0.09, 0.15), ((0, 0.2), (0.15, 1), (0.7, 0.9), (1, 0)))
        out.append(ps)
    return out


def dizzy_stars(center, f0, f1, n=3, radius=0.35, omega=2.6, seed=11, cam=None, name="dizzy", size=0.13):
    """slow orbiting stars over a head (billboards -> always flat to the camera). center = point | callable(f) | bone dict"""
    ps = PSys(name, mat_particle("vfx_dizzy", (255, 220, 60), emit=1.6, emit_rgb=(255, 210, 50)), mesh=mesh_star(), billboard=True, cam=cam)
    L = f1 - f0 + 1
    for i in range(n):
        pts = []
        for k in range(L):
            c = _evalpos(center, f0 + k); a = omega * k / FPS + 2 * math.pi * i / n
            pts.append(c + V((radius * math.cos(a), radius * math.sin(a), 0.05 * math.sin(2 * a))))
        ps.particle(f0, pts, size, ((0, 0), (0.08, 1), (0.92, 1), (1, 0)))
    return ps


def bucket_pour(lip, f0, dur=0.5, target_z=0.0, rate=90, seed=12, spread=0.25, name="pour", splash_at=None):
    """water falling out of a tipped bucket lip (point or callable) down to target_z, + splash at the impact point"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_drop", WATERC, emit=0.25, alpha=0.9, rough=0.08, emit_rgb=(170, 210, 255)))
    acc = 0.0; last = None
    for f in range(f0, f0 + int(dur * FPS)):
        acc += rate / FPS
        while acc >= 1:
            acc -= 1; p = _evalpos(lip, f, rng) + V((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0))
            v = V((rng.uniform(-spread, spread), rng.uniform(-spread, spread), rng.uniform(-0.5, 0.3)))
            pts = sim(p, v, 30, g=-9.8, ground=target_z)
            k = next((i for i, q in enumerate(pts) if q.z <= target_z + 1e-4), len(pts) - 1); pts = pts[:max(3, k + 1)]
            ps.particle(f, pts, rng.uniform(0.07, 0.13), ((0, 0.8), (0.1, 1), (0.9, 1), (1, 0)), stretch=1.2); last = pts[-1]
    out = dict(stream=ps)
    if splash_at is not None or last is not None:
        sp = V(splash_at) if splash_at is not None else last
        out["splash"] = splash(sp, f0 + 6, n=30, speed=2.0, up=2.0, seed=seed + 1, ground=target_z, ripple=False, name=name + "_sp")
    return out


def dust_burst(p, f, n=16, seed=13, name="dust", color=(196, 170, 130)):
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_dust", color, emit=0.0, alpha=0.7, rough=0.9))
    for i in range(n):
        a = rng.uniform(0, 6.28); v = V((math.cos(a), math.sin(a), 0)) * rng.uniform(0.6, 1.6) + V((0, 0, rng.uniform(0.3, 0.9)))
        pts = sim(V(p) + V((0, 0, 0.05)), v, rng.randint(16, 28), g=-0.6, drag=2.2)
        ps.particle(f + rng.randint(0, 2), pts, rng.uniform(0.07, 0.13), ((0, 0.3), (0.2, 1), (1, 1.5)), ((0, 0), (0.15, 1), (1, 0)))
    return ps


def leaf_burst(p, f, n=18, seed=14, name="leaves", fall=True, spread=1.2, ground=0.0):
    """leaves bursting out of a bush / canopy; if fall, they flutter down slowly (swaying) and settle, tumbling gently.
    Leaves are thin cubes (never vanish edge-on)."""
    rng = random.Random(seed)
    ms = [mat_particle("vfx_leaf%d" % k, c, emit=0.0, alpha=1.0, rough=0.8, fade=False) for k, c in enumerate(((84, 156, 50), (66, 130, 40), (110, 176, 64)))]
    pss = [PSys("%s%d" % (name, k), m) for k, m in enumerate(ms)]
    leafmesh = mesh_cube("px_leaf")
    for ps in pss: ps.mesh = leafmesh
    for i in range(n):
        v = _rv(rng, spread) + V((0, 0, 0.8 if not fall else 0.4))
        L = rng.randint(40, 70) if fall else rng.randint(16, 26)
        pts = sim(V(p), v, L, g=-2.5 if fall else -4.0, drag=2.8, rng=rng, turb=0.9 if fall else 0.2, ground=ground + 0.02)
        ob = pss[i % 3].particle(f + rng.randint(0, 3), pts, rng.uniform(0.1, 0.15), ((0, 0.4), (0.06, 1), (0.9, 1), (1, 0)),
                                 spin=(V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.2, 1))).normalized(), rng.uniform(3, 8)))
        ob.scale = (1, 1, 0.35)
    for ps in pss:                                    # thin leaves: flatten every key's z scale
        for ob in ps.objs:
            for fc in fcurves(ob):
                if fc.data_path == "scale" and fc.array_index == 2:
                    for k in fc.keyframe_points: k.co.y *= 0.35
                    fc.update()
    return pss


def spray_loop(line0, line1, n=60, up=(2.0, 4.0), out=(0.5, 2.0), direction=(1, 0, 0), period=(18, 30), seed=15, name="spray",
               size=(0.06, 0.12), ground=None, color=FOAM):
    """ambient looping spray along a line (waterfall bottom / rock hits): CYCLES-looped particles, continuous forever"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_spray", color, emit=0.35, alpha=0.8, rough=0.2, emit_rgb=(220, 235, 255)))
    a, b = V(line0), V(line1); d = V(direction)
    for i in range(n):
        p = a.lerp(b, rng.random()); P = rng.randint(*period)
        v = d * rng.uniform(*out) + V((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(*up)))
        L = max(6, P - rng.randint(2, 6)); pts = sim(p, v, L, g=-9.8, drag=0.6, ground=(p.z - 0.2) if ground is None else ground)
        ps.particle(rng.randint(-P, 0), pts, rng.uniform(*size), ((0, 0.4), (0.15, 1), (0.8, 0.8), (1, 0)), ((0, 1), (1, 0.6)), loop=P, stretch=0.6)
    return ps


def foam_churn(center, size=(4, 10), n=50, seed=16, name="churn", z=0.0):
    """white foam cubes bobbing/boiling on a water surface (pool under the fall), looped"""
    rng = random.Random(seed); ps = PSys(name, mat_particle("vfx_churn", FOAM, emit=0.3, alpha=1.0, rough=0.5, fade=False))
    c = V(center)
    for i in range(n):
        p = c + V((rng.uniform(-size[0] / 2, size[0] / 2), rng.uniform(-size[1] / 2, size[1] / 2), 0)); p.z = z
        P = rng.randint(20, 36); v = V((rng.uniform(0.2, 1.2), rng.uniform(-0.3, 0.3), rng.uniform(0.5, 1.4)))
        pts = sim(p, v, P - 2, g=-6.0, ground=z - 0.05)
        ps.particle(rng.randint(-P, 0), pts, rng.uniform(0.12, 0.26), ((0, 0.2), (0.3, 1), (0.8, 0.8), (1, 0)), loop=P,
                    spin=(V((rng.random(), rng.random(), 1)).normalized(), rng.uniform(1, 3)))
    return ps


def glass_rain(center, normal, w, h, f0, f1, n=16, seed=17, name="glassrain"):
    """raindrops running down a window pane (center of the glass, outward normal). Drops slide in stop-and-go jerks + tiny trails."""
    rng = random.Random(seed); c = V(center); nn = V(normal).normalized(); t = V((-nn.y, nn.x, 0)).normalized(); up = V((0, 0, 1))
    m = mat_particle("vfx_glassdrop", (200, 225, 255), emit=0.2, alpha=0.85, rough=0.03, fade=False, transmission=0.3)
    ps = PSys(name, m)
    for i in range(n):
        f = f0 + rng.randint(-30, 0)
        while f < f1:
            x = rng.uniform(-w / 2 + 0.06, w / 2 - 0.06); z = h / 2 - 0.05; pts = []
            while z > -h / 2 + 0.03 and len(pts) < 90:
                sp = rng.choice((0.0, 0.0, 0.3, 0.9, 1.5)) / FPS
                for _ in range(rng.randint(3, 8)):
                    z -= sp; pts.append(c + t * x + up * z + nn * 0.02)
            if pts:
                ps.particle(f, pts, rng.uniform(0.022, 0.035), ((0, 0.3), (0.05, 1), (0.95, 1), (1, 0)), stretch=0.6)
            f += len(pts) + rng.randint(6, 30)
    return ps


# ====================================================================== butterfly
def butterfly(points, f0, f1, color=(70, 140, 255), size=0.16, seed=18, name="butterfly", flap_hz=7.0):
    """small pixel butterfly following a smooth bobbing path through `points` during [f0, f1]. Returns the root empty."""
    rng = random.Random(seed)
    body = bpy.data.objects.new(name, None); link(body)
    mb = mat_particle(name + "_body", (40, 30, 40), fade=False); mw = mat_particle(name + "_wing", color, emit=0.25, fade=False, rough=0.6)
    mw2 = mat_particle(name + "_wing2", (25, 25, 40), fade=False)
    def part(nm, mesh, mat, loc, scl, parent):
        ob = bpy.data.objects.new(nm, mesh); link(ob); ob.parent = parent; ob.location = loc; ob.scale = scl
        ob.data.materials.append(mat) if not ob.data.materials else None
        ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = mat; ob.visible_shadow = False
        return ob
    part(name + "_b", mesh_cube(), mb, (0, 0, 0), (0.025 * size / 0.16, 0.12 * size / 0.16, 0.025 * size / 0.16), body)
    wings = []
    for s in (-1, 1):
        hinge = bpy.data.objects.new(name + "_h%d" % s, None); link(hinge); hinge.parent = body
        part(name + "_w%d" % s, mesh_cube(), mw, (s * size * 0.5, 0.0, 0), (size, size * 0.9, 0.006), hinge)
        part(name + "_wt%d" % s, mesh_cube(), mw2, (s * size * 0.92, -size * 0.3, 0.004), (size * 0.18, size * 0.22, 0.007), hinge)
        wings.append((hinge, s))
    pts = [V(p) for p in points]
    L = f1 - f0 + 1; fr = list(range(f0, f1 + 1)); locs, rots = [], []
    def along(u):
        x = u * (len(pts) - 1); i = min(len(pts) - 2, int(x)); t = x - i
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    for k in range(L):
        u = k / max(1, L - 1); q = along(u) + V((0, 0, 0.12 * math.sin(k * 0.45) + 0.05 * math.sin(k * 1.3)))
        q2 = along(min(1.0, u + 0.02)); d = q2 - q
        locs.append(q); rots.append((0, 0, math.atan2(-d.x, d.y) if d.length > 1e-5 else 0))
    key_vec(body, "location", fr, locs); key_vec(body, "rotation_euler", fr, rots)
    for hinge, s in wings:
        vals = [s * R(10 + 55 * (0.5 + 0.5 * math.sin(2 * math.pi * flap_hz * k / FPS))) for k in range(L)]
        key_series(hinge, "rotation_euler", 1, fr, vals)
    body.hide_render = True; body.keyframe_insert("hide_render", frame=f0 - 1)
    body.hide_render = False; body.keyframe_insert("hide_render", frame=f0)
    body.hide_render = True; body.keyframe_insert("hide_render", frame=f1 + 1)
    for ch in body.children_recursive:
        for f, hv in ((f0 - 1, True), (f0, False), (f1 + 1, True)): ch.hide_render = hv; ch.keyframe_insert("hide_render", frame=f)
        set_interp(ch, "CONSTANT", "hide_render")
    set_interp(body, "CONSTANT", "hide_render")
    return body


# ====================================================================== rainbow + sunbeams
RAINBOW = [(230, 50, 50), (250, 140, 40), (250, 225, 60), (80, 200, 80), (60, 120, 240), (130, 70, 210)]


class Rainbow:
    """pixel-stepped rainbow arc (6 bands) in a vertical plane. center = arc centre on the ground/horizon, facing toward `face_dir`.
    .key(f, alpha 0..1) fades it."""
    def __init__(self, center, radius=60.0, band=2.0, px=1.0, face_dir=(0, -1, 0), strength=1.4, alpha=0.55, name="rainbow"):
        c = V(center); fd = V(face_dir).normalized(); side = V((-fd.y, fd.x, 0)).normalized(); up = V((0, 0, 1))
        vs, fs, cols = [], [], []
        N = int((radius + 1) / px)
        for iu in range(-N, N + 1):
            for iv in range(0, N + 1):
                u, v = (iu + 0.5) * px, (iv + 0.5) * px; d = math.hypot(u, v)
                bi = int((radius - d) / band)
                if d > radius or bi < 0 or bi >= len(RAINBOW): continue
                p = c + side * (u - px / 2) + up * (v - px / 2); k = len(vs)
                vs += [tuple(p), tuple(p + side * px), tuple(p + side * px + up * px), tuple(p + up * px)]
                fs.append((k, k + 1, k + 2, k + 3)); cols.append(RAINBOW[bi])
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
        ca = me.color_attributes.new("rb", "FLOAT_COLOR", "CORNER")
        for i, p in enumerate(me.polygons):
            col = c8(cols[i])
            for li in p.loop_indices: ca.data[li].color = (*col, 1)
        m = bpy.data.materials.new(name + "_m"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
        for x in list(n):
            if x.type == "BSDF_PRINCIPLED": n.remove(x)
        at = n.new("ShaderNodeAttribute"); at.attribute_name = "rb"
        em = n.new("ShaderNodeEmission"); l.new(at.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength
        tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
        l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
        me.materials.append(m)
        self.ob = link(bpy.data.objects.new(name, me)); self.ob.visible_shadow = False
        for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            try: setattr(self.ob, a, False)
            except Exception: pass
        self.alpha = mx.inputs[0]; self.a0 = alpha

    def key(self, f, a):
        self.alpha.default_value = self.a0 * a; self.alpha.keyframe_insert("default_value", frame=f)


class Sunbeams:
    """stylised god rays: crossed translucent emissive quads slanting from the sky along the sun direction, fading toward the
    ground. .key(f, strength 0..1)."""
    def __init__(self, targets, sun_dir=(0.45, 0.35, -0.82), length=40.0, width=(1.5, 3.5), seed=19, rgb=(255, 236, 190),
                 strength=1.0, alpha=0.22, name="sunbeams"):
        rng = random.Random(seed); d = V(sun_dir).normalized(); vs, fs, uvs = [], [], []
        for t in targets:
            T = V(t); top = T - d * length; w = rng.uniform(*width)
            side = d.cross(V((0, 0, 1))).normalized()
            if side.length < 1e-4: side = V((1, 0, 0))
            side2 = d.cross(side).normalized()
            for sd in (side, side2):
                k = len(vs); vs += [tuple(top - sd * w / 2), tuple(top + sd * w / 2), tuple(T + sd * w / 2), tuple(T - sd * w / 2)]
                fs.append((k, k + 1, k + 2, k + 3)); uvs += [(0, 0), (1, 0), (1, 1), (0, 1)]
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = uvs[lp.vertex_index]
        m = bpy.data.materials.new(name + "_m"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
        for x in list(n):
            if x.type == "BSDF_PRINCIPLED": n.remove(x)
        uv = n.new("ShaderNodeUVMap"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(uv.outputs[0], sp.inputs[0])
        # alpha = along (fade in at top 0..0.2, fade out to ground 0.6..1) * across (soft edges)
        m1 = n.new("ShaderNodeMapRange"); l.new(sp.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 0.0; m1.inputs[2].default_value = 0.25
        m2 = n.new("ShaderNodeMapRange"); l.new(sp.outputs[1], m2.inputs[0]); m2.inputs[1].default_value = 1.0; m2.inputs[2].default_value = 0.55
        m3 = n.new("ShaderNodeMath"); m3.operation = "PINGPONG"; l.new(sp.outputs[0], m3.inputs[0]); m3.inputs[1].default_value = 0.5
        m4 = n.new("ShaderNodeMapRange"); l.new(m3.outputs[0], m4.inputs[0]); m4.inputs[1].default_value = 0.0; m4.inputs[2].default_value = 0.2
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(m1.outputs[0], mu.inputs[0]); l.new(m2.outputs[0], mu.inputs[1])
        mu2 = n.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; l.new(mu.outputs[0], mu2.inputs[0]); l.new(m4.outputs[0], mu2.inputs[1])
        mk = n.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; l.new(mu2.outputs[0], mk.inputs[0]); mk.inputs[1].default_value = alpha
        em = n.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*c8(rgb), 1); em.inputs["Strength"].default_value = 1.0
        tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
        l.new(mk.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
        me.materials.append(m)
        self.ob = link(bpy.data.objects.new(name, me)); self.ob.visible_shadow = False
        for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
            try: setattr(self.ob, a, False)
            except Exception: pass
        self.k = mk.inputs[1]; self.a0 = alpha; self.em = em.inputs["Strength"]

    def key(self, f, s):
        self.k.default_value = self.a0 * s; self.k.keyframe_insert("default_value", frame=f)


# ====================================================================== mist (volume)
def mist(center, size, density=0.15, rgb=(235, 242, 250), name="mist", falloff=True, emit=0.6):
    """soft volumetric mist box; density fades to 0 toward the box edges (no hard box). Returns (obj, density_socket)."""
    me = bpy.data.meshes.new(name)
    h = [s / 2 for s in size]
    vs = [(-h[0], -h[1], -h[2]), (h[0], -h[1], -h[2]), (h[0], h[1], -h[2]), (-h[0], h[1], -h[2]),
          (-h[0], -h[1], h[2]), (h[0], -h[1], h[2]), (h[0], h[1], h[2]), (-h[0], h[1], h[2])]
    me.from_pydata(vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    m = bpy.data.materials.new(name + "_m"); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n):
        if x.type == "BSDF_PRINCIPLED": n.remove(x)
    vol = n.new("ShaderNodeVolumePrincipled"); vol.inputs["Color"].default_value = (*c8(rgb), 1)
    vol.inputs["Anisotropy"].default_value = 0.3
    try: vol.inputs["Absorption Color"].default_value = (1, 1, 1, 1)      # scatter only: white spray mist, not grey smoke
    except Exception: pass
    try: vol.inputs["Emission Color"].default_value = (*c8(rgb), 1)
    except Exception: pass
    val = n.new("ShaderNodeValue"); val.outputs[0].default_value = density
    dens = val.outputs[0]
    if falloff:
        tc = n.new("ShaderNodeTexCoord"); vm = n.new("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"
        l.new(tc.outputs["Generated"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm2 = n.new("ShaderNodeVectorMath"); vm2.operation = "MULTIPLY"; l.new(vm.outputs[0], vm2.inputs[0]); vm2.inputs[1].default_value = (2, 2, 2)
        ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(vm2.outputs[0], ln.inputs[0])
        mr = n.new("ShaderNodeMapRange"); l.new(ln.outputs["Value"], mr.inputs[0]); mr.inputs[1].default_value = 0.35; mr.inputs[2].default_value = 1.0
        mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.2
        l.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr2 = n.new("ShaderNodeMapRange"); l.new(nz.outputs["Fac"], mr2.inputs[0]); mr2.inputs[1].default_value = 0.3; mr2.inputs[2].default_value = 0.7
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; l.new(mr.outputs[0], mu.inputs[0]); l.new(mr2.outputs[0], mu.inputs[1])
        mu2 = n.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; l.new(mu.outputs[0], mu2.inputs[0]); l.new(val.outputs[0], mu2.inputs[1])
        dens = mu2.outputs[0]
    l.new(dens, vol.inputs["Density"]); l.new(vol.outputs[0], n["Material Output"].inputs["Volume"])
    em = n.new("ShaderNodeMath"); em.operation = "MULTIPLY"; l.new(dens, em.inputs[0]); em.inputs[1].default_value = emit
    try: l.new(em.outputs[0], vol.inputs["Emission Strength"])       # Principled Volume emission is NOT scaled by density
    except Exception: pass
    me.materials.append(m)
    ob = link(bpy.data.objects.new(name, me)); ob.location = center; ob.visible_shadow = False
    return ob, val.outputs[0]


# ====================================================================== flowing water surface
def _water_mat(name, tex_names=("water_calm", "water_fast", "water_flood"), foam_tex="foam", alpha=0.85, uv_axis="OBJ"):
    """shared flowing-water shader. Returns dict of keyable sockets: off (mapping location), foff (foam mapping),
    fast (calm->fast mix), flood (->flood mix), foam (foam amount), alpha."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; out = n["Material Output"]
    if uv_axis == "OBJ":
        tc = n.new("ShaderNodeTexCoord"); vec = tc.outputs["Object"]
    else:
        tc = n.new("ShaderNodeUVMap"); vec = tc.outputs[0]
    mp = n.new("ShaderNodeMapping"); l.new(vec, mp.inputs["Vector"])
    mpf = n.new("ShaderNodeMapping"); l.new(vec, mpf.inputs["Vector"])
    texs = []
    for t in tex_names:
        tx = n.new("ShaderNodeTexImage"); tx.image = _img(tex_path(t)); tx.interpolation = "Closest"; l.new(mp.outputs[0], tx.inputs[0]); texs.append(tx)
    ft = n.new("ShaderNodeTexImage"); ft.image = _img(tex_path(foam_tex)); ft.interpolation = "Closest"; l.new(mpf.outputs[0], ft.inputs[0])
    def mixc(fac, a, bb):
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
        if isinstance(fac, float): mx.inputs[0].default_value = fac
        else: l.new(fac, mx.inputs[0])
        l.new(a, mx.inputs[6]); l.new(bb, mx.inputs[7]); return mx
    vfast = n.new("ShaderNodeValue"); vfast.label = "fast"; vfast.outputs[0].default_value = 0.0
    vflood = n.new("ShaderNodeValue"); vflood.label = "flood"; vflood.outputs[0].default_value = 0.0
    vfoam = n.new("ShaderNodeValue"); vfoam.label = "foam"; vfoam.outputs[0].default_value = 0.0
    valpha = n.new("ShaderNodeValue"); valpha.label = "alpha"; valpha.outputs[0].default_value = alpha
    m1 = mixc(vfast.outputs[0], texs[0].outputs["Color"], texs[1].outputs["Color"])
    m2 = mixc(vflood.outputs[0], m1.outputs[2], texs[2].outputs["Color"])
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "foam"
    # foam factor = (foam attribute * foam amount + foam amount*0.25) * foam texture alpha, clamped
    fa = n.new("ShaderNodeMath"); fa.operation = "MULTIPLY"; l.new(at.outputs["Fac"], fa.inputs[0]); l.new(vfoam.outputs[0], fa.inputs[1])
    fb = n.new("ShaderNodeMath"); fb.operation = "MULTIPLY_ADD"; l.new(vfoam.outputs[0], fb.inputs[0]); fb.inputs[1].default_value = 0.2
    l.new(fa.outputs[0], fb.inputs[2])
    fc_ = n.new("ShaderNodeMath"); fc_.operation = "MULTIPLY"; fc_.use_clamp = True; l.new(fb.outputs[0], fc_.inputs[0]); l.new(ft.outputs["Alpha"], fc_.inputs[1])
    m3 = mixc(fc_.outputs[0], m2.outputs[2], ft.outputs["Color"])
    l.new(m3.outputs[2], b.inputs["Base Color"])
    # alpha = max(texture alpha * alpha, foam)
    a1 = n.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; l.new(texs[0].outputs["Alpha"], a1.inputs[0]); l.new(valpha.outputs[0], a1.inputs[1])
    a2 = n.new("ShaderNodeMath"); a2.operation = "MAXIMUM"; a2.use_clamp = True; l.new(a1.outputs[0], a2.inputs[0]); l.new(fc_.outputs[0], a2.inputs[1])
    a3 = n.new("ShaderNodeMath"); a3.operation = "MAXIMUM"; a3.use_clamp = True; l.new(a2.outputs[0], a3.inputs[0]); l.new(vflood.outputs[0], a3.inputs[1])
    a3.inputs[1].default_value = 0
    # flood water is more opaque: alpha = max(alpha, flood*0.96)
    fl = n.new("ShaderNodeMath"); fl.operation = "MULTIPLY"; l.new(vflood.outputs[0], fl.inputs[0]); fl.inputs[1].default_value = 0.96
    l.new(fl.outputs[0], a3.inputs[1])
    l.new(a3.outputs[0], b.inputs["Alpha"])
    # foam glows very slightly so white water reads in dim storm light (cartoon readability, not a filter)
    try:
        l.new(m3.outputs[2], b.inputs["Emission Color"])
        fe = n.new("ShaderNodeMath"); fe.operation = "MULTIPLY"; l.new(fc_.outputs[0], fe.inputs[0]); fe.inputs[1].default_value = 0.3
        l.new(fe.outputs[0], b.inputs["Emission Strength"])
    except Exception: pass
    b.inputs["Roughness"].default_value = 0.08
    try: b.inputs["Specular IOR Level"].default_value = 0.55
    except Exception: pass
    b.inputs["IOR"].default_value = 1.33
    try: m.surface_render_method = "BLENDED"
    except Exception:
        try: m.blend_method = "BLEND"
        except Exception: pass
    return dict(mat=m, off=mp.inputs["Location"], foff=mpf.inputs["Location"], rot=mp.inputs["Rotation"], frot=mpf.inputs["Rotation"],
                fast=vfast.outputs[0], flood=vflood.outputs[0], foam=vfoam.outputs[0], alpha=valpha.outputs[0])


class RiverSurface:
    """flowing water plane over a rectangle (x0..x1, y0..y1) at height z (flow along +x rotated by flow_deg).
    foam_fn(x, y) -> 0..1 per-vertex foam (rocks, lip, banks). Keys (call any time before finish):
        .speed(f, m_per_s)   .look(f, fast=0..1, flood=0..1, foam=0..1, alpha=)   .waves(f, amplitude_m)
    finish(n_frames) writes the scrolling offsets (integrated speed, one key per frame, LINEAR)."""
    def __init__(self, name, x0, x1, y0, y1, z, res=0.5, flow_deg=0.0, foam_fn=None, alpha=0.85, waves=0.0):
        self.name = name; self.z = z
        nx = max(2, int((x1 - x0) / res) + 1); ny = max(2, int((y1 - y0) / res) + 1)
        vs, fs = [], []
        for j in range(ny):
            for i in range(nx): vs.append((x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), z))
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i; fs.append((a, a + 1, a + nx + 1, a + nx))
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
        at = me.attributes.new("foam", "FLOAT", "POINT")
        if foam_fn:
            for k, v in enumerate(vs): at.data[k].value = max(0.0, min(1.0, foam_fn(v[0], v[1])))
        self.W = _water_mat(name + "_mat", alpha=alpha)
        self.W["rot"].default_value = (0, 0, R(-flow_deg)); self.W["frot"].default_value = (0, 0, R(-flow_deg))
        me.materials.append(self.W["mat"])
        self.ob = link(bpy.data.objects.new(name, me)); self.ob.visible_shadow = False
        self.flow = V((math.cos(R(flow_deg)), math.sin(R(flow_deg)), 0))
        # travelling waves: displace by a moving cloud texture
        self.tex = bpy.data.textures.new(name + "_wav", "CLOUDS"); self.tex.noise_scale = 1.6; self.tex.noise_depth = 1
        self.emp = link(bpy.data.objects.new(name + "_wavepos", None))
        md = self.ob.modifiers.new("waves", "DISPLACE"); md.texture = self.tex; md.texture_coords = "OBJECT"
        md.texture_coords_object = self.emp; md.direction = "Z"; md.mid_level = 0.5; md.strength = waves
        self.md = md
        self._speed = {}; self._looks = []; self._waves = {}

    def speed(self, f, v): self._speed[int(f)] = float(v)

    def look(self, f, fast=None, flood=None, foam=None, alpha=None):
        for k, v in (("fast", fast), ("flood", flood), ("foam", foam), ("alpha", alpha)):
            if v is not None:
                s = self.W[k]; s.default_value = v; s.keyframe_insert("default_value", frame=f)

    def waves(self, f, amp):
        self.md.strength = amp; self.md.keyframe_insert("strength", frame=f)

    def finish(self, n, start=1):
        if not self._speed: self._speed = {start: 0.6}
        ks = sorted(self._speed.items())
        def sp(f):
            if f <= ks[0][0]: return ks[0][1]
            for (a, va), (b, vb) in zip(ks, ks[1:]):
                if f <= b: u = (f - a) / max(1, b - a); u = u * u * (3 - 2 * u); return va + (vb - va) * u
            return ks[-1][1]
        off = 0.0; fr, offs = [], []
        for f in range(start - 1, n + 2):
            fr.append(f); offs.append(off); off += sp(f) / FPS
        # mapping: texture at (p - off*flow) -> location = -off (in rotated flow space the offset runs along x)
        key_series(self.W["off"], "default_value", 0, fr, [-o for o in offs])
        key_series(self.W["foff"], "default_value", 0, fr, [-1.35 * o for o in offs])
        key_vec(self.emp, "location", fr, [tuple(self.flow * (0.85 * o)) for o in offs])
        _lin_socket_keys(self.W["mat"].node_tree)
        return self


def _lin_socket_keys(idb):
    """make the per-frame scroll-offset keys (Mapping Location = inputs[1]) LINEAR; look keys stay BEZIER"""
    for fc in fcurves(idb):
        if len(fc.keyframe_points) > 8 and ".inputs[1]." in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"


class Waterfall:
    """curved waterfall sheet: starts at the lip line x = lip_x (y0..y1) at height z_top, falls with a ballistic arc
    (horizontal speed u0 m/s) to z_bottom. Texture 'fall' scrolls downward; lip + bottom foam bands.
    .speed(f, v) keys the scroll speed; finish(n)."""
    def __init__(self, name, lip_x, y0, y1, z_top, z_bottom, u0=2.6, res_y=0.5, steps=28, alpha=0.9, thickness=0.35):
        prof = []; t = 0.0; zf = z_top
        T = math.sqrt(2 * (z_top - z_bottom) / 9.8)
        for k in range(steps + 1):
            t = T * (k / steps) ** 0.8
            prof.append((lip_x - 0.35 + 0.35 * min(1.0, k / 2) + u0 * t, z_top - 0.5 * 9.8 * t * t))
        prof[0] = (prof[0][0], z_top + 0.01)
        prof.insert(0, (lip_x - 1.2, z_top + 0.01))          # sheet starts just above the river surface before the lip (overlap 0.2 m)
        self.L = sum(math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1))
        ny = max(2, int((y1 - y0) / res_y) + 1)
        vs, fs, uvs = [], [], []
        for layer, dx in ((0, 0.0), (1, thickness)):
            base = len(vs); acc = 0.0
            for i, (x, z) in enumerate(prof):
                if i: acc += math.hypot(x - prof[i - 1][0], z - prof[i - 1][1])
                for j in range(ny):
                    y = y0 + (y1 - y0) * j / (ny - 1)
                    off = dx * min(1.0, i / 4)
                    vs.append((x + off, y, z)); uvs.append((y * 1.0 + layer * 0.37, acc))
            for i in range(len(prof) - 1):
                for j in range(ny - 1):
                    a = base + i * ny + j; fs.append((a, a + 1, a + ny + 1, a + ny))
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = uvs[lp.vertex_index]
        W = _water_mat(name + "_mat", tex_names=("fall", "fall", "fall_flood"), foam_tex="foam_dense", alpha=alpha, uv_axis="UV")
        # foam bands at the top (lip) and the bottom: drive the 'foam' attribute via UV v
        me.attributes.new("foam", "FLOAT", "POINT")
        for k, (u, v) in enumerate(uvs):
            me.attributes["foam"].data[k].value = max(1 - smoothstep(0.0, 1.6, v), smoothstep(self.L - 2.5, self.L, v))
        me.materials.append(W["mat"]); self.W = W
        W["rot"].default_value = (0, 0, 0)
        self.ob = link(bpy.data.objects.new(name, me)); self.ob.visible_shadow = False
        self.prof = prof; self._speed = {}
        W["foam"].default_value = 1.0

    def speed(self, f, v): self._speed[int(f)] = float(v)

    def look(self, f, flood=None, foam=None, alpha=None):
        for k, v in (("flood", flood), ("foam", foam), ("alpha", alpha)):
            if v is not None:
                s = self.W[k]; s.default_value = v; s.keyframe_insert("default_value", frame=f)

    def finish(self, n, start=1):
        if not self._speed: self._speed = {start: 7.0}
        ks = sorted(self._speed.items()); off = 0.0; fr, offs = [], []
        def sp(f):
            if f <= ks[0][0]: return ks[0][1]
            for (a, va), (b, vb) in zip(ks, ks[1:]):
                if f <= b: return va + (vb - va) * (f - a) / max(1, b - a)
            return ks[-1][1]
        for f in range(start - 1, n + 2): fr.append(f); offs.append(off); off += sp(f) / FPS
        key_series(self.W["off"], "default_value", 1, fr, [-o for o in offs])
        key_series(self.W["foff"], "default_value", 1, fr, [-1.2 * o for o in offs])
        _lin_socket_keys(self.W["mat"].node_tree)
        return self


class FoamPlane:
    """foam sheet on a pool surface, spreading away (+x) from the fall line, alpha fading with distance. finish(n)."""
    def __init__(self, name, x0, x1, y0, y1, z, speed=1.2):
        me = bpy.data.meshes.new(name); nx = max(2, int((x1 - x0) / 0.5) + 1); ny = max(2, int((y1 - y0) / 0.5) + 1)
        vs, fs = [], []
        for j in range(ny):
            for i in range(nx): vs.append((x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), z))
        for j in range(ny - 1):
            for i in range(nx - 1): a = j * nx + i; fs.append((a, a + 1, a + nx + 1, a + nx))
        me.from_pydata(vs, [], fs); me.update()
        at = me.attributes.new("foam", "FLOAT", "POINT")
        for k, v in enumerate(vs):
            u = (v[0] - x0) / max(1e-6, x1 - x0); e = min(v[1] - y0, y1 - v[1])
            at.data[k].value = (1 - smoothstep(0.0, 1.0, u)) * smoothstep(0.0, 1.5, e)
        W = _water_mat(name + "_mat", tex_names=("water_fast", "water_fast", "water_flood"), foam_tex="foam_dense", alpha=0.0)
        W["foam"].default_value = 1.0
        me.materials.append(W["mat"]); self.W = W; self.speed_v = speed
        self.ob = link(bpy.data.objects.new(name, me)); self.ob.visible_shadow = False

    def finish(self, n, start=1):
        fr = list(range(start - 1, n + 2))
        key_series(self.W["foff"], "default_value", 0, fr, [-self.speed_v * f / FPS for f in fr])
        key_series(self.W["off"], "default_value", 0, fr, [-self.speed_v * 0.7 * f / FPS for f in fr])
        _lin_socket_keys(self.W["mat"].node_tree)
        return self


# ====================================================================== rain (camera following)
class Rain:
    """two streak fields around the camera (light + heavy). key(f, intensity 0..1): 0.3 drizzle, 0.6 rain, 1.0 storm.
    wind(f, w 0..1) slants the streaks. finish(n) after the camera is keyed (CONSTANT keys, field wraps every 10 m)."""
    def __init__(self, cam=None, seed=11, rgb=(205, 215, 232)):
        self.cam = cam_obj(cam); self.fields = []; self._int = {}; self._wind = {}; self._mats = []
        for k, (nq, ln, al) in enumerate(((1100, (0.3, 0.55), 0.3), (2200, (0.45, 0.8), 0.34))):
            r = random.Random(seed + k); me = bpy.data.meshes.new("rain36_%d" % k); vs, fs = [], []
            for i in range(nq):
                x, y, z = r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 10); L = r.uniform(*ln); w = 0.006 + 0.002 * k
                if math.hypot(x, y) < 2.4: continue            # no fat streaks right at the lens
                q = len(vs); vs += [(x - w, y, z), (x + w, y, z), (x + w, y + 0.01, z + L), (x - w, y + 0.01, z + L)]; fs.append((q, q + 1, q + 2, q + 3))
                q = len(vs); vs += [(x, y - w, z), (x, y + w, z), (x + 0.01, y + w, z + L), (x + 0.01, y - w, z + L)]; fs.append((q, q + 1, q + 2, q + 3))
            # a duplicate 10 m higher so the wrap never leaves an empty band
            n0 = len(vs); vs += [(a, b, c + 10.0) for (a, b, c) in vs[:n0]]; fs += [tuple(i + n0 for i in f) for f in fs]
            me.from_pydata(vs, [], fs)
            m = bpy.data.materials.new("rain36_%d" % k); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Roughness"].default_value = 0.25
            b.inputs["Alpha"].default_value = 0.0; b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
            b.inputs["Emission Strength"].default_value = 0.2
            nt = m.node_tree; mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.name = "rain_alpha"
            mul.inputs[0].default_value = 0.0; mul.inputs[1].default_value = 1.0; nt.links.new(mul.outputs[0], b.inputs["Alpha"])
            try: m.surface_render_method = "BLENDED"
            except Exception: pass
            me.materials.append(m)
            ob = link(bpy.data.objects.new("rain36_%d" % k, me)); ob.visible_shadow = False
            for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                try: setattr(ob, a, False)
                except Exception: pass
            self.fields.append((ob, mul.inputs[0], al))
            self._mats.append((m, mul))

    def key(self, f, intensity): self._int[int(f)] = float(intensity)
    def wind(self, f, w): self._wind[int(f)] = float(w)

    def exclude_box(self, lo, hi):
        """no rain streaks inside this world AABB (house interiors / under a roof): shader mask on world position"""
        for (m, mul) in self._mats:
            nt = m.node_tree; N = nt.nodes; L = nt.links
            g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sp.inputs[0])
            acc = None
            for k in range(3):
                for (op, v) in (("GREATER_THAN", lo[k]), ("LESS_THAN", hi[k])):
                    c = N.new("ShaderNodeMath"); c.operation = op; L.new(sp.outputs[k], c.inputs[0]); c.inputs[1].default_value = v
                    if acc is None: acc = c
                    else:
                        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(acc.outputs[0], mm.inputs[0]); L.new(c.outputs[0], mm.inputs[1]); acc = mm
            inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(acc.outputs[0], inv.inputs[1])
            prev = mul.inputs[1].links[0].from_socket if mul.inputs[1].is_linked else None
            if prev is None: L.new(inv.outputs[0], mul.inputs[1])
            else:
                mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(prev, mm.inputs[0]); L.new(inv.outputs[0], mm.inputs[1])
                L.new(mm.outputs[0], mul.inputs[1])

    def _at(self, d, f, default=0.0):
        if not d: return default
        ks = sorted(d.items())
        if f <= ks[0][0]: return ks[0][1]
        for (a, va), (b, vb) in zip(ks, ks[1:]):
            if f <= b: return va + (vb - va) * (f - a) / max(1, b - a)
        return ks[-1][1]

    def finish(self, n, start=1):
        sc = S()
        for k, (ob, al, a0) in enumerate(self.fields):
            for f in sorted(set([start] + list(self._int.keys()) + [n])):
                i = self._at(self._int, f)
                a = a0 * min(1.0, i / 0.4) if k == 0 else a0 * max(0.0, min(1.0, (i - 0.4) / 0.6))
                al.default_value = a; al.keyframe_insert("default_value", frame=f)
            vis = [(f, (self._at(self._int, f) > (0.001 if k == 0 else 0.401))) for f in range(start, n + 1)]
            last = None
            for f, v in vis:
                if v != last: ob.hide_render = not v; ob.keyframe_insert("hide_render", frame=f); last = v
            set_interp(ob, "CONSTANT", "hide_render")
        fr = list(range(start, n + 1)); pos = {k: [] for k in range(len(self.fields))}; rots = []
        for f in fr:
            sc.frame_set(f); c = self.cam.matrix_world.to_translation(); w = self._at(self._wind, f)
            for k in range(len(self.fields)):
                sp = 9.0 + 2.0 * k
                pos[k].append((c.x, c.y, c.z - 6 - ((f * sp / FPS) % 10.0)))
            rots.append((R(-14 * w), R(6 * w), 0))
        for k, (ob, al, a0) in enumerate(self.fields):
            key_vec(ob, "location", fr, pos[k], "CONSTANT"); key_vec(ob, "rotation_euler", fr, rots, "CONSTANT")
        return self


# ====================================================================== daylight / weather light
PRESETS = {
    #            zenith          horizon         sky light/cam  sun  sun colour        sun rot (x, y, z deg)  angle  cloud col      deck  disc
    "sunny":      dict(zen=(104, 158, 252), hor=(196, 222, 255), sl=0.9, sc=1.0, sun=3.4, rgb=(255, 240, 214), rot=(52, 0, -32), ang=5, cloud=(255, 255, 255), deck=0.0, disc=1.0),
    "overcast":   dict(zen=(150, 166, 188), hor=(204, 210, 220), sl=1.15, sc=1.0, sun=0.9, rgb=(235, 238, 245), rot=(52, 0, -32), ang=25, cloud=(214, 218, 226), deck=0.55, disc=0.0),
    "drizzle":    dict(zen=(124, 138, 158), hor=(178, 186, 198), sl=1.05, sc=0.95, sun=0.5, rgb=(220, 228, 240), rot=(52, 0, -32), ang=35, cloud=(176, 182, 192), deck=0.85, disc=0.0),
    "storm":      dict(zen=(70, 82, 106), hor=(128, 140, 158), sl=1.0, sc=0.9, sun=0.55, rgb=(176, 192, 228), rot=(52, 0, -32), ang=40, cloud=(104, 110, 124), deck=1.0, disc=0.0),
    "golden":     dict(zen=(112, 128, 214), hor=(255, 186, 120), sl=0.75, sc=1.0, sun=3.2, rgb=(255, 168, 92), rot=(78, 0, -64), ang=3, cloud=(255, 204, 168), deck=0.0, disc=1.6),
    "post_storm": dict(zen=(100, 164, 252), hor=(214, 232, 252), sl=1.0, sc=1.0, sun=3.8, rgb=(255, 238, 204), rot=(60, 0, -40), ang=4, cloud=(246, 246, 252), deck=0.12, disc=1.2),
}
WET_TEX = ("grass_top", "grass_side", "dirt", "path", "stone", "cobble", "mossy_cobble", "mossy_stone", "mossy_stone_top", "planks",
           "dark_oak", "log", "log_top", "dark_log", "dark_log_top", "sand", "gravel", "leaves", "spruce", "wet_dirt", "mud")


class Daylight:
    """the daytime light rig (one per block/scene). preset keys interpolate smoothly between keyed frames.
        D = Daylight("sunny", area=(x0, x1, y0, y1))
        D.key(1, "sunny"); D.key(60, "overcast")   # sky, sun, disc, clouds, storm cloud deck
        D.lightning([frames]); D.wet(f, 0..1); D.drift((vx, vy) m/s); D.finish(n)"""
    def __init__(self, preset="sunny", area=(-80, 80, -40, 140), clouds=True, cloud_shadows=False, seed=21, disc=True, cloud_z=30):
        p = PRESETS[preset]; self.area = area; self._keys = {}; self._wet = {}; self.flashes = []; self.drift_v = None
        w = bpy.data.worlds.new("ms36sky"); S().world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
        bg = n["Background"]; out = n["World Output"]
        tc = n.new("ShaderNodeTexCoord"); nv = n.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"
        l.new(tc.outputs["Generated"], nv.inputs[0]); sp = n.new("ShaderNodeSeparateXYZ"); l.new(nv.outputs[0], sp.inputs[0])
        mr = n.new("ShaderNodeMapRange"); l.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.45
        self.zen = n.new("ShaderNodeRGB"); self.hor = n.new("ShaderNodeRGB")
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(mr.outputs[0], mx.inputs[0])
        l.new(self.hor.outputs[0], mx.inputs[6]); l.new(self.zen.outputs[0], mx.inputs[7])
        bg2 = n.new("ShaderNodeBackground"); l.new(mx.outputs[2], bg.inputs["Color"]); l.new(mx.outputs[2], bg2.inputs["Color"])
        lp = n.new("ShaderNodeLightPath"); mxs = n.new("ShaderNodeMixShader")
        l.new(lp.outputs["Is Camera Ray"], mxs.inputs[0]); l.new(bg.outputs[0], mxs.inputs[1]); l.new(bg2.outputs[0], mxs.inputs[2])
        l.new(mxs.outputs[0], out.inputs["Surface"])
        self.sl = bg.inputs["Strength"]; self.sc = bg2.inputs["Strength"]
        d = bpy.data.lights.new("sun36", "SUN"); self.sun_d = d
        self.sun = link(bpy.data.objects.new("sun36", d))
        # square sun disc (camera-only, far away along the sun direction)
        self.disc_m, self.disc_s, _ = mat_emit_alpha("sundisc", (255, 246, 214), 6.0, 1.0)
        self.disc = None
        if disc:
            ob = bpy.data.objects.new("sundisc", mesh_cube("sundisc_cube")); link(ob)
            ob.data.materials.append(self.disc_m) if not ob.data.materials else None
            ob.parent = self.sun; ob.location = (0, 0, 480); ob.scale = (26, 26, 0.5); ob.visible_shadow = False
            for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                try: setattr(ob, a, False)
                except Exception: pass
            self.disc = ob
        self.cloud_m = bpy.data.materials.new("cloud36"); self.cloud_m.use_nodes = True
        cb = self.cloud_m.node_tree.nodes["Principled BSDF"]; cb.inputs["Roughness"].default_value = 0.95
        self.cloud_col = cb.inputs["Base Color"]
        cb.inputs["Emission Color"].default_value = (1, 1, 1, 1); self.cloud_em = cb.inputs["Emission Strength"]
        self.clouds = self.deck = None
        if clouds:
            self.clouds = self._clouds("clouds36", 34, seed, cloud_z, self.cloud_m, sizes=((8, 10, 12, 14), (4, 6, 8)))
            self.clouds.visible_shadow = cloud_shadows
            dm = bpy.data.materials.new("deck36"); dm.use_nodes = True; nd = dm.node_tree.nodes; ll = dm.node_tree.links
            db = nd["Principled BSDF"]; db.inputs["Roughness"].default_value = 0.95
            self.deck_col = db.inputs["Base Color"]
            tr = nd.new("ShaderNodeBsdfTransparent"); mxd = nd.new("ShaderNodeMixShader"); mxd.inputs[0].default_value = 0.0
            ll.new(tr.outputs[0], mxd.inputs[1]); ll.new(db.outputs[0], mxd.inputs[2]); ll.new(mxd.outputs[0], nd["Material Output"].inputs["Surface"])
            try: dm.surface_render_method = "BLENDED"
            except Exception: pass
            self.deck_a = mxd.inputs[0]
            self.deck = self._clouds("deck36", 120, seed + 1, cloud_z - 6, dm, sizes=((12, 16, 20, 24), (8, 10, 14)), dense=True)
            self.deck.visible_shadow = False
        for ob in (self.clouds, self.deck):                   # clouds are seen by the camera only: light comes from the presets
            if ob is None: continue                           # (a hole in the deck would otherwise throw a bright patch on the ground)
            for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                try: setattr(ob, a, False)
                except Exception: pass
        self.key(1, preset)

    def _clouds(self, name, n, seed, z, m, sizes, dense=False):
        r = random.Random(seed); x0, x1, y0, y1 = self.area
        pad = 60; vs, fs = [], []
        def box(c, s):
            k = len(vs); h = [v / 2 for v in s]
            for (dx, dy, dz) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
                vs.append((c[0] + dx * h[0], c[1] + dy * h[1], c[2] + dz * h[2]))
            for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): fs.append(tuple(k + i for i in q))
        for _ in range(n):
            x = r.uniform(x0 - pad, x1 + pad); y = r.uniform(y0 - pad + (0 if dense else 40), y1 + pad + 40)
            for k in range(r.randint(2, 4)):
                box((round(x + r.uniform(-6, 6)), round(y + r.uniform(-3, 3)), z + r.choice((0, 0, 1, -1))),
                    (r.choice(sizes[0]), r.choice(sizes[1]), 2.0))
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); me.materials.append(m)
        ob = link(bpy.data.objects.new(name, me))
        return ob

    def key(self, f, preset, **over):
        p = dict(PRESETS[preset]); p.update(over); self._keys[int(f)] = p

    def lightning(self, frames, energy=9.0, bolt=True, bolt_top=None, seed=6):
        self.flashes += list(frames); self._bolt = (bolt, bolt_top, seed, energy)

    def wet(self, f, amount): self._wet[int(f)] = float(amount)

    def drift(self, v=(1.2, 0.3)): self.drift_v = v

    def finish(self, n, start=1):
        for f, p in sorted(self._keys.items()):
            self.zen.outputs[0].default_value = (*c8(p["zen"]), 1); self.zen.outputs[0].keyframe_insert("default_value", frame=f)
            self.hor.outputs[0].default_value = (*c8(p["hor"]), 1); self.hor.outputs[0].keyframe_insert("default_value", frame=f)
            self.sl.default_value = p["sl"]; self.sl.keyframe_insert("default_value", frame=f)
            self.sc.default_value = p["sc"]; self.sc.keyframe_insert("default_value", frame=f)
            self.sun_d.energy = p["sun"]; self.sun_d.keyframe_insert("energy", frame=f)
            self.sun_d.color = c8(p["rgb"]); self.sun_d.keyframe_insert("color", frame=f)
            try: self.sun_d.angle = R(p["ang"]); self.sun_d.keyframe_insert("angle", frame=f)
            except Exception: pass
            self.sun.rotation_euler = tuple(R(a) for a in p["rot"]); self.sun.keyframe_insert("rotation_euler", frame=f)
            self.disc_s.default_value = 7.0 * p["disc"]; self.disc_s.keyframe_insert("default_value", frame=f)
            self.cloud_col.default_value = (*c8(p["cloud"]), 1); self.cloud_col.keyframe_insert("default_value", frame=f)
            self.cloud_em.default_value = 0.12 * (1 - p["deck"]); self.cloud_em.keyframe_insert("default_value", frame=f)
            if self.deck is not None:
                self.deck_col.default_value = (*c8(p["cloud"]), 1); self.deck_col.keyframe_insert("default_value", frame=f)
                self.deck_a.default_value = p["deck"]; self.deck_a.keyframe_insert("default_value", frame=f)
        if self.disc is not None:
            gold = [f for f, p in self._keys.items() if p["disc"] > 1.3]
            for f, p in sorted(self._keys.items()):
                s = 26 * (1.5 if p["disc"] > 1.3 else 1.0); self.disc.scale = (s, s, 0.5); self.disc.keyframe_insert("scale", frame=f)
        if self.deck is not None:                                 # hide the deck while fully transparent (render cost)
            last = None
            for f in range(start, n + 1):
                a = self._deck_at(f); v = a > 0.01
                if v != last: self.deck.hide_render = not v; self.deck.keyframe_insert("hide_render", frame=f); last = v
            set_interp(self.deck, "CONSTANT", "hide_render")
        if self.drift_v and self.clouds is not None:
            for ob, k in ((self.clouds, 1.0), (self.deck, 1.4)):
                if ob is None: continue
                key_vec(ob, "location", [start, n], [(0, 0, 0), (self.drift_v[0] * k * (n - start) / FPS, self.drift_v[1] * k * (n - start) / FPS, 0)])
        if self._wet: self._apply_wet()
        if self.flashes: self._lightning(n)
        return self

    def _deck_at(self, f):
        ks = sorted(self._keys.items())
        if f <= ks[0][0]: return ks[0][1]["deck"]
        for (a, pa), (b, pb) in zip(ks, ks[1:]):
            if f <= b: return max(pa["deck"], pb["deck"])
        return ks[-1][1]["deck"]

    def _apply_wet(self):
        for tex in WET_TEX:
            for nm in ("b4_" + tex, "b36_" + tex):
                m = bpy.data.materials.get(nm)
                if not m or not m.use_nodes: continue
                n = m.node_tree.nodes; l = m.node_tree.links; b = n.get("Principled BSDF")
                if b is None: continue
                if "wetmul" not in n:
                    t = [x for x in n if x.type == "TEX_IMAGE"][0]
                    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else t.outputs["Color"]
                    mul = n.new("ShaderNodeMix"); mul.name = "wetmul"; mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
                    l.new(src, mul.inputs[6]); mul.inputs[7].default_value = (0.72, 0.72, 0.74, 1); l.new(mul.outputs[2], b.inputs["Base Color"])
                mul = n["wetmul"]
                r0 = 0.88 if tex not in ("leaves",) else 0.85
                for f, a in sorted(self._wet.items()):
                    mul.inputs[0].default_value = a; mul.inputs[0].keyframe_insert("default_value", frame=f)
                    rmin = 0.62 if tex in ("grass_top", "grass", "leaves", "tallgrass") else 0.4      # grass never turns into a mirror
                    b.inputs["Roughness"].default_value = r0 + (rmin - r0) * a; b.inputs["Roughness"].keyframe_insert("default_value", frame=f)
                    try:
                        b.inputs["Specular IOR Level"].default_value = 0.12 + 0.3 * a; b.inputs["Specular IOR Level"].keyframe_insert("default_value", frame=f)
                    except Exception: pass

    def _lightning(self, n):
        bolt, top, seed, E = self._bolt
        L = bpy.data.lights.new("lightning36", "SUN"); L.color = c8((214, 222, 255))
        try: L.angle = R(6)
        except Exception: pass
        lo = link(bpy.data.objects.new("lightning36", L)); lo.rotation_euler = (R(30), 0, R(160))
        keys = {1: 0.0}
        for f0 in self.flashes:
            for k, v in ((-1, 0.0), (0, E), (1, E * 0.6), (2, E * 0.05), (3, 0.0), (4, E * 0.75), (5, E * 0.25), (7, E * 0.04), (9, 0.0)):
                keys[f0 + k] = max(keys.get(f0 + k, 0.0), v)
        for f, v in sorted(keys.items()):
            if 1 <= f <= n: L.energy = v; L.keyframe_insert("energy", frame=f)
        set_interp(L, "LINEAR")
        # sky flash (camera strength spike) on top of the preset keys
        FL = ((-1, 1.0), (0, 2.4), (1, 1.8), (2, 1.05), (3, 1.0), (4, 2.1), (5, 1.35), (7, 1.0))
        want = {}
        for f0 in self.flashes:                                   # read ALL base values before inserting any key
            for k, mult in FL:
                f = f0 + k
                if 1 <= f <= n: want[f] = max(want.get(f, 0.0), mult)
        base = {}
        for f in want: S().frame_set(f); base[f] = self.sc.default_value
        for f in sorted(want):
            self.sc.default_value = base[f] * want[f]; self.sc.keyframe_insert("default_value", frame=f)
        S().frame_set(1)
        if bolt:
            x0, x1, y0, y1 = self.area
            top = V(top) if top else V(((x0 + x1) / 2 - 20, y1 + 20, 60))
            b = _bolt(top, 52, seed)
            b.hide_render = True; b.keyframe_insert("hide_render", frame=1)
            for f0 in self.flashes:
                b.hide_render = False; b.keyframe_insert("hide_render", frame=f0)
                b.hide_render = True; b.keyframe_insert("hide_render", frame=f0 + 3)
                b.hide_render = False; b.keyframe_insert("hide_render", frame=f0 + 4)
                b.hide_render = True; b.keyframe_insert("hide_render", frame=f0 + 7)
            set_interp(b, "CONSTANT", "hide_render")
            self.bolt = b


def _bolt(top, length=50, seed=1, strength=60.0):
    """blocky lightning bolt (emissive boxes), visible to camera only"""
    r = random.Random(seed); m, st, al = mat_emit_alpha("bolt36", (225, 232, 255), strength, 1.0)
    vs, fs = [], []
    def box(c, s):
        k = len(vs); h = [v / 2 for v in s]
        for (dx, dy, dz) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            vs.append((c[0] + dx * h[0], c[1] + dy * h[1], c[2] + dz * h[2]))
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): fs.append(tuple(k + i for i in q))
    p = V(top)
    for k in range(int(length / 3)):
        q = p + V((r.uniform(-2.2, 2.2), r.uniform(-1.0, 1.0), -3.0)); box(tuple((p + q) / 2), (0.8, 0.8, (q - p).length))
        if r.random() < 0.18:
            bq = q + V((r.uniform(-5, 5), 0, -r.uniform(3, 6))); box(tuple((q + bq) / 2), (0.45, 0.45, (bq - q).length))
        p = q
    me = bpy.data.meshes.new("bolt36"); me.from_pydata(vs, [], fs); me.update(); me.materials.append(m)
    ob = link(bpy.data.objects.new("bolt36", me)); ob.visible_shadow = False
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        try: setattr(ob, a, False)
        except Exception: pass
    return ob
