"""ACT B1 - ROCKY ALONE IN THE MINE: the scariest sequence. Shots 087-108, global 6738-8381.
Rocky (white helmet lamp, Steve's compass on his chest) walks the main tunnel -> Steve's dead torch (still smoking) ->
a minecart that moves when he isn't looking -> junction: music box left, heavy steps right -> white eyes far right ->
he runs LEFT (wrong choice), the eyes follow at a distance -> hides behind a support, lamp off -> black (steps) ->
a hand taps his lamp ("turn it on") -> lamp on: nothing there -> the warning mark with an arrow -> the flooded dip
(Fuse's monocle) -> amber wall lanterns light up one by one (glassy) -> he slaps his lamp bright: the lanterns die ->
the floor rumbles, he jumps into a minecart -> ride down, white eyes run alongside -> cart stops at the broken track,
he tumbles onto sand -> walks toward the amber glow (lamp low).
Helpers come from act_A4.py."""
import math, random
from common import block, black, FPS
import common as C
from act_A4 import bpy

if bpy is not None:
    from act_A4 import lamp_lens_scale
    from act_A4 import (keyval, bparent, emis_key, light_key, torch_prop, chest_compass, helmet_lamp, lamp_keys, flicker,
                        shot_light, eyes, hide_all, char_vis, lamp_tap, rest_world, zoff, boxes, emis_mat, aim, lamp_world)
    from mathutils import Vector as V, Matrix
    from core import R, smooth, smoother, c8, link, FLAT, lerp
    import sets35 as S35

FOGC = (120, 130, 160)


def _base(B, fogc, fogs, dens=0.012, exposure=1.6):
    I = B.set("mine_tunnels"); B.exposure = exposure
    for lp in I["props"]["wall_lanterns"]:
        emis_key(lp["mat"], [(1, 0.0)]); light_key(lp["light"], [(1, 0.0)])
    B.wx = C.Weather(B); B.wx.ensure_fog(fogc, fogs, FOGC, 0.5)
    for sh in B.shots: B.weather(sh, fog=dens)
    B.grade("cave", sat=0.6, tint=(0.74, 0.9, 1.1))
    return I


def _rocky(B, pos, yaw, torch=True, lamp_level=1.0):
    ro, rp = B.cast("rocky", pos, yaw)
    lamp = helmet_lamp(ro, energy=200.0)
    cc = chest_compass(ro, "rocky_compass")
    tp = None
    if torch:                                        # Steve's dead torch, carried in the right hand (unlit)
        tp = torch_prop("dead_torch", lit=False); bparent(tp["obj"], ro, "hand.R", (0, 0, -0.01))
    return ro, rp, lamp, tp


def _hold_torch_pose(rp, keys):
    rp.pose_layer(keys, lambda f: {"armR.fwd": 10, "armR.elbow": 55, "armR.abd": 14, "armR.twist": 0})


