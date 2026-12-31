"""ACT C - CLIMAX (shots 120-130, global 9276-10133): the white eyes come. Herobrine steps between Rocky and the Lantern Man,
white light beats amber (no violence), the moths swarm him, Rocky's fresh battery, two white beams, the lantern cracks,
the Lantern Man flies up the crack as moths, the kids wake, Rocky still fears Herobrine. Helpers: act_B2."""
import math, random
from common import block, black, caption, fade
import common as C
from act_B2 import *          # helper library (bpy part) + cavern_base / cavern_lights / wick_path_angle
import act_B2 as L2

try:
    import bpy
    from mathutils import Vector as V
except ImportError:
    bpy = None

LM_POS = (-2.11, 37.46)                    # = act_B2 wick_path_angle(252): where Wick melted
ROCKY_POS = (7.5, 34.0)                    # end of B2 (backed away, moths round his head)
HB_STAND = (4.6, 35.2)                     # Herobrine between Rocky and the Lantern Man


@block("120-130", name="C_climax")
def C_climax(B):
    base = L2.cavern_base(B)
    I = base["I"]; M = I["marks"]; chs = base["ch"]; ps = base["p"]
    L2.cavern_lights(I)
    rg = lambda sh: B.range(sh)
    A = {sh: rg(sh) for sh in B.shots}
    a129, b129 = A["129"]
    wake = {"mo": a129 + 8, "brick": a129 + 24, "fuse": a129 + 40, "kai": a129 + 56, "steve": a129 + 72}
    for k, kind in enumerate(("mo", "brick", "fuse", "kai")):
        w0 = wake[kind]
        sleep_pose(ps[kind], [(1, 1.0), (w0, 1.0), (w0 + 14, 0.0)], bow=18 + 3 * k, seed=k)
        ps[kind].expr(1, "sleepy"); ps[kind].expr(w0 + 4, "surprised"); ps[kind].expr(w0 + 26, "worried")
        ps[kind].take(w0 + 2, 0.4)
        ps[kind].look(w0 + 6, V((4.6, 35.2, 1.6)), 0.8)
    # Steve seated asleep -> wakes
    sx, sy, sz = M["seat_steve"]; syaw = I["facing"]["seat_steve"]
    st, sp = sitter(B, "steve", "seat_steve", off=0.22)
    sleep_pose(sp, [(1, 1.0), (wake["steve"], 1.0), (wake["steve"] + 14, 0.0)], bow=20, seed=7)
    sp.expr(1, "sleepy"); sp.expr(wake["steve"] + 4, "surprised"); sp.expr(wake["steve"] + 22, "worried")
    sp.take(wake["steve"] + 2, 0.5); sp.look(wake["steve"] + 6, V((4.6, 35.2, 1.6)), 0.8)
    chs["steve"] = st; ps["steve"] = sp
    # ---------------------------------------------------------------- Lantern Man
    a120, b120 = A["120"]; a121, b121 = A["121"]; a122, b122 = A["122"]; a123, b123 = A["123"]; a124, b124 = A["124"]
    a125, b125 = A["125"]; a126, b126 = A["126"]; a127, b127 = A["127"]; a128, b128 = A["128"]; a130, b130 = A["130"]
    lm, lp = B.cast("lanternman", LM_POS, 105)
    glow_core, glow_eye = MK.glow_lantern_man(lm, chest=12.0, eye=2.5)
    llan = MK.lantern("lm_lantern", 1.35, 60.0, 1.3); MK.hold_lantern(lm, llan, "R")
    lp.pose_layer([(1, 1), (a123, 1), (a123 + 8, 0.0), (a124 - 6, 0.0), (a124 + 10, 1), (a126 + 10, 1), (a126 + 22, 0.3)],
                  lambda f: {"armR.fwd": 78 + 4 * math.sin(f * 0.15), "armR.abd": 12, "armR.elbow": 10,
                             "armL.abd": 38, "armL.fwd": 20, "armL.elbow": 30})
    # 123: shields his face from the white light, staggers back
    lp.pose_layer([(a123, 0), (a123 + 8, 1), (b123 - 4, 1), (b123 + 6, 0)],
                  lambda f: {"armL.fwd": 112, "armL.abd": -26, "armL.elbow": 96, "armL.twist": 40,
                             "armR.fwd": 40, "armR.abd": 30, "armR.elbow": 50})
    lp.accent({"head.yaw": [(a123, 0), (a123 + 8, -32), (b123, -30), (b123 + 10, 0)],
               "chest.pitch": [(a123, 0), (a123 + 8, -10), (b123, -8), (b123 + 10, 0)]})
    lp.walk(a123 + 6, a123 + 40, (LM_POS[0] - 0.9, LM_POS[1] + 0.35), ts=13, face=False)
    lp.look(1, V((ROCKY_POS[0], ROCKY_POS[1], 1.8))); lp.look(a122 + 30, V((HB_STAND[0], HB_STAND[1], 1.6)))
    # ---------------------------------------------------------------- Rocky (glassy, then brave, then terror)
    rk, rp = B.cast("rocky", ROCKY_POS, -111)
    lamp, lamp_em = rocky_lamp(rk, 0.0)
    rp.expr(1, "sleepy")
    rp.walk(a120 + 18, a120 + 44, (7.1, 34.18), ts=14)
    rp.accent({"head.roll": [(1, 2), (a120 + 20, -6), (a121, 5), (a122, 0)], "head.pitch": [(1, 4), (a121, 8), (a122 + 20, 0)]})
    rp.look(1, lp)
    rp.expr(a122 + 30, "surprised"); rp.take(a122 + 30, 0.4); rp.look(a122 + 10, V((5.5, 34.2, 1.7)))
    rp.look(a124, V((HB_STAND[0], HB_STAND[1], 1.2)))
    rp.expr(a124 + 6, "worried")
    # 125: shakes the sleep off, slaps the battery in, lamp on, brave
    rp.accent({"head.yaw": [(a125, 0), (a125 + 4, 14), (a125 + 8, -14), (a125 + 12, 10), (a125 + 16, 0)]})
    rp.pose_layer([(a125 + 14, 0), (a125 + 22, 1), (a125 + 36, 1), (a125 + 46, 0)],
                  lambda f: {"armR.fwd": 150, "armR.abd": 28, "armR.elbow": 112, "armR.twist": -40})
    rp.impact(a125 + 28, 0.6)
    rp.expr(a125 + 30, "angry")
    rp.look(a125 + 34, V((HB_STAND[0] - 0.2, HB_STAND[1] + 0.1, 1.5)))
    rp.crouch([(a126 - 6, 0), (a126 + 4, 0.3), (b126, 0.3), (b126 + 10, 0)], depth=2.0, lean=12)
    rp.expr(a127, "focus")
    # 129 (off-screen): walks in front of the kids; 130: sees Herobrine up close -> silent scream, shields them
    rp.walk(a129 + 4, a129 + 42, (4.1, 36.55), ts=7)       # done before the kai/steve beats (no close crossing)
    rp.turn(a129 + 42, a129 + 56, 0)
    rp.expr(a130, "sleepy"); rp.blink(a130 + 6); rp.blink(a130 + 16)
    rp.expr(a130 + 22, "eek"); rp.take(a130 + 22, 1.0)
    rp.pose_layer([(a130 + 24, 0), (a130 + 32, 1), (b130 + 20, 1)],
                  lambda f: {"armL.abd": 82, "armR.abd": 82, "armL.fwd": 12, "armR.fwd": 12, "armL.elbow": 8, "armR.elbow": 8,
                             "armL.twist": -60, "armR.twist": 60})
    rp.crouch([(a130 + 24, 0), (a130 + 30, 0.35), (b130 + 20, 0.35)], depth=2.4, lean=-6)
    rp.look(a130, V((HB_STAND[0], HB_STAND[1] - 0.6, 1.7)))
    # ---------------------------------------------------------------- Herobrine
    hb, hp = B.cast("herobrine", (8.65, 32.75), -60)
    hcmp = chest_compass(hb)
    walk_pts(hp, a122 + 6, a122 + 64, [(6.85, 33.15), HB_STAND], ts=10)
    hp.turn(a122 + 64, a122 + 76, -101)
    hp.expr(1, "neutral"); hp.expr(a122 + 60, "focus")
    hp.look(a122 + 50, lp)
    # 124: the swarm forces him to one knee; 126: stands up
    hp.crouch([(a124 + 20, 0), (a124 + 44, 1.0), (a126 + 30, 1.0), (a126 + 60, 0.0)], depth=4.6, lean=18)
    hp.pose_layer([(a124 + 20, 0), (a124 + 40, 1), (a126 + 30, 1), (a126 + 56, 0)],
                  lambda f: {"armL.fwd": 60, "armL.abd": 20, "armL.elbow": 70, "armR.fwd": 30, "armR.abd": 24, "armR.elbow": 30})
    hp.expr(a124 + 30, "worried"); hp.expr(a126 + 20, "focus")
    hp.accent({"head.pitch": [(a124 + 20, 0), (a124 + 44, 14), (a126 + 30, 10), (a126 + 56, -6), (a128, 0)]})
    hp.look(a128, V((6.0, 39.0, 9.0)))                     # watches the swarm go up the crack
    hp.look(a129 + 30, V((4.1, 36.55, 1.9)))               # then turns to Rocky / the kids
    hp.turn(a129 + 30, a129 + 46, 180)
    # ---------------------------------------------------------------- bake
    B.bake()
    for kind in ("mo", "brick", "fuse", "kai"): eyes_closed(chs[kind], [(1, wake[kind])])
    eyes_closed(st, [(1, wake["steve"])])
    eyes_closed(rk, [(1, 3)])
    L2.vis(B, [llan], 1, a128 + 30); hide_char2(B, "lanternman", lm, 1, a128 + 30)
    scale_root(lm, lambda f: 1.0 - 0.8 * smoother((f - (a128 + 6)) / 24.0), a128 + 6, B.n)
    # Herobrine's eyes: dark until 121, open, blaze (122), dim under the swarm (124), flare (126), soft after
    hk = [(1, 0.0), (a121 + 20, 0.0), (a121 + 26, 18.0), (a122 + 40, 18.0), (a122 + 80, 60.0), (a124 + 20, 50.0), (a124 + 60, 6.0),
          (a126, 6.0), (a126 + 10, 80.0), (a127 + 10, 40.0), (a129, 22.0)]
    hl = [(1, 0.0), (a121 + 20, 0.0), (a121 + 26, 0.6), (a122 + 40, 0.8), (a122 + 80, 4.0), (a124 + 60, 0.4), (a126, 0.4), (a126 + 10, 6.0),
          (a127 + 10, 2.0), (a129, 1.2)]
    herobrine_glow(hb, hk, hl)
    flood = point_light("hb_flood", (0, 0, 0), 0.0, (225, 235, 255), 0.3); bone_parent_rest(flood, hb, "head", (0, 9 * hb.px, 40 * hb.px))
    key_energy(flood, [(1, 0), (a122 + 40, 0), (a122 + 80, 260), (a123 + 30, 380), (a124 + 20, 260), (a124 + 60, 15), (a126, 15),
                       (a126 + 10, 520), (a127 + 20, 180), (a129, 60), (B.n, 45)])
    # Rocky's lamp: dead until 125, fresh battery ON, dies after the flare (128 thunder)
    lk = [(1, 0), (a125 + 28, 0), (a125 + 29, 120), (a128 + 20, 120), (a128 + 22, 0), (a128 + 26, 60), (a128 + 28, 0)]
    key_energy(lamp, lk, "CONSTANT"); key_val(lamp_em, [(f, 2.2 * e / 120.0) for f, e in lk], "CONSTANT")
    # LM lantern + the altar lantern: crack + flame shrinks (127)
    lanL = bpy.data.objects[llan["light"]]
    key_energy(lanL, [(1, 90), (a123, 90), (a123 + 20, 30), (a124 + 10, 100), (a126 + 10, 90), (a127, 120), (a127 + 50, 6), (a128, 4)])
    al = I["props"]["altar_lantern"]
    key_val(al["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"],
            [(1, 0.8), (a127 + 10, 0.8), (a127 + 56, 0.15)])
    key_energy(al["light"], [(1, 420), (a127 + 10, 420), (a127 + 56, 6)])
    crack = crack_overlay(al["obj"], 3.2)
    L2.vis(B, [crack[0]], a127 + 14); L2.vis(B, [crack[1]], a127 + 24); L2.vis(B, [crack[2]], a127 + 34)
    # ---------------------------------------------------------------- moths
    specs = {k: (chs[k], "head", (0, 0, 33.5)) for k in ("mo", "brick", "fuse", "kai")}
    specs["steve"] = (st, "head", (0, -0.5, 32.4)); specs["rocky"] = (rk, "head", (0, 0, 31.5)); specs["hb"] = (hb, "head", (0, 0, 30))
    specs["lmhand"] = (lm, "hand.R", (-6, 0, 9)); specs["lmchest"] = (lm, "chest", (0, -2, 20))
    pts = sample(B, specs)
    crackp = V((6.0, 39.0, 11.0))
    for j, k in enumerate(("mo", "brick", "fuse", "kai", "steve")):
        n = 1 if k == "steve" else 3; w0 = wake[k]
        def mp(f, i, k=k, w0=w0, j=j, base=orbit_path(lambda f, k=k: pts[k][f] + V((0, 0, 0.15)), r=0.34, seed=j)):
            if k == "steve": p0 = pts[k][f]
            else: p0 = base(f, i)
            if f < w0 - 6: return p0
            u = (f - (w0 - 6)) / 30.0
            if u > 1: return None
            return p0.lerp(crackp + V((0.3 * i, 0, 0)), smoother(u) ** 1.5) + V((0.25 * math.sin(u * 9 + i), 0.25 * math.cos(u * 9 + i), 0))
        Moths("moth_" + k, n, mp, (1, a129 + 120), seed=j)
    # the swarm: round Rocky (120-122) -> flees the light (123) -> back on Herobrine (124) -> burnt to sparks (126)
    def swarm(f, i):
        rr = random.Random(i); ph = rr.uniform(0, 6.28); rad = rr.uniform(0.35, 0.8); sp_ = rr.uniform(2.5, 4.5) * (1 if i % 2 else -1)
        dz = rr.uniform(-0.25, 0.35); tt = f / 24.0
        orb = lambda c, k=1.0: c + V((k * rad * math.cos(ph + sp_ * tt), k * rad * math.sin(ph + sp_ * tt), dz + 0.08 * math.sin(f * 0.3 + i)))
        hd_r = pts["rocky"][f]; hd_h = pts["hb"][f] + V((0, 0, 0.2)); src = pts["lmhand"][f]
        burn = a126 + 12 + int(rr.uniform(0, 14))
        if f >= burn: return None
        if f < a123 + 4: return orb(hd_r + V((0, 0, 0.55)), 1.6)
        flee_end = a123 + 30
        out_ = src + V((rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2), rr.uniform(0.6, 2.2)))
        if f < flee_end:
            u = smoother((f - (a123 + 4)) / 26.0); return orb(hd_r + V((0, 0, 0.55)), 1.6).lerp(out_, u)
        if f < a124: return out_ + V((0.3 * math.sin(f * 0.4 + i), 0.3 * math.cos(f * 0.37 + i), 0.15 * math.sin(f * 0.5)))
        u = smoother((f - a124) / 22.0)
        return out_.lerp(orb(hd_h, 1.25), u) if u < 1 else orb(hd_h, 1.25 - 0.4 * smooth((f - a124 - 22) / 40.0))
    Moths("swarm", 40, swarm, (1, a126 + 30), seed=21)
    sparks(B, pts["hb"], a126 + 12, a126 + 40, n=60)
    # LM dissolves into moths -> up the crack (128)
    def dissolve(f, i):
        rr = random.Random(100 + i); t0 = a128 + 6 + rr.uniform(0, 18)
        if f < t0: return None
        u = (f - t0) / 56.0
        if u > 1: return None
        st_ = pts["lmchest"][min(f, a128 + 6)] + V((rr.uniform(-0.4, 0.4), rr.uniform(-0.3, 0.3), rr.uniform(-1.0, 0.9)))
        ctl = st_.lerp(crackp, 0.5) + V((rr.uniform(-2, 2), rr.uniform(-2, 2), 1.0))
        e = smoother(u); p0 = st_ * (1 - e) ** 2 + ctl * 2 * e * (1 - e) + crackp * e * e
        return p0 + V((0.2 * math.sin(f * 0.7 + i), 0.2 * math.cos(f * 0.6 + i), 0))
    Moths("dissolve", 50, dissolve, (a128, B.n), seed=31)
    B.weather("128", lightning=[1.3, 2.4])
    # ---------------------------------------------------------------- lights per shot
    kl = area_light("k120", (5.8, 35.0, 2.3), (7.3, 34.1, 1.9), 30, (255, 150, 60), 1.0); shot_energy(B, kl, ["120"], 30)
    kl = area_light("k122", (3.0, 31.5, 3.0), (5.0, 34.5, 1.5), 40, (255, 180, 120), 3.0); shot_energy(B, kl, ["121", "122"], 25)
    kl = area_light("k123r", (-4.2, 35.6, 3.4), (LM_POS[0] - 0.4, LM_POS[1] + 0.2, 2.2), 450, (150, 175, 255), 1.5); shot_energy(B, kl, ["123", "128"], 90)
    kl = area_light("k125", (5.8, 35.0, 2.3), (7.1, 34.2, 1.9), 30, (230, 238, 255), 1.0); shot_energy(B, kl, ["125"], 30)
    kl = area_light("k129", (0.5, 42.0, 2.0), (2.0, 37.5, 1.2), 120, (235, 240, 255), 4.0); shot_energy(B, kl, ["129"], 120)
    kl = area_light("k130", (6.2, 35.2, 2.4), (4.1, 36.5, 1.9), 30, (230, 238, 255), 1.0); shot_energy(B, kl, ["130"], 30)
    # ---------------------------------------------------------------- cameras
    B.cam.push("120", (5.45, 34.85, 1.72), (7.4, 34.05, 1.5), 0.05, 22, 22)
    B.cam.move("121", (4.4, 31.0, 1.6), (4.5, 31.15, 1.6), (7.6, 33.4, 1.7), (7.7, 33.3, 1.75), 26, 28)
    B.cam.move("122", (4.2, 29.3, 1.4), (3.7, 29.9, 1.45), (7.6, 33.5, 1.6), (4.5, 35.5, 1.65), 22, 22)
    B.cam.move("123", (-0.1, 39.7, 1.6), (-0.35, 39.9, 1.65), (LM_POS[0], LM_POS[1], 2.45), (LM_POS[0] - 0.7, LM_POS[1] + 0.3, 2.45), 22, 22)
    B.cam.shake("123", 0.2, amp=0.02, dur=0.5)
    B.cam.move("124", (2.55, 34.45, 1.3), (2.75, 34.55, 1.2), (4.55, 35.2, 1.3), (4.6, 35.2, 1.05), 24, 26)
    B.cam.handheld("124", 0.012, 0.5)
    B.cam.push("125", (5.35, 34.9, 1.72), (7.1, 34.2, 1.5), 0.05, 22, 22)
    B.cam.shake("125", 1.2, amp=0.015, dur=0.3)
    B.cam.move("126", (2.4, 33.6, 1.5), (2.6, 33.8, 1.6), (4.6, 35.2, 1.2), (4.6, 35.2, 1.6), 24, 24)
    B.cam.shake("126", 0.5, amp=0.03, dur=0.8)
    B.cam.push("127", (0.5, 43.2, 1.65), (0.5, 45.5, 1.62), 0.35, 40, 44)
    B.cam.shake("127", 1.0, amp=0.01, dur=0.4)
    def cam128(f, u):
        w = smoother(max(0.0, (u - 0.25) / 0.5))
        look = V((-2.8, 37.8, 2.2)).lerp(V((5.6, 39.0, 10.6)), w)
        return (V((0.0, 39.2, 1.4)).lerp(V((-0.6, 39.0, 1.2)), smooth(u)), look, 20, 0.0)
    B.cam._set("128", cam128)
    B.cam.shake("128", 1.3, amp=0.04, dur=0.8)
    heads = [ps[k].head_est(10) for k in ("mo", "brick", "fuse", "kai", "steve")]
    def cam129(f, u):
        x = smooth(u) * 4.0; i = min(3, int(x)); t = smoother(x - i)
        hd_ = heads[i].lerp(heads[i + 1], t) + V((0, 0, -0.1))
        a = math.atan2(hd_.y - 45.5, hd_.x - 0.5); toward = V((-math.cos(a), -math.sin(a), 0))
        return (hd_ + toward * 2.6 + V((-math.sin(a), math.cos(a), 0)) * 0.45 + V((0, 0, 0.05)), hd_, 27, 0.0)
    B.cam._set("129", cam129)
    B.cam.push("130", (6.35, 34.95, 2.05), (4.1, 36.55, 1.95), 0.3, 28, 30)
    B.cam.shake("130", 0.95, amp=0.015, dur=0.4)
    B.grade("cave")
    collqc(B, {"steve": sp, "rocky": rp, "herobrine": hp, "lanternman": lp, "mo": ps["mo"], "brick": ps["brick"], "fuse": ps["fuse"], "kai": ps["kai"]})
    frameqc(B, {"120": ["rocky"], "121": ["rocky"], "122": ["herobrine"], "123": ["lanternman"], "124": ["herobrine"], "125": ["rocky"],
                "126": ["herobrine", "rocky"], "130": ["rocky"]})
    cut_constant(B)
    sc = bpy.context.scene
    for f_, v_ in ((1, 0.3), (a129, 0.1), (b129 + 1, 0.3)):
        sc.render.motion_blur_shutter = v_; sc.render.keyframe_insert("motion_blur_shutter", frame=f_)
    for fc in fcurves(sc):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"


