"""DOOMSDAY EP1 shots, scenes 1-5."""
from sets import *

# ================= SCENE 1: space cold open (30 s) =================
def s01(n):
    P1, P2 = space_set(900)
    planets_motion(P1, P2, [(1, 30), (300, 28.5), (480, 22.5), (620, 16.5), (720, 13.2)], (0, 40))
    cry = box((2, 2, 2), (0, -6, 0), E("cry", (90, 255, 130), 0), rot=(45, 35, 0), bevel=False)
    for f, v in ((110, 0), (128, 25), (160, 6), (720, 8)): key_emit(MATS["cry"], f, v)
    kf(cry, "rotation_euler", 1); cry.rotation_euler.z = R(540); kf(cry, "rotation_euler", 720)
    fl = flash_light(128, (0, -6, 0), (90, 255, 130), 40000, 40)
    for o, st in ((P1, 150), (P2, 158)):
        beam(st, 720, lambda f: V((0, -6, 0)), lambda f, o=o: (S().frame_set(f), o.location.copy() + (V((0, -6, 0)) - o.location).normalized() * 11.3)[1],
             E("beam1", (110, 255, 150), 8), w=0.38, grow=20, step=3, jag=1.0, segs=9, seed=st)
    planet_debris(540, 720, P1, -1, 35, 1); planet_debris(540, 720, P2, 1, 35, 2)
    cam = Cam(30)
    cam.at(1, (-6, -95, 10), (0, 0, 0)); cam.at(300, (-3, -80, 6), (0, 0, 0)); cam.at(560, (0, -62, 3), (0, 0, 0)); cam.at(720, (1, -52, 1.5), (0, 0, 0))
    cam.shake(600, 720, 0.6)
    sfx("space_drone", 0, 0.8); sfx("shimmer", 4.6, 0.8); sfx("energy_zap", 6.2, 0.7); sfx("crackle_loop", 6.5, 0.5)
    sfx("rumble_rise", 12, 0.9); sfx("boom_big", 25.0, 1.0)
    say(None, "L01", 7.2)
    TL.setdefault("overlays", []).append(dict(img="title.png", t0=25.0, t1=30.0)); TL.setdefault("flash", []).append(25.0)

# ================= SCENE 2: the lab (45 s) =================
def lab_common():
    cry = lab_set(); man = Char("man", (0, -1.2, 0), 180); rest(man, 1); return cry, man

def s02a(n):   # 6 s wide establishing, dolly in
    cry, man = lab_common(); place(man, 1, (0, -6, 0), 0); vis(man, 1, False)
    cam = Cam(24); cam.at(1, (6, -12, 7), (0, 2, 2.5)); cam.at(n, (3, -7, 4.5), (0, 2, 2.5))
    sfx("lab_hum", 0, 0.6); sfx("door_creak", 3.5, 0.5)

def s02b(n):   # 6 s man walks in from behind to the table
    cry, man = lab_common()
    locomote(man, 1, 80, [(-0.5, -7, 0), (0, -0.4, 0)]); rest(man, 90, head=(-15, 0, 0)); idle(man, 90, n)
    cam = Cam(32); cam.at(1, (2.5, -13, 4.5), (0, -4, 3)); cam.at(n, (1.5, -7.5, 4.5), (0, 1, 3.2))
    for t in (0.3, 0.9, 1.5, 2.1, 2.7, 3.3): sfx("step", t, 0.4)

def s02c(n):   # 5 s close: the mask rises from the table (seen over his shoulder)
    cry, man = lab_common(); place(man, 1, (0, -0.4, 0), 180)
    mk = plane(0.94, 0.86, (0, 2.4, 2.12), IMG("grimmask", "mask_grim.png", "maske_grim.png", 6, alpha=True), rot=(0, 0, 0))
    rest(man, 1, head=(-30, 0, 0)); pose(man, 1, armL=(-40, 0, 0), armR=(-40, 0, 0))
    pose(man, 40, armL=(-70, 0, 0), armR=(-70, 0, 0)); pose(man, 100, armL=(-95, 0, 10), armR=(-95, 0, -10), head=(5, 0, 0))
    kf(mk, "location", 40); kf(mk, "rotation_euler", 40)
    mk.location = (0, 0.6, 3.85); mk.rotation_euler = (R(90), 0, R(180)); kf(mk, "location", 100); kf(mk, "rotation_euler", 100)
    cam = Cam(45); cam.at(1, (4.2, 5.0, 4.6), (0, 0.3, 3.0)); cam.at(n, (3.6, 4.4, 4.8), (0, 0.2, 3.6))
    sfx("mask_lift", 1.6, 0.6)