@block("087-088", name="B1_tunnel_torch")
def B1_tunnel_torch(B):
    I = _base(B, (0, 14, 2.5), (10, 34, 6))
    r087, r088 = B.range("087"), B.range("088")
    ro, rp, lamp, tp = _rocky(B, (-1.3, 3.8), 180, torch=True)
    # ---- 087: walking carefully, head left/right, the beam cuts the dark
    a, b = r087
    rp.expr(a, "scared"); rp.walk(a + 2, b - 2, (-1.3, 8.6), ts=12)
    rp.look(a + 10, (-3.0, 12, 1.0)); rp.look(a + 34, (3.0, 13, 1.2)); rp.look(a + 60, (-0.6, 12, 0.3))
    rp.crouch([(1, 0.35), (B.n, 0.35)], depth=1.5, lean=8)
    # ---- 088: the torch planted on the rails, smoking, just gone out; Rocky picks it up: still warm
    a, b = r088
    tpos = V((-0.55, 11.45, 0.0))
    st_t = torch_prop("steve_torch_floor", lit=False); so = st_t["obj"]; so.location = (tpos.x, tpos.y, 0.09); so.rotation_euler = (R(-90), 0, R(10))
    emb = emis_mat("torch_ember", (255, 90, 20), 3.0); eo = boxes("torch_ember", [((0, -0.505, 0), (0.07, 0.02, 0.07), emb)]); eo.parent = so
    emis_key(emb, [(1, 3.0), (a + 20, 2.0), (a + 44, 0.6)])
    sm = FLAT("smoke_wisp", (150, 152, 158), 1.0)
    smk = []
    for k in range(6):                                              # smoke wisp: little grey cubes rising and shrinking
        o = boxes("smoke%d" % k, [((0, 0, 0), (0.05, 0.05, 0.05), sm)]); o.visible_shadow = False; smk.append(o)
        for f in range(1, B.n + 1, 2):
            u = ((f / FPS) * 0.55 + k / 6.0) % 1.0
            o.location = (tpos.x + 0.04 * math.sin(u * 6 + k), tpos.y + 0.03 * math.cos(u * 5 + k), 0.66 + 0.6 * u)
            s_ = 1.4 * (1 - u) + 0.2; o.scale = (s_, s_, s_)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
    pick = a + 38
    rp.walk(a, a + 20, (-1.2, 10.75), ts=11)
    rp.look(a, V((tpos.x, tpos.y, 0.5))); rp.expr(a + 6, "worried")
    rp.crouch([(a + 18, 0), (pick - 4, 1), (pick + 6, 1), (pick + 20, 0)], depth=5.0, lean=34)
    rp.grab([(a + 22, 0), (pick, 1), (pick + 1, 1), (pick + 10, 0)], "R", lambda f: V((tpos.x, tpos.y, 0.36)), tip=True)
    rp.take(pick + 4, 0.6); rp.expr(pick + 4, "oh")
    rp.accent({"armR.wrist": [(pick + 4, 0), (pick + 7, 30), (pick + 10, -20), (pick + 13, 10), (pick + 17, 0)]})
    _hold_torch_pose(rp, [(pick + 8, 0), (pick + 18, 1), (B.n, 1)])
    rp.look(pick + 16, lambda f: rest_world(rp, f, (0.3, -0.45, 1.2))); rp.expr(pick + 20, "sad")
    hide_all(B, [so, eo] + smk, 1, pick)
    hide_all(B, [tp["obj"]], pick)
    lamp_keys(lamp, [(1, 1.0)])
    shot_light(B, ["087"], (0.4, 3.2, 3.2), 25, (140, 160, 220), 0.8, name="k087")
    shot_light(B, ["088"], (0.6, 12.8, 1.0), 8, (140, 160, 220), 0.6, name="k088")
    shot_light(B, ["087"], (-0.8, 10.4, 2.3), 10, (140, 160, 220), 0.8, name="k087f")       # QC: face fill
    B.bake(); B.notes.append("IK err %s" % rp.ik_err[:3])
    # 087 (QC): 1.4 s from behind (the beam cuts the dark), then a front tracking medium on his lit, scared face
    B.cam.dolly("087", (-0.4, 1.2, 2.1), (-0.5, 2.6, 2.05), (-1.3, 7.0, 1.4), (-1.3, 9.0, 1.35), 24, 24, t0=0.0, t1=1.4)
    B.cam.follow("087", rp, offset=(0.35, -3.0, 1.6), look_off=(0, 0, 1.5), lens=28, lag=0.2, t0=1.45)
    lamp_lens_scale(lamp, [(1, 1.0)], lambda f: 0.35 if B.f("087", 1.45) <= f <= r087[1] else 1.0, (B.f("087", 1.45), r087[1] + 1))
    B.cam.handheld("087", 0.006, 0.3, seed=31)
    B._extra_cuts = (B.f("087", 1.45) - 1,)
    B.cam.crane("088", (0.55, 12.95, 0.32), (0.65, 12.8, 0.75), (tpos.x, tpos.y, 0.4), (-1.1, 10.9, 1.4), 30, 28)


@block("089-091", name="B1_cart")
def B1_cart(B):
    I = _base(B, (0, 36, 2.5), (10, 30, 6))
    r089, r090, r091 = B.range("089"), B.range("090"), B.range("091")
    cart = I["props"]["cart_main"]
    keyval(cart, "location", [(1, 30.0), (r090[0] - 1, 30.0), (r090[0], 36.55)], "CONSTANT", index=1)   # moved while unseen
    ro, rp, lamp, tp = _rocky(B, (-1.4, 26.4), 180)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    a, b = r089
    rp.expr(a, "worried"); rp.walk(a + 2, b + 30, (-1.4, 38.0), ts=12)
    rp.look(a + 6, (-0.4, 34, 0.8)); rp.look(a + 40, (-1.4, 46, 1.8))
    a, b = r090
    rp.turn(a + 34, a + 46, 0); rp.look(a + 28, (0.0, 36.5, 0.7)); rp.expr(a + 44, "shock"); rp.take(a + 46, 1.0)
    a, b = r091
    rp.expr(a, "eek")
    rp.walk(a + 4, b, (-1.45, 39.6), ts=8, face=False)
    rp.look(a, (0.0, 36.5, 0.6)); rp.crouch([(a, 0), (a + 10, 0.6), (B.n, 0.6)], depth=1.5, lean=-6)
    rp.pose_layer([(a + 2, 0), (a + 10, 1), (B.n, 1)], lambda f: {"armL.fwd": 26, "armL.elbow": 40, "armL.abd": 16})
    lamp_keys(lamp, [(1, 1.0)])
    shot_light(B, ["089", "090"], (0.8, 39.5, 3.2), 14, (140, 160, 220), 0.8, name="k089")
    shot_light(B, ["091"], (-0.6, 37.4, 2.4), 8, (140, 160, 220), 0.6, name="k091")
    B.bake()
    B.cam.dolly("089", (1.0, 41.6, 1.55), (0.95, 41.2, 1.5), (-0.6, 30.5, 1.0), (-0.9, 33.5, 1.3), 26, 28)
    B.cam.dolly("090", (1.7, 41.9, 1.75), (1.6, 41.6, 1.7), (-0.9, 37.0, 1.4), (-0.4, 36.6, 0.9), 26, 28)
    B.cam.push("091", (-0.55, 36.0, 1.95), (-1.45, 39.4, 1.85), 0.5, 28, 34)
    B.cam.handheld("091", 0.008, 0.5, seed=32)