if bpy is not None:
    def crack_overlay(lan_ob, s):
        """three stages of white-hot crack lines on the front (-y) face of the big lantern glass (children of the lantern)"""
        m, _ = L2.emis_mat("lan_crack", (255, 236, 200), 2.2)
        zc = -0.0 - 0.2 * s; hw = 0.1 * s; y = -0.1 * s - 0.004
        segs = [[(-0.02, 0.06), (0.03, -0.01), (-0.01, -0.07)], [(0.03, -0.01), (0.08, 0.03), (0.09, 0.08)], [(-0.01, -0.07), (-0.07, -0.09), (-0.08, -0.03), (0.04, -0.09)]]
        out = []
        for k, sg in enumerate(segs):
            d = W.Decor()
            for (x0, z0), (x1, z1) in zip(sg, sg[1:]):
                ln = math.hypot(x1 - x0, z1 - z0); n = max(2, int(ln / 0.012))
                for j in range(n + 1):
                    u = j / n; x = (x0 + (x1 - x0) * u) * s; z = (z0 + (z1 - z0) * u) * s
                    d.box((x, y, zc + z), (0.016 * s, 0.004, 0.016 * s), m)
            ob = d.build("lan_crack%d" % k); ob.parent = lan_ob; ob.visible_shadow = False
            out.append(ob)
        return out

    def sparks(B, centers, f0, f1, n=60, seed=4):
        """white sparks bursting from the swarm round Herobrine (centers: {f: V})"""
        m, _ = L2.emis_mat("ms35_spark", (240, 246, 255), 14.0)
        d = W.Decor(); d.box((0, 0, 0), (0.03, 0.03, 0.03), m); me = d.build("spark_src").data
        r = random.Random(seed)
        for i in range(n):
            o = link(bpy.data.objects.new("spark%02d" % i, me)); o.visible_shadow = False
            t0 = f0 + r.uniform(0, 10); v = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 1))).normalized() * r.uniform(1.5, 3.5)
            c0 = centers[int(t0)] + V((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.3, 0.4)))
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            for f in range(int(t0), min(B.n, int(t0) + 16) + 1):
                t = (f - t0) / 24.0
                o.location = c0 + v * t + V((0, 0, -2.0 * t * t)); o.keyframe_insert("location", frame=f)
                sc = max(0.05, 1 - (f - t0) / 16.0); o.scale = (sc, sc, sc); o.keyframe_insert("scale", frame=f)
            o.hide_render = False; o.keyframe_insert("hide_render", frame=int(t0))
            o.hide_render = True; o.keyframe_insert("hide_render", frame=min(B.n, int(t0) + 17))
            for fc in fcurves(o):
                for k in fc.keyframe_points: k.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"
