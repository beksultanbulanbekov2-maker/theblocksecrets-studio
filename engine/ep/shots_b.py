"""DOOMSDAY EP1 shots, scenes 6-10."""
from sets import *

PL1 = (240, 75, 80)      # blue planet in the sky, scene 5-8
PL2 = (190, 120, 110)    # closer, scene 10 (fills half the sky)
VINE = lambda: M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6)
FIRE = lambda: E("fire", (255, 80, 10), 3)
FIRE2 = lambda: E("fire2", (255, 150, 30), 4)
ICE = lambda: E("iceb", (150, 235, 255), 3)
ICEW = lambda: M("icewall", (170, 230, 255), 0.15, 3, 0.05, 0.0, emit=0.6)
WIND = lambda: E("wind", (220, 200, 255), 2.5)

def vortex(f0, f1, center, r=2.0, h=6.0, n=40, seed=0, speed=1.0):
    rnd = random.Random(seed); piv = emp("vortex", center)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); z = rnd.uniform(0, h); rr = r * (0.5 + z / h)
        box((0.18, 0.18, 0.06), (rr * math.cos(a), rr * math.sin(a), z), WIND(), rot=(0, 0, math.degrees(a)), parent=piv, bevel=False)
    piv.scale = (0.01,) * 3; kf(piv, "scale", f0 - 1); piv.scale = (1, 1, 1); kf(piv, "scale", f0 + 10); kf(piv, "scale", f1 - 6)
    piv.scale = (0.01,) * 3; kf(piv, "scale", f1)
    piv.rotation_euler.z = 0; kf(piv, "rotation_euler", f0); piv.rotation_euler.z = speed * (f1 - f0) / 6; kf(piv, "rotation_euler", f1)
    for fc in piv.animation_data.action.fcurves if hasattr(piv.animation_data.action, "fcurves") else []:
        pass
    return piv

def heroes_line(rot=0, xs=(-4.5, -1.5, 1.5, 4.5), y=-4):
    v = Char("vinn", (xs[0], y, 0), rot); b = Char("blaze", (xs[1], y, 0), rot); fr = Char("frost", (xs[2], y, 0), rot); z = Char("zephyr", (xs[3], y, 0), rot)
    for c in (v, b, fr, z): rest(c, 1)
    return v, b, fr, z

# ================= SCENE 6: space, the pull grows (20 s) =================
def s06a(n):
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 16), (n, 14.5)], (40, 55))
    lightning_between(1, n, (-4.5, -1, 0), (4.5, -1, 0), seed=3, n=3)
    cam = Cam(32); cam.at(1, (10, -48, 8), (0, 0, 0)); cam.at(n, (6, -42, 5), (0, 0, 0))
    sfx("space_drone", 0, 0.8); sfx("crackle_loop", 0, 0.6); sfx("rumble_rise", 4, 0.7)

def s06b(n):   # a mountain tears off the green planet
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 14.5), (n, 13.5)], (55, 62))
    S().frame_set(60); bpy.context.view_layer.update()
    base = P1.location + V((9.5, -3, 4))
    mt = emp("mount", base)
    for i in range(14):
        s = 1.6 - i * 0.08; box((s, s, s), (random.uniform(-1, 1), random.uniform(-1, 1), i * 0.35), M("debrock", (110, 100, 90)) if i % 3 else M("debg", (70, 170, 60)), parent=mt, bevel=False)
    kf(mt, "location", 50); mt.location = base + V((6, -10, 14)); kf(mt, "location", n)
    kf(mt, "rotation_euler", 50); mt.rotation_euler = (R(80), R(40), 0); kf(mt, "rotation_euler", n)
    planet_debris(40, n, P1, -1, 30, 4)
    lightning_between(1, n, (-1.5, -1, 0), (1.5, -1, 0), seed=5, n=2)
    cam = Cam(40); cam.at(1, (-6, -36, 10), (-6, 0, 3)); cam.at(n, (-2, -34, 12), (0, -4, 8)); cam.shake(50, 90, 0.3)
    sfx("rock_tear", 2.0, 1.0); sfx("rumble_rise", 0, 0.7)