@block("092-096", name="B1_junction_chase")
def B1_junction_chase(B):
    I = _base(B, (-4, 60, 2.5), (40, 12, 6), 0.012)
    rr = {s: B.range(s) for s in ("092", "093", "094", "095", "096")}
    ro, rp, lamp, tp = _rocky(B, (-1.0, 50.8), 180)
    _hold_torch_pose(rp, [(1, 1), (rr["094"][0], 1), (rr["094"][0] + 8, 0.4), (rr["096"][0], 0.4), (rr["096"][0] + 8, 1), (B.n, 1)])
    # 092 junction: music box LEFT, heavy steps RIGHT
    a, b = rr["092"]
    rp.expr(a, "worried"); rp.walk(a + 2, a + 46, (0.3, 59.2), ts=12)
    rp.look(a + 46, (-10, 60.5, 1.6)); rp.expr(a + 48, "oh")
    rp.look(a + 64, (10, 60.5, 1.6)); rp.expr(a + 66, "scared")
    # 093 POV: two white eyes far down the right tunnel
    ey = eyes("right_eyes", (40.0, 60.5, 1.95), -90, 1.7, 60)
    emis_key(ey["mat"], [(1, 0.0), (rr["093"][0] + 8, 0.0), (rr["093"][0] + 9, 60.0), (rr["093"][0] + 44, 60.0), (rr["093"][0] + 45, 0.0),
                         (rr["093"][0] + 48, 60.0), (rr["094"][0], 0.0)], "CONSTANT")
    # 094 runs into the LEFT tunnel
    a, b = rr["094"]
    rp.take(a, 1.0); rp.expr(a, "eek"); rp.look(a + 4, None)
    rp.walk(a + 6, b + 2, (-8.6, 60.6), run=True, ts=5)
    # 095 chase: the eyes follow at the same distance; lamp flickers
    a, b = rr["095"]
    rp.walk(b - 74 + 0, b - 4, (-12.9, 60.6), run=True, ts=5)
    rp.look(a + 20, (-2, 60.6, 1.8), 0.7); rp.look(a + 40, None)
    ce = eyes("chase_eyes", (0, 60.6, 1.95), -90, 1.6, 50)
    eo = ce["obj"]
    emis_key(ce["mat"], [(1, 0.0), (a - 1, 0.0), (a, 50.0), (b, 50.0), (b + 1, 0.0)], "CONSTANT")
    # 096 hides behind a support (back to the post), lamp OFF, holds breath
    a, b = rr["096"]
    hide = (-14.22, 58.62)
    rp.walk(a, a + 12, hide, ts=6)
    rp.turn(a + 12, a + 20, -90)
    rp.crouch([(a + 12, 0), (a + 22, 1), (B.n, 1)], depth=5.5, lean=6)
    rp.expr(a + 14, "scared"); rp.look(a + 18, (-10, 60.5, 1.6), 0.6)
    lamp_tap(rp, a + 30, "L", hold=2)
    rp.expr(a + 36, "eek"); rp.accent({"chest.pitch": [(a + 36, 0), (a + 40, -5), (b, -4)]})
    f93b = B.f("093", 1.55)
    lamp_keys(lamp, [(1, 1.0), (f93b, 0.5), (rr["094"][0], 1.0)] + flicker(rr["095"][0] + 10, rr["095"][0] + 30, 5) + flicker(rr["095"][0] + 50, rr["095"][0] + 64, 6)
              + [(rr["096"][0], 0.55), (rr["096"][0] + 30, 0.55), (rr["096"][0] + 31, 0.0)])
    JK = [(1, 1.0), (f93b, 0.5), (rr["094"][0], 1.0)] + flicker(rr["095"][0] + 10, rr["095"][0] + 30, 5) + flicker(rr["095"][0] + 50, rr["095"][0] + 64, 6) \
        + [(rr["096"][0], 0.55), (rr["096"][0] + 30, 0.55), (rr["096"][0] + 31, 0.0)]
    _fb = B.f("092", 1.35)
    lamp_lens_scale(lamp, JK, lambda f: 0.4 if _fb <= f < rr["095"][0] else 1.0, (_fb, rr["095"][0]))     # QC: face shots
    shot_light(B, ["092"], (0.5, 56.0, 4.2), 60, (140, 160, 220), 1.0, name="k092")
    shot_light(B, ["093"], (16.0, 60.5, 3.4), 70, (140, 160, 220), 1.5, name="k093")
    shot_light(B, ["094"], (-12.0, 61.0, 3.0), 24, (140, 160, 220), 0.8, name="k094")
    shot_light(B, ["092"], (0.3, 62.6, 2.2), 15, (140, 160, 220), 0.8, name="k092f")       # QC: face fills
    shot_light(B, ["093"], (2.2, 60.2, 2.2), 10, (140, 160, 220), 0.6, name="k093f")
    shot_light(B, ["095"], (-9.0, 61.6, 3.4), 10, (140, 160, 220), 0.8, name="k095")
    shot_light(B, ["096"], (-15.8, 60.4, 2.6), 6, (130, 150, 215), 0.8, name="k096")
    B.bake()
    for f in range(1, B.n + 1):                         # chase eyes: 11.5 m behind Rocky, same pace (never close)
        eo.location = (rp.P(f).x + 11.5, 60.6, 1.95 + 0.04 * math.sin(f * 0.9)); eo.keyframe_insert("location", frame=f)
    # 092 (QC): 1.3 s establishing wide of the junction, then a front tracking medium on Rocky's face
    B.cam.dolly("092", (-0.6, 50.4, 2.6), (-0.55, 50.9, 2.55), (0.4, 61.5, 1.3), (0.4, 61.5, 1.3), 18, 19, t0=0.0, t1=1.3)
    B.cam.follow("092", rp, offset=(0.45, 2.6, 1.6), look_off=(0, 0, 1.5), lens=28, local=False, lag=0.2, t0=1.35)
    # 093 (QC): POV of the eyes 1.5 s, then Rocky's face as he stares down the right tunnel
    B.cam.move("093", (3.6, 60.5, 1.65), (4.6, 60.5, 1.65), (40, 60.5, 1.9), (40, 60.5, 1.9), 30, 35, t0=0.0, t1=1.5)
    B.cam.move("093", (2.7, 60.6, 1.65), (2.6, 60.55, 1.65), (0.3, 59.2, 1.55), (0.3, 59.2, 1.55), 30, 32, t0=1.55)
    B.cam.handheld("093", 0.005, 0.3, seed=33)
    # 094 (QC): track in front of him as he flees into the left tunnel (no tiny wide)
    B.cam.follow("094", rp, offset=(-3.0, 0.3, 1.65), look_off=(0, 0, 1.5), lens=26, local=False, lag=0.15)
    B._extra_cuts = (B.f("092", 1.35) - 1, f93b - 1)
    B.cam.follow("095", rp, offset=(-0.7, -3.4, 1.75), look_off=(0, 0, 1.5), lens=24, lag=0.2)
    B.cam.handheld("095", 0.012, 0.7, seed=34)
    B.cam.dolly("096", (-16.6, 60.7, 1.65), (-16.4, 60.5, 1.6), (-14.2, 58.7, 1.45), (-14.2, 58.7, 1.4), 30, 34)


