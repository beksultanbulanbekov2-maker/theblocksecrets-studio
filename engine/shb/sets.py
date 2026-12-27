"""Reusable sets + timeline recording for DOOMSDAY EP1."""
from eng import *
import json

TL = {"lines": [], "sfx": []}   # shot-local seconds; written by plan mode
_vp = os.path.join(HERE, "vo", "lines.json")
VO = json.load(open(_vp)) if os.path.exists(_vp) else {}
from cast import *

def say(ch, lid, sec, nod=True):
    """dialogue line at shot second `sec`: records audio event + animates mouth/head."""
    TL["lines"].append(dict(id=lid, t=sec))
    if ch is not None: talk(ch, int(sec * FPS) + 1, VO[lid]["env"], nod)
    return sec + VO[lid]["dur"]

def sfx(name, sec, vol=1.0, pan=0.0):
    TL["sfx"].append(dict(name=name, t=sec, vol=vol, pan=pan))

def F(sec): return int(round(sec * FPS)) + 1

# ------------------------------------------------------------ space
def nebula_world(strength=1.0):
    wd = bpy.data.worlds.new("w"); S().world = wd; wd.use_nodes = True; n = wd.node_tree.nodes; l = wd.node_tree.links
    bg = n["Background"]; g = n.new("ShaderNodeNewGeometry")
    def nz(scale, det, dist):
        z = n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = scale; z.inputs["Detail"].default_value = det
        z.inputs["Roughness"].default_value = 0.62; z.inputs["Distortion"].default_value = dist; l.new(g.outputs["Incoming"], z.inputs["Vector"]); return z
    def ramp(src, stops):
        c = n.new("ShaderNodeValToRGB"); el = c.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1); el[1].position, el[1].color = stops[1][0], (*stops[1][1], 1)
        for p, col in stops[2:]:
            e = el.new(p); e.color = (*col, 1)
        l.new(src.outputs["Fac"], c.inputs[0]); return c
    def mix(a, b, mode):
        m = n.new("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = mode; m.inputs["Factor"].default_value = 1.0
        l.new(a.outputs[2] if a.bl_idname == "ShaderNodeMix" else a.outputs[0], m.inputs[6]); l.new(b.outputs[0], m.inputs[7]); return m
    base = ramp(nz(1.1, 10, 0.4), [(0.35, (0.001, 0.0005, 0.004)), (0.62, (0.05, 0.008, 0.09)), (0.78, (0.16, 0.03, 0.22))])
    pink = ramp(nz(2.3, 12, 0.8), [(0.5, (0, 0, 0)), (0.72, (0.22, 0.02, 0.12)), (0.86, (0.6, 0.12, 0.35))])
    teal = ramp(nz(1.7, 12, 1.2), [(0.52, (0, 0, 0)), (0.74, (0.0, 0.12, 0.16)), (0.88, (0.05, 0.4, 0.45))])
    dark = ramp(nz(3.5, 8, 0.3), [(0.4, (0.15, 0.15, 0.15)), (0.65, (1, 1, 1))])
    m3 = mix(mix(mix(base, pink, "ADD"), teal, "ADD"), dark, "MULTIPLY")
    l.new(m3.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = strength

def space_set(star_n=700):
    nebula_world(); stars(star_n, 300)
    sun((80, 0, -55), 4.5)
    P1 = big_planet((-30, 0, 0), 11, "green"); P2 = big_planet((30, 0, 0), 11, "blue")
    for o in (P1, P2): o.rotation_euler = (R(15), 0, 0)
    return P1, P2

def planets_motion(P1, P2, keys, spin=(0, 30)):
    """keys: list of (frame, half_distance)"""
    for o, sx in ((P1, -1), (P2, 1)):
        for f, x in keys:
            o.location = (x * sx, 0, 0); kf(o, "location", f)
        o.rotation_euler = (R(15), 0, R(spin[0] * sx)); kf(o, "rotation_euler", keys[0][0])
        o.rotation_euler = (R(15), 0, R(spin[1] * sx)); kf(o, "rotation_euler", keys[-1][0])

def planet_debris(f0, f1, P, side, n=40, seed=0, hot=True):
    rnd = random.Random(seed)
    mats = [M("debg", (70, 170, 60)), M("debb", (60, 90, 190)), M("debrock", (110, 100, 90))] + ([E("hot", (255, 120, 40), 6)] if hot else [])
    for k in range(n):
        f0k = rnd.randint(f0, max(f0, f1 - 24)); S().frame_set(f0k); bpy.context.view_layer.update()
        ang = rnd.uniform(-0.9, 0.9); el = rnd.uniform(-0.8, 0.8)
        base = P.location + V((-side * 10.8 * math.cos(el) * math.cos(ang), 10.8 * math.cos(el) * math.sin(ang), 10.8 * math.sin(el)))
        s = rnd.uniform(0.3, 1.0); o = box((s, s, s), base, mats[k % len(mats)], bevel=False, name="pdeb")
        o.scale = (0.001,) * 3; kf(o, "scale", f0k - 1); o.scale = (1, 1, 1); kf(o, "scale", f0k); kf(o, "location", f0k)
        vel = V((rnd.uniform(-1, 1) * 3, rnd.uniform(-6, -1), rnd.uniform(-1, 1) * 4))
        o.location = base + vel * ((f1 - f0k) / 24); kf(o, "location", f1)
        o.rotation_euler = (0, 0, 0); kf(o, "rotation_euler", f0k); o.rotation_euler = (rnd.uniform(2, 6), rnd.uniform(2, 6), 0); kf(o, "rotation_euler", f1)

def lightning_between(f0, f1, a, b, rgb=(110, 255, 150), seed=0, w=0.3, n=2, strength=8):
    mat = E(f"bolt{rgb}", rgb, strength); out = []
    for k in range(n):
        out += beam(f0, f1, lambda f, a=a: a, lambda f, b=b: b, mat, w=w, grow=6, step=3, jag=1.2, segs=8, seed=seed + k * 7)
    return out

# ------------------------------------------------------------ city / plaza / roof / lab / park
def plaza_set(sky="day", planet=None, lit=0.0, seed=1):
    """plaza at origin r=12 inside a city. planet=(dist, radius, height) for the blue planet in the sky."""
    if sky in ("doom", "night") and not lit: lit = 1.0
    world_sky(sky); city((0, 0), 77, 31, seed, lit); plaza((0, 0), 13)
    for p in ((22, 22), (-22, 22), (22, -22), (-22, -22)): tree(p, abs(p[0] + 2 * p[1]) % 50, 1.0)
    for p in ((-22, 6), (22, 6)): water_pool(p[0], p[1], 6, 10)
    for p in ((-17, 17), (17, 17), (-17, -17), (17, -17)): flowers(p[0], p[1], 0.0, random.Random(p[0] * 7 + p[1]))
    s = {"day": sun((50, 10, -40), 3.5), "sunset": sun((80, 0, -60), 2.5, (255, 170, 110)),
         "doom": sun((60, 0, 30), 2.0, (200, 220, 255)), "night": sun((60, 0, 30), 0.3, (150, 160, 255))}[sky]
    P = None
    if planet:
        d, r, h = planet; P = big_planet((0, d, h), r, "blue", glow=0.6)
    return P

def roof_set(sky="day", planet=None, seed=2):
    """Vinn's rooftop at origin (roof top z=0 => buildings below). Roof edge facing -Y."""
    world_sky(sky)
    box((14, 10, 1), (0, 2, -0.5), M("rooftop", (120, 115, 110), 0.12, 2, 0.8), bevel=False)
    box((14, 0.4, 0.6), (0, -2.8, 0.3), M("ledge", (150, 140, 130)), bevel=False)
    box((14, 10, 30), (0, 2, -16), facade_mat("roofbld", lit=1.5 if sky == "sunset" else 0, kind="bricks"), bevel=False)
    box((1.4, 1.4, 1.6), (4, 4, 0.8), M("roofbox", (90, 90, 95)), bevel=False); box((0.3, 0.3, 3), (-5, 5, 1.5), M("lamp", (40, 40, 45)), bevel=False)
    rnd = random.Random(seed)
    for gx in range(-80, 81, 12):
        for gy in range(-90, 30, 12):
            if abs(gx) < 14 and -16 < gy - 20 < 12: continue
            w = rnd.uniform(6, 9); h = rnd.choice([14, 18, 22, 26, 30, 36])
            building((gx, gy - 20), w, w, h, rnd.randint(0, 999), 1.5 if sky == "sunset" else 0, z0=-30)
    for k in range(26):
        a = math.radians(k * 360 / 26 + 5); dd = rnd.uniform(55, 95)
        building((math.cos(a) * dd, math.sin(a) * dd), 10, 10, rnd.choice([40, 48, 56]), 2000 + k, 1.5 if sky == "sunset" else 0, z0=-30)
    box((600, 600, 1), (0, 0, -30.5), M("street", (85, 85, 92), 0.12, 1, 0.85), bevel=False)
    {"day": lambda: sun((50, 10, -40), 3.5), "sunset": lambda: sun((84, 0, 160), 2.6, (255, 160, 100))}[sky]()
    P = None
    if planet:
        d, r, h = planet; P = big_planet((0, -d, h), r, "blue", glow=0.7)   # in front of Vinn (he faces -Y)
    return P

def lab_set():
    world_sky("lab", 0.4)
    box((30, 30, 1), (0, 0, -0.5), M("labfloor", (40, 42, 44), 0.15, 2, 0.6, 0.2), bevel=False)
    for (loc, size) in [((0, 8, 6), (30, 1, 12)), ((-10, 0, 6), (1, 30, 12)), ((10, 0, 6), (1, 30, 12))]:
        box(size, loc, M("labwall", (35, 38, 40), 0.15, 2, 0.8), bevel=False)
    box((4, 2, 0.2), (0, 2, 2.0), M("labtable", (60, 50, 45)), bevel=False)
    for x in (-1.8, 1.8):
        for y in (1.2, 2.8): box((0.2, 0.2, 2.0), (x, y, 1.0), M("labtable", (60, 50, 45)), bevel=False)
    plane(6.4, 4.0, (0, 7.45, 6.0), IMG("plan", "plan.png", "plan.png", 0.6), rot=(90, 0, 180))
    for i in range(5):
        box((1.6, 0.8, 0.1), (-8.5, 4 - i * 2.2, 2 + (i % 3) * 1.5), M("shelf", (50, 45, 40)), bevel=False)
        box((0.4, 0.4, 0.6), (-8.5, 4 - i * 2.2, 2.4 + (i % 3) * 1.5), E(f"jar{i}", [(90, 255, 130), (120, 200, 255), (255, 200, 90)][i % 3], 2), bevel=False)
    cry = box((0.5, 0.5, 0.5), (0, 2, 2.45), E("labcrystal", (90, 255, 130), 12), rot=(45, 35, 0), bevel=False)
    light("POINT", (0, 2, 3.2), 600, (90, 255, 130), 0.5)
    light("AREA", (0, -8, 9), 2600, (160, 180, 255), 8, (40, 0, 0))
    light("AREA", (-6, 3, 10), 1200, (90, 255, 130), 4, (0, -30, 0))
    light("AREA", (6, 6, 8), 900, (120, 140, 255), 4, (-40, 30, 0))
    light("POINT", (0, 6.5, 9.5), 300, (255, 230, 200), 0.3)
    return cry

def park_set(seed=5):
    world_sky("day"); sun((50, 10, -40), 3.5)
    box((200, 200, 1), (0, 0, -0.5), M("grass", (90, 160, 70), 0.15, 1.5, 0.9), bevel=False)
    box((3, 200, 0.06), (0, 0, 0.03), M("path", (200, 185, 150), 0.1, 2), bevel=False)
    water_pool(-14, 14, 10, 8); water_pool(16, 30, 8, 12)
    for i in range(10): r0 = random.Random(100 + i); flowers(r0.choice([-1, 1]) * r0.uniform(4, 25), r0.uniform(-15, 40), 0.0, r0)
    rnd = random.Random(seed)
    for i in range(16):
        x = rnd.choice([-1, 1]) * rnd.uniform(5, 30); y = rnd.uniform(-20, 40); tree((x, y), i, rnd.uniform(0.9, 1.3))
    box((3, 0.8, 0.2), (4, 2, 1.0), M("bench", (130, 90, 50)), bevel=False); box((3, 0.2, 0.8), (4, 2.4, 1.4), M("bench", (130, 90, 50)), bevel=False)
    for gx in range(-60, 61, 12):
        h = rnd.choice([14, 18, 22, 26]); building((gx, 55), 8, 8, h, gx + 500)

def balloon(loc, parent=None):
    e = emp("balloon", loc, parent=parent)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.45, location=(0, 0, 1.6)); b = bpy.context.object
    b.data.materials.append(M("balloonred", (230, 40, 50), 0.05, 4, 0.3)); b.parent = e; b.scale = (1, 1, 1.15)
    box((0.03, 0.03, 1.2), (0, 0, 0.6), M("string", (240, 240, 240)), parent=e, bevel=False)
    return e

def leaf_obj(loc, s=1.0, glow=0.0, parent=None):
    e = emp("leafobj", loc, parent=parent); G = M("leafgold", (255, 200, 60), 0.1, 10, 0.25, 0.6) if not glow else E("leafglow", (255, 210, 90), glow)
    for (w, z) in ((0.12, 0.3), (0.26, 0.2), (0.36, 0.08), (0.38, -0.04), (0.3, -0.16), (0.16, -0.26)):
        box((w * s, 0.05 * s, 0.13 * s), (0, 0, z * s), G, parent=e, bevel=False)
    box((0.04 * s, 0.06 * s, 0.25 * s), (0, 0, -0.4 * s), G, parent=e, bevel=False)
    return e

def crowd(n, area, seed=0, run_to=None, f0=1, f1=100):
    rnd = random.Random(seed); out = []
    for i in range(n):
        k = f"cit{i % 4}"; p = (rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3]), 0)
        c = Char(k, p, rnd.uniform(0, 360), rnd.uniform(0.85, 1.0), cit=rnd.randint(0, 3)); rest(c, 1); out.append(c)
        if run_to:
            tgt = (p[0] + run_to[0] + rnd.uniform(-3, 3), p[1] + run_to[1] + rnd.uniform(-3, 3), 0)
            st = f0 + rnd.randint(0, 12); locomote(c, st, f1, [p, tgt], run=True)
            pose(c, st, armL=(-150, 0, 10), armR=(-150, 0, -10))   # panic arms
    return out