# ================= SCENE 7: Shard Squad arrives (50 s) =================
def s07a(n):   # 6 s Blaze lands in a fire streak
    plaza_set("doom", planet=PL1, seed=4); v = Char("vinn", (-11, -13, 0), 30); rest(v, 1, z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), head=(-25, 0, 0))
    b = Char("blaze", (-30, -40, 40), 0); rest(b, 1)
    place(b, 1, (-30, -40, 40)); place(b, 30, (-8, -10, 0)); pose(b, 1, armL=(-160, 0, 20), armR=(-160, 0, -20), legL=(30, 0, 0))
    pose(b, 30, legL=(-60, 0, 0), legR=(30, 0, 0), z=-0.7, armR=(-30, 0, -60), armL=(-20, 0, 50)); pose(b, 44, z=0, legL=(0, 0, 0), legR=(0, 0, 0), armR=(0, 0, 0), armL=(0, 0, 0))
    place(b, 44, rotz=-150); idle(b, 46, n)
    for k in range(0, 30, 2):
        S().frame_set(k + 1); p = b.root.location.copy() + V((0, 0, 2))
        o = box((0.6, 0.6, 0.6), p, FIRE() if k % 4 else FIRE2(), bevel=False); o.scale = (0.01,) * 3; kf(o, "scale", k)
        o.scale = (1, 1, 1); kf(o, "scale", k + 1); o.scale = (0.01,) * 3; kf(o, "scale", k + 14)
    burst(30, (-8, -10, 0.3), 40, [FIRE(), FIRE2()], 8, (0.12, 0.3), 24, seed=7); ring(30, (-8, -10), (255, 160, 40), 9)
    flash_light(30, (-8, -10, 1.5), (255, 150, 40), 6000, 16)
    cam = Cam(26); cam.at(1, (-2, -26, 3), (-14, -18, 10)); cam.at(30, (-1, -24, 2.5), (-8, -10, 2)); cam.at(n, (-2, -21, 3), (-9, -11, 2.5)); cam.shake(30, 44, 0.4)
    sfx("fire_streak", 0.1, 0.8); sfx("fire_impact", 1.22, 1.0)

def s07b(n):   # 6 s ice spreads, Frost slides in
    plaza_set("doom", planet=PL1, seed=4); fr = Char("frost", (14, -4, 0), 90); rest(fr, 1)
    for i in range(18):
        x = 14 - i * 1.3; t = box((2.4, 2.4, 0.1), (x, -10, 0.27), ICEW(), bevel=False); t.scale = (0.01, 0.01, 1); kf(t, "scale", 1 + i * 2)
        t.scale = (1, 1, 1); kf(t, "scale", 6 + i * 2)
    place(fr, 1, (16, -10, 0), 90); place(fr, 40, (-1.5, -10, 0)); pose(fr, 1, legL=(30, 0, 0), legR=(-20, 0, 0), armL=(-20, 0, 40), armR=(-20, 0, -40), chest=(-10, 0, 0))
    pose(fr, 40, legL=(0, 0, 0), legR=(0, 0, 0), armL=(0, 0, 0), armR=(0, 0, 0), chest=(0, 0, 0)); place(fr, 50, rotz=-160); idle(fr, 50, n)
    burst(36, (-1.5, -10, 0.3), 24, [ICE()], 5, (0.1, 0.25), 20, seed=2)
    cam = Cam(28); cam.at(1, (6, -24, 2.2), (8, -10, 1.5)); cam.at(n, (2, -21, 2.5), (-1.5, -10, 2.5))
    sfx("ice_spread", 0.1, 0.9); sfx("ice_slide", 0.5, 0.7); sfx("ice_crack", 1.7, 0.8)

def s07c(n):   # 6 s wind tornado, Zephyr descends
    plaza_set("doom", planet=PL1, seed=4); z = Char("zephyr", (-14, -6, 12), -70); rest(z, 1)
    place(z, 1, (-14, -6, 12)); place(z, 50, (-13, -8, 0)); pose(z, 1, armL=(0, 100, 0), armR=(0, -100, 0), legL=(10, 0, 0)); pose(z, 50, armL=(0, 20, 0), armR=(0, -20, 0), legL=(0, 0, 0))
    flutter(z, 1, n, 14, 14); vortex(1, n, (-13, -8, 0), 3.5, 12, 70, 3, 1.5); idle(z, 52, n)
    cam = Cam(26); cam.at(1, (-6, -22, 4), (-13, -8, 9)); cam.at(n, (-8, -19, 2.8), (-13, -8, 3))
    sfx("wind_gust", 0.1, 1.0); sfx("wind_loop", 0.5, 0.7)

def s07d(n):   # 6 s "Need a hand, kid?" Blaze helps Vinn up
    plaza_set("doom", planet=PL1, seed=4)
    v = Char("vinn", (-11, -13, 0), 30); rest(v, 1, z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), head=(-25, 0, 0), armR=(-40, 0, 0))
    b = Char("blaze", (-9.6, -10.6, 0), -150); rest(b, 1); idle(b, 1, n)
    pose(b, 1, armR=(-10, 0, 0)); pose(b, 14, armR=(-80, 0, 0), chest=(15, 0, 0))
    say(b, "L16", 0.6)
    pose(v, 60, armR=(-80, 0, 0)); pose(v, 80, z=0, legL=(0, 0, 0), legR=(0, 0, 0), head=(0, 0, 0), armR=(-30, 0, 0)); pose(b, 80, armR=(-30, 0, 0), chest=(0, 0, 0))
    idle(v, 82, n); say(v, "L17", 3.8)
    cam = Cam(32); cam.at(1, (-4, -20, 3), (-10.5, -12, 2.5)); cam.at(n, (-5, -19, 3.5), (-10.5, -12, 3.2))
    sfx("grab_hand", 2.6, 0.5)

