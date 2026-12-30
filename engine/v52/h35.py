"""H35: MS35 'Herobrine' HORROR background style tests (6 stills). STYLE53 world + blk4 textures + v5.3 skins (B).
Filters/effects allowed for this video: night grade, volumetric fog, god rays, torch glow, vignette, grain, lightning.
usage: python h35.py -- OUT_RAW.png SCENE(1-6) W H SPP        (grade: python3 h35post.py RAW OUT SCENE)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Euler
import core
from core import *
from rig import Char
from anim import Perf
import world as W
import s53 as S5

W.STYLE53 = True


# ------------------------------------------------------------------ helpers
def night_sky(zen=(8, 14, 34), hor=(26, 40, 66), light=0.35, stars=True, storm=False):
    w = bpy.data.worlds.new("night"); S().world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    out = n["World Output"]; bg = n["Background"]
    tc = n.new("ShaderNodeTexCoord"); nv = n.new("ShaderNodeVectorMath"); nv.operation = "NORMALIZE"; l.new(tc.outputs["Generated"], nv.inputs[0])
    sp = n.new("ShaderNodeSeparateXYZ"); l.new(nv.outputs[0], sp.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (*c8(hor), 1); cr.elements[1].position = 0.5; cr.elements[1].color = (*c8(zen), 1)
    l.new(sp.outputs[2], ramp.inputs[0])
    col = ramp.outputs[0]
    if stars:
        vo = n.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 140.0; l.new(nv.outputs[0], vo.inputs["Vector"])
        mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.075
        mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0; l.new(vo.outputs["Distance"], mr.inputs[0])
        rnd = n.new("ShaderNodeMath"); rnd.operation = "GREATER_THAN"; rnd.inputs[1].default_value = 0.72; l.new(vo.outputs["Color"], rnd.inputs[0])
        m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; l.new(mr.outputs[0], m1.inputs[0]); l.new(rnd.outputs[0], m1.inputs[1])
        up = n.new("ShaderNodeMath"); up.operation = "GREATER_THAN"; up.inputs[1].default_value = 0.06; l.new(sp.outputs[2], up.inputs[0])
        m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; l.new(m1.outputs[0], m2.inputs[0]); l.new(up.outputs[0], m2.inputs[1])
        m3 = n.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = 6.0 if not storm else 0.0; l.new(m2.outputs[0], m3.inputs[0])
        ad = n.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[0].default_value = 1.0
        l.new(col, ad.inputs[6]); l.new(m3.outputs[0], ad.inputs[7]); col = ad.outputs[2]
    bg2 = n.new("ShaderNodeBackground"); l.new(col, bg2.inputs["Color"]); bg2.inputs["Strength"].default_value = 1.0
    l.new(ramp.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = light
    lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(bg.outputs[0], mx.inputs[1]); l.new(bg2.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs["Surface"])


def moonlight(rot, energy=0.5, rgb=(150, 180, 255), angle=1.0):
    d = bpy.data.lights.new("moon", "SUN"); d.energy = energy; d.color = c8(rgb); d.angle = R(angle)
    o = link(bpy.data.objects.new("moon", d)); o.rotation_euler = tuple(R(a) for a in rot); return o


def moon_disc(direction, dist=400, size=26):
    """square Minecraft-style moon (emissive), camera-visible only"""
    dv = V(direction).normalized(); m = S5.emis("moon_disc", (230, 236, 255), 8.0)
    d = W.Decor(); d.box((0, 0, 0), (size, size, 0.5), m); ob = d.build("moondisc")
    ob.location = dv * dist; ob.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = True
    return ob


def fog(center, size, density, rgb=(170, 190, 220), aniso=0.55, name="fog", glow=0.0):
    me = bpy.data.meshes.new(name); s = [v / 2 for v in size]
    vs = [(x, y, z) for x in (-s[0], s[0]) for y in (-s[1], s[1]) for z in (-s[2], s[2])]
    me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    ob = link(bpy.data.objects.new(name, me)); ob.location = center
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    n.remove(n["Principled BSDF"]); pv = n.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = density; pv.inputs["Color"].default_value = (*c8(rgb), 1); pv.inputs["Anisotropy"].default_value = aniso
    if glow: pv.inputs["Emission Strength"].default_value = glow; pv.inputs["Emission Color"].default_value = (*c8(rgb), 1)
    l.new(pv.outputs[0], n["Material Output"].inputs["Volume"]); me.materials.append(m)
    return ob


def plight(pos, energy, rgb=(255, 170, 80), radius=0.15, name="pl"):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = c8(rgb); L.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, L)); o.location = pos; return o


def spot(pos, rot, energy, size_deg=40, rgb=(200, 220, 255), blend=0.4, radius=0.3, name="spot"):
    L = bpy.data.lights.new(name, "SPOT"); L.energy = energy; L.color = c8(rgb); L.spot_size = R(size_deg); L.spot_blend = blend
    L.shadow_soft_size = radius; o = link(bpy.data.objects.new(name, L)); o.location = pos; o.rotation_euler = tuple(R(a) for a in rot)
    return o


def lightning(top, length=60, seed=1, strength=60.0, light=4000):
    r = random.Random(seed); m = S5.emis("bolt", (210, 220, 255), strength); d = W.Decor()
    p = V(top)
    for k in range(int(length / 3)):
        q = p + V((r.uniform(-2.2, 2.2), r.uniform(-1.0, 1.0), -3.0))
        c = (p + q) / 2; ln = (q - p).length
        d.box(tuple(c), (0.8, 0.8, ln), m, 0.0)
        if r.random() < 0.18:                                   # branch
            b = q + V((r.uniform(-5, 5), 0, -r.uniform(3, 6))); d.box(tuple((q + b) / 2), (0.45, 0.45, (b - q).length), m)
        p = q
    ob = d.build("bolt"); ob.visible_shadow = False
    if light: plight(tuple(V(top) + V((0, -10, -length * 0.4))), light, (190, 200, 255), 6.0, "flash")
    return ob


def herobrine(pos, yaw=0.0, s=1.0):
    """OUR design: tall charcoal hooded cloak, violet trim, slate-grey face in the hood, glowing white eyes (not Steve)"""
    d = W.Decor(); cl = FLAT("hb_cloak", (34, 34, 40), 0.9, 0.1); tr = FLAT("hb_trim", (108, 58, 168), 0.7, 0.2)
    fc = FLAT("hb_face", (86, 90, 100), 0.9, 0.1); ey = S5.emis("hb_eye", (255, 255, 255), 40.0)
    H = 2.3 * s
    d.box((0, 0, H * 0.38), (0.95 * s, 0.55 * s, H * 0.76), cl)            # robe
    d.box((0, 0, H * 0.83), (0.62 * s, 0.62 * s, 0.6 * s), cl)              # hood
    d.box((0, -0.312 * s, H * 0.82), (0.44 * s, 0.02, 0.38 * s), fc)        # face in the hood
    for x in (-0.11, 0.11): d.box((x * s, -0.325 * s, H * 0.835), (0.08 * s, 0.02, 0.045 * s), ey)
    for x in (-0.49, 0.49): d.box((x * s, -0.2 * s, H * 0.38), (0.04 * s, 0.2 * s, H * 0.74), tr)
    d.box((0, -0.28 * s, H * 0.02), (0.97 * s, 0.03, 0.06 * s), tr)
    for sx in (-1, 1): d.box((0.56 * sx * s, 0, H * 0.5), (0.22 * s, 0.26 * s, H * 0.42), cl)   # arms (sleeves)
    ob = d.build("herobrine"); ob.location = pos; ob.rotation_euler = (0, 0, R(yaw))
    plight((pos[0], pos[1] - 0.6 * s, pos[2] + H * 0.83), 0.6 * s, (255, 255, 255), 0.05, "hb_eyeglow")
    return ob


def glow_eyes(pos, s=1.0):
    d = W.Decor(); ey = S5.emis("hb_eye", (255, 255, 255), 40.0)
    for x in (-0.11, 0.11): d.box((pos[0] + x * s, pos[1], pos[2]), (0.08 * s, 0.03, 0.05 * s), ey)
    return d.build("eyes")


def spruce(vx, x, y, h=9, z0=0, seed=0):
    r = random.Random(seed)
    for z in range(z0, z0 + h): vx.set(x, y, z, "spruce_log")
    top = z0 + h; layers = [0, 1, 1, 2, 1, 2, 3, 2, 3, 3]
    for k, rad in enumerate(layers):
        z = top - k + 1
        if z < z0 + 2: break
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if abs(dx) + abs(dy) > rad + (1 if rad >= 2 else 0): continue
                if (dx, dy) == (0, 0) and z < top: continue
                if rad >= 2 and abs(dx) == rad and abs(dy) == rad: continue
                vx.set(x + dx, y + dy, z, "spruce_leaves")


def mountain(vx, cx, cy, rad, h, seed=1, snow=0.65, base=0):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    for x in range(cx - rad, cx + rad + 1):
        for y in range(cy - rad, cy + rad + 1):
            d = math.hypot(x - cx, y - cy) / rad
            if d >= 1: continue
            n = 0.12 * math.sin(x * 0.21 + ph[0]) + 0.1 * math.sin(y * 0.17 + ph[1]) + 0.06 * math.sin((x + y) * 0.4 + ph[2])
            hh = int(h * max(0.0, (1 - d) ** 1.25 + n * (1 - d)))
            if hh <= 0: continue
            for z in range(base, base + hh):
                t = "stone"
                if z == base + hh - 1: t = "snow" if z > base + h * snow else ("grass" if z < base + h * 0.35 else "stone")
                vx.set(x, y, z, t)
    return base + h


def actor(kind, pos, yaw, expr="neutral", pose=None, look=None, accent=None, seed=1):
    ch = Char(kind, pos, 0, style="v53", skinvar="B"); p = Perf(ch, 12, pos, yaw, seed=seed)
    p.expr(2, expr)
    if pose: p.pose_layer([(1, 1), (12, 1)], lambda f: pose)
    if look is not None: p.look(1, look, 0.6)
    if accent: p.accent(accent)
    return ch, p


def bake_all(perfs):
    for p in perfs: p.bake()
    for p in perfs:
        o = p.ch.blinkp; o.animation_data_clear(); o.scale = (0.001,) * 3


def hand_torch(ch, side="R", light=60):
    """torch held in the hand (bone-parented): stick along the hand's local -Z (points up when the forearm is forward)"""
    px = ch.px; d = S5.UVBoxes()
    d.box((0, 0.0, -0.16), (0.07, 0.07, 0.36), W.BLK4("log")); d.box((0, 0.0, -0.37), (0.09, 0.09, 0.09), S5.emis("torch_flame", (255, 200, 70), 18.0))
    ob = d.build("torch_" + ch.name); ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = "hand." + side
    ob.location = (0, -0.02, 0)
    L = bpy.data.lights.new("tl", "POINT"); L.energy = light; L.color = c8((255, 170, 80)); L.shadow_soft_size = 0.08
    lo = link(bpy.data.objects.new("tl", L)); lo.parent = ch.arm; lo.parent_type = "BONE"; lo.parent_bone = "hand." + side
    lo.location = (0, -0.02, -0.45)
    return ob