def s02d(n):   # 6 s front close: mask clamps onto face, cracks ignite, eyes glow
    lab_set(); g = Char("grim", (0, 0, 0), 0); rest(g, 1); idle(g, 1, n)
    for o in g.armor + [g.crown, g.cape, g.core]: vis(o, 1, False)
    g.mask.location.y = -1.6; kf(g.mask, "location", 1); kf(g.mask, "location", 30)
    g.mask.location.y = -0.48; kf(g.mask, "location", 40)
    for o in g.mask_parts[1:]: vis(o, 1, False); vis(o, 40, True)
    m = MATS["grimmask"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 0), (42, 0), (60, 14), (90, 6)): m.default_value = v; m.keyframe_insert("default_value", frame=f)
    blink(g, [44]); pose(g, 1, head=(-4, 0, 0)); pose(g, 40, head=(6, 0, 0)); pose(g, 70, head=(-3, 0, 0))
    flash_light(60, (0, -2, 4.5), (90, 255, 130), 900, 30)
    cam = Cam(60); cam.at(1, (0.4, -5.2, 3.9), (0, 0, 3.75)); cam.at(n, (0.2, -4.2, 3.8), (0, 0, 3.75))
    sfx("mask_clamp", 1.55, 0.9); sfx("energy_ignite", 2.4, 0.8)

def s02e(n):   # 8 s plan on the wall, then camera finds him in front of it
    cry = lab_set(); g = Char("grim", (0, 4.5, 0), 180); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 4, 40)
    for o in g.armor + [g.crown]: vis(o, 1, False)
    cam = Cam(35); cam.at(1, (0, 1.0, 6.0), (0, 7.4, 6.0)); cam.at(100, (0, 0.5, 6.0), (0, 7.4, 6.0)); cam.at(n, (-3, -1.5, 4.8), (0, 4.5, 3.6))
    sfx("lab_hum", 0, 0.5); sfx("tension_hit", 4.0, 0.7)

def s02f(n):   # 10 s medium: "They laughed at me. Tomorrow... no one will laugh."
    cry = lab_set(); g = Char("grim", (0, -0.2, 0), 0); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 6, 30)
    for o in g.armor + [g.crown]: vis(o, 1, False)
    pose(g, 1, armR=(-10, 0, 0)); pose(g, 70, armR=(-40, -20, 0)); pose(g, 140, armR=(-60, -40, 10))
    t = say(g, "L02", 1.0); say(g, "L03", t + 1.2)
    cam = Cam(40); cam.at(1, (1.5, -8, 3.6), (0, 0, 3.4)); cam.at(n, (0.8, -6.2, 3.8), (0, 0, 3.7))

def s02g(n):   # 4 s he grabs the crystal -> green flash
    cry = lab_set(); g = Char("grim", (0, 0.4, 0), 180); rest(g, 1)
    for o in g.armor + [g.crown]: vis(o, 1, False)
    pose(g, 1, armR=(-30, 0, 0)); pose(g, 20, armR=(-80, 0, 0)); pose(g, 30, armR=(-70, 0, 0))
    S().frame_set(30); bpy.context.view_layer.update()
    kf(cry, "location", 26); cry.location = g.hand(1, 30); kf(cry, "location", 30)
    for f, v in ((28, 12), (34, 80), (60, 30)): key_emit(MATS["labcrystal"], f, v)
    flash_light(34, (0, 1.5, 3.5), (90, 255, 130), 30000, 40)
    cam = Cam(30); cam.at(1, (3.5, 5.5, 4.5), (0, 1.5, 3)); cam.at(n, (3.0, 4.8, 4.2), (0, 1.5, 3))
    sfx("grab", 1.2, 0.7); sfx("power_surge", 1.35, 1.0)

