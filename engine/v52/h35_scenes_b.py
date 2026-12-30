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
    d = S5.UVBoxes(); d.box((-2.3, 6.2, 0.75), (0.15, 0.15, 1.5), W.BLK4("dark_oak")); d.build("signpost")
    me = bpy.data.meshes.new("sign"); me.from_pydata([(-0.8, 0, -0.4), (0.8, 0, -0.4), (0.8, 0, 0.4), (-0.8, 0, 0.4)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(SHEET("sign_tb", A + "blk4" + os.sep + "sign_turnback.png", opaque=True))
    so = link(bpy.data.objects.new("sign", me)); so.location = (-2.3, 6.1, 1.45); so.rotation_euler = (0, R(5), R(22))
    glow_eyes((0.7, 40, 1.9), 1.6)
    p, pp = actor("pip", (-0.9, 8.4), 200, "scared", {"armL.fwd": 70, "armL.elbow": 60, "armL.abd": 10, "armR.fwd": 20, "armR.elbow": 50}, seed=3,
                  look=(-2.3, 6.1, 1.45))
    ro, pr = actor("rocky", (0.9, 9.0), 190, "worried", {"armL.fwd": 30, "armR.fwd": 30, "armL.elbow": 70, "armR.elbow": 70, "armL.twist": 40, "armR.twist": -40},
                   seed=5, look=(-2.3, 6.1, 1.45))
    k, pk = actor("kai", (0.1, 10.4), 180, "oh", None, seed=4, look=(0.7, 40, 1.9))
    bake_all([pp, pr, pk])
    hand_torch(p, "L", 80); helmet_lamp(ro, 45)
    plight((-1.4, 5.0, 2.4), 18, (160, 180, 255), 0.5, "fill")
    night_sky(zen=(6, 12, 28), hor=(30, 44, 66), light=0.3)
    moonlight((-40, 0, 15), 0.8, (150, 180, 255), 0.6)
    god_rays([((-6, 14, 26), (-1, 20, 0)), ((5, 26, 26), (1, 30, 0)), ((-4, 32, 26), (0, 36, 0)), ((3, 9, 26), (0.5, 12, 0))], 9000, 7)
    fog((0, 45, 14), (110, 120, 32), 0.028, (150, 170, 210), 0.65)
    cam((2.2, -0.6, 1.4), (-0.6, 18, 2.5), 20)
    return 6


def scene3():
    """giant ravine at night, epic scale, mist below, lightning on the horizon, heroes small at the edge"""
    vx = W.Vox(); r = random.Random(9)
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
        if math.hypot(x + 6, y - 2) > 6: spruce(vx, x, y, r.randint(8, 13), 0, seed=r.randint(0, 999))
    mountain(vx, 150, 40, 50, 60, seed=6); mountain(vx, 180, -10, 45, 46, seed=7)
    vx.build("world")
    p, pp = actor("pip", (-2.0, 4.0), 20, "scared", None, look=(30, 14, -20), seed=3)
    ro, pr = actor("rocky", (-0.6, 3.6), 30, "eek", None, look=(30, 14, -20), seed=5)
    k, pk = actor("kai", (0.8, 4.3), 40, "oh", {"armR.fwd": 95, "armR.elbow": 5, "armR.abd": 10}, look=(60, 14, 10), seed=4)
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 50); helmet_lamp(ro, 40)
    lightning((165, 70, 120), 80, seed=3, strength=90, light=0)
    lightning((185, 20, 110), 60, seed=8, strength=70, light=0)
    plight((140, 45, 70), 400000, (170, 190, 255), 25.0, "flash")
    W.clouds(30, seed=12, z=70, area=(60, 260, -60, 120))
    MATS["cloud"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c8((60, 66, 84)), 1)
    night_sky(zen=(8, 12, 30), hor=(36, 48, 80), light=0.3, stars=True)
    moonlight((55, 0, -60), 0.9, (150, 175, 255), 0.8)
    fog((50, 13, -32), (200, 30, 18), 0.03, (170, 190, 230), 0.5, "mist")
    fog((50, 13, -20), (200, 30, 12), 0.008, (170, 190, 230), 0.5, "mist2")
    fog((60, 20, 30), (400, 300, 100), 0.0025, (120, 140, 190), 0.3)
    cam((-9.0, 0.6, 3.4), (20.0, 15.0, -9.0), 16)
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
        plight((x + 0.5, y + 0.5, z + 0.8), 90, (190, 110, 255) if t == "crystal" else (110, 220, 255), 0.5)
    p, pp = actor("pip", (3.2, 52.6), 20, "oh", {"armR.fwd": 70, "armR.elbow": 50}, seed=3, look=(0, 25, 6))
    ro, pr = actor("rocky", (5.0, 53.4), -15, "eek", None, seed=5, look=(0, 25, 6))
    k, pk = actor("kai", (4.1, 54.8), 0, "surprised", None, seed=4, look=(0, 25, 8))
    bake_all([pp, pr, pk])
    hand_torch(p, "R", 70); helmet_lamp(ro, 90, 28)
    night_sky(zen=(10, 16, 40), hor=(40, 56, 90), light=0.2, stars=False)
    fog((0, 28, 10), (66, 70, 30), 0.012, (170, 150, 230), 0.4)
    cam((8.6, 59.0, 3.6), (-1.5, 26.0, 2.5), 15)
    return 6


def scene5():
    """ancient stone-brick temple on a mountain, storm sky, lightning, moss/vines, stairs, heroes tiny at the bottom"""
    vx = W.Vox(); r = random.Random(13)
    W.ground(vx, -80, 80, -40, 160)
    for x in range(-80, 81):
        for y in range(-40, 161):
            q = r.random()
            if q < 0.10: vx.set(x, y, -1, "gravel")
            elif q < 0.16: vx.set(x, y, -1, "mossy_cobble")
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
        x, y = r.choice([r.randint(-60, -8), r.randint(8, 60)]), r.randint(-30, 4)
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
    cam((5.5, yy - 9.0, 1.3), (-0.5, cy, top - 3.0), 15)
    return 6


def scene6():
    """temple interior hall: torch-lit corridor, murals, cobwebs, dust in light shafts, Herobrine silhouette at the far end"""
    vx = W.Vox(); r = random.Random(17)
    L = 34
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
    holes = [(-2, 12), (1, 20), (-1, 28)]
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
    for (hx, hy) in holes:
        spot((hx + 1.0, hy + 1.0 - 4, 20), (-18, 0, 0), 5000, 7, (170, 195, 255), 0.3, 0.05)
    herobrine((0.5, L - 0.5, 0), 0, 1.25)
    spot((0.5, L + 2.5, 6.5), (60, 0, 0), 0, 50)   # placeholder (off)
    plight((0.5, L + 2.2, 1.6), 260, (150, 170, 255), 1.0, "backrim")
    p, pp = actor("pip", (-0.8, 6.0), 180, "scared", {"armR.fwd": 70, "armR.elbow": 50}, look=(0.5, L, 2.5), seed=3)
    ro, pr = actor("rocky", (1.6, 6.6), 172, "eek", None, look=(0.5, L, 2.5), seed=5)
    bake_all([pp, pr])
    hand_torch(p, "R", 60); helmet_lamp(ro, 70, 30)
    night_sky(zen=(6, 10, 22), hor=(14, 20, 36), light=0.05, stars=False)
    fog((0.5, L / 2, 4), (10.5, L + 6, 8.5), 0.03, (190, 190, 200), 0.6)
    cam((2.6, -1.5, 2.2), (0.2, 30.0, 2.6), 18)
    return 6