def s07e(n):   # 8 s lineup + Frost & Zephyr intro lines
    plaza_set("doom", planet=PL1, seed=4)
    v, b, fr, z = heroes_line(180, y=-6)
    for c in (v, b, fr, z): idle(c, 1, n, hash(c.kind) % 9)
    flutter(z, 1, n, 8, 20)
    t = say(fr, "L18", 0.6); say(z, "L19", t + 0.3)
    pose(b, 1, armR=(0, 0, 0)); pose(b, 120, armR=(-60, -40, 0))
    cam = Cam(24)
    cam.at(1, (-9, 5, 2.2), (0, -6, 3)); cam.at(n, (8, 5, 2.4), (0, -6, 3.2))
    sfx("hero_sting", 0.1, 0.8)

def s07f(n):   # 16 s fight montage
    plaza_set("doom", planet=PL1, seed=4)
    g = Char("grim", (0, 4, 0), 180); rest(g, 1); flutter(g, 1, n, 10, 20)
    v, b, fr, z = heroes_line(0, xs=(-5, -2, 2, 5), y=-6)
    for c in (v, b, fr, z): place(c, 1, rotz=180); idle(c, 1, n)
    # 1) Blaze fire blast (frames 1-80), Grim blocks with a green shield
    pose(b, 10, armR=(-90, 0, 0), armL=(-90, 0, 0), chest=(-10, 0, 0)); pose(b, 70, armR=(-90, 0, 0)); pose(b, 80, armR=(0, 0, 0), armL=(0, 0, 0), chest=(0, 0, 0))
    beam(14, 70, lambda f: b.hand(1, f) + V((0, 0.4, 0)), lambda f: V((0, 2.8, 3.2)), FIRE(), w=0.6, grow=5, step=2, jag=0.25, segs=4, seed=1)
    sh = box((3.4, 0.15, 3.4), (0, 2.6, 3.2), E("shield", (90, 255, 130), 2.5), bevel=False); sh.scale = (0.01,) * 3; kf(sh, "scale", 12)
    sh.scale = (1, 1, 1); kf(sh, "scale", 18); kf(sh, "scale", 74); sh.scale = (0.01,) * 3; kf(sh, "scale", 80)
    pose(g, 10, armL=(-90, 0, 0), armR=(-90, 0, 0)); pose(g, 76, armL=(0, 0, 0), armR=(0, 0, 0))
    burst(40, (0, 2.5, 3.2), 30, [FIRE(), FIRE2()], 6, (0.1, 0.25), 18, seed=3, spread=(1, 0.3, 1))
    # 2) Frost ice wall + ice spikes at Grim's feet (80-170)
    pose(fr, 86, armR=(-100, 0, 0), armL=(-100, 0, 0)); pose(fr, 150, armR=(0, 0, 0), armL=(0, 0, 0))
    for i in range(8):
        a = i / 8 * 2 * math.pi; sp = box((0.6, 0.6, 3.5), (1.8 * math.cos(a), 4 + 1.8 * math.sin(a), 1.75), ICEW(), rot=(math.degrees(math.sin(a)) * 0.3, 0, 0), bevel=False)
        sp.scale = (1, 1, 0.01); kf(sp, "scale", 92 + i); sp.scale = (1, 1, 1); kf(sp, "scale", 98 + i); kf(sp, "scale", 230); sp.scale = (1, 1, 0.01); kf(sp, "scale", 236)
    pose(g, 96, chest=(-10, 0, 0), armL=(-40, 0, 30), armR=(-40, 0, -30)); pose(g, 160, chest=(0, 0, 0))
    # 3) Zephyr lifts him in a tornado (170-260)
    pose(z, 170, armR=(-150, 0, 0), armL=(-150, 0, 0)); pose(z, 250, armR=(0, 0, 0), armL=(0, 0, 0)); vortex(170, 270, (0, 4, 0), 2.5, 9, 50, 4, 2)
    place(g, 180, (0, 4, 0)); place(g, 230, (0, 4, 4)); place(g, 300, (0, 4, 0))
    pose(g, 200, legL=(20, 0, 0), legR=(-20, 0, 0), armL=(-20, 50, 0), armR=(-20, -50, 0)); pose(g, 300, legL=(0, 0, 0), legR=(0, 0, 0))
    # 4) Vinn ties his arms with the vine (240-n)
    pose(v, 236, armR=(-95, 0, 0)); pose(v, n, armR=(-95, 0, 0))
    beam(242, n - 6, lambda f: v.hand(1, f), lambda f: g.headpos(f) + V((0, 0, -1.6)), VINE(), w=0.14, grow=4)
    coil = [box((1.6, 0.9, 0.08), (0, 0, 1.0 + k * 0.18), VINE(), parent=g.chest, bevel=False) for k in range(5)]
    for k, c in enumerate(coil): c.scale = (0.01,) * 3; kf(c, "scale", 250 + k * 2); c.scale = (1, 1, 1); kf(c, "scale", 254 + k * 2)
    pose(g, 260, armL=(0, 0, 8), armR=(0, 0, -8))
    say(fr, "L20", 9.6); say(v, "L21", 12.2)
    pose(b, 330, armR=(-150, 0, 0)); pose(b, 345, armR=(-20, 0, 0))   # Blaze fist pump
    cam = Cam(26)
    cam.at(1, (-9, -12, 3), (0, 1, 3)); cam.at(80, (-7, -10, 3), (0, 2, 3)); cam.at(81, (9, -1, 2.2), (0, 3.5, 2.5)); cam.at(170, (8.5, -0.5, 2.5), (0, 3.5, 3))
    cam.at(171, (3, -15, 1.2), (0, 4, 5)); cam.at(240, (3, -14, 1.5), (0, 4, 6)); cam.at(241, (-10, -9, 3.5), (-2, 0, 3)); cam.at(n, (-9, -8, 3.5), (-1, 1, 3.5))
    sfx("fire_blast", 0.55, 1.0); sfx("shield_hit", 0.8, 0.8); sfx("ice_spikes", 3.8, 1.0); sfx("wind_gust", 7.1, 1.0); sfx("vine_thwip", 10.0, 0.9); sfx("vine_wrap", 10.4, 0.8)