# ================= SCENE 3: Vinn's day (45 s) =================
def s03a(n):   # 5 s aerial city
    plaza_set("day", seed=3); tree((0, 0), 1, 1.5)
    cam = Cam(28); cam.at(1, (-60, -70, 45), (0, 0, 5)); cam.at(n, (-30, -55, 32), (0, 0, 5))
    sfx("city_amb", 0, 0.6); sfx("whoosh", 3.0, 0.5)

def s03b(n):   # 8 s Vinn swings along a street canyon (fast arcs)
    street_set("day"); v = Char("vinn", (0, 0, 0)); rest(v, 1)
    path = []; anchors = []
    for i in range(4):
        x0 = -45 + i * 22
        for k in range(9):
            u = k / 8; path.append((x0 + 22 * u, -1 + 2 * math.sin(u * math.pi), 15 - 9 * math.sin(u * math.pi)))
        anchors.append((x0 + 11, 9.2, 24))
    fpp = n / len(path)
    for i, p in enumerate(path):
        f = 1 + int(i * fpp); place(v, f, p, -90)
        u = (i % 9) / 8
        pose(v, f, armR=(-10, -175, 0), armL=(-30, 30 + 30 * u, 0), legL=(40 * (1 - u), 0, 0), legR=(-30 * u + 20, 0, 0), chest=(-20 + 25 * u, 0, 0))
    G = M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6)
    for i, a in enumerate(anchors):
        f0 = 1 + int(i * 9 * fpp); f1 = f0 + int(9 * fpp)
        beam(f0, f1 - 2, lambda f: v.hand(1, f), lambda f, a=a: a, G, w=0.14, grow=3, step=2)
        sfx("vine_thwip", (f0 - 1) / FPS, 0.8); sfx("whoosh", (f0 + 8) / FPS, 0.6)
    cam = Cam(30)
    for f in range(1, n + 1, 12):
        S().frame_set(f); bpy.context.view_layer.update(); p = v.root.location.copy()
        cam.at(f, V((p.x - 9, -3.6, max(5.5, p.z - 1))), p + V((3, 0, 1.5)))

def s03c(n):   # 6 s kid with balloon in the park; balloon slips and floats up
    park_set(); kid = Char("kid", (0, 0, 0), 0, 0.7); rest(kid, 1); idle(kid, 1, n)
    b = balloon((0, 0, 0)); S().frame_set(1)
    b.parent = kid.elbow[1]; b.location = (0, 0, -0.7)
    pose(kid, 1, armR=(-60, 0, 0)); pose(kid, 40, armR=(-60, 0, 0))
    pose(kid, 48, armR=(-150, 0, 0), head=(-30, 0, 0), legL=(10, 0, 0)); pose(kid, 70, armR=(-160, 0, 0), head=(-45, 0, 0), z=0.2); pose(kid, 80, z=0)
    kf(b, "location", 44)
    b.location = (0.6, 0.2, -10); kf(b, "location", n)     # in arm space: up = -z
    say(kid, "L04", 2.4)
    cam = Cam(32); cam.at(1, (2, -7, 2.6), (0, 0, 2.2)); cam.at(n, (3, -10, 2.2), (0, 0, 3.6))
    sfx("park_amb", 0, 0.6); sfx("pop_slip", 1.8, 0.4)