def helmet_lamp(ch, energy=60, size=38):
    px = ch.px
    L = bpy.data.lights.new("lamp", "SPOT"); L.energy = energy; L.color = c8((255, 240, 200)); L.spot_size = R(size); L.spot_blend = 0.5
    L.shadow_soft_size = 0.03
    o = link(bpy.data.objects.new("lamp", L)); o.parent = ch.arm; o.parent_type = "BONE"; o.parent_bone = "hat"
    o.location = (0, -2.0 * px, 5.4 * px); o.rotation_euler = (math.pi + R(12), 0, 0)
    return o


def campfire(pos):
    x, y = pos; d = S5.UVBoxes(); lg = W.BLK4("log")
    for a in (0, 90):
        if a == 0: d.box((x, y - 0.25, 0.1), (0.9, 0.2, 0.2), lg); d.box((x, y + 0.25, 0.1), (0.9, 0.2, 0.2), lg)
        else: d.box((x - 0.25, y, 0.3), (0.2, 0.9, 0.2), lg); d.box((x + 0.25, y, 0.3), (0.2, 0.9, 0.2), lg)
    d.build("campfire_logs")
    f = W.Decor(); o1 = S5.emis("fire1", (255, 110, 20), 10.0); o2 = S5.emis("fire2", (255, 190, 60), 14.0)
    for (dx, dy, h, m) in ((0, 0, 0.75, o2), (0.15, 0.1, 0.5, o1), (-0.15, -0.08, 0.55, o1), (0.08, -0.15, 0.42, o1), (-0.1, 0.14, 0.38, o2)):
        f.box((x + dx, y + dy, 0.35 + h / 2), (0.16, 0.16, h), m)
    ob = f.build("fire"); ob.visible_shadow = False
    plight((x, y, 0.8), 75, (255, 140, 60), 0.3, "firelight")


