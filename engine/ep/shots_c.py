"""DOOMSDAY EP1 shots, scenes 11-14 (+ post-credit)."""
from sets import *

PL2 = (190, 120, 110)
VINE = lambda: M("vineg", (255, 200, 60), 0.1, 10, 0.25, 0.6)
GOLD = lambda: E("goldlight", (255, 205, 90), 6)
GOLDB = lambda: E("goldbeam", (255, 225, 140), 14)

GRIM_P, VINN_P = (0, -2, 0), (-1.5, -8, 0)
SIT = dict(z=-1.0, legL=(-90, 0, 0), legR=(-80, 0, 0), kneeL=(10, 0, 0), kneeR=(25, 0, 0))

def grim_with_orb(rot=0, loc=GRIM_P):
    g = Char("grim", loc, rot); rest(g, 1); flutter(g, 1, 2000, 10, 20)
    orb = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb.parent = g.elbow[1]; orb.location = (0, 0, -0.85)
    return g, orb

def glow_glass(name, rgb, strength, transp):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    for x in list(n): n.remove(x)
    em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (*c8(rgb), 1); em.inputs[1].default_value = strength
    tr = n.new("ShaderNodeBsdfTransparent"); lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    mx = n.new("ShaderNodeMixShader"); mt = n.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = transp
    mx.inputs[0].default_value = transp; l.new(em.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2])
    o = n.new("ShaderNodeOutputMaterial"); l.new(mx.outputs[0], o.inputs[0]); MATS[name] = m; return m

def light_pillar(f0, f1, x, y, w=2.2):
    p = segbox(V((x, y, 0)), V((x, y, 90)), w, glow_glass("pillar", (255, 180, 50), 8.0, 0.85), name="lightpillar")
    sc = p.scale.copy(); p.scale = (0.01, 0.01, sc.z); kf(p, "scale", f0); p.scale = sc; kf(p, "scale", f0 + 10)
    kf(p, "scale", f1 - 10); p.scale = (0.01, 0.01, sc.z); kf(p, "scale", f1)
    for i in range(30):
        r = random.Random(i); a = r.uniform(0, 6.28); rr = r.uniform(0.3, w * 0.6)
        cpart((x + rr * math.cos(a), y + rr * math.sin(a), r.uniform(10, 30)), (x + rr * math.cos(a), y + rr * math.sin(a), 0.2), r.randint(30, 50), r.randint(0, 40), GOLD(), 0.12)
    return p

def oldvinn_land(ov, f0, f1, x, y):
    place(ov, 1, (x, y, 40)); place(ov, f0, (x, y, 40)); place(ov, f1, (x, y, 0))
    pose(ov, f0, armL=(-20, 0, 40), armR=(-20, 0, -40), legL=(-10, 0, 0), kneeL=(30, 0, 0))
    pose(ov, f1, z=-0.7, legL=(-50, 0, 0), legR=(20, 0, 0), kneeL=(60, 0, 0), kneeR=(80, 0, 0), armL=(-30, 0, 60), armR=(-10, 0, -30), chest=(20, 0, 0))
    pose(ov, f1 + 18, z=0, legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0), armL=(0, 0, 0), armR=(0, 0, 0), chest=(0, 0, 0))
    ring(f1, (x, y), (255, 210, 110), 10, 16); burst(f1, (x, y, 0.3), 40, [GOLD(), M("plazastone", (175, 170, 160))], 7, (0.1, 0.3), 26, seed=f1)
    flash_light(f1, (x, y, 2), (255, 210, 120), 12000, 20)

# ================= SCENE 11: the second Vinn (28 s) =================
def s11a(n):   # 6 s golden pillar from the sky, Old Vinn lands
    plaza_set("doom", planet=PL2, seed=4)
    g, orb = grim_with_orb(0); idle(g, 1, n); pose(g, 70, armL=(-110, 0, 30), head=(-20, 0, 0), chest=(10, 0, 0))   # shields eyes
    v = Char("vinn", VINN_P, 180); rest(v, 1, **SIT, head=(-30, 0, 0)); pose(v, 60, head=(-50, 0, 0))
    light_pillar(10, n + 20, -4, -12); flash_light(10, (-4, -12, 20), (255, 210, 120), 30000, 90)
    ov = Char("oldvinn", (-4, -12, 0), 0); rest(ov, 1); flutter(ov, 1, n, 18, 14); oldvinn_land(ov, 20, 70, -4, -12)
    cam = Cam(24); cam.at(1, (4, -19, 1.2), (-3, -10, 9)); cam.at(70, (3, -18, 1.0), (-3.5, -11.5, 3)); cam.at(n, (2.5, -17.5, 1.2), (-3.5, -11.5, 3.2)); cam.shake(70, 90, 0.3)
    sfx("holy_rise", 0.2, 1.0); sfx("land_heavy", 2.9, 1.0); sfx("shimmer", 3.2, 0.7)

