"""v5 core: scene reset, clean flat materials, block-texture materials, camera, render setup (Minecraft GAME look, no filters)."""
import bpy, math, os, random
import mathutils
V = mathutils.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets") + os.sep
BA = A + "blk" + os.sep
FPS = 24
MATS = {}


def S(): return bpy.context.scene
def R(d): return math.radians(d)
def c8(c): return tuple((v / 255.0) ** 2.2 for v in c)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def smoother(t): t = max(0.0, min(1.0, t)); return t * t * t * (t * (t * 6 - 15) + 10)
def lerp(a, b, t): return a + (b - a) * t


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = S(); s.render.fps = FPS
    return s


def link(o):
    S().collection.objects.link(o); return o


def FLAT(name, rgb, rough=0.62, spec=0.25):
    """clean flat colour, no texture/noise"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c8(rgb), 1)
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    m.diffuse_color = (*c8(rgb), 1)
    MATS[name] = m; return m


def CHECK(name, rgb1, rgb2, size, rough=0.65):
    """clean 2-tone large check in REST space (does not swim when the limb bends) - needs obj.add_rest_position_attribute"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "rest_position"
    ck = n.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 1.0 / size
    ck.inputs["Color1"].default_value = (*c8(rgb1), 1); ck.inputs["Color2"].default_value = (*c8(rgb2), 1)
    l.new(at.outputs["Vector"], ck.inputs["Vector"]); l.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = 0.25
    except Exception: pass
    MATS[name] = m; return m


def _img(file):
    im = bpy.data.images.get(os.path.basename(file))
    if im is None: im = bpy.data.images.load(file)
    return im


