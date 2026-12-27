from sets import *
def t01(n):
    world_sky("day"); sun((50, 10, -40), 3.5)
    box((200, 200, 1), (0, 0, -0.5), M("grass", (90, 160, 70), 0.15, 1.5, 0.9), bevel=False)
    for i in range(6): tree((-12 + 5 * i, 16 + (i % 2) * 5), i, 1.0)
    p = cast("pip", (-3.5, 0, 0), 30); r = cast("rocky", (0.5, 0, 0), -20); g = cast("grandpa", (4.5, 0, 0), 0)
    pose(p, 1, legL=(-60, 0, 0), kneeL=(80, 0, 0), armR=(-120, 0, 0), elbowR=(-80, 0, 0), armL=(30, 0, 0), elbowL=(-60, 0, 0)); expr(p, 1, "happy")
    pose(r, 1, armL=(-70, 0, 20), elbowL=(-90, 0, 0), armR=(-70, 0, -20), elbowR=(-90, 0, 0), legR=(40, 0, 0), kneeR=(60, 0, 0)); expr(r, 1, "smirk")
    pose(g, 1, armR=(-150, 0, -10), elbowR=(-50, 0, 0)); expr(g, 1, "laugh")
    cam = Cam(32); cam.at(1, (0, -13, 3.4), (0.3, 0, 2.4))
SHOTS = [("t01", 0.05, t01)]

def t02(n):
    world_sky("day", 0.6); sun((50, 0, -30), 6.0, (255, 194, 125))
    pl = PLANKS(); cb = BLK("cobble", "cobble"); lg = BLK("trunk", "log", "log_top")
    box((14, 14, 1), (0, 4, -0.5), pl, bevel=False)
    box((14, 1, 1.2), (0, 9.5, 0.6), cb, bevel=False); box((14, 1, 3.8), (0, 9.5, 3.1), pl, bevel=False)
    box((1, 12, 1.2), (-6.5, 4, 0.6), cb, bevel=False); box((1, 12, 3.8), (-6.5, 4, 3.1), pl, bevel=False)
    for x in (-6, 6): box((1, 1, 5), (x, 9.5, 2.5), lg, bevel=False)
    box((3.2, 0.2, 2.2), (2.5, 9.0, 2.6), M("winglass", (235, 245, 250), 0.05, 2, 0.1), bevel=False)
    box((4.5, 3, 0.05), (0, 3.5, 0.03), M("rugb", (215, 30, 25), 0.1, 3, 0.9), bevel=False)
    box((3.9, 2.4, 0.07), (0, 3.5, 0.03), M("rug", (235, 120, 30), 0.1, 3, 0.9), bevel=False)
    box((14, 12, 1), (0, 4, 5.5), pl, bevel=False)
    box((0.9, 0.9, 0.9), (2.5, 3, 4.2), EM("glowlamp", (255, 220, 90), 6.0), bevel=False)
    pt = bpy.data.lights.new("lampL", "POINT"); pt.energy = 2000; pt.color = (1, 0.8, 0.5); pt.shadow_soft_size = 0.6
    o = bpy.data.objects.new("lampL", pt); o.location = (2.5, 3, 3.4); bpy.context.scene.collection.objects.link(o)
    p = cast("pip", (-0.9, 4.6, 0), 25); r = cast("rocky", (0.5, 4.9, 0), -20); b = cast("kai", (1.9, 5.8, 0), -35)
    pose(p, 1, armR=(-150, 0, 10), elbowR=(-40, 0, 0)); expr(p, 1, "happy")
    pose(r, 1, armL=(-40, 0, 10), elbowL=(-60, 0, 0)); expr(r, 1, "laugh")
    expr(b, 1, "shock")
    cam = Cam(30); cam.at(1, (0.3, 0.9, 1.5), (0.4, 5.0, 1.25))
SHOTS = [("t01", 0.05, t01), ("t02", 0.05, t02)]

def t03(n):
    world_sky("day", 0.9); sun((52, 0, -25), 5.0, (255, 214, 165))
    gr = BLK("grassb", "grass_side", "grass_top"); lv = BLK("leaves", "leaves"); pl = PLANKS(); gv = BLK("gravel", "gravel")
    for x in range(-14, 15):
        for y in range(-4, 24): sbox((1, 1, 1), (x + 0.5, y + 0.5, -0.5), gr)
    sbox((10, 6, 0.2), (0, 1, 0.1), pl)
    sbox((2, 28, 0.08), (-6.5, 10, 0.04), gv)
    for x in range(-14, 15):
        if -8 <= x <= -5: continue
        sbox((1, 1, 1), (x + 0.5, 12.5, 0.5), lv)
    rnd = random.Random(4)
    for x in range(-14, 15):
        if -8 <= x <= -5: continue
        for _ in range(2):
            c = rnd.choice([(230, 40, 40), (245, 215, 50), (60, 90, 230), (240, 240, 240)])
            sbox((0.32, 0.32, 0.32), (x + rnd.uniform(0.2, 0.8), 11.9, rnd.uniform(0.3, 0.95)), wool(c))
    for i, (x, y) in enumerate([(-10, 16), (3, 18), (10, 15)]): tree((x, y), i + 2, 1.0)
    r = cast("rocky", (-0.3, 1.6, 0.2), 10); k = cast("kai", (1.3, 2.4, 0.2), -25); g = cast("grandpa", (-2.0, 3.0, 0.2), 20)
    pose(r, 1, armR=(-60, 0, -10), elbowR=(-70, 0, 0)); expr(r, 1, "laugh")
    pose(k, 1, armL=(-160, 0, 15), elbowL=(-20, 0, 0)); expr(k, 1, "happy"); expr(g, 1, "smirk")
    cam = Cam(32); cam.at(1, (0.2, -3.4, 1.6), (0.0, 2.2, 1.45))