def s11b(n):   # 5 s Vinn: "Who... are you?"
    plaza_set("doom", planet=PL2, seed=4)
    v = Char("vinn", VINN_P, face_to(VINN_P, (-3.5, -11, 0))); rest(v, 1, **SIT, head=(-25, 0, 0), armR=(-30, 0, 0), elbowR=(-40, 0, 0)); idle(v, 1, n)
    light("POINT", (-3.5, -11, 3.5), 600, (255, 210, 120), 1.0)
    say(v, "L29", 1.2)
    cam = Cam(40); cam.at(1, (-4.6, -13.4, 1.9), (-1.5, -8, 2.5)); cam.at(n, (-4.3, -12.8, 1.9), (-1.5, -8, 2.6))

def s11c(n):   # 7 s Old Vinn: "Someone who never gave up. Like you will." + pulls him up
    plaza_set("doom", planet=PL2, seed=4)
    ov = Char("oldvinn", (-3.5, -11, 0), 20); rest(ov, 1); idle(ov, 1, n); flutter(ov, 1, n, 12, 18)
    v = Char("vinn", VINN_P, 200); rest(v, 1, **SIT, head=(-25, 0, 0))
    t = say(ov, "L30", 0.6); t = say(ov, "L31", t + 0.35)
    f = int((t + 0.4) * FPS)
    pose(ov, f, armR=(-80, 0, 0), elbowR=(-10, 0, 0), chest=(15, 0, 0)); pose(v, f, armR=(-90, 0, 0), elbowR=(-10, 0, 0))
    pose(v, f + 26, z=0, legL=(0, 0, 0), legR=(0, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0), head=(0, 0, 0), armR=(-40, 0, 0)); pose(ov, f + 26, chest=(0, 0, 0), armR=(-40, 0, 0))
    idle(v, f + 30, n)
    cam = Cam(30); cam.at(1, (2.5, -15, 2.0), (-2.6, -9.6, 3.6)); cam.at(n, (2.0, -14.4, 2.3), (-2.6, -9.6, 3.9))
    sfx("grab_hand", t + 0.5, 0.6); sfx("cloth_rise", t + 0.8, 0.6)

def s11d(n):   # 6 s the two golden leaves touch -> both glow
    plaza_set("doom", planet=PL2, seed=4)
    v = Char("vinn", (-2.0, -9.0, 0), 220); rest(v, 1); idle(v, 1, n)
    ov = Char("oldvinn", (-3.4, -10.6, 0), 40); rest(ov, 1); idle(ov, 1, n); flutter(ov, 1, n, 10, 18)
    lf = leaf_obj((0, 0, 0), 0.9, glow=3, parent=ov.elbow[1]); lf.location = (0.1, -0.2, -0.85); lf.rotation_euler = (R(90), 0, 0)
    pose(ov, 10, armR=(-75, 0, -10), elbowR=(-30, 0, 0)); pose(ov, n, armR=(-75, 0, -10), elbowR=(-30, 0, 0))
    for f, v_ in ((1, 3), (40, 3), (52, 40), (70, 12), (n, 10)): key_emit(MATS["leafglow"], f, v_)
    S().frame_set(52); bpy.context.view_layer.update(); hp = ov.hand(1, 52)
    ring(52, (hp.x, hp.y), (255, 215, 110), 14, 20, 1.5); burst(52, hp, 60, [GOLD(), GOLDB()], 6, (0.05, 0.16), 30, grav=0, seed=11)
    flash_light(52, hp, (255, 215, 120), 15000, 40)
    for c in (v, ov):   # golden aura swirl on both
        for i in range(16):
            r = random.Random(i + len(c.kind)); a = r.uniform(0, 6.28)
            cpart((1.2 * math.cos(a), 1.2 * math.sin(a), r.uniform(0, 1)), (1.4 * math.cos(a + 2), 1.4 * math.sin(a + 2), r.uniform(3, 4.5)), r.randint(26, 40), 52 + r.randint(0, 30), GOLD(), 0.08, c.root, 3.0, grow=True)
    cam = Cam(50); cam.at(1, (1.0, -14.0, 3.6), (-2.7, -9.8, 3.6)); cam.at(n, (0.4, -13.2, 3.7), (-2.7, -9.8, 3.7)); cam.shake(52, 70, 0.15)
    sfx("leaf_touch", 2.1, 1.0); sfx("power_surge", 2.2, 0.9)

