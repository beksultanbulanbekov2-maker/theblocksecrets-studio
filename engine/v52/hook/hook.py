"""MS35 HOOK TEST (script v4) - 10 s horror hook, 1920x1080, 24 fps, 240 frames.
Frames 1-216 are rendered by Cycles; 217-240 = black + caption "NEXT MORNING" (added by Blender's sequencer).
Night foggy spruce forest. Kai alone with a flashlight and a camera on a strap. An AMBER lantern swings in the fog and lures him;
his flashlight flickers out, amber light in his glasses, eyes half-close (entranced); he walks toward it while two WHITE eyes open
in the fog behind him and rush closer; the camera strap slips; crash zoom onto the white eyes + a long dark arm reaching (stinger);
the amber light dies, Kai is gone, his camera lies in the mud with a blinking red REC dot.
The cold horror grade is a Blender compositor node tree (setup_grade) so the RTX render looks like the server stills.
usage (server QC): python hook.py -- OUTDIR W H SPP [frames=1,13,25 | all]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if not os.path.exists(os.path.join(HERE, "core.py")): sys.path.insert(1, os.path.dirname(HERE))
import bpy
from mathutils import Vector as V, Quaternion, Matrix, Euler
import core
from core import *
from rig import Char
from anim import Perf, keyc
import world as W
import s53 as S5
from h35 import fog, plight, god_rays, night_sky, moonlight, spruce

W.STYLE53 = True
N_REND = 216
N_TOTAL = 240
SHOTS = [(1, 48), (49, 84), (85, 120), (121, 156), (157, 168), (169, 192), (193, 216)]
K_START, K_STOP, K_END = (0.3, 1.4), (0.3, 7.3), (-0.75, 9.4)
LANTERN = V((-4.5, 17.0, 1.75))
FL_OFF = (96, 106)            # flashlight flicker window (dead after)
HB_S = 1.3
HB_P0, HB_P1, HB_P2 = (6.6, -2.5), (0.75, 5.4), (0.65, 5.9)
HB_SHOW, EYES_OPEN = 122, (125, 127)
KAI_GONE = 169
LAN_DIE = 205
STINGER_F = 170
MUD_CAM = (-0.55, 9.55)
ARM_RZ = float(os.environ.get('ARM_RZ', '-18'))
CPROP = None


def ease(t): return smoother(max(0.0, min(1.0, t)))


def mat(name, rgb, rough=0.6, emit=0.0, ergb=None, spec=0.3, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = spec
    except Exception: pass
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*c8(ergb or rgb), 1); b.inputs["Emission Strength"].default_value = emit
    return m


def bsdf(m): return m.node_tree.nodes["Principled BSDF"]


def key_sock(sock, keys):
    for f, v in keys:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)


def interp(idb, mode, path=None):
    for fc in fcurves(idb):
        if path is None or fc.data_path.endswith(path):
            for k in fc.keyframe_points: k.interpolation = mode


def show_range(obs, f_on, f_off=None):
    for o in obs:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
        if f_on > 1:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=f_on - 1)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=f_on)
        if f_off:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=f_off)
        interp(o, "CONSTANT", "hide_render")


# ------------------------------------------------------------------ forest set
def keep_out():
    pts = []
    for u in [i / 12 for i in range(13)]:
        pts.append((K_START[0] + (K_STOP[0] - K_START[0]) * u, K_START[1] - 3 + (K_STOP[1] - K_START[1] + 3) * u, 2.6))
    for u in [i / 6 for i in range(7)]:
        pts.append((K_STOP[0] + (K_END[0] - K_STOP[0]) * u, K_STOP[1] + (K_END[1] - K_STOP[1]) * u, 2.6))
    for u in [i / 10 for i in range(11)]:                                 # Herobrine's rush lane
        pts.append((HB_P0[0] + (HB_P1[0] - HB_P0[0]) * u, HB_P0[1] + (HB_P1[1] - HB_P0[1]) * u, 2.4))
    for u in [i / 8 for i in range(9)]:                                   # sight line Kai -> lantern
        pts.append((K_STOP[0] + (LANTERN.x - K_STOP[0]) * u, K_STOP[1] + (LANTERN.y - K_STOP[1]) * u, 2.2))
    pts += [(MUD_CAM[0], MUD_CAM[1] - 0.5, 1.3), (3.1, 7.8, 3.0), (-1.9, 13.2, 3.0), (LANTERN.x, LANTERN.y, 3.0), (0.4, 8.6, 2.6), (-0.2, 8.6, 2.0)]
    return pts


def s4_lane(x, y):
    # shot-4 sight line: camera -> Kai's walk; no grass sprites in front of his feet
    def seg(ax, ay, bx, by):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(x - ax - t * dx, y - ay - t * dy)
    c = (-1.2, 12.6)
    return min(seg(c[0], c[1], K_STOP[0], K_STOP[1]), seg(c[0], c[1], K_END[0], K_END[1]), seg(K_STOP[0], K_STOP[1], K_END[0], K_END[1])) < 1.5


def build_forest():
    vx = W.Vox(); r = random.Random(23)
    W.ground(vx, -40, 40, -26, 60)
    path_x = lambda y: 0.3 + 0.9 * math.sin(y * 0.11)
    for y in range(-26, 40):                                                 # muddy trail
        for dx in (-1, 0, 1):
            x = int(math.floor(path_x(y) + dx))
            vx.set(x, y, -1, "path" if r.random() < 0.7 else "dirt")
    ko = keep_out(); taken = []
    def free(x, y, rad=0.0):
        return all(math.hypot(x + 0.5 - a, y + 0.5 - b) > rr + rad for (a, b, rr) in ko)
    for _ in range(900):
        x, y = r.randint(-34, 34), r.randint(-24, 56)
        if not free(x, y, 1.6): continue
        if any(abs(x - a) < 3 and abs(y - b) < 3 for (a, b) in taken): continue
        taken.append((x, y)); spruce(vx, x, y, r.randint(10, 17), 0, seed=r.randint(0, 9999))
    for (x, y) in ((-3, 3), (3, 12), (-5, 10), (4, 2)):                       # bare dead trunks near the trail (framing)
        if free(x, y, 0.6):
            for z in range(0, r.randint(5, 8)): vx.set(x, y, z, "spruce_log")
            vx.set(x + 1, y, 3, "spruce_log"); vx.set(x - 1, y, 5, "spruce_log")
    vx.build("world")
    sp = W.Sprites()
    for _ in range(1600):
        x, y = r.randint(-20, 20), r.randint(-14, 34)
        if vx.get(x, y, 0) is None and vx.get(x, y, -1) == "grass" and free(x, y, -1.6) and not s4_lane(x + 0.5, y + 0.5) and math.hypot(x + 0.5 - MUD_CAM[0], y + 0.5 - MUD_CAM[1] + 0.4) > 1.6:
            sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), 0, "tallgrass", 1.0, r.uniform(0.5, 1))
    sp.build("grass_sprites")
    # mud puddles on the trail (glossy dark), one under the dropped camera
    pm = mat("mud_puddle", (16, 13, 10), 0.08, spec=0.9); d = W.Decor()
    for (cx, cy, sx, sy) in ((0.4, 4.2, 1.2, 0.8), (-0.3, 9.6, 1.6, 1.1), (0.9, 12.8, 0.9, 0.7), (0.0, -2.0, 1.4, 0.9)):
        d.box((cx, cy, 0.004), (sx, sy, 0.006), pm)
    d.build("puddles")
    return vx


# ------------------------------------------------------------------ props
def herobrine():
    """OUR design: tall charcoal hooded cloak (pointed hood, sloped shoulders, flared ragged hem), violet trim, slate face
    deep in the hood, glowing white eyes, a long thin dark arm with four long grey fingers that can reach"""
    s = HB_S; H = 2.3 * s
    d = W.Decor(); cl = FLAT("hb_cloak", (40, 40, 50), 0.8, 0.15); cl2 = FLAT("hb_cloak2", (22, 22, 28), 0.9, 0.08)
    tr = mat("hb_trim", (120, 50, 200), 0.55, 0.45, (140, 40, 255))
    fc = FLAT("hb_face", (96, 102, 116), 0.9, 0.06)
    # cloak: stacked tiers, widest at the ground (flare), narrow at the chest
    tiers = [(0.00, 0.22, 1.30, 0.80), (0.22, 0.48, 1.16, 0.72), (0.48, 0.80, 1.02, 0.64), (0.80, 1.15, 0.92, 0.58),
             (1.15, 1.45, 0.86, 0.54)]
    for (z0, z1, w, dd) in tiers:
        d.box((0, 0, (z0 + z1) / 2 * s), (w * s, dd * s, (z1 - z0) * s), cl)
    # ragged hem: uneven strips hanging below the lowest tier edge
    r = random.Random(9)
    for k in range(9):
        x = (-0.6 + k * 0.15) * s; hgt = r.uniform(0.06, 0.2) * s
        d.box((x, -0.36 * s, hgt / 2), (0.12 * s, 0.1 * s, hgt), cl2)
        d.box((x, 0.36 * s, hgt / 2), (0.12 * s, 0.1 * s, hgt), cl2)
    # sloped shoulders (stepped), chest
    d.box((0, 0, 1.55 * s), (0.82 * s, 0.5 * s, 0.2 * s), cl)
    d.box((0, 0, 1.68 * s), (0.66 * s, 0.46 * s, 0.1 * s), cl)
    d.box((0, 0, 1.76 * s), (0.5 * s, 0.42 * s, 0.08 * s), cl)
    # hood: hollow shell (back, top, sides) + shrinking peak leaning back; slate face recessed inside, brim forward
    hz = 1.98 * s
    d.box((0, 0.24 * s, hz), (0.6 * s, 0.14 * s, 0.46 * s), cl)                         # back
    d.box((0, -0.02 * s, hz + 0.19 * s), (0.6 * s, 0.56 * s, 0.1 * s), cl)              # top
    for sx in (-1, 1): d.box((0.26 * sx * s, -0.02 * s, hz - 0.02 * s), (0.08 * s, 0.56 * s, 0.46 * s), cl)   # sides
    d.box((0, 0.03 * s, hz + 0.3 * s), (0.42 * s, 0.46 * s, 0.14 * s), cl)              # pointed peak (stepped)
    d.box((0, 0.07 * s, hz + 0.43 * s), (0.26 * s, 0.32 * s, 0.13 * s), cl)
    d.box((0, 0.11 * s, hz + 0.55 * s), (0.12 * s, 0.18 * s, 0.12 * s), cl)
    d.box((0, -0.27 * s, hz + 0.17 * s), (0.6 * s, 0.06 * s, 0.07 * s), cl)              # brim
    d.box((0, 0.0, hz - 0.04 * s), (0.44 * s, 0.4 * s, 0.4 * s), fc)                    # face block, front at y=-0.2s
    d.box((0, -0.2 * s, hz - 0.21 * s), (0.44 * s, 0.1 * s, 0.06 * s), cl2)             # dark collar under the face
    # violet trim: hood edge + cloak front opening + hem line
    d.box((0, -0.31 * s, hz + 0.21 * s), (0.62 * s, 0.02, 0.025 * s), tr)
    for sx in (-1, 1):
        d.box((0.3 * sx * s, -0.31 * s, hz - 0.02 * s), (0.025 * s, 0.02, 0.48 * s), tr)
        d.box((0.1 * sx * s, -0.28 * s, 1.55 * s), (0.03 * s, 0.02, 0.2 * s), tr)
        for (z0, z1, w, dd) in tiers:
            d.box((0.1 * sx * s + 0.02 * sx * s * z0, -dd / 2 * s - 0.012, (z0 + z1) / 2 * s), (0.03 * s, 0.02, (z1 - z0) * s), tr)
    d.box((0, -0.41 * s, 0.05 * s), (1.3 * s, 0.02, 0.03 * s), tr)
    d.box((-0.47 * s, 0, 1.15 * s), (0.17 * s, 0.2 * s, 0.75 * s), cl)                   # left sleeve hanging
    ob = d.build("herobrine")
    em = mat("hb_eye", (255, 255, 255), 0.5, 0.0)
    e = W.Decor()
    for x in (-0.1, 0.1): e.box((x * s, -0.205 * s, 0), (0.08 * s, 0.02, 0.045 * s), em)
    eo = e.build("hb_eyes"); eo.parent = ob; eo.location = (0, 0, hz + 0.02 * s)
    gl = bpy.data.lights.new("hb_eyeglow", "POINT"); gl.color = (0.9, 0.95, 1.0); gl.shadow_soft_size = 0.04; gl.energy = 0.0
    go = link(bpy.data.objects.new("hb_eyeglow", gl)); go.parent = ob; go.location = (0, -0.32 * s, hz + 0.02 * s)
    # cold rim light behind him (moon in the fog): catches the hood peak, shoulders, trim
    rl = bpy.data.lights.new("hb_rim", "SPOT"); rl.color = c8((150, 165, 240)); rl.energy = 350; rl.spot_size = R(40); rl.spot_blend = 0.5
    rl.shadow_soft_size = 0.4
    ro = link(bpy.data.objects.new("hb_rim", rl)); ro.parent = ob; ro.location = (0.6 * s, 2.6 * s, 3.2 * s)
    ro.rotation_euler = (V((0, -2.6, -2.0)).to_track_quat("-Z", "Y")).to_euler()
    # cold glow in the fog right behind him: dark silhouette against a halo
    bl = bpy.data.lights.new("hb_back", "POINT"); bl.color = c8((120, 140, 210)); bl.energy = 140; bl.shadow_soft_size = 0.6
    bo = link(bpy.data.objects.new("hb_back", bl)); bo.parent = ob; bo.location = (0, 1.6 * s, 1.9 * s)
    # right arm: thin long sleeve, grey hand, four separate long fingers (pivot at the shoulder, hangs along -Z)
    a = W.Decor(); hd = FLAT("hb_hand", (88, 90, 100), 0.75, 0.12)
    a.box((0, 0, -0.62 * s), (0.14 * s, 0.16 * s, 1.24 * s), cl)
    a.box((0, 0, -1.22 * s), (0.155 * s, 0.175 * s, 0.04 * s), tr)
    a.box((0, 0, -1.33 * s), (0.12 * s, 0.07 * s, 0.18 * s), hd)
    for k, x in enumerate((-0.05, -0.017, 0.017, 0.05)):
        ln = (0.36, 0.42, 0.44, 0.34)[k]
        a.box((x * s, 0, -1.42 * s - ln * s / 2), (0.022 * s, 0.03 * s, ln * s), hd)
    ao = a.build("hb_arm"); ao.parent = ob; ao.location = (0.47 * s, 0, 1.62 * s)
    return ob, eo, em, gl, ao, H


def lantern_amber():
    d = W.Decor(); fr = mat("lan_iron", (38, 36, 34), 0.45); gm = mat("lan_glow", (255, 150, 40), 0.5, 9.0, (255, 140, 30))
    d.box((0, 0, -0.42), (0.2, 0.2, 0.2), gm)
    for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): d.box((0.105 * x, 0.105 * y, -0.42), (0.03, 0.03, 0.25), fr)
    d.box((0, 0, -0.29), (0.25, 0.25, 0.04), fr); d.box((0, 0, -0.55), (0.25, 0.25, 0.04), fr)
    d.box((0, 0, -0.14), (0.02, 0.02, 0.28), fr)                                            # chain up into the dark
    ob = d.build("amber_lantern"); ob.visible_shadow = False; ob.location = LANTERN + V((0, 0, 0.42))
    Ld = bpy.data.lights.new("amber_light", "POINT"); Ld.color = c8((255, 150, 50)); Ld.shadow_soft_size = 0.08
    lo = link(bpy.data.objects.new("amber_light", Ld)); lo.parent = ob; lo.location = (0, 0, -0.42)
    return ob, Ld, gm


def flashlight():
    d = W.Decor(); body = mat("fl_body", (60, 62, 70), 0.4); lens = mat("fl_lens", (240, 240, 230), 0.2, 6.0)
    d.box((0, 0.07, 0), (0.06, 0.2, 0.06), body); d.box((0, -0.04, 0), (0.08, 0.04, 0.08), body)
    d.box((0, -0.062, 0), (0.06, 0.006, 0.06), lens)
    ob = d.build("flashlight")
    Ld = bpy.data.lights.new("flash_beam", "SPOT"); Ld.color = c8((235, 240, 255)); Ld.spot_size = R(30); Ld.spot_blend = 0.45
    Ld.shadow_soft_size = 0.02
    lo = link(bpy.data.objects.new("flash_beam", Ld)); lo.parent = ob; lo.location = (0, -0.07, 0); lo.rotation_euler = (R(90), 0, 0)
    return ob, Ld, lens


def cam_prop(name="kai_camera"):
    d = W.Decor(); body = mat(name + "_body", (85, 86, 94), 0.4); grey = mat(name + "_grey", (90, 92, 100), 0.4)
    glass = mat(name + "_glass", (20, 30, 40), 0.05, spec=1.0)
    rec = mat(name + "_rec", (255, 20, 20), 0.4, 0.0, (255, 10, 10))
    d.box((0, 0, 0), (0.17, 0.08, 0.11), body); d.box((0, -0.06, -0.005), (0.075, 0.05, 0.075), grey)
    d.box((0, -0.087, -0.005), (0.06, 0.006, 0.06), glass); d.box((0.06, -0.042, 0.04), (0.018, 0.006, 0.018), rec)
    d.box((-0.05, 0.0, 0.065), (0.05, 0.05, 0.02), grey)
    ob = d.build(name)
    return ob, rec


def glasses(ch):
    """round-ish pixel glasses parented to Kai's head (rest-space trick as the face planes)"""
    px = ch.px; fr = FLAT("glass_frame", (40, 34, 30), 0.5, 0.3)
    ln = mat("glass_lens", (200, 210, 220), 0.05, 0.0, (255, 150, 50), spec=1.0, alpha=0.15)
    try: ln.surface_render_method = "BLENDED"
    except Exception: pass
    d = W.Decor(); y = -4.2 * px; z = 27.0 * px
    for sx in (-1, 1):
        cx = 2.0 * sx * px
        d.box((cx, y, z + 1.3 * px), (3.0 * px, 0.25 * px, 0.4 * px), fr); d.box((cx, y, z - 1.3 * px), (3.0 * px, 0.25 * px, 0.4 * px), fr)
        d.box((cx - 1.5 * px, y, z), (0.4 * px, 0.25 * px, 3.0 * px), fr); d.box((cx + 1.5 * px, y, z), (0.4 * px, 0.25 * px, 3.0 * px), fr)
        d.box((cx, y - 0.05 * px, z), (2.6 * px, 0.08 * px, 2.2 * px), ln)
        d.box((4.0 * sx * px, -1.5 * px, z + 0.9 * px), (0.3 * px, 5.4 * px, 0.35 * px), fr)            # temples
    d.box((0, y, z + 0.6 * px), (1.0 * px, 0.25 * px, 0.35 * px), fr)
    ob = d.build("kai_glasses")
    ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = "head"
    bl = ch.arm.data.bones["head"]
    pm = ch.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))
    ob.matrix_parent_inverse = pm.inverted()
    return ob, ln