def cam(loc, look, lens):
    c = Cam(lens); c.at(1, loc, look, lens); c.at(12, loc, look, lens); c.finish(end=12)
    c.d.clip_end = 1500
    return c


# ================================================================== scenes
def scene1():
    """night village + campfire, Grandpa tells the legend, huge mountain with a tiny white light on top, stars, moon"""
    vx = W.Vox(); W.ground(vx, -70, 70, -20, 200)
    W.house53(vx, -15, 6, w=7, d=5, h=3, door_x=-12); W.house53(vx, 9, 9, w=6, d=5, h=3, door_x=11); W.house53(vx, 14, 26, w=7, d=6, h=4, door_x=17)
    for i, (x, y, h) in enumerate(((-22, 14, 6), (18, 16, 6), (24, 4, 5), (-26, 2, 5), (4, 30, 6), (-14, 32, 7), (16, 34, 6))):
        W.oak(vx, x, y, h, seed=i + 2)
    top = mountain(vx, -24, 160, 70, 78, seed=3)
    mountain(vx, 50, 190, 55, 50, seed=4); mountain(vx, -90, 200, 60, 46, seed=5)
    for y in range(-20, 6):
        for x in (-1, 0):
            if vx.get(x, y, -1) == "grass": vx.set(x, y, -1, "path")
    vx.build("world")
    sp = W.Sprites(); r = random.Random(3)
    for _ in range(500):
        x, y = r.randint(-30, 30), r.randint(-12, 40)
        if vx.get(x, y, 0) is None and vx.get(x, y, -1) == "grass" and math.hypot(x, y - 2) > 4:
            sp.add(x + 0.5, y + 0.5, 0, "tallgrass" if r.random() < 0.8 else r.choice(["poppy", "oxeye", "cornflower"]), 1.0, r.uniform(0.6, 1))
    sp.build("sprites")
    campfire((0.0, 2.0))
    # light on the mountain top (tiny white lantern far away)
    d = W.Decor(); d.box((-24, 160, top + 0.6), (0.7, 0.7, 1.0), S5.emis("peaklight", (255, 255, 250), 120.0)); d.build("peak")
    plight((-24, 158, top + 2), 500, (255, 255, 240), 0.5, "peakglow")
    for (x, y) in ((-12, 5.9), (11, 8.9), (17, 25.9)): plight((x + 0.5, y - 0.4, 2.6), 25, (255, 180, 100), 0.1)   # door lanterns
    perfs = []
    g, pg = actor("grandpa", (0.25, 4.4), -8, "talk", {"armR.fwd": 140, "armR.abd": 30, "armR.elbow": 20, "armL.fwd": 40, "armL.abd": 20, "armL.elbow": 50},
                  look=(-6, 60, 30), seed=2)
    p, pp = actor("pip", (-1.9, 1.6), 112, "scared", {"armL.fwd": 50, "armR.fwd": 50, "armL.elbow": 100, "armR.elbow": 100, "armL.twist": 40, "armR.twist": -40},
                  look=(0.2, 3.6, 1.7), seed=3)
    k, pk = actor("kai", (-1.6, 3.7), 78, "oh", None, look=(0.2, 3.6, 1.7), seed=4)
    ro, pr = actor("rocky", (2.0, 1.5), -105, "worried", {"armL.fwd": 40, "armR.fwd": 40, "armL.elbow": 90, "armR.elbow": 90, "armL.twist": 50, "armR.twist": -50},
                   look=(0.2, 3.6, 1.8), seed=5)
    bake_all([pg, pp, pk, pr])
    night_sky(light=0.28)
    moonlight((55, 0, 160), 1.0, (140, 170, 255), 1.0)
    moon_disc((-0.42, 0.82, 0.38), 600, 30)
    fog((0, 110, 30), (400, 260, 100), 0.007, (130, 150, 200), 0.3)
    cam((2.6, -4.6, 1.5), (-1.6, 6.0, 3.9), 17)
    return 6