@block("097", name="B1_dark")
def B1_dark(B):
    """097 (QC: was 2.5 s of pure black): 1.5 s - Rocky hidden behind the support in near darkness, lamp off, holding his
    breath while the steps come closer - then the frame drops to black for the last 24 frames (steps stop)."""
    I = _base(B, (-12, 60, 2.5), (20, 10, 6), 0.010)
    a, b = B.range("097")
    hide = (-14.22, 58.62)
    ro, rp, lamp, tp = _rocky(B, hide, -90)
    lamp_keys(lamp, [(1, 0.0)])
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    rp.crouch([(1, 1), (B.n, 1)], depth=5.5, lean=6)
    rp.expr(a, "eek"); rp.look(a, (-10, 60.5, 1.6), 0.6); rp.look(a + 18, (-12.6, 60.2, 1.6), 0.8)
    rp.accent({"chest.pitch": [(a, -4), (a + 10, -6), (a + 22, -3), (a + 34, -6)],
               "head.pitch": [(a + 14, 0), (a + 20, -4), (a + 30, 0)]})
    rp.blink(a + 26)
    shot_light(B, ["097"], (-15.7, 59.4, 2.2), 9.0, (120, 140, 210), 0.6, name="k097")
    B.bake()
    fb = b - 23                                              # last 24 frames black
    keyval(bpy.context.scene.view_settings, "exposure", [(1, B.exposure), (fb - 5, B.exposure), (fb, -20.0)], "LINEAR")
    B.cam.dolly("097", (-16.5, 59.75, 1.6), (-16.4, 59.7, 1.6), (-14.3, 58.95, 1.5), (-14.3, 58.95, 1.5), 30, 33)
    B.cam.handheld("097", 0.003, 0.2, seed=37)