def s11e(n):   # 4 s "Ready, kid?" "Ready." - both turn to Grimvault
    plaza_set("doom", planet=PL2, seed=4)
    v = Char("vinn", (-0.5, -9.5, 0), 180); rest(v, 1); idle(v, 1, n)
    ov = Char("oldvinn", (-3.0, -9.8, 0), 180); rest(ov, 1); idle(ov, 1, n); flutter(ov, 1, n, 14, 14)
    t = say(ov, "L32", 0.3); say(v, "L33", t + 0.15)
    for c in (v, ov): pose(c, n - 20, armR=(-20, 0, -20), elbowR=(-70, 0, 0), armL=(-20, 0, 20), elbowL=(-70, 0, 0), legL=(-15, 0, 0), kneeL=(15, 0, 0))
    cam = Cam(24); cam.at(1, (-1.0, -3.5, 1.3), (-1.8, -9.6, 3.4)); cam.at(n, (-1.0, -4.6, 1.1), (-1.8, -9.6, 3.4))
    sfx("hero_sting", 3.0, 0.9)

# ================= SCENE 12: the final fight (21 s) =================
def s12a(n):   # 5 s both run + leap, vines grab Grimvault's arms
    plaza_set("doom", planet=PL2, seed=4)
    g, orb = grim_with_orb(0); idle(g, 1, n)
    v = Char("vinn", (-0.5, -11, 0), 180); ov = Char("oldvinn", (-3.0, -11.5, 0), 180); flutter(ov, 1, n, 20, 10)
    for c, x in ((v, -0.5), (ov, -3.0)):
        rest(c, 1); locomote(c, 1, 40, [(x, -11, 0), (x * 0.6, -6.5, 0)], run=True)
        place(c, 52, (x * 0.3, -4.6, 2.6)); pose(c, 46, legL=(-60, 0, 0), kneeL=(90, 0, 0), legR=(30, 0, 0), kneeR=(40, 0, 0), armR=(-150, 0, 0), elbowR=(-10, 0, 0))
        place(c, n, (x * 0.25, -4.4, 2.4))
    beam(48, n, lambda f: v.hand(1, f), lambda f: g.hand(-1, f), VINE(), w=0.14, grow=4)
    beam(50, n, lambda f: ov.hand(1, f), lambda f: g.hand(1, f) + V((0, 0, 0.4)), VINE(), w=0.14, grow=4)
    pose(g, 56, armL=(-60, 0, 50), armR=(-60, 0, -50), chest=(10, 0, 0)); pose(g, n, armL=(-50, 0, 70), armR=(-50, 0, -70))
    cam = Cam(22); cam.at(1, (5, -14, 1.2), (-1, -8, 2.5)); cam.at(50, (5, -10, 2.0), (-0.5, -4, 3)); cam.at(n, (4.5, -8, 2.5), (0, -3, 3.5)); cam.shake(40, n, 0.2)
    sfx("run_steps", 0.1, 0.7); sfx("whoosh", 1.8, 0.9); sfx("vine_thwip", 2.0, 0.9); sfx("vine_thwip", 2.1, 0.8)