# ================= SCENE 8: Grimvault's answer (30 s) =================
def s08a(n):   # 8 s he squeezes the orb -> shockwave throws everyone
    plaza_set("doom", planet=PL1, seed=4)
    g = Char("grim", (0, 4, 0), 180); rest(g, 1); flutter(g, 1, n, 12, 16)
    coil = [box((1.6, 0.9, 0.08), (0, 0, 1.0 + k * 0.18), VINE(), parent=g.chest, bevel=False) for k in range(5)]
    orb = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb.parent = g.elbow[1]; orb.location = (0, 0, -0.85)
    for f, v_ in ((1, 8), (50, 40), (60, 80), (70, 10)): key_emit(MATS["orb"], f, v_)
    pose(g, 1, armR=(0, 0, -5), armL=(0, 0, 5)); pose(g, 40, armR=(-60, 0, -30), armL=(-60, 0, 30), chest=(15, 0, 0))
    pose(g, 60, armR=(-100, -80, 0), armL=(-100, 80, 0), chest=(-15, 0, 0))
    for k, c in enumerate(coil): kf(c, "location", 59); c.location = (random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(1, 5)); kf(c, "location", 80)
    for k, c in enumerate(coil): c.scale = (1, 1, 1); kf(c, "scale", 79); c.scale = (0.01,) * 3; kf(c, "scale", 82)
    ring(60, (0, 4), (90, 255, 130), 20, 16, 2.5); flash_light(60, (0, 4, 3), (90, 255, 130), 20000, 30)
    heroes = heroes_line(0, xs=(-5, -2, 2, 5), y=-6)
    for i, c in enumerate(heroes):
        place(c, 1, (c.root.location.x, -6, 0), 180); place(c, 62); dx = c.root.location.x
        place(c, 76, (dx * 1.6, -16, 2.5)); place(c, 86, (dx * 1.8, -19, 0))
        pose(c, 62, chest=(30, 0, 0), armL=(-120, 0, 0), armR=(-120, 0, 0)); pose(c, 86, chest=(0, 0, 0), z=-1.2, legL=(-90, 0, 0), legR=(-90, 0, 0), armL=(-20, 0, 0), armR=(-20, 0, 0))
    burst(60, (0, 0, 0.4), 50, [M("plazastone", (175, 170, 160))], 9, (0.15, 0.4), 30, seed=9)
    cam = Cam(24); cam.at(1, (1.5, -15, 3), (0, 2, 3.5)); cam.at(58, (1.0, -13, 3), (0, 3, 4)); cam.at(n, (-1, -24, 4), (0, -12, 2)); cam.shake(60, 100, 0.6)
    sfx("power_charge", 0.2, 0.8); sfx("shockwave", 2.45, 1.0); sfx("body_fall", 3.5, 0.7); sfx("body_fall", 3.65, 0.6)

def s08b(n):   # 8 s heroes on the ground, Grimvault walks forward
    plaza_set("doom", planet=PL1, seed=4)
    heroes = heroes_line(180, xs=(-8, -3, 3, 8), y=-19)
    for c in heroes: rest(c, 1, z=-1.2, legL=(-90, 0, 0), legR=(-90, 0, 0), chest=(20, 0, 0), head=(-20, 0, 0)); idle(c, 1, n)
    pose(heroes[0], 80, z=-0.9, head=(-10, 0, 0), chest=(10, 0, 0))
    g = Char("grim", (0, 4, 0), 0); rest(g, 1); flutter(g, 1, n, 10, 22); locomote(g, 1, n, [(0, 4, 0), (0, -9, 0)])
    cam = Cam(22); cam.at(1, (0.4, -26, 2.8), (0, 0, 3.2)); cam.at(n, (0.3, -25.5, 2.6), (0, -6, 3.4))
    for t in (0.3, 0.9, 1.5, 2.1, 2.7, 3.3, 3.9, 4.5, 5.1, 5.7, 6.3, 6.9): sfx("heavy_step", t, 0.6)