def s03d(n):   # 6 s Vinn swings in, grabs balloon with the vine, lands, gives it back
    park_set(); kid = Char("kid", (0, 0, 0), 0, 0.7); rest(kid, 1); pose(kid, 1, armR=(-160, 0, 0), head=(-40, 0, 0))
    v = Char("vinn", (-14, 3, 9)); rest(v, 1)
    b = balloon((1.5, 1, 7))
    place(v, 1, (-14, 3, 9), -90); pose(v, 1, armR=(-10, -170, 0), legL=(30, 0, 0))
    place(v, 18, (-6, 2, 8.5)); pose(v, 18, armR=(-60, -100, 0))
    beam(12, 24, lambda f: v.hand(1, f), lambda f: b.location + V((0, 0, 1.6)), M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6), w=0.12, grow=4)
    kf(b, "location", 24); b.location = (-3.5, 2, 5); kf(b, "location", 40)
    place(v, 40, (-2.5, 2, 0), -90); pose(v, 40, armR=(-90, 0, 0), legL=(-40, 0, 0), legR=(30, 0, 0), z=-0.5)
    place(v, 50, (-2.2, 1.2, 0), -60); rest(v, 52); pose(v, 52, armR=(-70, 0, -10))
    b.location = (-1.0, 1.0, 1.2); kf(b, "location", 60)
    pose(kid, 40, armR=(-60, 0, 0), head=(-5, 0, 0)); pose(kid, 62, armR=(-80, 0, 0))
    place(kid, 1, rotz=0); place(kid, 45, rotz=-60)
    t = say(v, "L05", 1.0, nod=False); say(kid, "L06", 2.9); say(v, "L07", 4.0)
    idle(kid, 60, n); idle(v, 60, n)
    cam = Cam(30); cam.at(1, (4, -11, 5), (-6, 2, 6)); cam.at(40, (3, -10, 3.5), (-2, 1, 2.5)); cam.at(n, (2, -8, 3.2), (-1, 1, 2.6))
    sfx("vine_thwip", 0.45, 0.8); sfx("land", 1.62, 0.8); sfx("whoosh", 0.1, 0.6)

def s03e(n):   # 5 s timelapse: day -> sunset over the rooftops
    roof_set("sunset")
    s = S().world.node_tree.nodes["Background"].inputs[1]
    for f, v in ((1, 1.6), (n, 0.9)): s.default_value = v; s.keyframe_insert("default_value", frame=f)
    cam = Cam(24); cam.at(1, (-10, 6, 6), (0, -40, 8)); cam.at(n, (-8, 6, 5), (8, -40, 4))
    sfx("timelapse_whoosh", 0.2, 0.6)

def s03f(n):   # 15 s Vinn sits on the roof edge, looks at the gold leaf
    roof_set("sunset"); v = Char("vinn", (0, -2.4, 0.15)); rest(v, 1)
    pose(v, 1, legL=(-90, 0, 0), legR=(-80, 0, 0), z=-1.0, chest=(10, 0, 0), armR=(-60, 0, 20), armL=(-55, 0, -25), head=(25, 0, 0))
    lf = leaf_obj((0, 0, 0), 0.9, parent=v.elbow[1]); lf.location = (0.1, -0.2, -0.85); lf.rotation_euler = (R(90), 0, 0)
    idle(v, 1, n)
    t = say(v, "L08", 3.0); say(v, "L09", t + 1.4)
    pose(v, 200, head=(15, 0, -10)); pose(v, 260, head=(-10, 0, 0))
    cam = Cam(40); cam.at(1, (4, -9, 1.5), (0, -2.4, 3.2)); cam.at(150, (3, -8, 2.3), (0, -2.4, 3.2)); cam.at(n, (1.2, -6.5, 2.8), (0, -2.4, 3.2))
    sfx("wind_soft", 0, 0.5); sfx("music_theme_soft", 0, 0.0)

# ================= SCENE 4: the sign (30 s) =================
def s04a(n):   # 6 s Vinn looks up; reverse: the blue planet is huge
    roof_set("sunset", planet=(260, 70, 70)); v = Char("vinn", (0, -2.4, 0.15)); rest(v, 1)
    pose(v, 1, legL=(-90, 0, 0), legR=(-80, 0, 0), z=-1.0, armR=(-60, 0, 20), head=(20, 0, 0))
    pose(v, 30, head=(-25, 0, 0)); pose(v, 50, z=0, legL=(0, 0, 0), legR=(0, 0, 0), head=(-30, 0, 0), armR=(-20, 0, 0))
    cam = Cam(20); cam.at(1, (0.5, 6, 2.5), (0, -60, 25)); cam.at(n, (0.5, 5, 2.0), (0, -60, 30))
    sfx("tension_hit", 0.8, 0.8); sfx("planet_hum", 0.5, 0.8)