@block("098-099", name="B1_tap")
def B1_tap(B):
    I = _base(B, (-12, 60, 2.5), (20, 10, 6), 0.010)
    r098, r099 = B.range("098"), B.range("099")
    hide = (-14.22, 58.62)
    ro, rp, lamp, tp = _rocky(B, hide, -90)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    rp.crouch([(1, 1), (B.n, 1)], depth=5.5, lean=6)
    a, b = r098
    rp.expr(a, "scared"); rp.look(a, (-16, 58.4, 1.5))
    # a small stone pushed gently toward his boot (from the corridor side)
    stn = boxes("push_stone", [((0, 0, 0.06), (0.12, 0.12, 0.12), FLAT("stone_c", (110, 110, 114), 0.9))])
    keyval(stn, "location", [(1, -14.55), (a + 2, -14.55), (a + 12, -14.42)], "BEZIER", index=0)
    keyval(stn, "location", [(1, 59.9), (a + 2, 59.9), (a + 12, 59.35)], "BEZIER", index=1)
    rp.look(a + 12, (-14.4, 59.3, 0.0)); rp.expr(a + 14, "oh")
    # a hand (Herobrine's: skin + teal sleeve) reaches in and taps the lamp twice
    sk = FLAT("hb_hand_skin", (150, 116, 96), 0.85); sl = FLAT("hb_hand_sleeve", (12, 100, 106), 0.85)
    hand = boxes("hb_hand", [((0, 0.12, 0), (0.13, 0.26, 0.13), sk), ((0, 0.45, 0), (0.14, 0.42, 0.14), sl)])
    t1, t2 = a + 22, a + 32
    lamp_keys(lamp, [(1, 0.0), (r099[0] + 2, 0.0), (r099[0] + 3, 0.4), (r099[0] + 4, 0.0), (r099[0] + 6, 1.2), (r099[0] + 10, 1.0)])
    rp.take(t1 + 1, 0.4); rp.expr(t1 + 2, "shock"); rp.look(t1 + 4, (-14.6, 59.8, 1.9))
    # 099: he switches it on and turns his head toward the corridor: nothing there
    a2, b2 = r099
    lamp_tap(rp, a2 + 2, "L", hold=1)
    rp.look(a2, (-13.6, 62.6, 1.4)); rp.expr(a2 + 4, "eek")
    shot_light(B, ["098"], (-15.7, 59.4, 2.2), 9.0, (120, 140, 210), 0.6, name="k098")
    B.bake()
    hand.rotation_mode = "XYZ"
    arm = ro.arm; pb = arm.pose.bones["head"]; bl = arm.data.bones["head"]; px = ro.px
    def lamp_actual(f):
        bpy.context.scene.frame_set(f)
        return arm.matrix_world @ pb.matrix @ bl.matrix_local.inverted() @ V((0, -5.6 * px, 32.0 * px))
    for f in range(1, B.n + 1):
        L = lamp_actual(f)
        if f < a + 14 or f > a + 44: off = V((-0.1, 0.9, -0.15))
        else:
            u_in = smooth((f - a - 14) / 7.0); u_out = smooth((f - a - 38) / 6.0)
            tap = 0.06 * (math.exp(-((f - t1) ** 2) / 3.0) + math.exp(-((f - t2) ** 2) / 3.0))
            off = V((-0.1, 0.9, -0.15)).lerp(V((-0.15 + tap, 0.06, 0.0)), u_in * (1 - u_out))
        hand.location = L + off; hand.rotation_euler = (R(-8), 0, R(-15))
        hand.keyframe_insert("location", frame=f); hand.keyframe_insert("rotation_euler", frame=f)
    hide_all(B, [hand], a + 12, a + 47)
    B.cam.dolly("098", (-16.5, 59.7, 1.6), (-16.3, 59.6, 1.6), (-14.3, 58.95, 1.5), (-14.3, 58.95, 1.5), 30, 34)
    B.cam.static("099", (-15.7, 60.1, 2.0), (-12.2, 59.3, 1.35), 20)
    B.cam.shake("099", 0.12, amp=0.04, dur=0.6)


@block("100", name="B1_mark")
def B1_mark(B):
    I = _base(B, (-22, 60, 2.5), (14, 10, 6), 0.010)
    a, b = B.range("100")
    ro, rp, lamp, tp = _rocky(B, (-18.2, 60.5), -90)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    lamp_keys(lamp, [(1, 0.35)])
    rp.walk(a + 2, a + 34, (-21.55, 59.75), ts=11); rp.turn(a + 34, a + 44, 0)
    rp.look(a + 20, (-22.0, 58.0, 1.7)); rp.expr(a + 30, "worried"); rp.expr(a + 46, "oh")
    rp.accent({"head.roll": [(a + 50, 0), (a + 56, 9), (b, 7)]})
    shot_light(B, ["100"], (-23.4, 61.0, 2.4), 12, (140, 160, 220), 0.8, name="k100")
    B.bake()
    B.cam.dolly("100", (-24.6, 59.5, 1.7), (-24.2, 59.4, 1.7), (-20.5, 60.2, 1.5), (-21.8, 59.2, 1.55), 24, 28)


@block("101", name="B1_flooded")
def B1_flooded(B):
    I = _base(B, (-34, 60, 2.0), (16, 10, 6), 0.010)
    a, b = B.range("101")
    ro, rp, lamp, tp = _rocky(B, (-30.4, 60.6), -90)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    lamp_keys(lamp, [(1, 1.0)])
    rp.walk(a + 2, a + 30, (-34.0, 60.6), ts=12)
    rp.walk(a + 46, b, (-36.6, 60.6), ts=12)
    mono = I["props"]["monocle"]
    keyval(mono, "location", [(1, -35.4), (a + 20, -35.0), (a + 34, -34.35)], "BEZIER", index=0)
    keyval(mono, "location", [(1, 61.4), (a + 20, 61.25), (a + 34, 60.9), (a + 46, 60.95), (a + 60, 61.85)], "BEZIER", index=1)
    keyval(mono, "location", [(a + 46, -34.35), (a + 60, -34.9)], "BEZIER", index=0)
    rp.take(a + 32, 1.0); rp.expr(a + 32, "eek"); rp.look(a + 34, (-34.3, 60.9, -0.1))
    rp.expr(a + 44, "phew"); rp.exhale(a + 42, 1.1)
    rp.look(a + 56, None); rp.expr(a + 60, "worried")
    shot_light(B, ["101"], (-37.6, 62.0, 2.2), 10, (140, 160, 220), 0.8, name="k101")
    B.bake()
    def depth(f):                                     # wade: the dip floor is 1 m lower (x -40..-31), knee/waist deep
        x = rp.P(f).x
        return -0.9 * smooth((-31.2 - x) / 0.6) * smooth((x + 40.2) / 0.6)
    zoff(ro, depth, B.n)
    B.cam.dolly("101", (-38.7, 62.25, 1.45), (-38.6, 62.0, 1.35), (-33.0, 60.6, 0.9), (-35.0, 60.6, 0.6), 26, 30)