# ------------------------------------------------------------------ Kai performance
def build_kai():
    ch = Char("kai", K_START, 0, style="v53", skinvar="B")
    p = Perf(ch, N_REND, (K_START[0], K_START[1] - 1.4), 180, seed=11)
    p.walk(-14, 90, K_STOP, ts=10.5, lead="L")
    # flashlight forward in the right hand, camera hand relaxed; after the trance: both arms limp
    p.pose_layer([(1, 1), (108, 1), (124, 0)], lambda f: {"armR.fwd": 52, "armR.elbow": 26, "armR.abd": 4, "armR.twist": 0,
                                                          "armL.fwd": 14, "armL.elbow": 30, "armL.abd": 6})
    p.pose_layer([(110, 0), (126, 1), (N_REND, 1)], lambda f: {"armR.fwd": 10, "armR.elbow": 8, "armR.abd": 3,
                                                               "armL.fwd": 8, "armL.elbow": 6, "armL.abd": 3, "spine.pitch": 3})
    p.expr(1, "focus"); p.look(1, (0.3, 9.0, 1.0), 0.6)
    p.look(60, (LANTERN.x, LANTERN.y, LANTERN.z), 0.85)       # notices the amber light
    p.expr(58, "oh"); p.brow(58, 0.6)
    p.expr(98, "worried"); p.brow(98, 0.7)                     # flashlight dies
    p.expr(109, "sleepy"); p.brow(109, -0.2)                   # entranced
    p.accent({"head.roll": [(104, 0), (114, 7), (N_REND, 6)], "head.pitch": [(104, 0), (114, -4), (N_REND, -4)]})
    p.walk(124, 178, K_END, ts=15.0, lead="R")                 # walks toward the light, slow, dreamy
    p.blink(24); p.blink(72)
    p.bake()
    return ch, p