def s08c(n):   # 8 s "You're too late. Look up."
    plaza_set("doom", planet=PL1, seed=4)
    g = Char("grim", (0, -9, 0), 0); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 8, 26)
    t = say(g, "L22", 0.8); pose(g, int((t + 0.6) * 24), armR=(-170, 0, 0), head=(-10, 0, 0)); say(g, "L23", t + 1.0)
    cam = Cam(30); cam.at(1, (1.5, -17, 2.0), (0, -9, 4.0)); cam.at(n, (1.0, -15.5, 2.2), (0, -9, 4.3))

def s08d(n):   # 6 s heroes look up: the planet fills the sky
    plaza_set("doom", planet=PL2, seed=4)
    heroes = heroes_line(180, xs=(-8, -3, 3, 8), y=-19)
    for c in heroes: rest(c, 1, z=-0.9, legL=(-90, 0, 0), legR=(-60, 0, 0), chest=(10, 0, 0), head=(-10, 0, 0)); pose(c, 30, head=(-40, 0, 0), chest=(-10, 0, 0))
    cam = Cam(18); cam.at(1, (0, -26.5, 1.0), (0, 40, 26)); cam.at(n, (0, -26, 1.0), (0, 40, 30)); cam.shake(1, n, 0.15)
    sfx("planet_hum", 0, 1.0); sfx("tension_hit", 1.0, 0.9)

# ================= SCENE 9: space, the collision begins (30 s) =================
def s09a(n):   # 10 s atmospheres touch
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 13.2), (n, 11.6)], (60, 70))
    for k in range(0, n, 12):
        S().frame_set(k + 1); bpy.context.view_layer.update()
        burst(k + 1, (0, random.uniform(-3, 3), random.uniform(-6, 6)), 14, [E("atmofire", (255, 90, 30), 5), E("atmofire2", (255, 180, 60), 6)], 4, (0.3, 0.8), 30, grav=0, seed=k, spread=(0.4, 1, 1))
    planet_debris(1, n, P1, -1, 40, 7); planet_debris(1, n, P2, 1, 40, 8)
    lightning_between(1, n, (-1.5, -2, 4), (1.5, -2, -4), seed=7, n=3)
    cam = Cam(30); cam.at(1, (14, -40, 6), (0, 0, 0)); cam.at(n, (8, -32, 3), (0, 0, 0)); cam.shake(1, n, 0.25)
    sfx("collision_roar", 0, 1.0); sfx("crackle_loop", 0, 0.7)

def s09b(n):   # 10 s mountains break, debris everywhere
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 11.6), (n, 11.0)], (70, 76))
    planet_debris(1, n, P1, -1, 70, 9); planet_debris(1, n, P2, 1, 70, 10)
    lightning_between(1, n, (-1, -3, 6), (1, -3, -6), seed=9, n=3)
    cam = Cam(24); cam.at(1, (-8, -22, 12), (0, 0, 4)); cam.at(n, (-4, -20, 6), (0, 0, 0)); cam.shake(1, n, 0.3)
    sfx("rock_tear", 0.5, 0.9); sfx("rock_tear", 4.0, 0.8); sfx("collision_roar", 0, 0.9)

def s09c(n):   # 10 s camera dives into the crack between the worlds
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 11.0), (n, 10.8)], (76, 80))
    lightning_between(1, n, (-0.5, -2, 8), (0.5, -2, -8), seed=11, n=4)
    planet_debris(1, n, P1, -1, 40, 11); planet_debris(1, n, P2, 1, 40, 12)
    cam = Cam(24); cam.at(1, (0, -40, 0), (0, 0, 0)); cam.at(n, (0, -9, 0), (0, 10, 0)); cam.shake(100, n, 0.5)
    sfx("deep_boom", 0.2, 1.0); sfx("collision_roar", 0, 0.9); sfx("whoosh_long", 4.0, 0.8)

# ================= SCENE 10: the heroes try to stop the planet (70 s) =================
def s10a(n):   # 8 s wide low angle: the planet above, heroes stand up
    plaza_set("doom", planet=PL2, seed=4)
    heroes = heroes_line(180, xs=(-6, -2, 2, 6), y=-10)
    for i, c in enumerate(heroes):
        rest(c, 1, z=-0.9, legL=(-90, 0, 0), legR=(-60, 0, 0), chest=(10, 0, 0)); rest(c, 40 + i * 8, head=(-25, 0, 0)); idle(c, 60, n)
    cam = Cam(18); cam.at(1, (0, -24, 0.8), (0, 20, 22)); cam.at(n, (0, -22, 0.8), (0, 20, 21)); cam.shake(1, n, 0.1)
    sfx("planet_hum", 0, 1.0); sfx("rumble_rise", 2, 0.6)