def god_rays(spots, energy=6000, size=9, rgb=(160, 190, 255)):
    """moon shafts: narrow spots from high gaps, visible in the fog volume"""
    for (pos, look) in spots:
        d = V(look) - V(pos); rot = d.to_track_quat("-Z", "Y").to_euler()
        L = bpy.data.lights.new("ray", "SPOT"); L.energy = energy; L.color = c8(rgb); L.spot_size = R(size); L.spot_blend = 0.25
        L.shadow_soft_size = 0.05; o = link(bpy.data.objects.new("ray", L)); o.location = pos; o.rotation_euler = rot


def scene2():
    """dark spruce forest, thick fog, moon god rays, TURN BACK sign, 3 heroes with a torch, tiny eyes deep in the fog"""
    vx = W.Vox(); W.ground(vx, -50, 50, -12, 110); r = random.Random(7)
    px_ = lambda y: int(round(1.2 * math.sin(y * 0.09)))
    for y in range(-12, 110):
        for x in (-1, 0, 1): vx.set(x + px_(y), y, -1, "path")
    taken = []
    for _ in range(460):
        x, y = r.randint(-46, 46), r.randint(-6, 104)
        if abs(x - px_(y)) < 4.5: continue
        if any(abs(x - a) < 3 and abs(y - b) < 3 for (a, b) in taken): continue
        taken.append((x, y)); spruce(vx, x, y, r.randint(10, 16), 0, seed=r.randint(0, 999))
    vx.build("world")
    sp = W.Sprites()
    for _ in range(900):
        x, y = r.randint(-30, 30), r.randint(-6, 60)
        if vx.get(x, y, 0) is None and vx.get(x, y, -1) == "grass": sp.add(x + 0.5, y + 0.5, 0, "tallgrass", 1.0, r.uniform(0.6, 1))
    sp.build("sprites")
    d = S5.UVBoxes(); d.box((-2.9, 9.1, 0.75), (0.15, 0.15, 1.5), W.BLK4("dark_oak")); d.build("signpost")
    me = bpy.data.meshes.new("sign"); me.from_pydata([(-0.8, 0, -0.4), (0.8, 0, -0.4), (0.8, 0, 0.4), (-0.8, 0, 0.4)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(SHEET("sign_tb", A + "blk4" + os.sep + "sign_turnback.png", opaque=True))
    so = link(bpy.data.objects.new("sign", me)); so.location = (-2.9, 9.0, 1.45); so.rotation_euler = (0, R(5), R(20))
    glow_eyes((0.1, 30, 3.5), 1.8)
    p, pp = actor("pip", (-1.3, 7.7), 14, "scared", {"armR.fwd": 70, "armR.elbow": 60, "armR.abd": 10, "armL.fwd": 20, "armL.elbow": 50}, seed=3,
                  look=(0.5, 2.4, 1.3))
    ro, pr = actor("rocky", (1.5, 8.5), -10, "worried", {"armL.fwd": 30, "armR.fwd": 30, "armL.elbow": 70, "armR.elbow": 70, "armL.twist": 40, "armR.twist": -40},
                   seed=5, look=(-2.3, 6.1, 1.45))
    k, pk = actor("kai", (0.15, 9.8), 4, "scared", None, seed=4, look=(1.5, 0, 1.6))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 80); helmet_lamp(ro, 45)
    plight((-1.4, 5.0, 2.4), 18, (160, 180, 255), 0.5, "fill"); plight((1.0, 6.2, 2.7), 30, (160, 180, 255), 0.5, "fill2")
    night_sky(zen=(6, 12, 28), hor=(30, 44, 66), light=0.3)
    moonlight((-40, 0, 15), 0.8, (150, 180, 255), 0.6)
    god_rays([((-2.5, 13, 15), (-0.5, 17, 0)), ((2.5, 22, 15), (0.8, 25, 0)), ((-2, 30, 15), (0.5, 33, 0)), ((2.8, 12.5, 15), (1.2, 10.5, 0))], 20000, 6)
    fog((0, 45, 14), (110, 120, 32), 0.028, (150, 170, 210), 0.65)
    cam((0.5, 2.4, 1.25), (-0.4, 18, 2.3), 19)
    return 6


def scene3():
    """giant ravine at night, epic scale, mist below, lightning on the horizon, heroes small at the edge"""
    vx = W.Vox(); vx.allsides = True; r = random.Random(9)
    Y0, Y1, DEP = 6, 20, 40
    wob = lambda x: int(2.2 * math.sin(x * 0.11) + 1.5 * math.sin(x * 0.05 + 1))
    for x in range(-40, 140):
        for y in range(-20, 80):
            w0 = wob(x); wid = int(2 * math.sin(x * 0.07))
            if Y0 + w0 <= y <= Y1 + w0 + wid:
                vx.set(x, y, -DEP, "gravel" if r.random() < 0.5 else "stone")
                continue
            near = (Y0 + w0 - 2 <= y <= Y1 + w0 + wid + 2)
            depth = DEP if near else 2
            for z in range(-depth, 0):
                t = "stone" if z < -3 else "dirt"
                if near and z < -3:
                    q = r.random()
                    if q < 0.10: t = "gravel"
                    elif q < 0.22: t = "deepslate"
                    elif q < 0.25: t = "mossy_cobble"
                if z == -1: t = "grass"
                vx.set(x, y, z, t)
    for _ in range(170):
        x, y = r.randint(-30, 135), r.randint(26, 78)
        spruce(vx, x, y, r.randint(8, 14), 0, seed=r.randint(0, 999))
    for _ in range(40):
        x, y = r.randint(-30, 135), r.randint(-18, 2)
        if math.hypot(x + 6, y - 2) > 9: spruce(vx, x, y, r.randint(8, 13), 0, seed=r.randint(0, 999))
    mountain(vx, 150, 40, 50, 60, seed=6); mountain(vx, 180, -10, 45, 46, seed=7)
    vx.build("world")
    p, pp = actor("pip", (-1.0, 6.4), 40, "scared", None, look=(30, 14, -20), seed=3)
    ro, pr = actor("rocky", (-2.6, 4.7), 45, "eek", None, look=(30, 14, -20), seed=5)
    k, pk = actor("kai", (1.4, 6.1), 60, "oh", {"armR.fwd": 95, "armR.elbow": 5, "armR.abd": 10}, look=(60, 14, 10), seed=4)
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 50); helmet_lamp(ro, 40)
    lightning((150, 30, 70), 60, seed=3, strength=90, light=0)
    lightning((175, -12, 62), 50, seed=8, strength=70, light=0)
    plight((140, 45, 70), 400000, (170, 190, 255), 25.0, "flash")
    W.clouds(30, seed=12, z=70, area=(60, 260, -60, 120))
    MATS["cloud"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c8((60, 66, 84)), 1)
    night_sky(zen=(8, 12, 30), hor=(36, 48, 80), light=0.3, stars=True)
    moonlight((55, 0, -60), 0.9, (150, 175, 255), 0.8)
    fog((50, 13, -36), (200, 30, 9), 0.05, (170, 190, 230), 0.5, "mist", 0.012)
    fog((50, 13, -24), (200, 30, 14), 0.012, (190, 205, 235), 0.5, "mist2")
    fog((60, 20, 30), (400, 300, 100), 0.0025, (120, 140, 190), 0.3)
    cam((-10.0, 11.5, 5.0), (24.0, 11.0, -4.5), 14)
    return 6


