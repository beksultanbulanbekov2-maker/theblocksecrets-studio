"""ACT H - HOOK (timeline shots 001-004, global frames 0-191): the river took Puff. Camera segments inside the block:
001  g0-35    high establishing of the flood + lip, pushing down to over Ender's shoulder: Puff on the log pinned between the
              lip rocks, the fall on the right; the flood slams the log into the rocks at g19.
001b g36-56   low 3/4-front close-up of Puff on the log at the lip (clings, ears back, scared, whimper; the current slaps the log).
002  g57-68   front 3/4 on Ender: one step to the very edge, crouches, starts to reach.
002b g69-87   ECU his hand over the rushing water: a spray drop hits the fingers at g74 -> sizzle + steam, the hand jerks back,
              trembles, reaches forward again.
002c g88-107  Ender's face: determined ('brave' face: hero resolve, not angry).
003  g108-143  ECU eyes, fast push, rain; eye glow flares at g122.
004  g144-191 black card; caption "3 DAYS EARLIER" (drawn by assemble / the kit).
"""
import math
from common import block, black, fade

H = {}                    # debug info for tests


@block("001-003", name="H_storm")
def H_storm(B):
    import bpy
    from mathutils import Vector as V, Matrix
    from core import R, FPS
    import lib36 as L
    FX = B.fx
    I = B.set("waterfall", weather="storm", cloud_z=44)      # storm deck lifted (z 38): it no longer fills the low 002 frame
    n = B.n
    _thin_deck(I["daylight"], keep=0.3)                       # lighter storm deck: fewer heavy slabs over the low 002 frames
    a1, b1 = B.range("001"); a2, b2 = B.range("002"); a3, b3 = B.range("003")

    # ---------------------------------------------------------------- the log: bobbing, pressed against the lip rocks
    lg = I["props"]["float_log"]; LX, LY, LZ, LYAW = -1.50, 4.35, 0.13, -4.0     # pinned between lip rocks (-1,3) and (-1,5); the gap (-1,4) pours over the lip behind Puff
    F_BUMP = a1 + 19                                           # 0.8 s: the flood slams it into the rocks

    def log_off(f):
        """x push (toward the rocks), z bob, roll (deg about its axis), yaw wobble"""
        t = f / FPS
        if f < F_BUMP - 5: dx = 0.02 * math.sin(t * 3.1)
        elif f < F_BUMP: u = (f - F_BUMP + 5) / 5.0; dx = -0.06 * math.sin(u * math.pi)            # pulled back before the slam
        elif f < F_BUMP + 3: u = (f - F_BUMP) / 3.0; dx = 0.19 * (u * u * (3 - 2 * u))              # SLAM
        else:
            k = f - F_BUMP - 3; dx = 0.13 + 0.06 * math.exp(-k / 5.0) * math.cos(k * 0.9) + 0.015 * math.sin(t * 2.7)
        dz = 0.035 * math.sin(t * 2 * math.pi * 0.85) + 0.015 * math.sin(t * 7.1)
        if F_BUMP <= f < F_BUMP + 10: dz += 0.05 * math.sin((f - F_BUMP) / 10 * math.pi)             # jolt up at the hit
        roll = 2.5 * math.sin(t * 2 * math.pi * 0.65 + 1.0) + (5.0 * math.exp(-(f - F_BUMP) / 6.0) * math.sin((f - F_BUMP) * 0.8) if f >= F_BUMP else 0)
        yw = 2.0 * math.sin(t * 1.3)
        return dx, dz, roll, yw

    def log_M(f):
        dx, dz, roll, yw = log_off(f)
        return (Matrix.Translation((LX + dx, LY, LZ + dz)) @ Matrix.Rotation(R(LYAW + yw), 4, "Z") @ Matrix.Rotation(R(roll), 4, "Y"))
    L.key_follow(lg, list(range(0, n + 2)), log_M)
    TOP = 0.31                                                 # log half thickness (0.62 m log)
    PUFF_LOCAL = V((0.0, -0.42, TOP))                          # on top, ahead of the branch stub (stub at local y +0.47)

    # ---------------------------------------------------------------- camera segments (GLOBAL frames; block starts at 0)
    G = lambda g: g + 1                                        # global -> local
    W0, W1 = 0, 35          # 001  wide storm push-in (slam at 19)
    P0, P1 = 36, 56         # 001b Puff close-up on the log at the lip
    E0g, E1g = 57, 68       # 002  Ender steps to the edge and reaches (front 3/4)
    K0, K1 = 69, 87         # 002b ECU hand over the rushing water; spray drop hits at 74
    F0, F1 = 88, 107        # 002c Ender's face: determined
    F_HIT = G(74); fg = G(122)

    # ---------------------------------------------------------------- cast
    L.register_faces()
    EA = V((-5.0, -2.4)); EB = V((-3.6, -0.95)); E1 = V((-3.4, -0.62))   # E1 = the bank edge (water starts at y -0.35)
    yaw_log = math.degrees(math.atan2((LX - E1.x), -(LY - 0.42 - E1.y)))       # faces Puff
    ender, pe = B.cast("ender", tuple(EA), 135)
    pv = log_M(1) @ PUFF_LOCAL
    puff, pp = B.cast("puff", (pv.x, pv.y), LYAW)
    pp.ride(0, n + 1, lambda f: (tuple(log_M(f) @ PUFF_LOCAL), LYAW + log_off(f)[3]))
    H.update(E1=tuple(E1), yaw_log=yaw_log)

    # Puff: clinging the whole block, scared; whimper pulses; jolt + shock at the slam; ears pinned back in his close-up
    pp.cling(0, n + 2, ease=1)
    pp.whimper(G(2), G(17)); pp.whimper(G(37), G(55)); pp.whimper(G(58), b3 + 2)
    pp.look(1, pe, 0.8)
    pp.look(G(P0) - 4, V((E1.x, E1.y, 1.0)), 0.6)             # 001b: looks across to Ender on the bank (face toward the lens)
    pp.look(G(P1) + 2, pe, 0.8)
    pp.expr(1, "scared"); pp.expr(F_BUMP, "shock"); pp.expr(F_BUMP + 10, "scared")
    pp.accent({"body.dz": [(F_BUMP - 1, 0), (F_BUMP + 1, -1.2), (F_BUMP + 4, 0.5), (F_BUMP + 9, 0)],
               "body.roll": [(F_BUMP - 1, 0), (F_BUMP + 1, -7), (F_BUMP + 5, 4), (F_BUMP + 10, -1.5), (F_BUMP + 14, 0),
                             (G(P0) + 2, 0), (G(P0) + 7, 5), (G(P0) + 13, -5), (G(P0) + 19, 3), (G(P1) + 2, 0)],
               "ear.L.back": [(F_BUMP - 1, 0), (F_BUMP + 1, 20), (F_BUMP + 6, 8), (G(P0) - 2, 8), (G(P0) + 1, 28), (G(P1), 28), (G(P1) + 6, 10)],
               "ear.R.back": [(F_BUMP - 1, 0), (F_BUMP + 1, 20), (F_BUMP + 6, 8), (G(P0) - 2, 8), (G(P0) + 1, 28), (G(P1), 28), (G(P1) + 6, 10)],
               "head.pitch": [(F_BUMP - 1, 0), (F_BUMP + 1, 8), (F_BUMP + 6, -4), (F_BUMP + 12, 0),
                              (G(P0) - 3, 0), (G(P0), -6), (G(P1), -6), (G(P1) + 5, 0)]})
    for f in (G(11), G(47), G(95)): pp.blink(f)

    # Ender 001: hurries toward the bank, stops short, turns to the log; 002: one more step to the very edge
    pe.walk(G(4), G(28), tuple(EB))
    pe.turn(G(28), G(38), yaw_log)
    pe.walk(G(E0g), G(E0g) + 7, tuple(E1))
    puff_head = lambda f: V(pp.head_world(f))
    pe.look(1, puff_head, 0.9)
    pe.expr(1, "fear"); pe.blink(G(33))
    pe.impact(F_BUMP + 1, 0.7)
    pe.pose_layer([(G(27), 0), (G(36), 1), (G(E0g) + 2, 1), (G(E0g) + 7, 0)],
                  lambda f: {"armL.fwd": 8, "armR.fwd": 6, "armL.elbow": 30, "armR.elbow": 26, "armL.abd": 10, "armR.abd": 10})

    # 002: crouch + lean over the water, reach toward Puff; 002b spray drop hits the fingers -> jerk back, tremble, reach again
    fwv = V((math.sin(R(yaw_log)), -math.cos(R(yaw_log)), 0)); rtv = V((math.cos(R(yaw_log)), math.sin(R(yaw_log)), 0))
    pe.crouch([(G(E0g) + 4, 0), (G(E0g) + 12, 0.7), (b2, 0.7), (b3, 0.5)], depth=3.5, lean=16)
    tgt = V((E1.x, E1.y, 0)) + fwv * 1.25 - rtv * 0.3
    tgt.z = 1.18
    def hand_target(f):
        tr = 0.0
        if F_HIT + 4 <= f <= F_HIT + 14: tr = math.sin((f - F_HIT - 4) / 10 * math.pi)
        return tgt + V((0.012 * tr * math.sin(f * 2.9), 0.0, 0.02 * math.sin(f * 0.9) + 0.02 * tr * math.sin(f * 3.7)))
    R0 = G(E0g) + 3
    pe.grab([(R0, 0), (R0 + 8, 0.7), (R0 + 11, 0.66), (F_HIT - 5, 1.0), (F_HIT, 1.0), (F_HIT + 3, 0.5), (F_HIT + 6, 0.56),
             (F_HIT + 10, 0.75), (F_HIT + 14, 1.0), (b2, 1.0), (b2 + 1, 1.0), (b3, 0.9)], "R", hand_target)
    pe.accent({"armR.wrist": [(R0 + 6, 0), (R0 + 9, 14), (R0 + 13, -8), (F_HIT - 4, 0), (F_HIT + 1, 0), (F_HIT + 3, 24), (F_HIT + 8, 10),
                              (F_HIT + 14, 0)]})
    pe.flinch(F_HIT, "R", amt=0.6)
    pe.look(G(E0g) + 2, puff_head, 1.0)
    pe.expr(G(E0g), "fear"); pe.expr(F_HIT, "pain"); pe.expr(F_HIT + 10, "brave")
    pe.blink(G(E0g) + 3); pe.blink(G(F0) + 12)
    pe.look(a3 - 2, puff_head, 1.0)

    B.bake()

    # ---------------------------------------------------------------- VFX
    hand_tip = lambda f: L.bone_world(ender, "hand.R", f, t=1.0)
    hp = V(hand_tip(F_HIT))
    L.raindrop_hit(hand_tip, F_HIT, fall=0.9, frames=4, size=0.09)
    FX.splash(V((hp.x + 0.05, hp.y + 0.1, 0.2)), F_HIT - 3, n=16, speed=1.2, up=2.4, size=(0.03, 0.07), seed=7, ripple=False, name="spray")
    hsz = FX.sizzle(C_bone(ender, "hand.R", 0.9), F_HIT, dur=0.6, rate=55, strength=0.8, seed=4, name="hsz", spread=0.6, steam_scale=0.2)
    if hsz.get("steam") is not None:                           # steam reads in the ECU; hide leftovers after the cut to his face
        objs = list(hsz["steam"].objs)
        for o in objs:
            o.hide_render = False; o.keyframe_insert("hide_render", frame=1)
            o.hide_render = True; o.keyframe_insert("hide_render", frame=G(F0))
            for fc in L.fcurves(o):
                if fc.data_path == "hide_render":
                    for k in fc.keyframe_points: k.interpolation = "CONSTANT"
        H["steam_hidden"] = len(objs)
    # the slam: spray off the rocks at the log end
    FX.splash(V((-1.0, 3.6, 0.35)), F_BUMP + 1, n=30, speed=1.8, up=2.6, size=(0.05, 0.1), seed=12, ripple=False, name="slam")
    # 001b: the current slaps the upstream side of the log
    for i, g in enumerate((38, 45, 52)):
        FX.splash(V((LX - 0.45, 3.75 + 0.25 * i, 0.3)), G(g), n=18, speed=1.4, up=2.0, size=(0.04, 0.08), seed=30 + i, ripple=False, name="lsp%d" % i)
    # 003: eye glow flare at 0.6 s
    import mkskin_ms36 as M36
    for f, s_, l_ in ((1, 4.0, 0.6), (fg - 3, 4.0, 0.6), (fg, 7.5, 3.0), (fg + 6, 6.0, 1.8), (b3, 5.5, 1.4)):
        M36.eye_glow(ender, f, s_, l_)

    # ---------------------------------------------------------------- cameras
    # 001: high establishing (flood, lip, Ender on the bank) pushing down to over Ender's shoulder -> Puff at the lip
    L.cam_move(B, W0, W1, (-12.0, -9.0, 8.5), WIDE_END[0], (-2.5, 3.0, -0.5), WIDE_END[1], 24, WIDE_END[2], ease="out")
    L.cam_jolt(B, 20, amp=0.025, dur=8, rot=0.6)
    # 001b: low 3/4 front on Puff, the lip / mist behind him
    ph = V(pp.head_world(G(46)))
    L.cam_move(B, P0, P1, ph + V(PUFF_CAM[0]), ph + V(PUFF_CAM[0]) * 0.86 + V((0, 0, 0.02)), ph + V((0, 0, -0.15)),
               ph + V((0, 0, -0.13)), PUFF_CAM[1], PUFF_CAM[1] + 3)
    L.cam_noise(B, P0, P1, amp=0.008, rot=0.5, seed=11)
    # 002 / 002c: front 3/4, over the water in front of him (river in the foreground)
    fc = V((E1.x, E1.y, 0)) + fwv * FACE_CAM[0] - rtv * FACE_CAM[1]; fc.z = FACE_CAM[2]
    flook = V((E1.x, E1.y, FACE_CAM[3]))
    L.cam_move(B, E0g, E1g, fc, fc + fwv * -0.15, flook, flook, FACE_CAM[4], FACE_CAM[4])
    L.cam_noise(B, E0g, E1g, amp=0.01, rot=0.5, seed=4)
    fc2 = V((E1.x, E1.y, 0)) + fwv * (FACE_CAM[0] - 0.45) - rtv * (FACE_CAM[1] - 0.2); fc2.z = FACE_CAM[2] + 0.1
    flook2 = V((E1.x, E1.y, FACE_CAM[3] + 0.25))
    L.cam_move(B, F0, F1, fc2, fc2 + (flook2 - fc2).normalized() * 0.3, flook2, flook2, FACE_CAM[4] + 4, FACE_CAM[4] + 6)
    L.cam_noise(B, F0, F1, amp=0.01, rot=0.5, seed=8)
    # 002b: ECU hand over the water (camera on the downstream side, looking upstream)
    bpy.context.scene.frame_set(F_HIT)
    hm = V(L.bone_world(ender, "hand.R", F_HIT, t=0.9))
    kc = hm - rtv * HAND_CAM[0] + V((0, 0, HAND_CAM[1]))
    klook = hm + V((0, 0, -HAND_CAM[2]))
    L.cam_move(B, K0, K1, kc, hm + (kc - hm) * 0.85, klook, klook, HAND_CAM[3], HAND_CAM[3] + 3)
    L.cam_noise(B, K0, K1, amp=0.005, rot=0.4, seed=9)
    L.cam_jolt(B, 74, amp=0.012, dur=7, rot=0.6)
    H.update(hand=tuple(hm), cam_hand=tuple(kc), cam_face=tuple(fc), puff_head=tuple(ph))
    # 003: ECU eyes, fast push, from the downstream side in front of him
    bpy.context.scene.frame_set(a3 + 12)
    hmx = L.bone_matrix(ender, "head", a3 + 12)
    head_c = hmx @ V((0, ender.arm.data.bones["head"].length * 0.5, 0))
    face_dir = (hmx.to_3x3() @ V((0, 0, 1)))
    fd = V((face_dir.x, face_dir.y, 0)).normalized()
    side = Matrix.Rotation(R(28), 3, "Z") @ fd
    up = (hmx.to_3x3() @ V((0, 1, 0))).normalized()
    eye = head_c + face_dir.normalized() * 0.2 - up * 0.02
    H.update(head_c=tuple(head_c), face_dir=tuple(face_dir))
    B.cam.move("003", eye + side * 1.7 + V((0, 0, -0.1)), eye + side * 1.0, eye, eye, 35, 38, ease="snap")
    B.cam.handheld("003", amp=0.004, rot=0.3, seed=6)
    L.extra_cuts(B, [W1, P1, E1g, K1])
    # ---------------------------------------------------------------- weather
    B.weather("001", preset="storm", rain=1.0, wind=0.65, lightning=[1.25])
    B.weather("002", preset="storm", rain=1.0, wind=0.55)
    B.weather("003", preset="storm", rain=1.0, wind=0.5, lightning=[0.6])
    I["daylight"].lightning([], energy=2.5)
    B.notes.append("hook: F_BUMP g%d F_HIT g%d glow g%d | segs W %d-%d P %d-%d E %d-%d K %d-%d F %d-%d"
                   % (F_BUMP - 1, F_HIT - 1, fg - 1, W0, W1, P0, P1, E0g, E1g, K0, K1, F0, F1))


def _thin_deck(D, keep=0.45, seed=5):
    """delete part of the storm deck's boxes (8 verts each)"""
    import bmesh, random
    if D is None or D.deck is None: return
    me = D.deck.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    r = random.Random(seed); nb = len(bm.verts) // 8
    kill = [v for b in range(nb) if r.random() > keep for v in bm.verts[b * 8:(b + 1) * 8]]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(me); bm.free()
WIDE_END = ((-8.2, -4.0, 4.8), (-2.2, 3.0, 1.3), 30)   # over Ender's shoulder: Puff on the log at the lip, the fall right
PUFF_CAM = ((-1.6, -1.35, 0.55), 30)
FACE_CAM = (3.0, 1.7, 1.2, 1.85, 26)        # along-facing, side (downstream), cam z, look z, lens
HAND_CAM = (1.45, 0.1, 0.05, 35)            # side dist, up, look below, lens


def C_bone(ch, bone, t, off=(0, 0, 0)):
    import common as C
    return C.bone_spot(ch, bone, t=t, off=off)


black("004")