def s04b(n):   # 5 s close: the leaf glows in his hand
    roof_set("sunset", planet=(260, 70, 70)); v = Char("vinn", (0, -2.4, 0.15)); rest(v, 1); pose(v, 1, armR=(-80, 0, 15), head=(25, 0, 0))
    lf = leaf_obj((0, 0, 0), 0.9, glow=1, parent=v.elbow[1]); lf.location = (0.1, -0.2, -0.85); lf.rotation_euler = (R(90), 0, 0)
    for f, val in ((1, 0.5), (40, 6), (70, 2), (100, 8), (n, 4)): key_emit(MATS["leafglow"], f, val)
    light("POINT", (0.9, -4.6, 2.2), 40, (255, 210, 90), 0.3)
    hp = v.hand(1, 1)
    cam = Cam(70); cam.at(1, hp + V((0.8, -3.2, 0.9)), hp); cam.at(n, hp + V((0.6, -2.6, 0.8)), hp)
    sfx("shimmer", 1.0, 0.7)

def s04c(n):   # 5 s Vinn: "That wasn't there yesterday..."
    roof_set("sunset", planet=(260, 70, 70)); v = Char("vinn", (0, -2.4, 0.15), 180); rest(v, 1, head=(-20, 0, 0)); idle(v, 1, n)
    say(v, "L10", 1.0)
    cam = Cam(45); cam.at(1, (1.5, 3.5, 3.2), (0, -2.4, 3.7)); cam.at(n, (1.0, 2.6, 3.4), (0, -2.4, 3.8))

def s04d(n):   # 8 s quake: windows shatter, people run
    P = plaza_set("sunset", planet=(260, 70, 70), seed=4)
    crowd(14, (-10, 10, -10, 10), 3, run_to=(0, -40), f0=20, f1=n + 90)
    for i in range(6):
        burst(20 + i * 12, (random.uniform(-18, 18), random.uniform(15, 20), random.uniform(4, 12)), 14, [E("glass", (180, 220, 255), 1.5)], 5, (0.1, 0.25), 30, seed=i)
    cam = Cam(26); cam.at(1, (0, -24, 5), (0, 0, 4)); cam.at(n, (0, -20, 4.5), (0, 0, 4)); cam.shake(15, n, 0.35)
    say(None, "L11", 2.0)
    sfx("quake_rumble", 0.5, 1.0); sfx("glass_shatter", 0.9, 0.8); sfx("glass_shatter", 1.9, 0.6); sfx("crowd_panic", 1.2, 0.7)

def s04e(n):   # 6 s Vinn leaps off the roof toward the center
    roof_set("sunset", planet=(260, 70, 70)); v = Char("vinn", (0, 2, 0), 0); rest(v, 1)
    locomote(v, 1, 30, [(0, 2, 0), (0, -2.6, 0)], run=True)
    place(v, 30, (0, -2.6, 0.3)); pose(v, 32, armL=(-160, 0, 20), armR=(-160, 0, -20), legL=(-30, 0, 0), legR=(30, 0, 0), chest=(-30, 0, 0))
    place(v, 50, (0, -14, 6)); place(v, n, (0, -40, -10))
    pose(v, 60, armR=(-170, 0, 0), armL=(-20, 0, 0)); beam(70, n, lambda f: v.hand(1, f), lambda f: (5, -60, 20), M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6), w=0.14, grow=4)
    cam = Cam(28); cam.at(1, (5, 8, 3.5), (0, -2, 2.5)); cam.at(40, (4, 4, 3.0), (0, -8, 3)); cam.at(n, (3, -2, 2.0), (0, -30, -2))
    sfx("run_steps", 0.1, 0.6); sfx("whoosh", 1.3, 0.8); sfx("vine_thwip", 2.9, 0.7)

# ================= SCENE 5: the villain arrives (50 s) =================
def s05a(n):   # 8 s green cracks spread across the plaza, smoke
    plaza_set("doom", planet=(240, 75, 80), seed=4)
    rnd = random.Random(2); GL = E("crackg", (90, 255, 130), 6)
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(4, 13); st = 10 + int(i * 3)
        seg = box((0.25, L, 0.05), (0, 0, 0.22), GL, rot=(0, 0, math.degrees(a)), bevel=False)
        seg.scale = (1, 0.01, 1); kf(seg, "scale", st); seg.scale = (1, 1, 1); kf(seg, "scale", st + 14)
        seg.location = (math.sin(-a) * L / 2 * -1, math.cos(a) * L / 2, 0.22)
    smoke(60, n, (0, 0, 0), (30, 70, 40), 40, 2.5, 6, 1, emit=0.4)
    light("POINT", (0, 0, 1.5), 3000, (90, 255, 130), 2)
    cam = Cam(24); cam.at(1, (0, -22, 14), (0, 0, 0)); cam.at(n, (6, -18, 9), (0, 0, 1)); cam.shake(1, n, 0.12)
    sfx("ground_crack", 0.4, 0.9); sfx("ground_crack", 1.5, 0.7); sfx("smoke_hiss", 2.4, 0.6); sfx("villain_drone", 0, 0.7)

