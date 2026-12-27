"""SH21 "The Sign at His Door" - wordless emotional Short. Shots (frames at 24 fps). World/helpers: sh21lib.py"""
from sets import *
from sh21lib import *
import eng
MAJ, MIN = [0, 4, 7], [0, 3, 7]

HAND_EYES_R = dict(armR=(-168, 0, -22), elbowR=(-95, 0, 0))
SHRUG = dict(armR=(-25, -40, 0), armL=(-25, 40, 0), elbowR=(-85, 0, 0), elbowL=(-85, 0, 0))
STRETCH = dict(armL=(-165, -22, 0), armR=(-165, 22, 0), elbowL=(-10, 0, 0), elbowR=(-10, 0, 0))
DOWN = dict(armL=(-4, 0, 6), armR=(-4, 0, -6), elbowL=(-12, 0, 0), elbowR=(-12, 0, 0))
CHEST_R = dict(armR=(-14, 0, -26), elbowR=(-45, 0, 0))
FLEX_R = dict(armR=(-90, 0, 90), elbowR=(-100, 0, 0))
COOL = dict(armR=(28, 0, -8), armL=(28, 0, 8), elbowR=(-35, 0, 0), elbowL=(-35, 0, 0))   # hands behind back, plays it cool
CROSS = dict(armR=(-35, 0, -30), armL=(-35, 0, 30), elbowR=(-100, 0, 0), elbowL=(-100, 0, 0))
PUPPY = dict(armR=(-40, 0, -25), armL=(-40, 0, 25), elbowR=(-90, 0, 0), elbowL=(-90, 0, 0))
TIPTOE = dict(armL=(-45, 0, 10), armR=(-45, 0, -10), elbowL=(-80, 0, 0), elbowR=(-80, 0, 0))
CARRY = dict(armL=(-75, 0, 6), armR=(-75, 0, -6), elbowL=(-25, 0, 0), elbowR=(-25, 0, 0))
def WAVE(side, f0, f1, ch, per=8):
    k = "armR" if side > 0 else "armL"; e = "elbowR" if side > 0 else "elbowL"
    for i, f in enumerate(range(f0, f1 + 1, per // 2)):
        sw = 1 if i % 2 else -1
        pose(ch, f, **{k: (-10, -side * (150 + 12 * sw), 0), e: (-30 - 25 * sw, 0, 0)})

def hop(ch, f, h=0.35, dur=8):
    pose(ch, f, z=0); pose(ch, f + 2, z=-0.15); pose(ch, f + dur // 2 + 1, z=h); pose(ch, f + dur, z=-0.05); pose(ch, f + dur + 2, z=0)

def nod(ch, f, n=2, amp=14, per=6):
    for i in range(n):
        look(ch, f + i * per, 0, amp, 0); look(ch, f + i * per + per // 2, 0, -4, 0)

# ---------------------------------------------------------------- DAY 1
def s01(n):   # HOOK: push-in on sign 1; Pip steps out, leans in, curious, looks around
    W = meadow("morning", pip_sign="day1")
    p = cast("pip", (-6, 2.2, 0), 0); calm_head(p)
    door(W["pdoor"], 2, 12, 105); sfx("door_open", 0.05, 0.8, -0.3)
    walk(p, 6, 26, [(-6, 2.2, 0), (-6, -0.6, 0), (-4.85, -1.15, 0)])
    sfx("step_soft", 0.45, 0.5, -0.3); sfx("step_soft", 0.78, 0.5, -0.3)
    pose(p, 28, **DOWN); place(p, 28, rotz=40); place(p, 34, rotz=46)
    pose(p, 30, chest=(-12, 12, 0), head=(14, 0, 0)); pose(p, 40, chest=(-14, 16, 0), head=(18, -18, 6))
    expr(p, 26, "shock"); expr(p, 36, "worried"); blink(p, [33])
    pose(p, 44, chest=(-4, 6, 0)); look(p, 44, 40, 4, 0); look(p, 52, -45, 4, 0); look(p, 60, -20, 10, -8)
    expr(p, 46, "worried"); sfx("whoosh_soft", 1.75, 0.3, 0.3)
    cam = Cam(30)
    cam.at(1, (-3.4, -5.0, 1.62), (-3.4, -1.8, 1.55)); cam.at(26, (-3.42, -4.68, 1.66), (-3.42, -1.8, 1.58))
    cam.at(40, (-3.75, -6.3, 2.3), (-3.75, -1.4, 2.2)); cam.at(n, (-3.8, -6.0, 2.35), (-3.8, -1.4, 2.25))
    sfx("birds_amb", 0.0, 0.5); ov("hook.png", 0.25, 2.5)

def s02(n):   # Pip searches left/right, shrugs, then beams with joy (hearts)
    W = meadow("morning", pip_sign="day1"); door_open(W["pdoor"], 105)
    p = cast("pip", (-4.85, -1.15, 0), 0); calm_head(p)
    place(p, 1, rotz=20); pose(p, 1, **DOWN); expr(p, 1, "worried")
    place(p, 6, rotz=-55); pose(p, 6, chest=(-6, 0, 0), **HAND_EYES_R); look(p, 6, -20, -4, 0)
    look(p, 12, -35, -2, 0); place(p, 16, rotz=-60)
    place(p, 21, rotz=65); look(p, 21, 25, -2, 0); look(p, 28, 35, -2, 0); sfx("whoosh_soft", 0.8, 0.3, 0.2)
    pose(p, 26, armR=(-168, 0, -22)); expr(p, 22, "focus")
    place(p, 32, rotz=0); look(p, 32, 0, 0, 8); pose(p, 32, **SHRUG); pose(p, 32, chest=(0, 0, 0)); expr(p, 31, "worried"); sfx("shrug", 1.3, 0.5)
    pose(p, 38, **SHRUG)
    pose(p, 40, **DOWN); look(p, 40, 0, -6, 0); expr(p, 39, "laugh"); hop(p, 39, 0.3, 8); sfx("boing_small", 1.62, 0.5)
    hearts(40, (-4.85, -1.4, 3.4), 4, 2); sfx("sparkle", 1.65, 0.6); blink(p, [18, 44])
    cam = Cam(32, 4.0); cam.at(1, (-4.1, -7.6, 2.3), (-4.2, -1.3, 1.95)); cam.at(n, (-4.15, -7.0, 2.35), (-4.25, -1.3, 2.0))
    sfx("birds_amb", 0.0, 0.5); ov("day1.png", 0.1, 1.9)

# ---------------------------------------------------------------- DAY 2
def s03(n):   # low angle: door opens, Pip stretches/yawns, nearly steps on bread -> hops back in surprise
    W = meadow("morning", lean=1, pip_sign="day2")
    br = bread((-5.75, -0.9, 0.12)); br.rotation_euler.z = R(12)
    p = cast("pip", (-6, 2.4, 0), 0); calm_head(p)
    door(W["pdoor"], 3, 12, 105); sfx("door_open", 0.1, 0.8, -0.2)
    walk(p, 8, 28, [(-6, 2.4, 0), (-6, -0.05, 0)], arms=STRETCH, lean=6, bob=0.08)
    lids(p, 12, True); expr(p, 12, "shock"); sfx("yawn_air", 0.5, 0.35)
    sfx("step_soft", 0.6, 0.5); sfx("step_soft", 0.95, 0.5)
    pose(p, 30, **STRETCH); look(p, 30, 0, -10, 0)
    lids(p, 31, False, 2); look(p, 32, 0, 30, 0); expr(p, 32, "shock", 2); pose(p, 32, chest=(-10, 0, 0))
    p.root.location = (-6, -0.05, 0); kf(p.root, "location", 33); p.root.location = (-6, 0.35, 0); kf(p.root, "location", 41)
    hop(p, 33, 0.45, 8); pose(p, 36, armL=(-120, -30, 0), armR=(-120, 30, 0), elbowL=(-40, 0, 0), elbowR=(-40, 0, 0))
    sfx("boing_small", 1.38, 0.6); sfx("surprise_pop", 1.35, 0.5)
    pose(p, 46, **DOWN); look(p, 46, 0, 32, -6); expr(p, 46, "focus"); look(p, n, 8, 30, 8); expr(p, n - 2, "happy")
    cam = Cam(22, 5.0); cam.at(1, (-4.3, -4.6, 0.55), (-6.1, -0.4, 2.0)); cam.at(n, (-4.4, -4.3, 0.6), (-6.05, -0.4, 2.05))
    sfx("birds_amb", 0.0, 0.5); ov("day2.png", 0.1, 1.9)

def s04(n):   # Pip picks up the bread, reads "YOU CAN DO IT!", bites, flexes
    W = meadow("morning", lean=1, pip_sign="day2"); door_open(W["pdoor"], 105)
    p = cast("pip", (-5.4, -0.25, 0), 0); calm_head(p); nolife(p)
    pose(p, 1, **DOWN); look(p, 1, 0, 30, 0); expr(p, 1, "happy")
    sq = dict(SQUAT); sq.update(chest=(-32, 0, 0), armL=(-55, 0, 8), elbowL=(-10, 0, 0), armR=(-30, 0, -10))
    pose(p, 4, legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0), z=0, chest=(0, 0, 0)); pose(p, 13, **sq); look(p, 13, 0, 20, 0)
    hb = p.hand(-1, 13)
    br = bread((hb.x, hb.y, 0.12)); br.keyframe_insert("location", frame=1); br.keyframe_insert("rotation_euler", frame=1)
    sfx("pickup", 0.52, 0.5)
    pose(p, 24, legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(4, 0, 0), kneeR=(4, 0, 0), z=0, chest=(-4, 0, 0), armL=(-40, 0, 12), elbowL=(-45, 0, 0), armR=(-6, 0, -6))
    walk(p, 26, 34, [(-5.4, -0.25, 0), (-5.05, -0.85, 0)], arms=dict(armL=(-40, 0, 12), elbowL=(-45, 0, 0), armR=(-6, 0, -6)))
    place(p, 36, rotz=42); look(p, 30, 10, 14, 0); expr(p, 30, "focus"); expr(p, 37, "happy"); look(p, 37, 0, 10, 6)
    pose(p, 38, armL=(-40, 0, 12), elbowL=(-45, 0, 0)); pose(p, 42, armL=(-58, 0, 22), elbowL=(-95, 0, 0)); look(p, 42, 0, 0, 0)
    expr(p, 42, "laugh"); expr(p, 45, "happy", 2); crumbs(44, (0, 0, 0)) if False else None
    pose(p, 47, armL=(-55, 0, 10), elbowL=(-70, 0, 0)); pose(p, 52, armL=(-30, 0, 8), elbowL=(-45, 0, 0)); pose(p, 46, **FLEX_R); pose(p, n, armR=(-90, 0, 90), elbowR=(-95, 0, 0)); hop(p, 45, 0.22, 7)
    hold(br, p, 14, n, (0, 0, 0.12), hands=-1)
    S().frame_set(44); bpy.context.view_layer.update(); crumbs(44, br.matrix_world.translation + V((0, -0.2, 0.15)), 10, 4)
    sfx("bite", 1.8, 0.8); sfx("sparkle", 1.95, 0.4); blink(p, [20])
    cam = Cam(26, 4.5); cam.at(1, (-4.2, -6.3, 2.0), (-4.0, -1.2, 1.75)); cam.at(n, (-4.15, -5.9, 2.05), (-4.0, -1.2, 1.8))
    sfx("birds_amb", 0.0, 0.5)

# ---------------------------------------------------------------- RAINY NIGHT
def s05(n):   # rain on the house at night; the lit window goes dark
    W = meadow("night", lean=2, rain=True)
    key_emit(MATS["winlit"], 1, 3.0); key_emit(MATS["winlit"], 24, 3.0); key_emit(MATS["winlit"], 27, 0.15)
    cam = Cam(26, 5.6); cam.at(1, (-3.6, -15.5, 3.4), (-5.2, 0, 3.1)); cam.at(n, (-3.8, -14.2, 3.3), (-5.2, 0, 3.1))
    sfx("rain_loop", 0.0, 0.9); sfx("click", 1.0, 0.4); ov("night.png", 0.1, 1.55)

# ---------------------------------------------------------------- DAY 3
def s06(n):   # after the rain: a little roof is built over Pip's door; Pip looks up, touched
    W = meadow("morning", awning=True, wet=True, lean=2, pip_sign="day3")
    p = cast("pip", (-6, 2.4, 0), 0); calm_head(p)
    door(W["pdoor"], 3, 12, 105); sfx("door_open", 0.1, 0.8, -0.2)
    walk(p, 8, 26, [(-6, 2.4, 0), (-6, -0.85, 0)]); sfx("step_soft", 0.6, 0.5); sfx("step_soft", 0.9, 0.5)
    pose(p, 28, **DOWN); look(p, 28, 0, 0, 0); expr(p, 27, "neutral")
    look(p, 33, 0, -38, 0); pose(p, 33, chest=(8, 0, 0)); expr(p, 32, "shock"); sfx("surprise_pop", 1.35, 0.35)
    expr(p, 42, "sad"); pose(p, 44, **CHEST_R); look(p, 44, 0, -30, 6); expr(p, 52, "happy"); look(p, n, 0, -26, -6); blink(p, [40, 54])
    m = E("drip", (190, 220, 255), 1.5)
    for k, x in enumerate((-7.0, -5.3, -6.2)):
        cpart((x, -2.15, 4.35), (x, -2.15, 0.02), 16 + k * 3, k * 5, m, 0.07)
    cam = Cam(22, 5.0); cam.at(1, (-5.0, -5.7, 0.7), (-6.0, -0.8, 3.0)); cam.at(n, (-5.1, -5.4, 0.75), (-6.0, -0.8, 3.1))
    sfx("birds_amb", 0.0, 0.45); sfx("drip", 0.4, 0.4); sfx("drip", 1.3, 0.35); ov("day3.png", 0.1, 2.3)

def s07(n):   # CU: sign "STAY DRY!" + Pip, hand on chest -> turns to camera, determined squint + nod
    W = meadow("morning", awning=True, wet=True, lean=2, pip_sign="day3"); door_open(W["pdoor"], 105)
    p = cast("pip", (-4.0, -1.0, 0), 0); calm_head(p)
    pose(p, 1, **CHEST_R); look(p, 1, 0, 24, 0); expr(p, 1, "happy"); pose(p, 1, chest=(-8, 0, 0))
    pose(p, 16, **DOWN); pose(p, 16, chest=(0, 0, 0)); look(p, 20, 0, 0, 0); expr(p, 20, "focus")
    nod(p, 24, 2, 14, 6); pose(p, 26, armR=(-32, 0, -26), elbowR=(-70, 0, 0)); pose(p, 32, armR=(-24, 0, -26), elbowR=(-78, 0, 0))
    sfx("whoosh_soft", 0.8, 0.3); sfx("tick", 1.0, 0.4); sfx("tick", 1.25, 0.4); blink(p, [10])
    cam = Cam(30, 4.0); cam.at(1, (-3.6, -5.8, 2.3), (-3.6, -1.4, 2.1)); cam.at(n, (-3.62, -5.3, 2.4), (-3.65, -1.4, 2.3))
    sfx("birds_amb", 0.0, 0.45)

# ---------------------------------------------------------------- NIGHT 3: the stake-out
NIGHT_MOON = (-100, 200, 80)
def s08(n):   # wide night: Pip tiptoes from his door and hides behind the bush
    W = meadow("night", awning=True, lean=3, moon=NIGHT_MOON);
    p = cast("pip", (-5.4, -2.2, 0), 140); calm_head(p)
    walk(p, 1, 40, [(-5.4, -2.2, 0), (-2.8, -5.2, 0), (-1.2, -9.4, 0)], arms=TIPTOE, lean=-16, tiptoe=True, sneak=12, stride=26)
    look(p, 6, 30, 0, 0); look(p, 18, -30, 0, 0); look(p, 30, 20, 0, 0); expr(p, 1, "focus")
    turn(p, 40, 46, math.degrees(p.root.rotation_euler.z), 180); place(p, 46, loc=(-1.2, -9.35, 0))
    pose(p, 48, legL=(-40, 0, 0), legR=(-40, 0, 0), kneeL=(80, 0, 0), kneeR=(80, 0, 0), z=-0.45, chest=(-12, 0, 0), armL=(-60, 0, 10), armR=(-60, 0, -10), elbowL=(-50, 0, 0), elbowR=(-50, 0, 0))
    look(p, 48, 0, 0, 0); expr(p, 47, "worried")
    for t in (0.1, 0.4, 0.7, 1.0, 1.3, 1.6): sfx("tiptoe", t, 0.45)
    cam = Cam(24, 8.0); cam.at(1, (4.6, -15.6, 4.8), (-2.6, -4.8, 2.0)); cam.at(n, (4.2, -15.0, 4.6), (-2.2, -5.6, 1.9))
    light("POINT", (-1.5, -10.5, 4.0), 90, (170, 190, 255), 1.5)
    sfx("crickets", 0.0, 0.7); ov("thatnight.png", 0.1, 2.3)

def carried_sign(tex):
    s = make_sign(tex, (0, 0, -50), 0, 0, name="carried"); return s

def s09(n):   # over Pip's shoulder: a big figure tiptoes in from the right carrying a sign
    W = meadow("night", awning=True, lean=3, moon=NIGHT_MOON)
    p = cast("pip", (-1.2, -9.35, 0), 180); calm_head(p)
    pose(p, 1, legL=(-40, 0, 0), legR=(-40, 0, 0), kneeL=(80, 0, 0), kneeR=(80, 0, 0), z=-0.45, chest=(-12, 0, 0), armL=(-60, 0, 10), armR=(-60, 0, -10), elbowL=(-50, 0, 0), elbowR=(-50, 0, 0))
    look(p, 1, -10, 0, 0); look(p, 26, 15, 0, 0); look(p, 40, 30, -6, 0); pose(p, 14, z=-0.34); pose(p, 26, z=-0.48); pose(p, 40, z=-0.62); pose(p, 46, z=-0.55); pose(p, 56, z=-0.4)
    pose(p, 20, armR=(-80, 0, -10), elbowR=(-30, 0, 0)); pose(p, 40, armR=(-60, 0, -10), elbowR=(-50, 0, 0))
    r = cast("rocky", (5.0, -3.0, 0), -90); calm_head(r); nolife(r)
    walk(r, 1, n, [(5.0, -3.0, 0), (-0.8, -3.0, 0)], arms=CARRY, lean=-12, tiptoe=True, sneak=10, stride=24)
    sg = carried_sign("night"); hold(sg, r, 1, n, (0, 0, BZ + 0.6), hands=0, step=1)
    for t in (0.1, 0.45, 0.8, 1.15, 1.5, 1.85, 2.2): sfx("tiptoe_heavy", t, 0.5, 0.3)
    blink(r, [30])
    light("POINT", (1.5, -6.0, 4.0), 60, (150, 170, 255), 1.0)
    cam = Cam(26, 5.0); cam.at(1, (0.6, -14.2, 3.2), (3.4, -3.0, 2.4)); cam.at(n, (0.4, -13.6, 3.2), (1.05, -3.0, 2.4))
    light("POINT", (2.0, -5.5, 3.5), 120, (255, 190, 120), 1.5)
    sfx("crickets", 0.0, 0.7); sfx("tension_soft", 0.3, 0.5); ov("whoisit.png", 0.4, 2.5)

def s10(n):   # REVEAL: Rocky (lantern light) plants "GOOD NIGHT, LITTLE BRO" and smiles shyly
    W = meadow("night", awning=True, lean=3, moon=NIGHT_MOON)
    r = cast("rocky", (-2.75, -0.68, 0), -90); calm_head(r); nolife(r)
    walk(r, 1, 14, [(-2.75, -0.68, 0), (-3.4, -0.62, 0)], arms=CARRY, lean=-10, tiptoe=True, sneak=8, stride=24)
    turn(r, 14, 20, -90, 0); pose(r, 20, **CARRY, chest=(-6, 0, 0)); expr(r, 1, "neutral")
    plant = dict(armL=(-41, 0, 4), armR=(-41, 0, -4), elbowL=(-4, 0, 0), elbowR=(-4, 0, 0))
    pose(r, 32, **plant, chest=(-4, 0, 0)); look(r, 24, 0, 20, 0)
    sg = carried_sign("night"); hold(sg, r, 1, 33, (0, 0, BZ + 0.6), hands=0)
    S().frame_set(33); bpy.context.view_layer.update(); end = sg.location.copy()
    sg.location = (end.x, end.y, 0.0); sg.keyframe_insert("location", frame=34)
    sfx("sign_plant", 1.38, 0.9); burst(34, V((end.x, end.y, 0.05)), 8, [T2("grass", "grass_side", "grass_top")], speed=1.6, size=(0.05, 0.1), life=12, seed=3, up=1.0)
    pose(r, 40, **DOWN, chest=(0, 0, 0)); look(r, 40, 0, 12, 0); expr(r, 38, "happy")
    pose(r, 46, armR=(-150, 0, -30), elbowR=(-95, 0, 0)); look(r, 46, -18, 10, 10); expr(r, 46, "happy"); lids(r, 48, True); lids(r, 56, False)
    pose(r, n, armR=(-155, 0, -30), elbowR=(-100, 0, 0)); look(r, n, -22, 12, 12); blink(r, [22])
    light("POINT", (-2.6, -3.6, 3.8), 140, (255, 200, 140), 1.5)
    cam = Cam(24, 3.5); cam.at(1, (-2.95, -7.6, 2.9), (-3.0, -1.2, 3.5)); cam.at(36, (-3.3, -6.4, 2.75), (-3.4, -1.2, 3.05))
    cam.at(n, (-3.35, -5.3, 2.85), (-3.4, -1.2, 3.0))
    sfx("crickets", 0.0, 0.6); sfx("tiptoe_heavy", 0.1, 0.4); sfx("tiptoe_heavy", 0.4, 0.4); sfx("sparkle", 2.0, 0.4)

def s11(n):   # CU Pip behind the bush: wet eyes, then a teary smile
    W = meadow("night", awning=True, lean=3, pip_sign="night", moon=NIGHT_MOON)
    p = cast("pip", (-1.2, -9.35, 0), 180); calm_head(p)
    crouch = dict(legL=(-18, 0, 0), legR=(-18, 0, 0), kneeL=(36, 0, 0), kneeR=(36, 0, 0), z=-0.12, chest=(-4, 0, 0))
    pose(p, 1, **crouch, armL=(-60, 0, 10), armR=(-60, 0, -10), elbowL=(-50, 0, 0), elbowR=(-50, 0, 0))
    expr(p, 1, "shock"); look(p, 1, 0, -4, 0); expr(p, 12, "sad")
    for k, f in enumerate(range(14, 30, 4)): pose(p, f, chest=(-4 - 4 * (k % 2), 0, 3 * (1 - 2 * (k % 2))))
    look(p, 14, 0, 6, -6); tears(p, 12, n)
    pose(p, 24, armR=(-70, 0, -30), elbowR=(-100, 0, 0)); pose(p, 31, armR=(-25, 0, -10), elbowR=(-30, 0, 0)); expr(p, 30, "happy"); look(p, 34, 0, -2, 6); nod(p, 38, 1, 10, 8)
    blink(p, [24, 46]); sfx("sniff", 0.9, 0.5); sfx("sniff", 1.6, 0.4)
    light("POINT", (-1.0, -6.2, 3.6), 70, (170, 190, 255), 1.0)
    cam = Cam(45, 2.8); cam.at(1, (-1.1, -5.3, 3.55), (-1.18, -9.35, 2.95)); cam.at(n, (-1.12, -5.8, 3.5), (-1.18, -9.35, 2.95))
    sfx("crickets", 0.0, 0.5)

# ---------------------------------------------------------------- NEXT MORNING: Rocky's turn
def s12(n):   # Rocky steps out stretching, finds a sign at HIS door
    W = meadow("morning", awning=True, lean=3, pip_sign="night", rock_sign="bro")
    r = cast("rocky", (8, 2.8, 0), 0); calm_head(r)
    door(W["rdoor"], 3, 12, 100); sfx("door_open", 0.1, 0.8, 0.2)
    walk(r, 8, 28, [(8, 2.8, 0), (8, -1.0, 0)], arms=STRETCH, lean=5, bob=0.08); lids(r, 12, True); expr(r, 12, "shock")
    sfx("step_heavy", 0.6, 0.5); sfx("step_heavy", 1.0, 0.5)
    pose(r, 30, **DOWN); lids(r, 30, False, 2); expr(r, 30, "neutral")
    look(r, 34, -55, 8, 0); expr(r, 35, "shock", 2); sfx("surprise_pop", 1.42, 0.45)
    place(r, 38, rotz=0); place(r, 44, rotz=-48); look(r, 44, -10, 14, 0); pose(r, 44, chest=(-12, 0, 0)); expr(r, 46, "focus")
    cam = Cam(26, 5.6); cam.at(1, (4.6, -9.6, 2.9), (6.5, -1.2, 2.6)); cam.at(n, (4.8, -8.6, 2.95), (6.3, -1.2, 2.6))
    sfx("birds_amb", 0.0, 0.5); ov("nextmorning.png", 0.1, 2.3)

def s13(n):   # CU: Rocky reads "GOOD MORNING, BIG BRO <3", blushes, looks around embarrassed
    W = meadow("morning", awning=True, lean=3, pip_sign="night", rock_sign="bro"); door_open(W["rdoor"], 100)
    r = cast("rocky", (6.1, -0.95, 0), -40); calm_head(r)
    pose(r, 1, chest=(-12, 0, 0), **DOWN); look(r, 1, -8, 16, 0); expr(r, 1, "focus")
    expr(r, 12, "happy"); look(r, 14, -6, 10, 8); pose(r, 18, chest=(-2, 0, 0))
    look(r, 22, 45, 0, 0); expr(r, 22, "worried"); look(r, 30, -60, 0, 0); look(r, 38, 30, 4, 0)
    pose(r, 17, armR=(-60, 0, -95), elbowR=(-30, 0, 0)); pose(r, 24, armR=(-170, 0, -100), elbowR=(-60, 0, 0)); pose(r, 40, armR=(-170, 0, -100), elbowR=(-60, 0, 0))
    pose(r, 46, **DOWN); look(r, 46, 60, 0, 0); expr(r, 45, "worried", 2); blink(r, [9, 34])
    blush = E("blush", (255, 90, 110), 1.2)
    for s in (-1, 1):
        b = box((0.18, 0.02, 0.08), (0.27 * s, -0.47, 0.3), blush, parent=r.head, bevel=False)
        b.scale = (0.01,) * 3; kf(b, "scale", 1); kf(b, "scale", 12); b.scale = (1, 1, 1); kf(b, "scale", 18)
    sfx("whoosh_soft", 0.9, 0.3); sfx("whoosh_soft", 1.25, 0.3); sfx("blush_chime", 0.55, 0.4)
    cam = Cam(28, 4.0); cam.at(1, (5.35, -6.7, 2.9), (5.4, -1.3, 2.75)); cam.at(n, (5.4, -6.2, 3.0), (5.45, -1.3, 2.85))
    sfx("birds_amb", 0.0, 0.5)

def s14(n):   # Pip pops out from behind Rocky's house and waves
    W = meadow("morning", awning=True, lean=3, pip_sign="night", rock_sign="bro")
    p = cast("pip", (0.9, 1.6, 0), 0); calm_head(p)
    p.root.location = (0.9, 1.6, 0); kf(p.root, "location", 4); p.root.location = (1.0, -1.2, 0); kf(p.root, "location", 12)
    hop(p, 4, 0.5, 8); pose(p, 6, armL=(-10, 150, 0), armR=(-10, -150, 0)); expr(p, 6, "laugh")
    WAVE(1, 12, n, p); WAVE(-1, 14, n, p); look(p, 12, 0, 0, 8); look(p, 30, 0, 0, -8)
    hearts(18, (1.0, -1.5, 3.5), 4, 9); sfx("pop", 0.2, 0.7); sfx("boing_small", 0.22, 0.5); sfx("sparkle", 0.8, 0.5); blink(p, [26])
    cam = Cam(30, 4.0); cam.at(1, (2.4, -6.4, 2.1), (1.2, -0.6, 1.9)); cam.at(n, (2.3, -5.9, 2.15), (1.1, -0.8, 1.9))
    sfx("birds_amb", 0.0, 0.5)

import os as _os
HUGPL, HUGRR, HUGRE = eval(_os.environ.get('HUGV', '((-15, -35, 0), (30, 55, 0), (-42, 0, 0))'))
def s15(n):   # Rocky plays it cool (arms crossed, looks away) ... breaks, and they hug
    W = meadow("morning", awning=True, lean=3, pip_sign="night", rock_sign="bro")
    r = cast("rocky", (3.9, -3.3, 0), -90); calm_head(r)
    p = cast("pip", (1.0, -3.3, 0), 90); calm_head(p)
    pose(r, 1, **COOL); look(r, 1, 40, 0, 0); expr(r, 1, "smirk"); pose(r, 1, chest=(0, 0, -6))
    pose(p, 1, **PUPPY); look(p, 1, 0, -6, 10); expr(p, 1, "worried"); look(p, 14, 0, -6, -10)
    for k, f in enumerate(range(1, 33, 6)): pose(p, f, z=0.06 if k % 2 else -0.04)
    for k, f in enumerate(range(4, 30, 5)): pose(r, f, kneeR=(25 if k % 2 else 4, 0, 0), legR=(-12 if k % 2 else 0, 0, 0))
    look(r, 20, 40, 0, 0); look(r, 24, 5, 4, 0); expr(r, 25, "neutral"); look(r, 28, 40, 0, 0); expr(r, 29, "smirk")
    look(r, 32, 0, 6, 0); expr(r, 33, "happy"); pose(r, 30, **COOL); pose(r, 38, armR=(-70, 0, -40), armL=(-70, 0, 40), elbowR=(-20, 0, 0), elbowL=(-20, 0, 0))
    pose(r, 38, chest=(-8, 0, 0))
    expr(p, 34, "laugh"); pose(p, 34, **PUPPY)
    walk(p, 36, 46, [(1.0, -3.3, 0), (2.4, -3.25, 0)], arms=dict(armL=(-80, 0, 30), armR=(-80, 0, -30), elbowL=(-30, 0, 0), elbowR=(-30, 0, 0)), lean=-10)
    # side-by-side hug facing camera: both turn front, Rocky dips (knees bent), right arm over Pip's shoulders
    turn(p, 45, 50, 90, 0); turn(r, 44, 50, -90, 0); 
    HUG_P = dict(armR=HUGPL, elbowR=(-25, 0, 0), armL=(-10, 150, 0), elbowL=(-30, 0, 0))
    HUG_R = dict(armL=HUGRR, elbowL=HUGRE, armR=(-10, -150, 0), elbowR=(-30, 0, 0), legL=(-22, 0, 0), legR=(-22, 0, 0), kneeL=(44, 0, 0), kneeR=(44, 0, 0), z=-0.2, chest=(-6, 0, 8))
    pose(p, 50, **HUG_P); look(p, 50, 15, -10, 8); expr(p, 50, "laugh"); look(p, n, 20, -8, 12)
    pose(r, 48, armL=(45, 95, 0), elbowL=(-20, 0, 0)); pose(r, 55, **HUG_R); look(r, 50, -20, 10, -10); expr(r, 50, "happy"); look(r, n, -24, 12, -12)
    pose(r, 58, z=-0.24); pose(r, 64, z=-0.18); pose(r, n, chest=(-6, 0, 10)); pose(p, 58, chest=(0, 0, -6)); pose(p, 66, chest=(-3, 0, 4))
    hearts(50, (3.4, -3.6, 4.4), 5, 12, 0.8); sfx("hug_cloth", 1.95, 0.7); sfx("sparkle", 2.1, 0.6); sfx("run_light", 1.5, 0.5)
    blink(p, [22]); blink(r, [14])
    cam = Cam(30, 5.0); cam.at(1, (2.5, -11.5, 2.7), (2.5, -3.5, 2.45)); cam.at(44, (2.6, -11.0, 2.7), (2.6, -3.5, 2.45)); cam.at(n, (3.0, -9.4, 2.8), (3.2, -3.5, 2.7))
    sfx("birds_amb", 0.0, 0.5)

def s16(n):   # END: both signs side by side, the brothers wave. "TAG YOUR BIG BRO"
    W = meadow("morning", awning=True, lean=3, nobush=True)
    make_sign("night", (-1.05, -3.4, 0), 2, 0); make_sign("bro", (1.05, -3.4, 0), -2, 0)
    p = cast("pip", (-0.95, -2.35, 0), 0); calm_head(p); r = cast("rocky", (1.25, -2.2, 0), 0); calm_head(r)
    expr(p, 1, "laugh"); expr(r, 1, "happy"); pose(p, 1, **DOWN); pose(r, 1, **DOWN)
    WAVE(-1, 4, n, p, 8); WAVE(1, 8, n, r, 10); hop(p, 22, 0.35, 8); hop(p, 44, 0.3, 8); pose(r, 20, chest=(-4, 0, 8)); pose(r, 40, chest=(-2, 0, -8)); pose(r, n, chest=(-4, 0, 6))
    look(p, 1, 0, 0, 8); look(r, 1, -10, 4, -6); look(r, 30, -18, 6, -10)
    blink(p, [30]); blink(r, [40]); hearts(10, (0.1, -2.6, 4.9), 6, 21, 1.4)
    cam = Cam(28, 5.0); cam.at(1, (0.55, -11.8, 2.3), (0.55, -2.8, 2.75)); cam.at(n, (0.55, -11.2, 2.35), (0.55, -2.8, 2.8))
    sfx("birds_amb", 0.0, 0.5); sfx("sparkle", 0.4, 0.5); ov("tag.png", 0.3, 2.6)

SHOTS = [
    ("s01", 2.5, s01),
    ("s02", 2.0, s02),
    ("s03", 2.2083334, s03),
    ("s04", 2.2916667, s04),
    ("s05", 1.5833334, s05),
    ("s06", 2.4166667, s06),
    ("s07", 1.7916667, s07),
    ("s08", 2.4166667, s08),
    ("s09", 2.5833334, s09),
    ("s10", 2.5, s10),
    ("s11", 2.2083334, s11),
    ("s12", 2.5, s12),
    ("s13", 2.2083334, s13),
    ("s14", 1.7916667, s14),
    ("s15", 3.0, s15),
    ("s16", 2.5833334, s16),
]
def _fin(fn):
    def g(n): fn(n); finalize()
    return g
SHOTS = [(a, b, _fin(c)) for a, b, c in SHOTS]

MUSIC = [
    ("s01", "s04", dict(root=50, prog=((0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)), bpm=76, pad=0.45, bass=0.2, arp=0.55, bright=2600)),
    ("s05", "s05", dict(root=45, prog=((0, MIN), (8, MAJ)), bpm=66, pad=0.6, bass=0.15, arp=0.25, bright=1500)),
    ("s06", "s07", dict(root=50, prog=((5, MAJ), (0, MAJ), (7, MAJ), (9, MIN)), bpm=76, pad=0.55, bass=0.2, arp=0.5, choir=0.25, bright=2600)),
    ("s08", "s09", dict(root=45, prog=((0, MIN), (5, MIN), (8, MAJ), (7, MAJ)), bpm=70, pad=0.5, bass=0.25, arp=0.25, pulse=0.2, bright=1400)),
    ("s10", "s11", dict(root=50, prog=((5, MAJ), (0, MAJ), (7, MAJ), (9, MIN)), bpm=70, pad=0.8, bass=0.3, arp=0.45, choir=0.6, bright=2600, swell=True)),
    ("s12", "s14", dict(root=52, prog=((0, MAJ), (5, MAJ), (7, MAJ), (5, MAJ)), bpm=92, pad=0.45, bass=0.35, arp=0.55, perc=0.15, bright=3000)),
    ("s15", "s16", dict(root=50, prog=((5, MAJ), (7, MAJ), (0, MAJ), (0, MAJ)), bpm=72, pad=0.9, bass=0.35, arp=0.5, choir=0.7, bright=3000, swell=True)),
]