def shard_field(sp, cells, r, n_per=3):
    for (x, y, z) in cells:
        for _ in range(n_per):
            sp.add(x + r.uniform(0.2, 0.8), y + r.uniform(0.2, 0.8), z, r.choice(["crystal_shard", "crystal_cyan_shard"]) if r.random() < 0.3 else "crystal_shard",
                   r.uniform(0.9, 1.7), r.uniform(0, 3.14))


def scene4():
    """huge crystal cave: glowing crystals, underground lake reflections, heroes small at the entrance"""
    vx = W.Vox(); r = random.Random(11)
    X0, X1, Y0, Y1, Z0, Z1 = -34, 34, -6, 66, -3, 30
    C = V((0, 28, 9)); RAD = V((28, 32, 17))
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1):
            for z in range(Z0, Z1 + 1):
                q = V(((x - C.x) / RAD.x, (y - C.y) / RAD.y, (z - C.z) / RAD.z))
                nn = 0.08 * math.sin(x * 0.5) + 0.08 * math.sin(y * 0.4 + 1) + 0.06 * math.sin(z * 0.7)
                inside = q.length < 1.0 + nn and z >= 0
                tunnel = (abs(x - 4) <= 2 and 0 <= z <= 4 and y >= 55)
                if inside or tunnel: continue
                vx.set(x, y, z, "deepslate" if (z < 4 or r.random() < 0.4) else "stone")
    for x in range(-15, 16):
        for y in range(8, 42):
            if ((x / 15) ** 2 + ((y - 25) / 17) ** 2) < 1: vx.set(x, y, -1, "water"); vx.set(x, y, -2, "deepslate")
    floor, wall, ceil = [], [], []
    for _ in range(900):
        x, y, z = r.randint(-28, 28), r.randint(-4, 60), r.randint(0, 26)
        if vx.get(x, y, z) is not None: continue
        if vx.get(x, y, z - 1) not in (None, "water") and z <= 3: floor.append((x, y, z))
    cols = []
    for (x, y, z) in floor[::3]:
        t = "crystal" if r.random() < 0.75 else "crystal_cyan"; h = r.randint(1, 3)
        for kk in range(h): vx.set(x, y, z + kk, t)
        cols.append((x, y, z + h, t))
    for _ in range(40):                                                  # crystals hanging from the ceiling
        x, y = r.randint(-20, 20), r.randint(0, 56)
        z = 26
        while z > 2 and vx.get(x, y, z) is None: z += 1
        while z > 2 and vx.get(x, y, z - 1) is not None: z -= 1
        if z <= 3: continue
        for kk in range(r.randint(1, 3)): vx.set(x, y, z - 1 - kk, "crystal")
    vx.build("world")
    sp = W.Sprites(); shard_field(sp, [c for c in floor[1::3]], r, 2)
    for (x, y, z, t) in cols: sp.add(x + 0.5, y + 0.5, z, t + "_shard" if t == "crystal" else "crystal_cyan_shard", 1.3, r.uniform(0, 3))
    sp.build("shards")
    for (x, y, z, t) in cols[::3]:
        plight((x + 0.5, y + 0.5, z + 0.8), 350, (190, 110, 255) if t == "crystal" else (110, 220, 255), 0.5)
    p, pp = actor("pip", (3.2, 52.6), 20, "oh", {"armR.fwd": 70, "armR.elbow": 50}, seed=3, look=(0, 25, 6))
    ro, pr = actor("rocky", (5.0, 53.4), -15, "eek", None, seed=5, look=(0, 25, 6))
    k, pk = actor("kai", (4.1, 54.8), 0, "surprised", None, seed=4, look=(0, 25, 8))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 90); helmet_lamp(ro, 300, 26)
    AL = bpy.data.lights.new("cavefill", "AREA"); AL.energy = 9000; AL.size = 30; AL.color = c8((150, 120, 255))
    ao = link(bpy.data.objects.new("cavefill", AL)); ao.location = (0, 28, 22)
    night_sky(zen=(10, 16, 40), hor=(40, 56, 90), light=0.2, stars=False)
    fog((0, 28, 10), (66, 70, 30), 0.012, (170, 150, 230), 0.4)
    cam((4.6, 61.0, 2.6), (-1.0, 26.0, 3.0), 15)
    return 6