def deform(ch, bone, f_cache):
    """rest-space -> world deformation matrix of a bone at the current frame"""
    arm = ch.arm; pb = arm.pose.bones[bone]; bl = arm.data.bones[bone]
    return arm.matrix_world @ pb.matrix @ bl.matrix_local.inverted()


def track(ch, p, fl, cprop, strap):
    """per-frame: flashlight in the right hand (beam along Kai's facing, gentle sweep); camera on the chest + its strap; slip"""
    px = ch.px; hand = {}; chest = {}; head = {}
    for f in range(1, N_REND + 1):
        S().frame_set(f)
        hand[f] = ch.arm.matrix_world @ ch.arm.pose.bones["hand.R"].tail
        chest[f] = deform(ch, "chest", None)
        head[f] = deform(ch, "head", None) @ V((0, 0, 28.0 * px))
    for f in range(1, N_REND + 1):
        yw = p.Y(f); sw = 7 * math.sin(f * 0.11) + 3 * math.sin(f * 0.27)
        pitch = -10 + 3 * math.sin(f * 0.17)
        if f > FL_OFF[1]: pitch = keyc([(FL_OFF[1], -10), (126, -55)])(f)      # dead torch hangs down
        fl.location = hand[f] + V((0, 0, -0.02))
        fl.rotation_euler = Euler((R(pitch), 0, R(yw + 180 + (sw if f < FL_OFF[1] else 0))), "ZXY")
        fl.keyframe_insert("location", frame=f); fl.keyframe_insert("rotation_euler", frame=f)
        # camera on the left chest (rest space), strap from the camera to the left shoulder; slips 158-168
        s = ease((f - 158) / 9.0) if f >= 158 else 0.0
        loc_r = V((2.6 * px + 3.5 * px * s, -2.9 * px - 1.0 * px * s, 17.0 * px - 5.0 * px * s))
        M = chest[f]
        cprop.matrix_world = M @ Matrix.Translation(loc_r) @ Matrix.Rotation(R(-38 * s), 4, "Y") @ Matrix.Rotation(R(12 * s), 4, "X")
        cprop.keyframe_insert("location", frame=f); cprop.keyframe_insert("rotation_euler", frame=f)
        top_r = V((2.8 * px + 4.5 * px * s, -2.35 * px, 24.4 * px - 5.0 * px * s))
        a = M @ (loc_r + V((0, -0.3 * px, 0.055))); b = M @ top_r
        c = (a + b) / 2; dv = b - a
        strap.location = c; strap.rotation_mode = "QUATERNION"; strap.rotation_quaternion = dv.to_track_quat("Z", "Y")
        strap.scale = (1, 1, dv.length)
        strap.keyframe_insert("location", frame=f); strap.keyframe_insert("rotation_quaternion", frame=f); strap.keyframe_insert("scale", frame=f)
    for o in (fl, cprop, strap): interp(o, "LINEAR")
    return hand, chest, head