SHOTS = [("t01", 0.05, t01), ("t02", 0.05, t02), ("t03", 0.05, t03)]

def t04(n):
    mc_light(target=(0, 2.3, 1.0), key_dir=(55, 0, 20), key=3.2, rim=False, sky=1.1)
    gr = BLK("grassb", "grass_side", "grass_top"); lv = BLK("leaves", "leaves"); pl = PLANKS(); lg = BLK("trunk", "log", "log_top"); cb = BLK("cobble", "cobble")
    for x in range(-14, 15):
        for y in range(-6, 26): sbox((1, 1, 1), (x + 0.5, y + 0.5, -0.5), gr)
    rnd = random.Random(7)
    for x in range(-14, 15):
        sbox((1, 1, 1), (x + 0.5, 8.5, 0.5), lv)
        for _ in range(2):
            col = rnd.choice([(230, 40, 40), (245, 215, 50), (60, 90, 230), (240, 240, 240), (255, 130, 180)])
            sbox((0.3, 0.3, 0.3), (x + rnd.uniform(0.2, 0.8), 7.92, rnd.uniform(0.35, 0.95)), wool(col))
    # small plank house in the background
    for x in range(-7, -1):
        for z in range(0, 4):
            sbox((1, 1, 1), (x + 0.5, 14.5, z + 0.5), cb if z == 0 else pl)
    for z in range(0, 4):
        for x in (-7, -2): sbox((1, 1, 1), (x + 0.5, 14.5, z + 0.5), lg)
    sbox((7, 1, 1), (-4.5, 14.0, 4.5), pl)
    sbox((1.6, 0.2, 1.2), (-4.5, 13.95, 2.0), M("winglass2", (235, 245, 250), 0.05, 2, 0.1))
    for (x, y) in ((5, 13), (10, 18), (-11, 19)): tree((x, y), int(x * 3 + y), 1.0)
    for _ in range(40):   # tall grass tufts + flowers around the feet
        x, y = rnd.uniform(-4, 4), rnd.uniform(3.6, 7.0)
        if abs(x) < 1.6 and 1.4 < y < 3.2: continue
        sbox((0.06, 0.06, rnd.uniform(0.25, 0.45)), (x, y, 0.15), BLK("stem", "leaves"))
        if rnd.random() < 0.35: sbox((0.18, 0.18, 0.18), (x, y, 0.42), wool(rnd.choice([(230, 40, 40), (245, 215, 50), (255, 255, 255)])))
    a = cast("pip", (-0.85, 2.0, 0), 18); b = cast("rocky", (0.0, 2.7, 0), 0); c = cast("kai", (0.85, 2.0, 0), -18)
    pose(a, 1, armR=(-15, 0, 6), elbowR=(-30, 0, 0)); pose(b, 1, armL=(-20, 0, 8), armR=(-25, 0, -12), elbowR=(-35, 0, 0)); pose(c, 1, armL=(-30, 0, -10), elbowL=(-60, 0, 0))
    expr(a, 1, "happy"); expr(b, 1, "laugh"); expr(c, 1, "smirk")
    cam = Cam(35, 2.0); cam.at(1, (0.35, -3.2, 1.2), (0, 2.3, 1.15))
def t05(n):
    import cast as _c
    mc_light(target=(0, 2.3, 1.0), key_dir=(55, 0, 20), key=3.2, rim=False, sky=1.1)
    gr = BLK("grassb", "grass_side", "grass_top"); lv = BLK("leaves", "leaves")
    for x in range(-14, 15):
        for y in range(-6, 26): sbox((1, 1, 1), (x + 0.5, y + 0.5, -0.5), gr)
    for x in range(-14, 15): sbox((1, 1, 1), (x + 0.5, 8.5, 0.5), lv)
    for (x, y) in ((5, 13), (-6, 14)): tree((x, y), int(x * 3 + y), 1.0)
    for i, v in enumerate(("miner", "explorer", "hoodie")):
        _c.ROCKY_V = v; r = cast("rocky", ((i - 1) * 1.45, 2.4, 0), 0)
        if i == 0: r.kind = "rocky"
        pose(r, 1, armL=(-10, 0, 6), armR=(-10, 0, -6)); expr(r, 1, "happy")
    _c.ROCKY_V = "miner"
    cam = Cam(35); cam.at(1, (0, -4.9, 1.1), (0, 2.4, 1.05))
SHOTS = SHOTS + [("t05", 0.05, t05)]
SHOTS = SHOTS + [("t04", 0.05, t04)]