def s12b(n):   # 5 s Old Vinn rips the orb out of his hand
    plaza_set("doom", planet=PL2, seed=4)
    g, orb = grim_with_orb(0); idle(g, 1, n); pose(g, 1, armR=(-60, 0, -40), elbowR=(-30, 0, 0))
    ov = Char("oldvinn", (1.2, -3.4, 0), 200); rest(ov, 1); flutter(ov, 1, n, 16, 12)
    orb2 = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb2.parent = ov.elbow[1]; orb2.location = (0, 0, -0.85)
    vis(orb2, 1, False); vis(orb2, 50, True); vis(orb, 1, True); vis(orb, 50, False)
    pose(ov, 30, armR=(-100, 0, -30), elbowR=(-10, 0, 0), chest=(15, 0, 0)); pose(ov, 50, armR=(-95, 0, -40), elbowR=(-15, 0, 0))
    pose(ov, 62, armR=(-30, 0, 20), elbowR=(-80, 0, 0), chest=(-10, 0, 0)); place(ov, 50, (1.2, -3.4, 0)); place(ov, 66, (2.0, -5.5, 0))
    pose(g, 50, armR=(-80, 0, -30)); pose(g, 60, armR=(-40, 0, -20), chest=(-15, 0, 0), head=(15, 0, 0))
    S().frame_set(50); bpy.context.view_layer.update(); hp = ov.hand(1, 50)
    burst(50, hp, 40, [E("orbshard", (90, 255, 130), 12), GOLD()], 7, (0.06, 0.18), 22, seed=5); flash_light(50, hp, (130, 255, 160), 9000, 18)
    cam = Cam(32); cam.at(1, (-3.8, -5.8, 3.2), (0.6, -2.6, 3.2)); cam.at(n, (-3.5, -5.5, 3.1), (0.8, -2.9, 3.1)); cam.shake(50, 64, 0.25)
    sfx("grab", 2.05, 1.0); sfx("energy_zap", 2.1, 0.8)

def s12c(n):   # 5 s Grimvault falls, the mask cracks, scared eyes show
    plaza_set("doom", planet=PL2, seed=4)
    g = Char("grim", GRIM_P, 0); rest(g, 1); flutter(g, 1, n, 16, 10)
    br = plane(0.94, 0.86, (0, -0.483, 0.47), IMG("grimbroken", "mask_grimbroken.png", "maske_grimbroken.png", 4, alpha=True), parent=g.fx["head"])
    vis(br, 1, False); vis(br, 40, True); vis(g.mask, 40, False)
    g.root.rotation_euler.x = 0; kf(g.root, "rotation_euler", 20); place(g, 20, GRIM_P)
    g.root.rotation_euler.x = R(-80); kf(g.root, "rotation_euler", 40); place(g, 40, (0, -1.2, 0.3))
    pose(g, 20, armL=(-30, 0, 30), armR=(-30, 0, -30)); pose(g, 40, armL=(-150, 0, 40), armR=(-150, 0, -40), head=(20, 0, 0)); pose(g, 70, head=(35, 0, 0))
    S().frame_set(40); bpy.context.view_layer.update(); hp = g.headpos(40)
    burst(40, hp, 30, [M("maskshard", (20, 20, 22)), E("crackg", (90, 255, 130), 6)], 5, (0.05, 0.14), 26, seed=8)
    burst(40, (0, -1, 0.3), 40, [M("plazastone", (175, 170, 160))], 6, (0.15, 0.35), 24, seed=9); ring(40, (0, -1), (180, 180, 180), 7, 14)
    cam = Cam(30); cam.at(1, (3.5, -7, 2.8), (0, -2, 3.0)); cam.at(40, (2.0, -4.5, 2.0), (0, -1.2, 1.2)); cam.at(n, (1.2, -3.2, 1.6), (0, -0.6, 0.7)); cam.shake(40, 56, 0.35)
    sfx("body_fall", 1.6, 1.0); sfx("glass_shatter", 1.65, 0.9); sfx("villain_gasp", 2.4, 0.7)