def strap_obj():
    d = W.Decor(); d.box((0, 0, 0), (0.05, 0.01, 1.0), FLAT("strap", (225, 212, 185), 0.8, 0.1))
    return d.build("kai_strap")


# ------------------------------------------------------------------ camera
def cam_rig():
    c = bpy.data.cameras.new("cam"); c.lens = 30; c.clip_end = 500; c.clip_start = 0.03; c.dof.use_dof = False
    c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36
    o = link(bpy.data.objects.new("cam", c)); S().camera = o; o.rotation_mode = "QUATERNION"
    return o, c


def look_q(loc, look, roll):
    d = V(look) - V(loc); q = d.to_track_quat("-Z", "Y")
    return q @ Quaternion((0, 0, 1), R(roll))


def hh(f, amp, rot, seed):
    t = f / 24.0; r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(6)]
    off = V((math.sin(t * 1.3 + ph[0]) + 0.5 * math.sin(t * 2.9 + ph[1]), 0.6 * math.sin(t * 1.1 + ph[2]),
             math.sin(t * 1.7 + ph[3]) + 0.4 * math.sin(t * 3.3 + ph[4]))) * amp
    return off, rot * math.sin(t * 1.5 + ph[5])


def cam_at(f, p, hb, head):
    P = p.P(f); yw = R(p.Y(f)); fw = V((math.sin(yw), -math.cos(yw), 0)); lf = V((math.cos(yw), math.sin(yw), 0))
    hp = V(head[f]) if f in head else V((P.x, P.y, 1.4))
    if f <= 48:                                     # 1: wide, fog, crane down a little; Kai walks in alone
        u = ease((f - 1) / 47)
        loc = V((2.7 - 0.15 * u, 8.6 - 0.4 * u, 2.1 - 0.5 * u)); look = V((0.25, 3.0 + 1.3 * u, 1.05)); lens = 26 + 3 * u
        o, rr = hh(f, 0.008, 0.25, 1); return loc + o, look, lens, -3 + rr
    if f <= 84:                                     # 2: Kai's eyes: the amber lantern swings in the fog
        u = ease((f - 49) / 35)
        loc = V((P.x, P.y, 1.42)) + fw * 0.28 + V((0, 0, 0.0))
        look = LANTERN + V((0.0, 0.0, -0.1)); lens = 30 + 14 * u
        o, rr = hh(f, 0.012, 0.6, 2); return loc + o, look + o * 3, lens, 2 + rr
    if f <= 120:                                    # 3: face close-up, flashlight dies, amber in the glasses, eyes half-close
        u = ease((f - 85) / 35)
        tl = (LANTERN.xy - V((P.x, P.y))).normalized(); dirc = (V((tl.x, tl.y, 0)) * 0.55 + fw * 0.45).normalized()
        loc = hp + dirc * (2.55 - 0.3 * u) + V((0, 0, 0.1 - 0.04 * u)); look = hp + V((0, 0, 0.02)); lens = 38 + 5 * u
        o, rr = hh(f, 0.004, 0.25, 3); return loc + o, look, lens, -4 + rr
    if f <= 156:                                    # 4: wide front: Kai walks toward the light; white eyes rush up behind him
        u = ease((f - 121) / 35)
        loc = V((-1.2 + 0.1 * u, 12.6 - 0.3 * u, 1.3 + 0.1 * u)); look = V((0.2, 6.3 + 0.9 * u, 1.45)); lens = 27 + 4 * u
        o, rr = hh(f, 0.006, 0.25, 4); return loc + o, look, lens, 4 + rr
    if f <= 168:                                    # 5: strap slipping off the shoulder (close, silence)
        u = ease((f - 157) / 11)
        cp = CPROP.matrix_world.to_translation()
        sh = hp + lf * 0.25 + V((0, 0, -0.45))
        loc = hp + fw * 1.45 + lf * 0.8 + V((0, 0, -0.1)); look = hp + lf * 0.1 + V((0, 0, -0.3 - 0.04 * u)); lens = 30
        o, rr = hh(f, 0.003, 0.2, 5); return loc + o, look, lens, 8 + rr
    hbh = V((hb.location.x, hb.location.y + 0.43, 2.3 * HB_S * 0.835))
    if f <= 192:                                    # 6: crash zoom on the white eyes, the arm reaches for the lens
        u = ease((f - 169) / 4.0); u2 = ease((f - 173) / 19.0)
        loc = V((0.45, 9.3 - 0.6 * u - 0.12 * u2, 2.05)); look = hbh + V((0, 0, -0.1 - 0.12 * u2)); lens = 16 + 18 * u
        o, rr = hh(f, 0.004, 0.3, 6)
        if 169 <= f <= 174: o += V((0.008, 0, 0.008)) * (1 if f % 2 else -1)
        return loc + o, look, lens, -5 + rr
    u = ease((f - 193) / 23)                        # 7: low in the mud: the dropped camera, REC blinking, amber light dies
    loc = V((-0.2 - 0.03 * u, 9.08 - 0.05 * u, 0.17)); look = V((-1.5, 12.0, -0.12)); lens = 27 + 2 * u
    o, rr = hh(f, 0.002, 0.15, 7); return loc + o, look, lens, -9 + rr