def scene5():
    """ancient stone-brick temple on a mountain, storm sky, lightning, moss/vines, stairs, heroes tiny at the bottom"""
    vx = W.Vox(); r = random.Random(13)
    W.ground(vx, -80, 80, -40, 160)
    for x in range(-80, 81):
        for y in range(-40, 161):
            q = r.random()
            if q < 0.03: vx.set(x, y, -1, "gravel")
            elif q < 0.05: vx.set(x, y, -1, "mossy_cobble")
    # plateau (mountain shoulder) with the temple on top
    PZ = 8; cy = 26
    for x in range(-26, 27):
        for y in range(cy - 20, cy + 30):
            e = max(abs(x) / 26.0, abs(y - cy - 5) / 25.0)
            hh = PZ if e < 0.8 else int(PZ * (1 - (e - 0.8) / 0.2 * 0.9))
            for z in range(0, hh): vx.set(x, y, z, "stone" if z < hh - 1 else ("grass" if r.random() < 0.6 else "mossy_cobble"))
    levels = [(14, 4), (11, 4), (8, 4), (5, 5)]; z = PZ
    for (hs, hh) in levels:
        for x in range(-hs, hs + 1):
            for y in range(cy - hs, cy + hs + 1):
                for zz in range(z, z + hh):
                    edge = abs(x) == hs or abs(y - cy) == hs
                    if not edge and zz < z + hh - 1: continue
                    t = "mossy_bricks" if r.random() < 0.3 else "stone_bricks"
                    if zz == z + hh - 1 and edge and (x + y) % 4 == 0: t = "deepslate_bricks"
                    vx.set(x, y, zz, t)
        z += hh
    for x in range(-3, 4):
        for y in range(cy - 3, cy + 4):
            for zz in range(z, z + 5):
                if abs(x) == 3 or abs(y - cy) == 3 or zz == z + 4: vx.set(x, y, zz, "deepslate_bricks")
    for zz in range(z, z + 3):
        for x in (-1, 0, 1): vx.clear(x, cy - 3, zz)
    top = z
    # one long staircase from the ground to the top (width 5), up the -y face
    y_start = cy - 14 - top
    for kk in range(top):
        y = y_start + kk
        for x in range(-2, 3):
            for zz in range(0, kk + 1): vx.set(x, y, zz, "stone_bricks" if (kk + x) % 6 else "mossy_bricks")
    for x in (-4, 4):                                                  # broken pillars at the foot
        for zz in range(0, 4 + (x > 0)): vx.set(x, y_start - 2, zz, "mossy_bricks" if zz % 2 else "stone_bricks")
    for _ in range(30):
        x, y = r.choice([r.randint(-60, -20), r.randint(20, 60)]), r.randint(-30, 4)
        spruce(vx, x, y, r.randint(9, 14), 0, seed=r.randint(0, 999))
    mountain(vx, -70, 150, 60, 70, seed=8); mountain(vx, 70, 160, 60, 60, seed=9)
    vx.build("world")
    sp = W.Sprites()
    for _ in range(320):
        lvl = r.randint(0, 3); hs = levels[lvl][0]; zt = PZ + sum(h for _, h in levels[:lvl + 1])
        side = r.choice(["front", "front", "left", "right"])
        if side == "front": a_, b_ = r.uniform(-hs, hs), cy - hs - 0.03
        elif side == "left": a_, b_ = -hs - 0.03, r.uniform(cy - hs, cy + hs)
        else: a_, b_ = hs + 1.03, r.uniform(cy - hs, cy + hs)
        if side == "front" and -3 < a_ < 3: continue
        sp.add(a_ + 0.5, b_, zt - r.uniform(1.0, 3.0), "vine", 1.0, 0.0 if side == "front" else math.pi / 2)
    for _ in range(300):
        x, y = r.randint(-25, 25), r.randint(y_start - 20, y_start - 1)
        if vx.get(x, y, 0) is None and vx.get(x, y, -1) == "grass" and abs(x) > 3: sp.add(x + 0.5, y + 0.5, 0, "tallgrass", 1.0, r.uniform(0.6, 1))
    sp.build("sprites")
    d = W.Decor()
    for x in (-4, 4):
        d.box((x + 0.5, y_start - 1.5, 4.25 + (x > 0)), (0.4, 0.4, 0.5), S5.emis("lantern", (255, 190, 90), 12.0))
        plight((x + 0.5, y_start - 2.2, 4.6 + (x > 0)), 50, (255, 170, 80), 0.1)
    d.box((0.5, cy - 2.6, top + 1.2), (2.6, 0.05, 2.2), S5.emis("shrineglow", (150, 90, 255), 4.0)); d.build("lanterns")
    plight((0.5, cy - 3.6, top + 1.5), 200, (150, 90, 255), 0.5, "shrinel")
    yy = y_start - 4
    p, pp = actor("pip", (-0.9, yy), 180, "oh", {"armR.fwd": 70, "armR.elbow": 50}, look=(0, cy, top + 2), seed=3)
    ro, pr = actor("rocky", (0.9, yy + 0.4), 180, "worried", None, look=(0, cy, top + 2), seed=5)
    k, pk = actor("kai", (0.1, yy - 1.2), 180, "neutral", None, look=(0, cy, top + 3), seed=4)
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 60); helmet_lamp(ro, 40)
    lightning((-14, 90, 95), 80, seed=4, strength=90, light=0)
    lightning((30, 110, 110), 70, seed=11, strength=70, light=0)
    plight((-6, 70, 60), 150000, (170, 190, 255), 15.0, "flash")
    W.clouds(50, seed=31, z=52, area=(-160, 160, 20, 260))
    MATS["cloud"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c8((70, 76, 92)), 1)
    night_sky(zen=(14, 18, 30), hor=(46, 52, 70), light=0.35, stars=False, storm=True)
    moonlight((50, 0, 25), 0.9, (150, 175, 255), 2.0)
    fog((0, 60, 20), (300, 260, 60), 0.005, (130, 140, 170), 0.3)
    cam((7.0, yy - 15.0, 2.0), (-0.5, cy, top - 6.0), 16)
    return 6