def s12d(n):   # 6 s Old Vinn flies up toward the planets, Vinn: "Wait!"
    plaza_set("doom", planet=PL2, seed=4)
    v = Char("vinn", (-0.5, -9.5, 0), 180); rest(v, 1); idle(v, 1, 30)
    ov = Char("oldvinn", (-2.5, -9.0, 0), 180); rest(ov, 1); flutter(ov, 1, n, 22, 8)
    orb2 = box((0.5, 0.5, 0.5), (0, 0, 0), E("orb", (90, 255, 130), 10), bevel=False); orb2.parent = ov.elbow[1]; orb2.location = (0, 0, -0.85)
    pose(ov, 14, z=-0.6, kneeL=(70, 0, 0), kneeR=(70, 0, 0), legL=(-40, 0, 0), legR=(-40, 0, 0), armR=(-20, 0, 0))
    pose(ov, 24, z=0, kneeL=(10, 0, 0), kneeR=(30, 0, 0), legL=(10, 0, 0), legR=(-10, 0, 0), armR=(-170, 0, 0), armL=(-170, 0, 0))
    place(ov, 22, (-2.5, -9.0, 0)); place(ov, n, (0, 80, 70))
    for k in range(0, n - 22, 2):
        S().frame_set(24 + k); bpy.context.view_layer.update(); p = ov.root.location.copy() + V((0, 0, 2))
        o = box((0.5, 0.5, 0.5), p, GOLD(), bevel=False); o.scale = (0.01,) * 3; kf(o, "scale", 23 + k); o.scale = (1, 1, 1); kf(o, "scale", 24 + k); o.scale = (0.01,) * 3; kf(o, "scale", 44 + k)
    ring(22, (-2.5, -9.0), (255, 210, 110), 9, 14); flash_light(22, (-2.5, -9, 2), (255, 210, 120), 9000, 16)
    pose(v, 40, armR=(-150, 0, 0), elbowR=(-5, 0, 0), legL=(-30, 0, 0), kneeL=(25, 0, 0), head=(-40, 0, 0), chest=(-10, 0, 0))
    say(v, "L34", 2.1)
    cam = Cam(20); cam.at(1, (1.5, -15, 1.0), (-1.5, -9, 4)); cam.at(30, (1.5, -15, 1.0), (-1.5, -8, 8)); cam.at(n, (1.0, -15.5, 0.9), (-0.5, 8, 14))
    sfx("launch", 0.95, 1.0); sfx("whoosh_long", 1.1, 0.8)

# ================= SCENE 13: space, the sacrifice (15 s) =================
def gold_wrap(P, f0, grow=30, r=12.4, seed=0):
    """golden vine rings wrapping a planet (children of the planet)"""
    m = E("goldwrap", (255, 150, 20), 3.5); out = []
    for k, tilt in enumerate((0, 35, -35, 70)):
        piv = emp("wrap", (0, 0, 0), (tilt, k * 40, 0)); cc = piv.constraints.new("COPY_LOCATION"); cc.target = P   # follows the planet, does not spin with it
        segs = 96
        for i in range(segs):
            a0, a1 = i / segs * 2 * math.pi, (i + 1) / segs * 2 * math.pi
            o = segbox(V((r * math.cos(a0), r * math.sin(a0), 0)), V((r * math.cos(a1), r * math.sin(a1), 0)) * 1.0 + (V((r * math.cos(a1), r * math.sin(a1), 0)) - V((r * math.cos(a0), r * math.sin(a0), 0))) * 0.3, 0.3, m, name="wrapseg")
            o.parent = piv; st = f0 + k * 6 + int(i / segs * grow)
            o.scale = (0.001,) * 3; kf(o, "scale", st - 1); o.scale = (1, 1, 1); kf(o, "scale", st)
            out.append(o)
    return out

def s13a(n):   # 8 s gold dot between the worlds, vines wrap both planets
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 11.2), (n, 11.4)], (80, 84))
    dot = box((0.6, 0.6, 0.6), (0, -30, -14), GOLDB(), bevel=False)
    kf(dot, "location", 1); dot.location = (0, -2, 0); kf(dot, "location", 50); kf(dot, "location", n)
    light("POINT", (0, -2, 0), 0, (255, 210, 120), 0.5)
    for i in range(14):
        r = random.Random(i); a = r.uniform(0, 6.28)
        cpart((0, 0, 0), (1.5 * math.cos(a), 0, 1.5 * math.sin(a)), r.randint(14, 22), r.randint(0, 20), GOLD(), 0.15, dot)
    gold_wrap(P1, 60, seed=1); gold_wrap(P2, 66, seed=2)
    beam(56, n, lambda f: V((0, -2, 0)), lambda f: (S().frame_set(f), P1.location.copy() + V((10.8, 0, 0)))[1], E("goldvine", (255, 205, 80), 7), w=0.35, grow=8, step=3)
    beam(58, n, lambda f: V((0, -2, 0)), lambda f: (S().frame_set(f), P2.location.copy() - V((10.8, 0, 0)))[1], E("goldvine", (255, 205, 80), 7), w=0.35, grow=8, step=3)
    lightning_between(1, n, (-1, -3, 5), (1, -3, -5), seed=21, n=2)
    cam = Cam(28); cam.at(1, (6, -44, 6), (0, 0, 0)); cam.at(n, (3, -36, 3), (0, -1, 0)); cam.shake(60, n, 0.15)
    sfx("space_drone", 0, 0.8); sfx("holy_rise", 1.5, 0.8); sfx("vine_wrap_big", 2.5, 1.0); sfx("strain", 5.0, 0.8)