@block("102-104", name="B1_lanterns")
def B1_lanterns(B):
    I = _base(B, (-56, 60.5, 2.5), (34, 10, 6), 0.013)
    r102, r103, r104 = B.range("102"), B.range("103"), B.range("104")
    ro, rp, lamp, tp = _rocky(B, (-42.6, 60.4), -90)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    wl = sorted(I["props"]["wall_lanterns"], key=lambda d: -d["obj"].location.x)
    a, b = r102
    on = {}
    for k, lp in enumerate(wl):
        f_on = a + 8 + k * 7; on[k] = f_on
    a3, b3 = r104
    for k, lp in enumerate(wl):
        f_off = a3 + 10 + k * 6
        emis_key(lp["mat"], [(1, 0.0), (on[k] - 1, 0.0), (on[k], 10.0), (on[k] + 3, 7.0), (f_off - 1, 7.0), (f_off, 0.6), (f_off + 3, 0.0)], "LINEAR")
        light_key(lp["light"], [(1, 0.0), (on[k] - 1, 0.0), (on[k], 36.0), (on[k] + 3, 28.0), (f_off - 1, 28.0), (f_off, 3.0), (f_off + 3, 0.0)], "LINEAR")
    rp.expr(a, "worried"); rp.look(a + 6, (-60, 60.5, 2.6))
    rp.expr(a + 30, "sleepy"); rp.walk(a + 34, a + 66, (-44.2, 60.4), ts=14)
    rp.accent({"head.yaw": [(a + 70, 0), (a + 74, 16), (a + 78, -16), (a + 82, 14), (a + 86, -8), (a + 90, 0)]})
    rp.expr(a + 72, "worried")
    a2, b2 = r103
    rp.expr(a2 + 6, "angry"); rp.blink(a2 + 8); rp.blink(a2 + 12)
    rp.accent({"chest.pitch": [(a2 + 6, 0), (a2 + 12, 6), (a2 + 30, 6), (a2 + 40, -4), (a2 + 52, 0)]})
    lamp_tap(rp, a2 + 40, "L", hold=2); rp.expr(a2 + 44, "focus"); rp.take(a2 + 44, 0.5)
    rp.look(a3, (-58, 60.5, 2.8)); rp.look(a3 + 30, (-66, 60.5, 3.0))
    rp.expr(a3 + 40, "focus"); rp.expr(b3 - 10, "smile")
    LK = [(1, 1.0)] + flicker(a + 40, a + 60, 13, base=0.7) + [(a + 60, 0.6), (a2 + 40, 0.6), (a2 + 41, 1.9), (a2 + 48, 1.6)]
    lamp_keys(lamp, LK)
    # QC: the lens glow blew out the 103 close-up / 104 front shot -> lens emission scaled down there (beam unchanged)
    def _lev(f):
        v = LK[0][1]
        for ff, vv in LK:
            if ff <= f: v = vv
        return v
    sc_ = lambda f: 0.3 if a2 <= f else 1.0
    fr_ = sorted(set([f for f, _ in LK] + [a2, b2 + 1]))
    emis_key(lamp["mat"], [(f, 10.0 * _lev(f) * sc_(f)) for f in fr_], "CONSTANT")
    shot_light(B, ["102", "104"], (-41.0, 62.0, 3.0), 8, (140, 160, 220), 0.8, name="k102")
    shot_light(B, ["103", "104"], (-46.0, 61.4, 2.4), 6, (140, 160, 220), 0.6, name="k103")
    B.bake()
    B.cam.dolly("102", (-39.6, 61.7, 2.05), (-40.0, 61.6, 2.05), (-70, 60.8, 2.0), (-70, 60.6, 1.9), 24, 26)
    B.cam.push("103", (-46.5, 60.15, 2.0), (-44.2, 60.4, 1.95), 0.25, 28, 32)            # QC: helmet inside frame
    B.cam.handheld("103", 0.005, 0.3, seed=35)
    # 104 (QC): closer over-the-shoulder as the lanterns die (1.3 s), then his lit face from the front-side
    B.cam.dolly("104", (-42.3, 61.05, 2.0), (-42.5, 61.0, 2.0), (-70, 60.6, 1.9), (-70, 60.6, 2.0), 26, 26, t0=0.0, t1=1.3)
    B.cam.move("104", (-46.2, 61.7, 1.85), (-46.0, 61.65, 1.85), (-44.2, 60.4, 1.75), (-44.2, 60.4, 1.75), 30, 33, t0=1.35)
    B._extra_cuts = (B.f("104", 1.35) - 1,)


def _cart(name, loc, yaw, s=1.6):
    c = S35.minecart(name, (0, 0, 0), 0.0)
    c.data.transform(Matrix.Scale(s, 4))
    c.location = loc; c.rotation_euler = (0, 0, R(yaw))
    return c