def s10b(n):   # 6 s Frost: "If we can't stop him... we stop the planet!"
    plaza_set("doom", planet=PL2, seed=4)
    fr = Char("frost", (2, -10, 0), 200); rest(fr, 1, head=(-15, 0, 0)); idle(fr, 1, n)
    b = Char("blaze", (-2, -10.5, 0), 160); rest(b, 1); idle(b, 1, n)
    say(fr, "L24", 0.8); pose(fr, 70, armR=(-150, 0, 0)); pose(b, 80, head=(-30, 0, 0))
    cam = Cam(32); cam.at(1, (4, -3, 2.4), (1, -10, 3.5)); cam.at(n, (3.6, -3.6, 2.6), (1, -10, 3.7))

def power_poses(heroes, f, n):
    v, b, fr, z = heroes
    pose(v, f, armR=(-160, 0, 0), armL=(-160, 0, 0), legL=(-15, 0, 0), legR=(15, 0, 0), chest=(-12, 0, 0), head=(-30, 0, 0))
    pose(b, f, armR=(-160, 0, 0), armL=(-160, 0, 0), chest=(-12, 0, 0), head=(-30, 0, 0))
    pose(fr, f, armR=(-150, 0, -15), armL=(-150, 0, 15), chest=(-12, 0, 0), head=(-30, 0, 0))
    pose(z, f, armR=(-170, 0, -20), armL=(-170, 0, 20), z=0.6, head=(-30, 0, 0))

TARGET = V((0, 120, 60))   # point on the planet's underside the powers hit
def s10c(n):   # 8 s Frost grows giant ice pillars up to the planet
    plaza_set("doom", planet=PL2, seed=4)
    fr = Char("frost", (0, -10, 0), 180); rest(fr, 1); pose(fr, 1, armR=(-20, 0, 0)); pose(fr, 14, armR=(-150, 0, -15), armL=(-150, 0, 15), head=(-30, 0, 0), chest=(-12, 0, 0))
    for i in range(5):
        x = (i - 2) * 6; base = V((x, 6 + i % 2 * 4, 0)); top = TARGET + V((x * 0.4, -10, -8))
        p = segbox(base, top, 4.0 - abs(i - 2) * 0.6, ICEW(), name="pillar")
        sc0 = p.scale.copy(); p.scale = (sc0.x, sc0.y, 0.01); kf(p, "scale", 16 + i * 6)
        p.scale = sc0; kf(p, "scale", 70 + i * 6); p.location = base + (top - base) / 2
        d = (top - base); kf(p, "location", 70 + i * 6); p.location = base + d * 0.005; kf(p, "location", 16 + i * 6)
    burst(16, (0, -12, 0.5), 30, [ICE()], 5, (0.1, 0.3), 30, seed=12)
    cam = Cam(22); cam.at(1, (6, -22, 1.5), (0, -10, 4)); cam.at(60, (8, -26, 1.2), (0, 20, 20)); cam.at(n, (8, -25, 1.2), (0, 40, 40)); cam.shake(16, n, 0.15)
    sfx("ice_grow_huge", 0.6, 1.0); sfx("ice_crack", 2.5, 0.6)

def s10d(n):   # 6 s Blaze fire beam up
    plaza_set("doom", planet=PL2, seed=4)
    b = Char("blaze", (-2, -10, 0), 180); rest(b, 1); pose(b, 10, armR=(-160, 0, 0), armL=(-160, 0, 0), chest=(-12, 0, 0), head=(-30, 0, 0))
    beam(14, n, lambda f: b.hand(1, f) + V((0, 0, 0.5)), lambda f: TARGET, E("fireD", (255, 80, 10), 3), w=0.7, grow=12, step=2, jag=1.0, segs=10, seed=3)
    beam(16, n, lambda f: b.hand(-1, f) + V((0, 0, 0.5)), lambda f: TARGET, E("fireD2", (255, 150, 30), 4), w=0.35, grow=12, step=2, jag=1.2, segs=10, seed=4)
    flash_light(14, (-2, -10, 5), (255, 150, 40), 8000, 120)
    cam = Cam(24, fstop=22); cam.at(1, (12, -16, 1.5), (-2, -9, 4)); cam.at(n, (14, -18, 1.2), (-1, 10, 16))
    sfx("fire_beam", 0.5, 1.0)