def s05b(n):   # 8 s Grimvault steps out of the smoke, low hero angle
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (0, 6, -4.5), 0); rest(g, 1); flutter(g, 1, n, 10, 24)
    place(g, 1, (0, 6, -4.5)); place(g, 60, (0, 6, 0)); idle(g, 70, n)
    locomote(g, 70, n, [(0, 6, 0), (0, 2.5, 0)])
    smoke(1, n, (0, 6, 0), (30, 70, 40), 40, 2.5, 6, 2, emit=0.4)
    light("POINT", (0, 5, 1.0), 2500, (90, 255, 130), 2)
    orb = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb.parent = g.elbow[1]; orb.location = (0, 0, -0.85)
    cam = Cam(22); cam.at(1, (2, -9, 0.6), (0, 6, 3.5)); cam.at(n, (1.5, -6, 0.8), (0, 3, 4.0))
    sfx("rise_rumble", 0.2, 0.9); sfx("villain_sting", 2.6, 1.0)
    for t in (3.0, 3.6, 4.2, 4.8, 5.4, 6.0, 6.6): sfx("heavy_step", t, 0.7)

def s05c(n):   # 6 s close on the mask: real eyes behind it
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (0, 2.5, 0), 0); rest(g, 1); idle(g, 1, n)
    pose(g, 1, head=(0, 0, -8)); pose(g, 60, head=(-4, 0, 6)); blink(g, [80])
    cam = Cam(80); cam.at(1, (0.3, -3.5, 3.85), (0, 2.5, 3.8)); cam.at(n, (0.2, -2.4, 3.82), (0, 2.5, 3.8))
    sfx("heartbeat", 0.4, 0.7)

def s05d(n):   # 8 s "Your world is too small. I'll crush two into one."
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (0, 2.5, 0), 0); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 8, 26)
    orb = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb.parent = g.elbow[1]; orb.location = (0, 0, -0.85)
    pose(g, 1, armR=(-20, 0, 0)); pose(g, 60, armR=(-90, -40, 0)); pose(g, 120, armR=(-110, -30, 0))
    t = say(g, "L12", 0.6); say(g, "L13", t + 0.6)
    for f, v in ((1, 8), (100, 30), (130, 12)): key_emit(MATS["orb"], f, v)
    cam = Cam(32); cam.at(1, (-3, -9, 3.2), (0, 2.5, 3.6)); cam.at(n, (-2, -7, 3.4), (0, 2.5, 3.8))

def s05e(n):   # 6 s Vinn lands in the plaza and fires his vine
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (0, 4, 0), 180); rest(g, 1); idle(g, 1, n)
    v = Char("vinn", (0, -20, 10), 0); rest(v, 1)
    place(v, 1, (0, -20, 10)); place(v, 22, (0, -6, 0)); pose(v, 1, armL=(-160, 0, 10), armR=(-160, 0, -10), legL=(30, 0, 0))
    pose(v, 22, legL=(-50, 0, 0), legR=(40, 0, 0), z=-0.6, armR=(-30, 0, 0), armL=(-30, 0, 0)); pose(v, 30, z=-0.2, legL=(-20, 0, 0), legR=(20, 0, 0))
    burst(22, (0, -6, 0.2), 16, [M("plazastone", (175, 170, 160))], 5, (0.15, 0.3), 20, seed=3)
    say(v, "L14", 1.6)
    pose(v, 80, armR=(-90, 0, 0)); pose(v, 86, armR=(-95, 0, 0))
    beam(88, n, lambda f: v.hand(1, f), lambda f: g.headpos(f) + V((0, 0, -1.2)), M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6), w=0.14, grow=5)
    cam = Cam(26); cam.at(1, (9.5, -9, 3), (0, -8, 4)); cam.at(30, (8.5, -8.5, 2.5), (0, -6, 2)); cam.at(n, (7.5, -7.5, 3), (0, -1, 3))
    sfx("land_heavy", 0.9, 1.0); sfx("vine_thwip", 3.6, 0.9)