@block("105", name="B1_cart_jump")
def B1_cart_jump(B):
    I = _base(B, (-68, 60.5, 2.5), (16, 10, 6), 0.013)
    I["props"]["cart_slope"].hide_render = True
    a, b = B.range("105")
    cart = _cart("ride_cart", (-73.5, 60.5, 0.0), 90, s=1.3)
    ro, rp, lamp, tp = _rocky(B, (-65.6, 60.4), -90)
    _hold_torch_pose(rp, [(1, 1), (a + 30, 1), (a + 38, 0.3)])
    lamp_keys(lamp, [(1, 1.3)])
    rp.walk(a + 2, a + 26, (-69.6, 60.45), ts=10); rp.expr(a, "focus")
    rum = a + 22
    rp.take(rum + 2, 1.0); rp.expr(rum + 2, "eek"); rp.look(rum + 3, (-66, 60.5, 3.5))
    rp.walk(rum + 8, rum + 22, (-71.75, 60.5), run=True, ts=5)
    rp.jump(rum + 22, b + 4, (-73.55, 60.5), h=0.75, ant=4, rec=6)
    rp.look(rum + 20, None)
    # gravel falls from the ceiling behind him
    gm = FLAT("gravel_fall", (110, 104, 98), 0.9); r = random.Random(5)
    for k in range(22):
        o = boxes("gravel%d" % k, [((0, 0, 0), (0.18, 0.18, 0.18), gm)])
        x, y, f0 = r.uniform(-67.6, -64.8), r.uniform(59.2, 62.0), rum + r.randint(-2, 20)
        for f in range(1, B.n + 1):
            t = max(0.0, (f - f0) / FPS); z = max(0.09, 4.85 - 4.9 * t * t)
            o.location = (x, y, z); o.rotation_euler = (t * 3, t * 2, 0); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        B.visible([o], max(1, f0))
    shot_light(B, ["105"], (-71.0, 61.8, 3.0), 24, (140, 160, 220), 0.8, name="k105")
    B.bake()
    l0, l1 = rum + 27, b - 2
    zoff(ro, lambda f: 0.30 * smooth((f - l0) / max(1, l1 - l0)), B.n)
    B.cam.dolly("105", (-75.6, 59.35, 1.8), (-75.6, 59.4, 2.25), (-68.0, 60.5, 1.4), (-72.6, 60.5, 2.05), 26, 18)
    B.cam.shake("105", (rum - a) / FPS, amp=0.04, dur=1.2)