def key_camera(o, c, p, hb, head):
    for f in range(1, N_REND + 1):
        S().frame_set(f)
        loc, look, lens, roll = cam_at(f, p, hb, head)
        o.location = loc; o.rotation_quaternion = look_q(loc, look, roll); c.lens = lens
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); c.keyframe_insert("lens", frame=f)
    last = {b for (a, b) in SHOTS}
    for idb in (o, c):
        for fc in fcurves(idb):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT" if int(round(k.co.x)) in last else "LINEAR"


# ------------------------------------------------------------------ events
def animate_events(ch, p, hb, eyes, eye_m, eye_gl, harm, lan, lan_L, lan_m, fl_L, fl_lens, gl_lens, cprop, strap, glasses_ob):
    # amber lantern: slow "come here" swing (pendulum from the chain), soft flicker, dies at LAN_DIE
    r = random.Random(5)
    for f in range(1, N_REND + 1):
        a = 16 * math.sin(f * 0.105) * (1 if f < LAN_DIE else max(0, 1 - (f - LAN_DIE) / 10))
        lan.rotation_euler = (0, R(a), R(20)); lan.keyframe_insert("rotation_euler", frame=f)
        e = 160 * (1 + 0.05 * math.sin(f * 1.3) + r.uniform(-0.03, 0.03)); g = 9.0 * e / 160
        if f == LAN_DIE - 2: e, g = 60, 3.0
        if f == LAN_DIE - 1: e, g = 130, 7.0
        if f >= LAN_DIE: e, g = 0, 0
        lan_L.energy = e; lan_L.keyframe_insert("energy", frame=f)
        key_sock(bsdf(lan_m).inputs["Emission Strength"], [(f, g)])
    interp(lan, "LINEAR")
    # amber "spill" on Kai from the lantern direction (cheat fill, same colour), only while he faces the light
    am = bpy.data.lights.new("amber_fill", "POINT"); am.color = c8((255, 150, 50)); am.shadow_soft_size = 0.4
    ao = link(bpy.data.objects.new("amber_fill", am)); ao.location = (-1.9, 11.6, 1.9)
    for f, v in ((1, 0), (60, 0), (86, 14), (100, 26), (118, 34), (120, 34), (121, 20), (156, 22), (157, 10), (168, 10), (169, 0), (LAN_DIE - 1, 0)):
        am.energy = v; am.keyframe_insert("energy", frame=f)
    interp(am, "LINEAR")
    # flashlight: on, flicker, dead
    seq = {}
    for f in range(1, N_REND + 1): seq[f] = 160.0
    for f, m in zip(range(FL_OFF[0], FL_OFF[1] + 1), (0.6, 0.1, 0.9, 0.0, 0.0, 0.7, 0.05, 0.4, 0.0, 0.15, 0.0)): seq[f] = 160 * m
    for f in range(FL_OFF[1] + 1, N_REND + 1): seq[f] = 0.0
    for f, v in seq.items():
        fl_L.energy = v; fl_L.keyframe_insert("energy", frame=f)
        key_sock(bsdf(fl_lens).inputs["Emission Strength"], [(f, 6.0 * v / 160.0)])
    interp(fl_L, "CONSTANT")
    # amber glints in the glasses as he gets entranced
    key_sock(bsdf(gl_lens).inputs["Emission Strength"], [(1, 0.0), (96, 0.0), (112, 0.22), (156, 0.25), (157, 0.0)])
    # Herobrine: hidden until the eyes open in the fog, rushes up behind Kai, then reaches
    for f in range(1, N_REND + 1):
        if f < 126: q = V(HB_P0)
        elif f <= 154: q = V(HB_P0).lerp(V(HB_P1), ease((f - 126) / 28) ** 0.85)
        else: q = V(HB_P1).lerp(V(HB_P2), ease((f - 154) / 30))
        hb.location = (q.x, q.y, 0); hb.rotation_euler = (R(-6 * ease((f - 172) / 14)), 0, R(180 + 8 * ease((f - 126) / 28)))
        hb.keyframe_insert("location", frame=f); hb.keyframe_insert("rotation_euler", frame=f)
    interp(hb, "LINEAR")
    hbx = [bpy.data.objects[n] for n in ("hb_rim", "hb_eyeglow", "hb_back")]
    show_range([hb, eyes, harm] + hbx, HB_SHOW, LAN_DIE - 12)
    for o in [hb, eyes, harm] + hbx:                     # strap shot: keep the frame clean (he is right behind, off this angle)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=157)
        o.hide_render = False; o.keyframe_insert("hide_render", frame=169)
        interp(o, "CONSTANT", "hide_render")
    key_sock(bsdf(eye_m).inputs["Emission Strength"], [(1, 0.0), (EYES_OPEN[0] - 1, 0.0), (EYES_OPEN[0], 14.0), (EYES_OPEN[1], 22.0), (N_REND, 22.0)])
    key_sock(bsdf(eye_m).inputs["Base Color"], [(1, (0, 0, 0, 1)), (EYES_OPEN[0] - 1, (0, 0, 0, 1)), (EYES_OPEN[0], (1, 1, 1, 1))])
    for f, sz in ((EYES_OPEN[0] - 1, 0.06), (EYES_OPEN[0], 0.5), (EYES_OPEN[1], 1.0), (169, 1.0), (171, 1.35), (176, 1.2)):
        eyes.scale = (1, 1, sz); eyes.keyframe_insert("scale", frame=f)
    for f, v in ((1, 0.0), (EYES_OPEN[0] - 1, 0.0), (EYES_OPEN[1], 2.0), (169, 2.0), (171, 3.5), (180, 2.5)):
        eye_gl.energy = v; eye_gl.keyframe_insert("energy", frame=f)
    for f, (ax, sc) in ((1, (4, 1.0)), (170, (4, 1.0)), (176, (-62, 1.08)), (184, (-80, 1.06)), (192, (-82, 1.1))):
        harm.rotation_euler = (R(ax), 0, R(ARM_RZ)); harm.scale = (1, 1, sc)
        harm.keyframe_insert("rotation_euler", frame=f); harm.keyframe_insert("scale", frame=f)
    # Kai (and everything he carries) is gone from the crash zoom on
    kai_obs = [o for o in bpy.data.objects if (o.parent == ch.arm or o == ch.arm or (o.type == "MESH" and any(m.object == ch.arm for m in o.modifiers if m.type == "ARMATURE")))]
    kai_obs += [cprop, strap, glasses_ob]
    kai_obs += [o for o in bpy.data.objects if o.name.startswith("flashlight")]
    show_range(list(set(kai_obs)), 1, KAI_GONE)
    fl_L.energy = 0.0
    return kai_obs