def street_set(sky="day", length=160, seed=8):
    """street canyon along X: shops on both sides, sidewalks, lamps, parked and driving cars"""
    world_sky(sky); sun((55, 10, -30), 3.5)
    box((600, 600, 1), (0, 0, -0.5), M("street", (85, 85, 92), 0.12, 1, 0.85), bevel=False)
    sw = BLK("sidewalk", "smooth", None, (1.0, 0.98, 0.95)); yel = BLK("roadmarky", "wool_white", None, (0.95, 0.8, 0.2))
    sbox((length * 2, 3, 0.3), (0, -7.5, 0.15), sw); sbox((length * 2, 3, 0.3), (0, 7.5, 0.15), sw)
    for x in range(-length, length, 3): sbox((1.6, 0.18, 0.04), (x, 0, 0.02), yel)
    rnd = random.Random(seed); anchors = []
    for x in range(-length, length + 1, 10):
        for side in (-1, 1):
            w = rnd.uniform(8, 9.5); d = rnd.uniform(7, 9); h = rnd.choice([16, 20, 24, 28, 34])
            building((x, side * (9 + d / 2), 0), w, d, h, rnd.randint(0, 999), fronts=(-side,))
            if side == 1: anchors.append((x, 9, h))
    for x in range(-length + 5, length, 12):
        for side in (-1, 1):
            streetlamp(x, side * 6.4, 0.3, 90 * -side if False else (-90 if side > 0 else 90))
            r = rnd.random()
            if r < 0.25: planter(x + 4, side * 7.8, 0.3)
            elif r < 0.4: bench(x + 4, side * 8.2, 0.3, 0)
            elif r < 0.55: hydrant(x + 4, side * 6.6, 0.3)
            if rnd.random() < 0.55: car(x + 6, side * 4.9, 0, 90 if side > 0 else -90, rnd.choice(WOOL))
    for i in range(8):
        dirn = rnd.choice([-1, 1]); e = car(0, 0, 0, 0, rnd.choice(WOOL), dynamic=True); e.rotation_euler.z = R(-90 * dirn)
        st = rnd.uniform(-length, length); drive(e, 1, 400, (st, dirn * -2.0, 0), (st + dirn * 160, dirn * -2.0, 0))
    return anchors