def s10e(n):   # 6 s Zephyr's giant vortex pushes up
    plaza_set("doom", planet=PL2, seed=4)
    z = Char("zephyr", (2, -10, 0.6), 180); rest(z, 1); flutter(z, 1, n, 20, 10)
    pose(z, 12, armR=(-170, 0, -20), armL=(-170, 0, 20), head=(-30, 0, 0))
    vortex(12, n + 30, (2, -10, 0), 3, 40, 140, 6, 2.5)
    cam = Cam(22); cam.at(1, (8, -20, 1.5), (2, -10, 5)); cam.at(n, (10, -22, 1.0), (2, -5, 12))
    sfx("wind_huge", 0.4, 1.0)

def s10f(n):   # 8 s Vinn shoots many vines up and pulls
    plaza_set("doom", planet=PL2, seed=4)
    v = Char("vinn", (-8, -8.5, 0), 180); rest(v, 1)
    pose(v, 8, armR=(-160, 0, 0), armL=(-160, 0, 0), head=(-30, 0, 0))
    rnd = random.Random(4)
    for k in range(12):
        tgt = TARGET + V((rnd.uniform(-25, 25), rnd.uniform(-8, 8), rnd.uniform(-6, 6)))
        beam(10 + k * 3, n, lambda f, s=(1 if k % 2 else -1): v.hand(s, f), lambda f, t=tgt: t, VINE(), w=0.22, grow=10, step=2)
    pose(v, 80, armR=(-130, 0, 0), armL=(-130, 0, 0), chest=(20, 0, 0), legL=(-35, 0, 0), legR=(30, 0, 0), z=-0.4)
    pose(v, 120, chest=(25, 0, 0)); pose(v, n, chest=(22, 0, 0))
    cam = Cam(28); cam.at(1, (-9, -16, 1.8), (-8, -8.5, 3.5)); cam.at(80, (-9.5, -17, 1.6), (-8, -4.5, 6)); cam.at(n, (-10, -18, 2.0), (-8, -8.5, 3.5)); cam.shake(80, n, 0.12)
    sfx("vine_multi", 0.4, 1.0); sfx("strain", 3.4, 0.8)

def all_powers(heroes, n, f0=1):
    v, b, fr, z = heroes
    power_poses(heroes, f0, n)
    for i in range(5):
        x = (i - 2) * 6; base = V((x, 6 + i % 2 * 4, 0)); top = TARGET + V((x * 0.4, -10, -8)); segbox(base, top, 4.0 - abs(i - 2) * 0.6, ICEW(), name="pillar")
    beam(f0, n, lambda f: b.hand(1, f) + V((0, 0, 0.5)), lambda f: TARGET, FIRE(), w=0.7, grow=1, step=3, jag=1.0, segs=10, seed=3)
    vortex(f0, n + 40, (2, -10, 0), 3, 40, 100, 6, 2.5)
    rnd = random.Random(4)
    vines = []
    for k in range(12):
        tgt = TARGET + V((rnd.uniform(-25, 25), rnd.uniform(-8, 8), rnd.uniform(-6, 6)))
        vines.append(beam(f0, n, lambda f, s=(1 if k % 2 else -1): v.hand(s, f), lambda f, t=tgt: t, VINE(), w=0.22, grow=1, step=3))
    return vines

def s10g(n):   # 8 s all four at once; the planet halts; "It's working!"
    plaza_set("doom", planet=PL2, seed=4)
    heroes = heroes_line(180, xs=(-6, -2, 2, 6), y=-10)
    all_powers(heroes, n)
    say(heroes[0], "L26", 4.6, nod=False)
    cam = Cam(16); cam.at(1, (0, -25.5, 1.0), (0, 30, 30)); cam.at(n, (0, -24, 1.0), (0, 30, 28))
    sfx("all_powers_loop", 0, 1.0); sfx("planet_halt", 3.0, 0.9)

def s10h(n):   # 6 s Grimvault crushes the orb, it bursts green
    plaza_set("doom", planet=PL2, seed=4)
    g = Char("grim", (0, 8, 0), 180); rest(g, 1); flutter(g, 1, n, 12, 16)
    orb = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb.parent = g.elbow[1]; orb.location = (0, 0, -0.85)
    pose(g, 1, armR=(-90, 0, 0), head=(-10, 0, 0)); pose(g, 40, armR=(-120, 0, 0)); pose(g, 52, armR=(-80, 0, 0), chest=(10, 0, 0))
    for f, v_ in ((1, 10), (48, 60), (52, 150), (70, 20)): key_emit(MATS["orb"], f, v_)
    orb.scale = (1, 1, 1); kf(orb, "scale", 48); orb.scale = (2.5,) * 3; kf(orb, "scale", 52); orb.scale = (0.01,) * 3; kf(orb, "scale", 56)
    S().frame_set(52); bpy.context.view_layer.update(); hp = g.hand(1, 52)
    burst(52, hp, 60, [E("orbshard", (90, 255, 130), 12)], 9, (0.1, 0.3), 30, seed=6); flash_light(52, hp, (90, 255, 130), 30000, 30)
    beam(56, n, lambda f: hp, lambda f: TARGET, E("orbbeam", (90, 255, 130), 14), w=1.0, grow=6, step=2, jag=1.5, segs=10, seed=7)
    cam = Cam(32); cam.at(1, (3, 15, 3.6), (0, 8, 4)); cam.at(n, (2.5, 14, 3.8), (0, 8, 4.5)); cam.shake(52, n, 0.4)
    sfx("orb_crush", 2.05, 1.0); sfx("villain_laugh", 3.0, 0.8)