def mud_camera():
    ob, rec = cam_prop("mud_camera")
    ob.location = (MUD_CAM[0], MUD_CAM[1], 0.04); ob.rotation_euler = (R(8), R(-82), R(35))
    show_range([ob], 193)
    for f in range(193, N_REND + 1):
        on = ((f - 193) // 8) % 2 == 0
        key_sock(bsdf(rec).inputs["Emission Strength"], [(f, 9.0 if on else 0.3)])
    key_sock(bsdf(rec).inputs["Emission Strength"], [(1, 0.3)])
    kl = bpy.data.lights.new("mud_key", "POINT"); kl.color = c8((130, 150, 210)); kl.shadow_soft_size = 0.3
    ko = link(bpy.data.objects.new("mud_key", kl)); ko.location = (0.5, 9.1, 0.9)
    for f, v in ((1, 0.0), (192, 0.0), (193, 22.0)):
        kl.energy = v; kl.keyframe_insert("energy", frame=f)
    interp(kl, "CONSTANT")
    rl = bpy.data.lights.new("rec_glow", "POINT"); rl.color = (1, 0.05, 0.05); rl.shadow_soft_size = 0.01
    ro = link(bpy.data.objects.new("rec_glow", rl)); ro.location = (MUD_CAM[0] + 0.05, MUD_CAM[1] - 0.12, 0.11)
    for f in range(1, N_REND + 1):
        rl.energy = (0.25 if (f >= 193 and ((f - 193) // 8) % 2 == 0) else 0.0); rl.keyframe_insert("energy", frame=f)
    interp(rl, "CONSTANT")
    return ob


# ------------------------------------------------------------------ grade (compositor)
def setup_grade():
    """cold horror grade (= the approved stills look) inside Blender's compositor:
    bloom on lights -> desaturate + teal multiply (warm amber keeps its colour) -> crush + contrast -> vignette"""
    s = S(); s.render.use_compositing = True
    v5 = hasattr(s, "compositing_node_group")
    if v5:
        ng = bpy.data.node_groups.new("hook_grade", "CompositorNodeTree"); s.compositing_node_group = ng
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        out_in = ng.nodes.new("NodeGroupOutput").inputs[0]
    else:
        s.use_nodes = True; ng = s.node_tree; ng.nodes.clear()
        out_in = ng.nodes.new("CompositorNodeComposite").inputs["Image"]
    n = ng.nodes; l = ng.links
    rl = n.new("CompositorNodeRLayers")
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
            m = n.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend
            if isinstance(fac, float): m.inputs[0].default_value = fac
            else: l.new(fac, m.inputs[0])
            (l.new(a, m.inputs[6]) if not isinstance(a, tuple) else setattr(m.inputs[6], "default_value", a))
            (l.new(b, m.inputs[7]) if not isinstance(b, tuple) else setattr(m.inputs[7], "default_value", b))
            return m.outputs[2]
        m = n.new("CompositorNodeMixRGB"); m.blend_type = blend
        if isinstance(fac, float): m.inputs[0].default_value = fac
        else: l.new(fac, m.inputs[0])
        (l.new(a, m.inputs[1]) if not isinstance(a, tuple) else setattr(m.inputs[1], "default_value", a))
        (l.new(b, m.inputs[2]) if not isinstance(b, tuple) else setattr(m.inputs[2], "default_value", b))
        return m.outputs[0]

    gl = n.new("CompositorNodeGlare")
    if v5:
        setv(gl, ["Type"], "Bloom"); setv(gl, ["Quality"], "High")
        setv(gl, ["Threshold"], 1.0); setv(gl, ["Strength"], 0.5); setv(gl, ["Size"], 0.6)
    else:
        gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 1.0; gl.size = 7; gl.mix = -0.5
    l.new(rl.outputs["Image"], inp(gl, ["Image"])); img = gl.outputs[0]
    sep = n.new("CompositorNodeSeparateColor"); l.new(img, inp(sep, ["Image"]))
    sub = n.new(MATH); sub.operation = "SUBTRACT"; l.new(sep.outputs[0], sub.inputs[0]); l.new(sep.outputs[2], sub.inputs[1])
    add = n.new(MATH); add.operation = "ADD"; l.new(sep.outputs[0], add.inputs[0]); add.inputs[1].default_value = 0.03
    div = n.new(MATH); div.operation = "DIVIDE"; l.new(sub.outputs[0], div.inputs[0]); l.new(add.outputs[0], div.inputs[1])
    mr = n.new(MATH); mr.operation = "MULTIPLY_ADD"; mr.use_clamp = True
    l.new(div.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 1.6; mr.inputs[2].default_value = -0.4
    hs = n.new("CompositorNodeHueSat"); l.new(img, inp(hs, ["Image"])); setv(hs, ["Saturation"], float(os.environ.get("HOOK_COLDSAT", "0.4")))
    cold = mix("MULTIPLY", 1.0, hs.outputs[0], (0.70, 0.92, 1.14, 1))
    hs2 = n.new("CompositorNodeHueSat"); l.new(img, inp(hs2, ["Image"])); setv(hs2, ["Saturation"], 0.9)
    graded = mix("MIX", mr.outputs[0], cold, hs2.outputs[0])
    gm = n.new("ShaderNodeGamma" if v5 else "CompositorNodeGamma"); l.new(graded, inp(gm, ["Image", "Color"])); setv(gm, ["Gamma"], 1.15)
    bc = n.new("CompositorNodeBrightContrast"); l.new(gm.outputs[0], inp(bc, ["Image"])); setv(bc, ["Contrast"], 0.12 if v5 else 12.0); setv(bc, ["Bright", "Brightness"], 0.0)
    em = n.new("CompositorNodeEllipseMask")
    if v5: setv(em, ["Size"], (1.2, 1.05))
    else: em.width = 1.2; em.height = 1.05
    bl = n.new("CompositorNodeBlur")
    if v5:
        bw = int(0.13 * s.render.resolution_x * s.render.resolution_percentage / 100); setv(bl, ["Size"], (bw, bw))
        try: inp(bl, ["Type"]).default_value = "Gaussian"
        except Exception: pass
    else:
        bw = int(0.13 * s.render.resolution_x * s.render.resolution_percentage / 100); bl.size_x = bw; bl.size_y = bw; bl.filter_type = "GAUSS"; bl.use_relative = False
    l.new(em.outputs[0], inp(bl, ["Image", "Mask"]))
    vm = n.new(MATH); vm.operation = "MULTIPLY_ADD"; l.new(bl.outputs[0], vm.inputs[0]); vm.inputs[1].default_value = 0.78; vm.inputs[2].default_value = 0.22
    res = mix("MULTIPLY", 1.0, bc.outputs[0], vm.outputs[0])
    taps = dict(glare=img, cold=cold, graded=graded, gamma=gm.outputs[0], bc=bc.outputs[0], vig=vm.outputs[0], res=res)
    l.new(taps[os.environ.get('HOOK_TAP', 'res')], out_in)
    return ng


# ------------------------------------------------------------------ build
def build_scene():
    reset()
    build_forest()
    night_sky(zen=(4, 6, 12), hor=(14, 18, 26), light=0.25, stars=False)
    moonlight((38, 0, 160), 3.2, (140, 165, 225), 1.5)
    fog((0, 10, 6), (60, 70, 12), 0.035, (150, 165, 190), 0.5)
    god_rays([((6.0, 26.0, 22), (1.0, 8.0, 0)), ((-8.0, 2.0, 22), (-1.5, 6.0, 0)), ((10, 0, 22), (4.0, -2.0, 0))], 9000, 5, (140, 165, 225))
    plight((0.5, 6.0, 6.0), 260, (120, 140, 200), 4.0, "coldamb")
    plight((-1.0, 16.0, 6.0), 200, (120, 140, 200), 4.0, "coldamb2")
    plight((3.0, -3.0, 6.0), 200, (120, 140, 200), 4.0, "coldamb3")
    hb, eyes, eye_m, eye_gl, harm, H = herobrine()
    lan, lan_L, lan_m = lantern_amber()
    fl, fl_L, fl_lens = flashlight()
    global CPROP
    cprop, _rec = cam_prop(); strap = strap_obj(); CPROP = cprop
    ch, p = build_kai()
    gob, gl_lens = glasses(ch)
    hand, chest, head = track(ch, p, fl, cprop, strap)
    animate_events(ch, p, hb, eyes, eye_m, eye_gl, harm, lan, lan_L, lan_m, fl_L, fl_lens, gl_lens, cprop, strap, gob)
    mud_camera()
    o, c = cam_rig(); key_camera(o, c, p, hb, head)
    steps = sorted(int(round(st["land"])) for sd in p.feet.values() for st in sd["steps"] if 1 <= st["land"] <= N_REND)
    return dict(pip=p, steps=steps)


def setup(Wd, Hd, spp, mb=0.3):
    setup_render(Wd, Hd, spp, 1, N_REND, motion_blur=mb, persistent=False)
    s = S()
    try: s.render.motion_blur_position = "START"
    except Exception: pass
    s.cycles.volume_step_rate = 4.0 if Wd < 1000 else 1.5
    s.cycles.volume_max_steps = 256
    s.render.fps = 24
    if os.environ.get('HOOK_NOGRADE') != '1': setup_grade()


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    sel = a[4] if len(a) > 4 else "frames=1"
    info = build_scene()
    print("STEPS", info["steps"])
    setup(Wd, Hd, spp)
    frames = list(range(1, N_REND + 1)) if sel == "all" else [int(x) for x in sel.split("=", 1)[1].split(",")]
    os.makedirs(out, exist_ok=True)
    for f in frames:
        pth = os.path.join(out, "f%04d.png" % f)
        if os.path.exists(pth) and os.path.getsize(pth) > 2000: continue
        S().frame_set(f); S().render.filepath = pth
        bpy.ops.render.render(write_still=True)
        print("WROTE", pth, flush=True)