def SHEET(name, file, opaque=False):
    """pixel sheet (16x16 upscaled) with alpha cut-out; used for faces / expressions / pupils / blink"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _img(file); t.interpolation = "Closest"
    t.extension = "CLIP"
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    try: b.inputs["Specular IOR Level"].default_value = 0.2
    except Exception: pass
    if not opaque:
        out = n["Material Output"]; tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
        l.new(t.outputs["Alpha"], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], out.inputs["Surface"])
        try: m.blend_method = "CLIP"
        except Exception: pass
    MATS[name] = m; return m


def BLK(name, file, tint=(1, 1, 1), rough=0.88, alpha=1.0, spec=0.15, emit=0.0):
    """Minecraft-like block face texture (UV 0..1 per face), crisp pixels"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _img(BA + file + ".png"); t.interpolation = "Closest"
    src = t.outputs["Color"]
    if tuple(tint) != (1, 1, 1):
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        l.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); src = mx.outputs[2]
    l.new(src, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    if emit > 0:
        l.new(src, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.blend_method = "BLEND"
        except Exception: pass
    MATS[name] = m; return m


def WATER(name="water"):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = _img(BA + "water.png"); t.interpolation = "Closest"
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    l.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (0.75, 0.95, 1.1, 1)
    l.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.06; b.inputs["Alpha"].default_value = 0.82
    try: b.inputs["Specular IOR Level"].default_value = 0.5
    except Exception: pass
    try: m.blend_method = "BLEND"
    except Exception: pass
    MATS[name] = m; return m


# ------------------------------------------------------------------ sky + light
def sky(zenith=(96, 170, 236), horizon=(236, 242, 246), light_strength=0.55, cam_strength=1.0):
    """gradient sky. Camera rays see it at cam_strength, lighting uses light_strength (keeps characters from clipping)."""
    w = bpy.data.worlds.new("v5sky"); S().world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    bg = n["Background"]; out = n["World Output"]
    tc = n.new("ShaderNodeTexCoord"); nv = n.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"
    l.new(tc.outputs["Generated"], nv.inputs[0]); sp = n.new("ShaderNodeSeparateXYZ"); l.new(nv.outputs[0], sp.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*c8(horizon), 1)
    cr.elements[1].position = 0.45; cr.elements[1].color = (*c8(zenith), 1)
    l.new(sp.outputs[2], ramp.inputs[0])
    bg2 = n.new("ShaderNodeBackground"); l.new(ramp.outputs[0], bg.inputs["Color"]); l.new(ramp.outputs[0], bg2.inputs["Color"])
    bg.inputs["Strength"].default_value = light_strength; bg2.inputs["Strength"].default_value = cam_strength
    lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(bg.outputs[0], mx.inputs[1]); l.new(bg2.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs["Surface"])
    return w


def sun(rot_deg=(50, 0, -35), energy=2.6, rgb=(255, 246, 232), angle=3.0):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = energy; d.color = c8(rgb)
    try: d.angle = R(angle)
    except Exception: pass
    o = link(bpy.data.objects.new("sun", d)); o.rotation_euler = tuple(R(a) for a in rot_deg); return o


# ------------------------------------------------------------------ camera
class Cam:
    """camera with track target; at(f, loc, look) keys; keys are smoothed (auto-clamped bezier)"""
    def __init__(self, lens=30):
        self.d = bpy.data.cameras.new("cam"); self.d.lens = lens; self.d.clip_end = 600; self.d.clip_start = 0.05
        self.d.sensor_fit = "AUTO"; self.d.dof.use_dof = False
        self.o = link(bpy.data.objects.new("cam", self.d)); S().camera = self.o
        self.t = link(bpy.data.objects.new("camtgt", None))
        c = self.o.constraints.new("TRACK_TO"); c.target = self.t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"

    def at(self, f, loc, look, lens=None):
        self.o.location = loc; self.o.keyframe_insert("location", frame=f)
        self.t.location = look; self.t.keyframe_insert("location", frame=f)
        if lens: self.d.lens = lens; self.d.keyframe_insert("lens", frame=f)

    def finish(self, handheld=0.0, seed=3, end=120):
        """smooth all camera keys; optional very gentle handheld drift (blocks)"""
        for o in (self.o, self.t, self.d):
            ad = o.animation_data
            if not ad or not ad.action: continue
            for fc in fcurves(o):
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        if handheld > 0:
            rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
            base = {}
            for f in range(1, end + 1):
                S().frame_set(f); base[f] = V(self.t.location)
            for f in range(1, end + 1, 2):
                t = f / FPS
                off = V((math.sin(t * 0.9 + ph[0]) + 0.5 * math.sin(t * 2.1 + ph[1]),
                         0, math.sin(t * 1.1 + ph[2]) + 0.5 * math.sin(t * 2.6 + ph[3]))) * handheld
                self.t.location = base[f] + off; self.t.keyframe_insert("location", frame=f)


def fcurves(o):
    """all fcurves of an ID's action (Blender 4.x and 5.x layered actions)"""
    ad = getattr(o, "animation_data", None)
    if not ad or not ad.action: return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        pass
    out = []
    try:
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out.extend(cb.fcurves)
    except Exception:
        pass
    return out


def setup_render(W, H, spp, start=1, end=120, motion_blur=0.35, persistent=True):
    s = S(); r = s.render; r.engine = "CYCLES"
    s.cycles.device = "CPU"; s.cycles.samples = spp
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02; s.cycles.adaptive_min_samples = 16
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    try: s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception: pass
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4; s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    try: s.cycles.blur_glossy = 1.0
    except Exception: pass
    s.cycles.filter_width = 1.2
    s.frame_start = start; s.frame_end = end
    r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100
    r.use_persistent_data = persistent
    r.use_motion_blur = motion_blur > 0; r.motion_blur_shutter = motion_blur
    try: r.motion_blur_position = "CENTER"
    except Exception: pass
    # GAME look: no filters / grade / contrast look
    s.view_settings.view_transform = "Standard"
    try: s.view_settings.look = "None"
    except Exception: pass
    s.view_settings.exposure = 0.0; s.view_settings.gamma = 1.0
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
    try: r.image_settings.color_depth = "8"
    except Exception: pass
    s.render.threads_mode = "AUTO"


def set_blk_dir(sub):
    """switch block texture folder (e.g. 'blk2' = v5.1 toy textures)"""
    global BA
    BA = A + sub + os.sep