def s10i(n):   # 10 s everything fails
    plaza_set("doom", planet=PL2, seed=4)
    heroes = heroes_line(180, xs=(-6, -2, 2, 6), y=-10); v, b, fr, z = heroes
    vines = all_powers(heroes, 70)
    # pillars crack and fall (hide + debris)
    for o in [o for o in bpy.data.objects if o.name.startswith("pillar")]:
        sc0 = o.scale.copy(); kf(o, "scale", 30); o.scale = (sc0.x * 1.1, sc0.y * 1.1, 0.01); kf(o, "scale", 60)
    for i in range(5): burst(30 + i * 5, ((i - 2) * 9, 30, 15), 40, [ICEW(), ICE()], 10, (0.4, 1.2), 50, seed=20 + i)
    pose(fr, 60, armR=(-30, 0, 0), armL=(-30, 0, 0), chest=(25, 0, 0), z=-0.5)
    pose(b, 70, armR=(0, 0, 0), armL=(0, 0, 0), chest=(30, 0, 0), z=-0.8, legL=(-90, 0, 0), legR=(-80, 0, 0))
    place(z, 80, (6, -10, 0.6)); place(z, 100, (14, -22, 4)); place(z, 120, (16, -24, 0))
    pose(z, 100, chest=(40, 0, 60), armR=(-120, 0, 0), armL=(-120, 0, 0)); pose(z, 120, z=-1.2, legL=(-90, 0, 0), legR=(-90, 0, 0), chest=(20, 0, 0))
    # vines snap one by one
    for k, vb in enumerate(vines):
        for o in vb: o.scale = o.scale; kf(o, "scale", 100 + k * 8); o.scale = (0.001,) * 3; kf(o, "scale", 101 + k * 8)
    pose(v, 150, armR=(-90, 0, 0), armL=(-90, 0, 0), chest=(25, 0, 0)); pose(v, 200, z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), armR=(-30, 0, 0), armL=(-30, 0, 0), head=(-30, 0, 0), chest=(15, 0, 0))
    say(v, "L27", 6.6, nod=False)
    cam = Cam(24); cam.at(1, (0, -25.5, 2.0), (0, 10, 20)); cam.at(90, (-2, -24, 2), (-1, -10, 4)); cam.at(150, (-3, -3, 2.2), (-6, -10, 2.5)); cam.at(n, (-4, -4.5, 1.8), (-6, -10, 2.2)); cam.shake(20, 120, 0.3)
    for k in range(12): sfx("vine_snap", (100 + k * 8) / 24, 0.7)
    sfx("ice_shatter_big", 1.3, 1.0); sfx("fire_die", 2.8, 0.8); sfx("wind_blowaway", 3.4, 0.8); sfx("body_fall", 5.0, 0.6)

def s10j(n):   # 8 s "No one can hold two worlds."
    plaza_set("doom", planet=PL2, seed=4)
    g = Char("grim", (0, -2, 0), 0); rest(g, 1); idle(g, 1, n); flutter(g, 1, n, 10, 20)
    v = Char("vinn", (-1.5, -8, 0), 180); rest(v, 1, z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), head=(-35, 0, 0), chest=(10, 0, 0))
    pose(g, 1, armR=(0, 0, 0)); pose(g, 40, armR=(-60, 0, 30), head=(15, 0, 0))
    say(g, "L28", 1.2)
    cam = Cam(26); cam.at(1, (3.2, -10.5, 1.1), (0, -2, 4.2)); cam.at(n, (2.8, -10, 1.1), (0, -2, 4.5))

SHOTS_B = [("s06a", 10, s06a), ("s06b", 10, s06b),
           ("s07a", 6, s07a), ("s07b", 6, s07b), ("s07c", 6, s07c), ("s07d", 6, s07d), ("s07e", 8, s07e), ("s07f", 16, s07f),
           ("s08a", 8, s08a), ("s08b", 8, s08b), ("s08c", 8, s08c), ("s08d", 6, s08d),
           ("s09a", 10, s09a), ("s09b", 10, s09b), ("s09c", 10, s09c),
           ("s10a", 8, s10a), ("s10b", 6, s10b), ("s10c", 8, s10c), ("s10d", 6, s10d), ("s10e", 6, s10e), ("s10f", 8, s10f),
           ("s10g", 8, s10g), ("s10h", 6, s10h), ("s10i", 10, s10i), ("s10j", 8, s10j)]