@block("106-107", name="B1_ride")
def B1_ride(B):
    I = _base(B, (-85, 60.5, -2), (26, 10, 14), 0.012)
    for k in ("cart_slope", "cart_end"): I["props"][k].hide_render = True
    r106, r107 = B.range("106"), B.range("107")
    cart = _cart("ride_cart", (-73.5, 60.5, 0.0), 90, s=1.3)
    # cart path: down the slope (z offset above the stepped floor), decelerating hard at the broken track end
    x0, x1, xs = -74.0, -92.5, -94.4
    pts = [(q[0], q[2]) for q in I["paths"]["cart_ride"]]
    def cz(x):
        if x >= pts[0][0]: return pts[0][1]
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            if xb <= x <= xa: return lerp(za, zb, (xa - x) / (xa - xb))
        return pts[-1][1]
    def tilt(x):
        return math.degrees(math.atan2(cz(x + 0.8) - cz(x - 0.8), 1.6))
    def cart_x(f):
        if f <= r106[1]:
            u = (f - r106[0]) / (r106[1] - r106[0] + 1); return x0 + (x1 - x0) * (u * u * 0.35 + u * 0.65)
        u = min(1.0, (f - r107[0]) / 16.0); return x1 + (xs - x1) * (1 - (1 - u) ** 2)
    for f in range(1, B.n + 1):
        x = cart_x(f); z = cz(x)
        x2 = cart_x(f + 1) if f < r106[1] else x
        cart.location = (x, 60.5, z); cart.rotation_euler = (0, R(-0.25 * tilt(x)), R(90))
        cart.keyframe_insert("location", frame=f); cart.keyframe_insert("rotation_euler", frame=f)
    stop = r107[0] + 16
    # ---- rider (106): crouched, gripping the front rim; parented to the cart
    rider = link(bpy.data.objects.new("rider", None)); rider.rotation_euler = (0, 0, R(90))
    for f in range(1, B.n + 1):
        x = cart_x(f); rider.location = (x, 60.5, cz(x) + 0.30); rider.keyframe_insert("location", frame=f)
    ro, rp, lamp, tp = _rocky(B, (0.0, 0.0), -90)
    ro.arm.parent = rider
    rp.crouch([(1, 1), (B.n, 1)], depth=3.0, lean=10)
    rp.pose_layer([(1, 1), (B.n, 1)], lambda f: {"armL.fwd": 62, "armR.fwd": 62, "armL.elbow": 38, "armR.elbow": 38, "armL.abd": 8, "armR.abd": 8})
    rp.expr(1, "eek"); rp.look(r106[0] + 30, (-2.0, 2.5, 1.8)); rp.look(r106[0] + 60, (-6.0, 0.0, 1.0)); rp.look(r106[0] + 80, (-2.0, 2.5, 1.8))
    rp.accent({"head.roll": [(1, 0), (30, 4), (60, -4), (90, 4), (108, 0)]})
    char_vis(B, ro, 1, r107[0] + 14)
    for o in [tp["obj"]]: hide_all(B, [o], 1, r107[0] + 14)
    lamp_keys(lamp, [(1, 0.5), (r106[0] + 22, 0.5), (r106[0] + 30, 1.0)] + flicker(r106[0] + 40, r106[0] + 56, 17, base=1.0))
    # ---- tumbler (107): free instance, flung out of the stopped cart onto the sand pile
    t2, tq = B.cast("rocky", (xs - 0.05, 60.5), -90, name="rocky_t")
    lamp2 = helmet_lamp(t2, "rocky_t_lamp", energy=200.0); cc2 = chest_compass(t2, "rocky_t_compass")
    tp2 = torch_prop("dead_torch_t", lit=False); bparent(tp2["obj"], t2, "hand.R", (0, 0, -0.01))
    char_vis(B, t2, r107[0] + 14)
    tq.crouch([(1, 1), (r107[0] + 18, 1), (r107[0] + 24, 0.2), (r107[0] + 40, 0.5), (B.n, 0.3)], depth=4.0, lean=18)
    land = r107[0] + 34
    tq.jump(r107[0] + 15, land + 8, (-96.5, 59.65), h=0.55, ant=2, rec=8)
    tq.stumble(land + 2, land + 26)
    tq.expr(r107[0] + 14, "eek"); tq.expr(land + 28, "worried"); tq.look(land + 30, (-100.5, 61.0, -6.0)); tq.exhale(land + 30, 1.0)
    lamp_keys(lamp2, [(1, 1.0)])
    def tz(f):
        if f < r107[0] + 19: return -8.0 + 0.30
        if f >= land: return -7.0
        return lerp(-7.70, -7.0, smooth((f - r107[0] - 19) / (land - r107[0] - 19)))
    # ---- white eyes running alongside in the dark (106 only)
    ey = eyes("ride_eyes", (0, 61.3, 0), 0, 1.5, 30)
    emis_key(ey["mat"], [(1, 0.0), (r106[0] + 18, 0.0), (r106[0] + 19, 30.0), (r106[1] - 6, 30.0), (r106[1] - 5, 0.0)], "CONSTANT")
    eo = ey["obj"]
    for f in range(1, B.n + 1):
        xc = cart_x(f); x = xc + 4.0; eo.location = (x, 61.3, cz(xc) + 1.55 + 0.08 * math.sin(f * 1.1)); eo.rotation_euler = (0, 0, R(-150))
        eo.keyframe_insert("location", frame=f)
    # ---- sparks from the wheels
    sm = emis_mat("spark", (255, 200, 120), 30.0); r = random.Random(9)
    for k in range(40):
        o = boxes("spark%d" % k, [((0, 0, 0), (0.025, 0.025, 0.025), sm)]); o.visible_shadow = False
        f0 = r.randint(r106[0] + 4, r107[0] + 14); life = r.randint(4, 8); side = r.choice((-1, 1))
        vx, vy, vz = r.uniform(1.0, 3.0), side * r.uniform(0.3, 1.2), r.uniform(0.6, 2.0)
        x = cart_x(f0)
        for f in range(f0, f0 + life + 1):
            t = (f - f0) / FPS; o.location = (x + 0.5 + vx * t, 60.5 + side * 0.6 + vy * t, cz(x) + 0.12 + vz * t - 4.9 * t * t)
            o.keyframe_insert("location", frame=f)
        B.visible([o], f0, f0 + life)
    shot_light(B, ["106"], (-84.0, 62.5, -1.0), 8, (140, 160, 220), 1.0, name="k106")
    shot_light(B, ["107"], (-95.0, 62.4, -5.2), 20, (140, 160, 220), 0.8, name="k107")
    B.bake()
    zoff(t2, tz, B.n)
    B.notes.append("IK err rider %s" % rp.ik_err[:3])
    # camera: side-front tracking the cart down the slope, then a MS of the stop
    def cam_at(f):
        x = cart_x(f); return V((x - 2.7, 61.5, cz(x) + 1.95)), V((x + 0.3, 60.4, cz(x) + 1.45))
    B.cam._set("106", lambda f, u: cam_at(f) + (26, 0.0))
    B.cam.handheld("106", 0.02, 0.9, seed=36)
    B.cam.dolly("107", (-98.8, 59.4, -4.45), (-98.85, 59.4, -4.45), (-94.6, 60.4, -6.4), (-96.2, 59.8, -5.75), 18, 18)
    B.cam.shake("107", 16 / FPS, amp=0.05, dur=0.6)


@block("108", name="B1_glow")
def B1_glow(B):
    I = _base(B, (-96, 60.5, -6), (12, 10, 6), 0.016)
    for k in ("cart_slope", "cart_end"): I["props"][k].hide_render = True
    a, b = B.range("108")
    cart = _cart("ride_cart", (-94.4, 60.5, -8.0), 90, s=1.3)
    ro, rp, lamp, tp = _rocky(B, (-96.55, 60.2), -90)
    _hold_torch_pose(rp, [(1, 1), (B.n, 1)])
    rp.expr(a, "worried"); rp.look(a, (-100.5, 60.5, -6.3))
    rp.walk(a + 6, b, (-98.7, 59.6), ts=13)
    lamp_tap(rp, a + 30, "L", hold=1); rp.expr(a + 36, "scared")
    rp.look(a + 54, (-92.0, 61.0, -6.8), 0.5); rp.look(a + 66, (-100.5, 60.5, -6.3))
    lamp_keys(lamp, [(1, 1.0), (a + 30, 1.0), (a + 31, 0.35)])
    try: light_key(I["lights"]["cav_glow"], [(1, 300.0), (b, 380.0)])
    except Exception: pass
    shot_light(B, ["108"], (-93.4, 59.0, -5.6), 6, (140, 160, 220), 0.8, name="k108")
    B.bake()
    zoff(ro, lambda f: -7.0, B.n)
    B.cam.dolly("108", (-93.0, 61.9, -5.6), (-93.8, 61.8, -5.6), (-97.0, 60.0, -5.9), (-99.5, 59.8, -5.8), 26, 28)