def s05f(n):   # 6 s Grimvault catches the vine, snaps it, flings Vinn into a wall
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (0, 4, 0), 180); rest(g, 1)
    v = Char("vinn", (0, -6, 0), 0); rest(v, 1); pose(v, 1, armR=(-95, 0, 0))
    G = M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6)
    pose(g, 1, armL=(-20, 0, 0)); pose(g, 8, armL=(-90, 0, 0))
    b = beam(1, 20, lambda f: v.hand(1, f), lambda f: g.hand(-1, f), G, w=0.14, grow=1)
    pose(g, 20, armL=(-100, 0, 30)); pose(g, 26, armL=(-60, -80, 0))
    place(v, 20, (0, -6, 0)); place(v, 34, (-7, -11, 4)); place(v, 40, (-11, -13, 3)); place(v, 60, (-11, -13, 0))
    pose(v, 24, chest=(30, 0, 40), armL=(-150, 0, 0), armR=(-150, 0, 0), legL=(40, 0, 0)); pose(v, 40, chest=(20, 0, 0), z=-0.8, legL=(-90, 0, 0), legR=(-80, 0, 0))
    burst(40, (-11, -13.6, 3), 20, [M("plazastone", (175, 170, 160)), M("wallchip", (170, 120, 100))], 6, (0.15, 0.35), 24, seed=5)
    box((6, 2, 8), (-11, -15.2, 4), facade_mat("fac(170, 120, 100)0.0", (170, 120, 100), (70, 100, 140)), bevel=False)
    cam = Cam(24); cam.at(1, (8, -2, 3.5), (0, -2, 3)); cam.at(26, (9, -3, 3.5), (-2, -4, 3)); cam.at(50, (-3, -7, 2.8), (-11, -13, 1.8)); cam.at(n, (-4, -8, 2.5), (-11, -13, 1.5))
    cam.shake(38, 60, 0.4)
    sfx("vine_snap", 0.85, 1.0); sfx("whoosh", 1.0, 0.8); sfx("wall_impact", 1.62, 1.0)

def s05g(n):   # 8 s "A boy with a vine? Go home."
    plaza_set("doom", planet=(240, 75, 80), seed=4); g = Char("grim", (-6, -6, 0), -130); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 8, 26)
    v = Char("vinn", (-11, -13, 0), 30); rest(v, 1, z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), chest=(25, 0, 0), armL=(-30, 0, 20), head=(-15, 0, 0))
    pose(g, 1, armR=(-10, 0, 0)); pose(g, 40, armR=(-70, 0, 20))
    say(g, "L15", 1.4)
    pose(v, 120, chest=(10, 0, 0), head=(-25, 0, 0))
    cam = Cam(26); cam.at(1, (-21.5, -17, 3.0), (-7.5, -7.5, 3.4)); cam.at(n, (-21, -16.5, 3.1), (-7.5, -7.5, 3.8))
    sfx("villain_laugh_low", 4.2, 0.5)

SHOTS_A = [("s01", 30, s01), ("s02a", 6, s02a), ("s02b", 6, s02b), ("s02c", 5, s02c), ("s02d", 6, s02d), ("s02e", 8, s02e), ("s02f", 10, s02f), ("s02g", 4, s02g),
           ("s03a", 5, s03a), ("s03b", 8, s03b), ("s03c", 6, s03c), ("s03d", 6, s03d), ("s03e", 5, s03e), ("s03f", 15, s03f),
           ("s04a", 6, s04a), ("s04b", 5, s04b), ("s04c", 5, s04c), ("s04d", 8, s04d), ("s04e", 6, s04e),
           ("s05a", 8, s05a), ("s05b", 8, s05b), ("s05c", 6, s05c), ("s05d", 8, s05d), ("s05e", 6, s05e), ("s05f", 6, s05f), ("s05g", 8, s05g)]