def s13b(n):   # 7 s the orb bursts: white light, the planets drift apart
    P1, P2 = space_set(); planets_motion(P1, P2, [(1, 11.4), (40, 11.4), (n, 21)], (84, 100))
    gold_wrap(P1, -40); gold_wrap(P2, -40)
    for o in [o for o in bpy.data.objects if o.name.startswith("wrapseg")]:
        o.scale = (1, 1, 1); kf(o, "scale", 44); o.scale = (0.001,) * 3; kf(o, "scale", 60)
    core = box((1, 1, 1), (0, -2, 0), E("whiteburst", (255, 255, 240), 30), bevel=False)
    core.scale = (0.3,) * 3; kf(core, "scale", 36); core.scale = (6,) * 3; kf(core, "scale", 44); core.scale = (0.01,) * 3; kf(core, "scale", 70)
    flash_light(40, (0, -6, 0), (255, 255, 240), 400000, 40, 10)
    burst(42, (0, -2, 0), 80, [GOLD(), E("orbshard", (90, 255, 130), 12)], 14, (0.15, 0.5), 50, grav=0, seed=31)
    ring(42, (0, -2), (255, 240, 200), 40, 30, 0);
    cam = Cam(28); cam.at(1, (3, -36, 3), (0, -1, 0)); cam.at(n, (0, -60, 4), (0, 0, 0)); cam.shake(40, 70, 0.6)
    sfx("orb_burst", 1.6, 1.0); sfx("deep_boom", 1.7, 1.0); sfx("shimmer", 3.5, 0.6)
    TL.setdefault("flash", []).append(1.6)

# ================= SCENE 14: ending (24 s) + post-credit (4 s) =================
def calm_planets():
    P1 = big_planet((-62, 300, 175), 38, "green", 0.55); P2 = big_planet((62, 300, 175), 38, "blue", 0.55)
    return P1, P2

def s14a(n):   # 6 s peace: squad behind Vinn, broken mask on the ground
    plaza_set("sunset", seed=4); calm_planets()
    v = Char("vinn", (0, -4, 0), 180); rest(v, 1, head=(-15, 0, 0)); idle(v, 1, n)
    for c, (x, y) in ((Char("blaze", (0, 0, 0), 180), (-3, -7)), (Char("frost", (0, 0, 0), 180), (2.6, -7.2)), (Char("zephyr", (0, 0, 0), 180), (5, -6.5))):
        place(c, 1, (x, y, 0)); rest(c, 1); idle(c, 1, n)
    mk = plane(0.94, 0.86, (0.6, -1.0, 0.24), IMG("grimbroken", "mask_grimbroken.png", "maske_grimbroken.png", 0.0, alpha=True), rot=(0, 0, 25))
    cam = Cam(24); cam.at(1, (0.5, 6, 2.2), (0, -5, 2.4)); cam.at(n, (0.3, 5, 2.0), (0, -5, 2.2))
    sfx("wind_soft", 0, 0.7); sfx("city_amb", 0, 0.4)

def s14b(n):   # 7 s a golden leaf floats down into Vinn's palm; Old Vinn's voice
    plaza_set("sunset", seed=4); calm_planets()
    v = Char("vinn", (0, -4, 0), 180); rest(v, 1, head=(-30, 0, 0)); idle(v, 1, n)
    pose(v, 70, armR=(-70, 0, 0), elbowR=(-40, 0, 0), head=(-10, 0, 0))
    lf = leaf_obj((0, 0, 0), 1.0, glow=2.5)
    S().frame_set(118); bpy.context.view_layer.update(); hp = v.hand(1, 118) + V((0, 0, 0.25))
    for f in range(1, 119, 6):
        t = (f - 1) / 117; lf.location = hp + V((1.6 * math.sin(t * 9) * (1 - t), 0.6 * math.cos(t * 7) * (1 - t), 14 * (1 - t) ** 1.3))
        lf.rotation_euler = (R(80 * math.sin(t * 6)), R(40 * math.cos(t * 5)), R(t * 300)); kf(lf, "location", f); kf(lf, "rotation_euler", f)
    lf.location = hp; lf.rotation_euler = (R(-20), 0, 0); kf(lf, "location", 118); kf(lf, "rotation_euler", 118)
    for f, v_ in ((1, 2.5), (110, 2.5), (120, 14), (140, 4)): key_emit(MATS["leafglow"], f, v_)
    ring(118, (hp.x, hp.y), (255, 215, 110), 4, 14, 0.05)
    say(None, "L35", 1.2)
    cam = Cam(36); cam.at(1, (2.2, 2.0, 3.2), (0.2, -4, 6.5)); cam.at(118, (1.6, 0.6, 3.4), (0.3, -3.4, 3.6)); cam.at(n, (1.5, 0.3, 3.4), (0.3, -3.4, 3.6))
    sfx("leaf_flutter", 0.5, 0.6); sfx("shimmer", 4.9, 0.9)

