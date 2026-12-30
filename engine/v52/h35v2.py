"""H35 v2: darker, scarier MS35 horror stills (rain forest / fog mine / crystal cave / temple hall).
usage: python h35v2.py -- OUT_RAW.png SCENE(1-4) W H SPP      grade: python3 h35post2.py RAW OUT"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Quaternion
import core
from core import *
import world as W
import s53 as S5
import h35 as H
from h35 import actor, bake_all, hand_torch, helmet_lamp, fog, plight, spot, god_rays, night_sky, moonlight, lightning, herobrine, glow_eyes, spruce, shard_field

W.STYLE53 = True


def cam2(loc, look, lens, roll=0.0):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 1500; c.clip_start = 0.05; c.dof.use_dof = False
    o = link(bpy.data.objects.new("cam", c)); S().camera = o; o.location = loc
    d = V(look) - V(loc); q = d.to_track_quat("-Z", "Z")
    q = q @ Quaternion((0, 0, 1), math.radians(roll)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
    return o


def wet(names, rough=0.22, darken=0.7):
    """wet look: glossy, darker block materials (rain)"""
    for nm in names:
        m = W.BLK4(nm); b = m.node_tree.nodes["Principled BSDF"]; n = m.node_tree.nodes; l = m.node_tree.links
        b.inputs["Roughness"].default_value = rough
        try: b.inputs["Specular IOR Level"].default_value = 0.6
        except Exception: pass
        t = [x for x in n if x.type == "TEX_IMAGE"][0]
        mul = n.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
        l.new(t.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (darken, darken, darken, 1); l.new(mul.outputs[2], b.inputs["Base Color"])


def puddle(x, y, sx, sy, z=0.004):
    m = bpy.data.materials.get("puddle")
    if not m:
        m = bpy.data.materials.new("puddle"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.04, 0.045, 0.05, 1); b.inputs["Roughness"].default_value = 0.06
        try: b.inputs["Specular IOR Level"].default_value = 1.0
        except Exception: pass
    d = W.Decor(); d.box((x, y, z), (sx, sy, 0.006), m); return d.build("puddle")


def rain(center, size, n=9000, seed=5, length=(0.5, 1.1), strength=0.12, alpha=0.22):
    """rain streaks: thin vertical quads (slightly slanted = wind), translucent + faint emission so they read at night"""
    r = random.Random(seed); m = bpy.data.materials.new("rain"); m.use_nodes = True; nd = m.node_tree.nodes; lk = m.node_tree.links
    b = nd["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.75, 0.82, 0.95, 1); b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (0.7, 0.8, 1.0, 1); b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.1
    vs, fs = [], []
    for _ in range(n):
        x = center[0] + r.uniform(-size[0] / 2, size[0] / 2); y = center[1] + r.uniform(-size[1] / 2, size[1] / 2)
        z = center[2] + r.uniform(-size[2] / 2, size[2] / 2); L = r.uniform(*length); w = 0.005
        dx = 0.12 * L; i = len(vs)
        # crossed pair so it is visible from any side
        vs += [(x - w, y, z), (x + w, y, z), (x + w + dx, y, z + L), (x - w + dx, y, z + L)]
        vs += [(x, y - w, z), (x, y + w, z), (x + dx, y + w, z + L), (x + dx, y - w, z + L)]
        fs += [(i, i + 1, i + 2, i + 3), (i + 4, i + 5, i + 6, i + 7)]
    me = bpy.data.meshes.new("rain"); me.from_pydata(vs, [], fs); me.materials.append(m)
    o = link(bpy.data.objects.new("rain", me)); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return o


def dead_tree(vx, x, y, h, seed):
    r = random.Random(seed)
    for z in range(0, h): vx.set(x, y, z, "spruce_log")
    for k in range(r.randint(2, 4)):                                   # bare branches
        z = r.randint(h // 2, h - 1); dx, dy = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        for s in range(1, r.randint(2, 4)):
            vx.set(x + dx * s, y + dy * s, z + (s // 2), "spruce_log")


# ------------------------------------------------------------------ 1. rain forest + lightning reveal
def scene1():
    vx = W.Vox(); W.ground(vx, -50, 50, -12, 110); r = random.Random(21)
    px_ = lambda y: int(round(1.4 * math.sin(y * 0.08)))
    for y in range(-12, 110):
        for x in (-1, 0, 1): vx.set(x + px_(y), y, -1, "path")
    taken = []
    for _ in range(520):
        x, y = r.randint(-46, 46), r.randint(-4, 104)
        if abs(x - px_(y)) < 4.0: continue
        if math.hypot(x + 9.0, y - 15.5) < 5.0: continue
        ax_, ay_, bx_, by_ = 1.9, -1.2, -9.0, 15.5; tt = max(0, min(1, ((x + 0.5 - ax_) * (bx_ - ax_) + (y + 0.5 - ay_) * (by_ - ay_)) / ((bx_ - ax_) ** 2 + (by_ - ay_) ** 2)))
        if math.hypot(x + 0.5 - (ax_ + tt * (bx_ - ax_)), y + 0.5 - (ay_ + tt * (by_ - ay_))) < 3.8: continue
        if any(abs(x - a) < 3 and abs(y - b) < 3 for (a, b) in taken): continue
        taken.append((x, y)); spruce(vx, x, y, r.randint(11, 17), 0, seed=r.randint(0, 999))
    for (x, y) in ((-8, 18), (4, 15), (6, 21)): spruce(vx, x, y, 15, 0, seed=x * 7 + y)
    vx.build("world")
    wet(["grass_top", "grass_side", "path", "dirt", "spruce_log", "spruce_leaves"])
    for (x, y, sx, sy) in ((0.6, 3.4, 1.0, 0.7), (-0.9, 7.6, 0.8, 0.6), (0.9, 9.6, 1.0, 1.0), (-0.2, 12.5, 1.4, 0.8), (1.0, 1.4, 0.6, 0.5)):
        puddle(x, y, sx, sy)
    herobrine((-9.0, 15.5, 0), 30, 1.15)
    p, pp = actor("pip", (-0.7, 5.6), 15, "scared", {"armR.fwd": 75, "armR.elbow": 55, "armL.fwd": 40, "armL.elbow": 110, "armL.twist": 40,
                  "spine.pitch": -6}, seed=3, look=(3.0, 2.0, 1.5))
    ro, pr = actor("rocky", (1.1, 6.6), -15, "eek", {"armL.fwd": 50, "armR.fwd": 50, "armL.elbow": 110, "armR.elbow": 110, "armL.twist": 50, "armR.twist": -50},
                   seed=5, look=(-3.0, 2.0, 1.8))
    k, pk = actor("kai", (2.4, 9.4), 200, "shock", {"armR.fwd": 95, "armR.elbow": 5, "armR.abd": 10}, seed=4, look=(-9.0, 15.5, 2.3))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 60); helmet_lamp(ro, 35)
    rain((0.5, 16, 6), (22, 24, 12), 16000, seed=3)
    night_sky(zen=(4, 6, 12), hor=(16, 20, 30), light=0.18, stars=False, storm=True)
    # lightning flash: cold white key from behind the trees, bolt in the sky gap
    moonlight((-58, 0, 200), 3.0, (205, 220, 255), 2.5)
    AL = bpy.data.lights.new("flash", "AREA"); AL.energy = 16000; AL.size = 14; AL.color = c8((205, 220, 255))
    ao = link(bpy.data.objects.new("flash", AL)); ao.location = (-1.0, 12.0, 19.0); ao.visible_camera = False
    AL2 = bpy.data.lights.new("flash2", "AREA"); AL2.energy = 3500; AL2.size = 8; AL2.color = c8((205, 220, 255))
    ao2 = link(bpy.data.objects.new("flash2", AL2)); ao2.location = (-9.0, 22.0, 8.0); ao2.rotation_euler = (R(-70), 0, 0); ao2.visible_camera = False
    lightning((-8, 60, 70), 50, seed=6, strength=200, light=0)
    W.clouds(40, seed=31, z=40, area=(-100, 100, 10, 160))
    MATS["cloud"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c8((40, 44, 56)), 1)
    fog((0, 40, 12), (90, 100, 26), 0.02, (150, 165, 200), 0.5)
    cam2((1.9, -1.2, 1.1), (-1.8, 16.0, 2.6), 22, roll=-4)
    return 6


# ------------------------------------------------------------------ 2. dry fog after rain + abandoned mine
def scene2():
    vx = W.Vox(); W.ground(vx, -60, 60, -14, 90); r = random.Random(31)
    # hillside with the mine (stone cliff face at y>=14)
    for x in range(-40, 41):
        for y in range(14, 60):
            h = int(9 + 5 * math.sin(x * 0.13) + 3 * math.sin(x * 0.31 + 1) + (y - 14) * 0.4)
            for z in range(0, h):
                t = "stone" if z < h - 1 else ("grass" if r.random() < 0.5 else "gravel")
                if z < h - 1 and r.random() < 0.12: t = r.choice(["gravel", "deepslate", "mossy_cobble"])
                vx.set(x, y, z, t)
    for y in range(14, 40):                                             # tunnel 3 wide 4 high
        for x in (-1, 0, 1):
            for z in range(0, 4): vx.clear(x, y, z)
        for x in (-1, 0, 1): vx.set(x, y, -1, "gravel")
    for z in range(0, 4):                                               # dark-oak frame
        vx.set(-2, 13, z, "dark_oak"); vx.set(2, 13, z, "dark_oak")
    for x in range(-2, 3): vx.set(x, 13, 4, "dark_oak")
    vx.clear(2, 13, 2); vx.set(2, 13, 2, None) if False else None      # broken post gap
    for y in range(-14, 14):
        if r.random() < 0.6: vx.set(r.choice((-1, 0, 1)), y, -1, "gravel")
    for _ in range(40):
        x, y = r.randint(-30, 30), r.randint(-6, 12)
        if (abs(x) > 9 or y < 0) and not (abs(x) < 5 and y < 0): dead_tree(vx, x, y, r.randint(5, 9), r.randint(0, 999))
    vx.build("world")
    # broken rails (iron + spruce sleepers)
    rail = FLAT("rail", (90, 88, 86), 0.5, 0.5); sl = W.BLK4("spruce"); d = W.Decor(); u = S5.UVBoxes()
    for y in range(-6, 30):
        if y in (2, 3, 9): continue
        u.box((0.5, y + 0.5, 0.04), (1.1, 0.22, 0.08), sl)
        for xx in (0.18, 0.82):
            if not (y == 4 and xx > 0.5) and not (y == 10):
                d.box((xx, y + 0.5, 0.1), (0.06, 1.0, 0.06), rail, R(6) if y in (4, 11) else 0)
    d.box((1.6, 2.6, 0.06), (0.06, 1.0, 0.06), rail, R(40)); d.build("rails"); u.build("sleepers")
    # single flickering lantern hanging on the frame
    lt = W.Decor(); lt.box((-1.5, 12.7, 3.3), (0.35, 0.35, 0.45), S5.emis("lantern", (255, 170, 70), 6.0)); lt.build("lantern")
    plight((-1.5, 12.3, 3.25), 45, (255, 150, 60), 0.08, "lanternL")
    glow_eyes((0.5, 24, 1.8), 1.3)
    p, pp = actor("pip", (-2.4, 4.4), 165, "scared", {"armR.fwd": 70, "armR.elbow": 55}, seed=3, look=(0.5, 24, 1.8))
    ro, pr = actor("rocky", (3.0, 4.0), 205, "eek", None, seed=5, look=(0.5, 24, 1.8))
    k, pk = actor("kai", (-1.0, 1.2), 25, "scared", {"armL.fwd": 40, "armL.elbow": 100, "armR.fwd": 40, "armR.elbow": 100}, seed=4, look=(5.2, -8.0, 1.4))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 25); helmet_lamp(ro, 40, 26)
    night_sky(zen=(4, 6, 12), hor=(18, 22, 30), light=0.25, stars=False)
    moonlight((58, 0, 25), 2.2, (150, 170, 220), 1.5)
    fog((0, 10, 0.6), (90, 70, 1.2), 0.1, (170, 180, 200), 0.2, "groundfog")
    fog((0, 10, 6), (90, 70, 10), 0.025, (140, 150, 180), 0.4)
    cam2((0.8, -5.6, 1.3), (0.4, 14.0, 2.4), 22, roll=3)
    return 6


# ------------------------------------------------------------------ 3. crystal cave redo
def scene3():
    vx = W.Vox(); r = random.Random(11)
    X0, X1, Y0, Y1, Z0, Z1 = -34, 34, -6, 66, -3, 30
    C = V((0, 28, 9)); RAD = V((28, 32, 17))
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1):
            for z in range(Z0, Z1 + 1):
                q = V(((x - C.x) / RAD.x, (y - C.y) / RAD.y, (z - C.z) / RAD.z))
                nn = 0.08 * math.sin(x * 0.5) + 0.08 * math.sin(y * 0.4 + 1) + 0.06 * math.sin(z * 0.7)
                if (q.length < 1.0 + nn and z >= 0) or (abs(x - 4) <= 2 and 0 <= z <= 4 and y >= 55): continue
                vx.set(x, y, z, "deepslate" if (z < 4 or r.random() < 0.5) else "stone")
    for x in range(-15, 16):
        for y in range(8, 46):
            if ((x / 15) ** 2 + ((y - 27) / 19) ** 2) < 1: vx.set(x, y, -1, "water"); vx.set(x, y, -2, "deepslate")
    floor = []
    for _ in range(900):
        x, y, z = r.randint(-28, 28), r.randint(-4, 60), r.randint(0, 3)
        if vx.get(x, y, z) is None and vx.get(x, y, z - 1) not in (None, "water"): floor.append((x, y, z))
    cols = []
    floor = [f for f in floor if not (0 <= f[0] <= 7 and 45 <= f[1] <= 53) and not (-5 <= f[0] <= 3 and 40 <= f[1] <= 50)]
    for (x, y, z) in floor[::4]:
        t = "crystal" if r.random() < 0.75 else "crystal_cyan"; h = r.randint(1, 3)
        for kk in range(h): vx.set(x, y, z + kk, t)
        cols.append((x, y, z + h, t))
    for (x, y, h, t) in ((7, 47, 3, "crystal_cyan"), (9, 44, 2, "crystal")):   # crystals near the heroes (face light)
        for kk in range(h): vx.set(x, y, kk, t)
        cols.append((x, y, h, t))
    vx.build("world")
    sp = W.Sprites(); shard_field(sp, floor[1::4], r, 2)
    for (x, y, z, t) in cols: sp.add(x + 0.5, y + 0.5, z, t + "_shard", 1.3, r.uniform(0, 3))
    sp.build("shards")
    for (x, y, z, t) in cols[::3] + cols[-3:]:
        plight((x + 0.5, y + 0.5, z + 0.8), 160, (190, 110, 255) if t == "crystal" else (110, 220, 255), 0.5)
    # heroes at the tunnel mouth facing INTO the cave (toward the camera)
    p, pp = actor("pip", (3.0, 49.5), 8, "scared", {"armR.fwd": 70, "armR.elbow": 55}, seed=3, look=(-6, 18, 0.2))
    ro, pr = actor("rocky", (5.2, 50.3), -6, "eek", None, seed=5, look=(-6, 18, 0.2))
    k, pk = actor("kai", (4.2, 51.6), 0, "shock", None, seed=4, look=(-6, 18, 0.2))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 30); helmet_lamp(ro, 120, 30)
    plight((4.0, 46.5, 2.4), 60, (140, 200, 255), 1.0, "facefill")       # cool crystal bounce on faces
    # something watching from the water (eyes just above the surface, foreground)
    glow_eyes((-0.6, 44.5, 0.05), 1.4)
    night_sky(zen=(0, 0, 0), hor=(0, 0, 0), light=0.0, stars=False)
    fog((0, 28, 10), (66, 70, 30), 0.01, (150, 130, 220), 0.4)
    cam2((-3.8, 40.8, 0.75), (3.9, 50.5, 1.4), 30, roll=-3)
    return 6


# ------------------------------------------------------------------ 4. temple hall redo
def scene4():
    vx = W.Vox(); r = random.Random(17); L = 27
    for y in range(-6, L + 4):
        for x in range(-5, 6):
            vx.set(x, y, -1, "deepslate_bricks" if (x + y) % 7 else "stone_bricks"); vx.set(x, y, 8, "stone_bricks")
        for z in range(0, 8):
            for x in (-5, 5): vx.set(x, y, z, "mossy_bricks" if r.random() < 0.18 else ("deepslate_bricks" if z in (0, 7) else "stone_bricks"))
    for x in range(-5, 6):
        for z in range(0, 9): vx.set(x, L + 3, z, "deepslate_bricks"); vx.set(x, -6, z, "stone_bricks")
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
        for (x, rot) in ((-3.98, -90), (4.98, 90)):
            me = bpy.data.meshes.new("mural"); me.from_pydata([(-2.4, 0, -1.2), (2.4, 0, -1.2), (2.4, 0, 1.2), (-2.4, 0, 1.2)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
            me.materials.append(mat); o = link(bpy.data.objects.new("mural", me)); o.location = (x, y + 1.0, 3.4); o.rotation_euler = (0, 0, R(rot))
    sp = W.Sprites()
    for y in range(-4, L, 2):
        for x in (-3.4, 4.4):
            if r.random() < 0.8: sp.add(x, y + r.uniform(0, 1), 6.9, "cobweb", 1.3, r.uniform(0, 3.14))
        if r.random() < 0.3: sp.add(r.uniform(-3, 4), y, 7.0, "cobweb", 1.1, r.uniform(0, 3.14))
    for (x, y, z) in ((-3.5, 1.0, 0.5), (4.4, 2.5, 0.6), (-3.5, 3.5, 3.0)): sp.add(x, y, z, "cobweb", 1.4, 0.7)
    sp.build("webs")
    god_rays([((hx + 3.0, hy + 4.0, 16), (hx, hy - 0.5, 0)) for (hx, hy) in holes], 16000, 6, (160, 185, 230))
    herobrine((0.5, L - 0.5, 0), 0, 1.3)
    plight((0.5, L + 2.2, 1.8), 140, (130, 150, 220), 1.0, "backrim")
    # Pip in the foreground, scared, torch as the only warm key on his face
    p, pp = actor("pip", (1.5, 3.0), -25, "eek", {"armR.fwd": 85, "armR.elbow": 70, "armR.abd": 12, "armL.fwd": 30, "armL.elbow": 110, "armL.twist": 50,
                  "spine.pitch": -8}, seed=3, look=(-2.0, -1.0, 1.6))
    ro, pr = actor("rocky", (-1.6, 6.4), 180, "scared", None, seed=5, look=(0.5, L, 2.6))
    bake_all([pp, pr])
    hand_torch(p, "R", 90); helmet_lamp(ro, 35, 26)
    plight((1.0, 2.2, 1.35), 30, (255, 150, 70), 0.15, "torchkey")
    night_sky(zen=(0, 0, 0), hor=(0, 0, 0), light=0.0, stars=False)
    fog((0.5, L / 2, 4), (10.5, L + 10, 8.5), 0.025, (160, 170, 190), 0.6)
    plight((0.5, 12, 6.5), 120, (120, 140, 200), 3.0, "coldamb")
    cam2((-0.4, 0.2, 0.7), (2.0, 20.0, 2.4), 18, roll=-9)
    return 6


SCENES = {1: scene1, 2: scene2, 3: scene3, 4: scene4}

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