def scene6():
    """temple interior hall: torch-lit corridor, murals, cobwebs, dust in light shafts, Herobrine silhouette at the far end"""
    vx = W.Vox(); r = random.Random(17)
    L = 27
    for y in range(-4, L + 4):
        for x in range(-5, 6):
            vx.set(x, y, -1, "deepslate_bricks" if (x + y) % 7 else "stone_bricks")
            vx.set(x, y, 8, "stone_bricks")
        for z in range(0, 8):
            for x in (-5, 5): vx.set(x, y, z, "mossy_bricks" if r.random() < 0.18 else ("deepslate_bricks" if z in (0, 7) else "stone_bricks"))
    for x in range(-5, 6):
        for z in range(0, 9): vx.set(x, L + 3, z, "deepslate_bricks"); vx.set(x, -4, z, "stone_bricks")
    for y in range(2, L, 7):
        for z in range(0, 8):
            for x in (-4, 4): vx.set(x, y, z, "stone_bricks" if z % 3 else "deepslate_bricks")
    holes = [(-2, 10), (1, 17), (-1, 23)]
    for (hx, hy) in holes:
        for dx in (0, 1):
            for dy in (0, 1): vx.clear(hx + dx, hy + dy, 8)
    vx.build("world")
    mat = SHEET("mural", A + "blk4" + os.sep + "mural.png", opaque=True)
    for y in range(5, L - 2, 7):
        for (x, rot) in ((-4.48, -90), (4.48, 90)):
            me = bpy.data.meshes.new("mural"); me.from_pydata([(-2.4, 0, -1.2), (2.4, 0, -1.2), (2.4, 0, 1.2), (-2.4, 0, 1.2)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
            me.materials.append(mat); o = link(bpy.data.objects.new("mural", me))
            o.location = (x + 0.5 if x < 0 else x + 0.5, y + 1.0, 3.4); o.rotation_euler = (0, 0, R(rot))
    d = S5.UVBoxes(); fl = S5.emis("torch_flame", (255, 200, 70), 18.0); f2 = S5.UVBoxes()
    for y in range(2, L, 7):
        for x in (-3.0, 4.0):
            xx = x + 0.5 + (-0.45 if x < 0 else 0.45)
            d.box((xx, y - 0.5, 3.0), (0.12, 0.12, 0.6), W.BLK4("log"))
            f2.box((xx, y - 0.5, 3.38), (0.15, 0.15, 0.15), fl)
            plight((xx + (0.3 if x < 0 else -0.3), y - 0.7, 3.5), 45, (255, 160, 70), 0.08)
    d.build("torches"); f2.build("flames")
    sp = W.Sprites()
    for y in range(0, L, 2):
        for x in (-3.4, 4.4):
            if r.random() < 0.7: sp.add(x, y + r.uniform(0, 1), 6.9, "cobweb", 1.2, r.uniform(0, 3.14))
        if r.random() < 0.25: sp.add(r.uniform(-3, 4), y, 7.0, "cobweb", 1.0, r.uniform(0, 3.14))
    sp.build("webs")
    god_rays([((hx + 1.0 + 2.0, hy + 1.0 + 3.0, 16), (hx + 1.0 - 1.0, hy + 1.0 - 1.5, 0)) for (hx, hy) in holes], 20000, 6, (170, 195, 255))
    herobrine((0.5, L - 0.5, 0), 0, 1.25)
    plight((0.5, L + 2.2, 1.6), 260, (150, 170, 255), 1.0, "backrim")
    p, pp = actor("pip", (-1.9, 6.0), 185, "scared", {"armR.fwd": 70, "armR.elbow": 50}, look=(0.5, L, 2.5), seed=3)
    ro, pr = actor("rocky", (2.7, 6.6), 172, "eek", None, look=(0.5, L, 2.5), seed=5)
    bake_all([pp, pr])
    hand_torch(p, "R", 60); helmet_lamp(ro, 70, 30)
    night_sky(zen=(6, 10, 22), hor=(14, 20, 36), light=0.05, stars=False)
    fog((0.5, L / 2, 4), (10.5, L + 6, 8.5), 0.03, (170, 185, 215), 0.6)
    cam((0.5, -1.8, 2.0), (0.5, 24.0, 2.6), 20)
    return 6


SCENES = {1: scene1, 2: scene2, 3: scene3, 4: scene4, 5: scene5, 6: scene6}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, sc, Wd, Hd, spp = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
    reset(); f = SCENES[sc]()
    setup_render(Wd, Hd, spp, 1, 12, motion_blur=0.0, persistent=False)
    S().cycles.volume_step_rate = 4.0 if Wd < 1000 else 2.0
    S().cycles.volume_max_steps = 256
    S().frame_set(f); S().render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("WROTE", out)