def s14c(n):   # 5 s "I won't give up. I promise."
    plaza_set("sunset", seed=4); calm_planets()
    v = Char("vinn", (0, -4, 0), 180); rest(v, 1, armR=(-70, 0, 0), elbowR=(-40, 0, 0)); idle(v, 1, n)
    lf = leaf_obj((0, 0, 0), 1.0, glow=4, parent=v.elbow[1]); lf.location = (0.1, -0.2, -0.85); lf.rotation_euler = (R(90), 0, 0)
    pose(v, 70, armR=(-90, 0, 0), elbowR=(-80, 0, 0))   # holds it to his chest
    say(v, "L36", 1.0)
    cam = Cam(45); cam.at(1, (0.8, 3.2, 3.5), (0, -4, 3.6)); cam.at(n, (0.6, 2.4, 3.5), (0, -4, 3.7))

def s14d(n):   # 6 s final wide: two planets side by side, title + TO BE CONTINUED
    plaza_set("sunset", seed=4); calm_planets()
    heroes = [Char(k, (x, -2, 0), 0) for k, x in (("blaze", -4.5), ("vinn", -1.5), ("frost", 1.5), ("zephyr", 4.5))]
    for c in heroes: rest(c, 1); idle(c, 1, n)
    flutter(heroes[3], 1, n, 8, 20)
    cam = Cam(18); cam.at(1, (0, -13, 1.0), (0, 40, 24)); cam.at(n, (0, -16, 1.4), (0, 40, 26))
    TL.setdefault("overlays", []).append(dict(img="title.png", t0=1.0, t1=4.2)); TL["overlays"].append(dict(img="tbc.png", t0=4.2, t1=6.0))
    sfx("ending_sting", 0.8, 1.0)

def s14e(n):   # 4 s post-credit: the broken mask flashes green in the dark
    world_sky("night", 0.3)
    box((40, 40, 1), (0, 0, -0.5), BLK("plazastone", "stonebrick", "smooth"), bevel=False)
    mk = plane(0.94, 0.86, (0, 0, 0.03), IMG("grimbroken_pc", "mask_grimbroken.png", "maske_grimbroken.png", 0.0, alpha=True), rot=(0, 0, 20))
    m = MATS["grimbroken_pc"]; s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v_ in ((1, 0), (50, 0), (54, 25), (62, 3), (70, 18), (n, 0)): s.default_value = v_; s.keyframe_insert("default_value", frame=f)
    light("POINT", (0.4, -0.6, 1.6), 25, (150, 170, 255), 0.5)
    flash_light(54, (0, 0, 0.6), (90, 255, 130), 800, 20, 0.3)
    cam = Cam(50); cam.at(1, (0, -2.6, 1.4), (0, 0, 0)); cam.at(n, (0, -2.2, 1.2), (0, 0, 0))
    sfx("heartbeat", 0.5, 0.8); sfx("villain_sting", 2.15, 1.0)

SHOTS_C = [("s11a", 6, s11a), ("s11b", 5, s11b), ("s11c", 7, s11c), ("s11d", 6, s11d), ("s11e", 4, s11e),
           ("s12a", 5, s12a), ("s12b", 5, s12b), ("s12c", 5, s12c), ("s12d", 6, s12d),
           ("s13a", 8, s13a), ("s13b", 7, s13b),
           ("s14a", 6, s14a), ("s14b", 7, s14b), ("s14c", 5, s14c), ("s14d", 6, s14d), ("s14e", 4, s14e)]
