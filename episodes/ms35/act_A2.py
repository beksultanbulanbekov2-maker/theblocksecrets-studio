"""MS35 act A2 - THE DARK FOREST (shots 032-048). Steve (torch) + Rocky (white helmet lamp) follow the scratched marks,
Kai's prints and burned rings; something watches them; fireflies; the rivals' pit; the log bridge; knocking -> a hut shutter."""
import math, random
import common as C
from common import block, black, caption, fade
from act_A_lib import *

TX = lambda y: 2.5 * math.sin(y * 0.06) + 0.5                  # dark_forest trail centre x(y)
TORCH_POSE = lambda f: {"armR.fwd": 38, "armR.elbow": 62, "armR.abd": 10}
TORCH_HIGH = lambda f: {"armR.fwd": 82, "armR.elbow": 38, "armR.abd": 12}
TORCH_LOW = lambda f: {"armR.fwd": 26, "armR.elbow": 30, "armR.abd": 14}


def forest_base(B, rain=0.30, fog=0.016, grade="night"):
    I = B.set("dark_forest")
    if C.bpy is None: return I
    B.sets.make_wet(I)
    wx_init(B, (0, 55, 8), (120, 210, 16), (140, 150, 180))   # fog box reaches y=-50: its lit end face showed as a white slab behind 032
    for s in B.shots: B.weather(s, rain=rain, fog=fog, wind=0.35)
    B.grade(grade)
    return I


def forest_pair(B, s_pos, s_yaw, r_pos, r_yaw, lamp_on=True):
    """Steve with a burning torch (right hand) + compass; Rocky with his WHITE helmet lamp."""
    st, sp = B.cast("steve", s_pos, s_yaw); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", r_pos, r_yaw)
    tor, tl, tfl = torch("steve_torch", 20.0)
    follow_hand(tor, st, "R", (0, 0, 0.02))
    lamp, lens, L = helmet_lamp(B, ro, [(1, 1 if lamp_on else 0)])
    return dict(st=st, sp=sp, ro=ro, rp=rp, tor=tor, tl=tl, lamp=lamp, L=L)


def torch_layer(sp, keys_fns):
    """keys_fns: list of (f0, f1, pose_fn) ; arm pose of the torch arm, crossfaded 6 frames"""
    for (f0, f1, fn) in keys_fns:
        sp.pose_layer([(f0, 0), (f0 + 6, 1), (f1 - 6, 1), (f1, 0)] if f0 > 1 else [(1, 1), (f1 - 6, 1), (f1, 0)], fn)


# =================================================================== 032-036  the walk, the branch, the marks
@block("032-036", name="A2_marks")
def A2_marks(B):
    I = forest_base(B, rain=0.22)
    if C.bpy is None: return
    s32, s33, s34, s35, s36 = (B.range(s) for s in ("032", "033", "034", "035", "036"))
    B.weather("032", rain=0.14); B.weather("033", rain=0.2)
    # 032 looks back south: the forest set ends at y~-9 and the bright sky/fog showed through as a white slab -> dense dark treeline
    lm = FLAT("a2_edge_leaves", (18, 30, 22), 0.95); tm = FLAT("a2_edge_trunk", (34, 26, 20), 0.9); rr = random.Random(32); parts = []
    for k in range(14):
        x = -14 + 2.1 * k + rr.uniform(-0.4, 0.4); h = rr.uniform(5.5, 8.5); y = -10.5 - rr.uniform(0, 2.0)
        parts += [((x, y, h / 2), (2.6, 2.2, h), lm), ((x + rr.uniform(-0.5, 0.5), y + 1.25, 1.3), (0.5, 0.5, 2.6), tm)]
    boxes("a2_edge_treeline", parts)
    P = forest_pair(B, (TX(1.6) + 0.45, 1.6), 180, (TX(0.8) - 0.45, 0.8), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    # ---- 032 tracking side: close together, tense, Rocky glancing about
    a0, a1 = s32
    walk_to(sp, a0 + 1, (TX(7.2) + 0.45, 7.2), 1.25); walk_to(rp, a0 + 1, (TX(6.3) - 0.45, 6.3), 1.2)
    sp.expr(a0, "worried"); rp.expr(a0, "scared"); sp.look(a0, (TX(20), 20, 1.6), 0.8)
    look_around(rp, a0 + 6, a1, [(-6, 8, 2.0), (TX(14), 14, 1.8), (8, 6, 2.2)], 0.9)
    sp.look(a0 + 50, rp, 0.6); sp.blink(a0 + 30); rp.blink(a0 + 44)
    # ---- 033 CU Rocky: a long branch scrapes across his helmet, he spins round, beam swinging
    b0, b1 = s33
    BR = V((TX(8.2) + 1.9, 8.2, 2.42))                                     # pivot on the east trunk side, reaching west
    f_scr = b0 + 18
    walk_to(sp, b0, (TX(10.2) + 0.45, 10.2), 1.25)
    rp.turn(b0, b0 + 6, 180); rp.walk(b0, f_scr + 2, (TX(8.3) - 0.45, 8.3), ts=10)     # faces where he walks (north, to the camera)
    rp.look(b0, (TX(11.0) - 0.6, 11.5, 1.7), 0.9)                                    # eyes ahead (toward the camera) until the branch touches him
    rp.expr(f_scr, "eek"); rp.take(f_scr + 1, 1.6); rp.brow(f_scr + 2, 1.0)
    rp.turn(f_scr + 3, f_scr + 11, 160)                                   # spins toward the branch (3/4 to the camera)
    rp.look(f_scr + 4, BR + V((-0.8, 0.0, 0.0)), 0.6)
    look_around(rp, f_scr + 14, b1, [(TX(8) + 3, 9.5, 2.3), (TX(8) - 2.0, 9.0, 2.2)], 1.0)
    scared_pose(rp, [(f_scr + 6, 0), (f_scr + 12, 1), (b1, 1), (s34[0] + 10, 0)])
    sp.turn(f_scr + 8, f_scr + 18, 20); sp.look(f_scr + 9, rp, 1.0); sp.expr(f_scr + 10, "worried")
    # ---- 034 MS the trunk in torchlight: two eyes + a crossed-out LANTERN
    c0, c1 = s34
    MK1 = V(I["marks"]["mark_decal_1"])                                    # (5.0, 13.0, 1.55) faces -x
    tele(sp, c0, (MK1.x - 0.56, MK1.y + 0.36), 60); tele(rp, c0, (MK1.x - 1.85, MK1.y + 1.35), 70)
    sp.look(c0, MK1, 1.0); sp.expr(c0, "focus"); sp.brow(c0 + 10, 0.6)
    rp.look(c0 + 6, MK1, 0.9); rp.expr(c0, "worried")
    sp.accent({"head.roll": [(c0 + 20, 0), (c0 + 30, -9), (c1, -6)]})      # puzzled tilt
    rp.accent({"chest.yaw": [(c0, 0), (c0 + 10, 6), (c1, 4)]})
    # ---- 035 2-shot: Steve touches the mark; Rocky points: eyes = HEROBRINE was here! shiver
    d0, d1 = s35
    sp.grab([(d0 + 4, 0), (d0 + 16, 1), (d0 + 44, 1), (d0 + 54, 0)], "L",
            lambda f: MK1 + V((-0.07, 0.10 + 0.05 * math.sin(max(0, f - d0 - 18) * 0.35), 0.06)), pole=(0.7, 0.3, -1.0))
    sp.expr(d0 + 14, "focus")
    point_at(rp, d0 + 20, d0 + 56, MK1 + V((0, 0, 0.1)), side="R", ease=6)
    rp.expr(d0 + 20, "eek"); rp.brow(d0 + 22, 1.0); shiver(rp, d0 + 30, d1, 1.6)
    sp.look(d0 + 30, MK1 + V((0, -0.35, 0.15)), 1.0); sp.expr(d0 + 34, "scared"); sp.take(d0 + 50, 0.6)   # eyes stay on the mark (face open to camera)        # head turns to Rocky, body stays open to camera
    rp.look(d0 + 40, sp, 1.0)
    # ---- 036 more marks on tree after tree, deeper in
    e0, e1 = s36
    tele(sp, e0, (TX(18.4) + 0.4, 18.4), 180); tele(rp, e0, (TX(17.6) - 0.4, 17.6), 180)
    walk_to(sp, e0 + 4, (TX(23.5) + 0.4, 23.5), 1.15); walk_to(rp, e0 + 2, (TX(22.6) - 0.4, 22.6), 1.15)
    sp.look(e0 + 4, (1.0, 20.0, 1.55), 0.9); rp.look(e0 + 10, (6.0, 27.0, 1.55), 0.9)
    sp.expr(e0, "worried"); rp.expr(e0, "scared")
    torch_layer(sp, [(1, c0 + 4, TORCH_POSE), (c0 + 2, d0 + 50, TORCH_HIGH), (d0 + 46, B.n, TORCH_LOW)])
    keylight(B, st, {"032": 6, "033": 5, "034": 10, "035": 9, "036": 4}, side=1, rgb=(255, 190, 130))
    keylight(B, ro, {"032": 7, "033": 12, "034": 6, "035": 9, "036": 4}, side=-1, rgb=(190, 205, 240))
    shot_light(B, "a2_mark_beam", (1.2, 20.0, 1.9), {"036": 14}, (215, 225, 255), 0.2)          # beams catch the marks ahead
    shot_light(B, "a2_mark_beam2", (3.8, 27.0, 1.9), {"036": 14}, (255, 200, 140), 0.2)
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.2, 32)
    # the branch: dark spruce limb + twigs, its tip bends up as it scrapes the helmet, springs back
    bm = FLAT("a2_branch", (92, 74, 58), 0.9); tw = FLAT("a2_twig", (60, 78, 56), 0.9)
    br = boxes("a2_branch", [((-1.15, 0, 0), (2.3, 0.09, 0.09), bm), ((-2.05, 0.08, -0.03), (0.5, 0.05, 0.05), bm),
                             ((-1.7, -0.1, 0.02), (0.45, 0.04, 0.04), tw), ((-2.2, -0.05, 0.0), (0.35, 0.18, 0.04), tw),
                             ((-1.2, 0.12, 0.03), (0.3, 0.16, 0.04), tw)])
    bend = smoothstep_keys([(1, 0.0), (f_scr - 4, 0.0), (f_scr, 7.0), (f_scr + 3, 4.0), (f_scr + 5, -3.0), (f_scr + 9, 1.5), (f_scr + 14, 0.0)])
    carry(br, 1, B.n, lambda f: (BR, (0, -6 + bend(f), 4 * math.sin(f * 0.05))))
    key_vis(B, [br], s33[0] - 1, s33[1] + 1)
    # cameras
    track_pair(B, "032", [sp, rp], (-2.3, 2.9, 1.6), look_z=1.45, lens=26, lag=0.55, lens1=28)
    B.cam.handheld("032", 0.006, 0.2, seed=32)
    B.cam.move("033", (TX(8.3) - 1.35, 10.9, 1.55), (TX(8.3) - 1.3, 10.75, 1.55), (TX(8.3) - 0.45, 8.0, 1.5), (TX(8.3) - 0.4, 8.3, 1.58), 25, 27, 2, -2)
    B.cam.shake("033", (f_scr - b0) / 24.0, 0.03, 0.45)
    B.cam.move("034", (MK1.x - 0.3, MK1.y - 1.45, 1.62), (MK1.x - 0.32, MK1.y - 1.3, 1.62), (MK1.x - 0.3, MK1.y + 0.2, 1.58), (MK1.x - 0.28, MK1.y + 0.18, 1.6), 30, 34, 0, 0)
    B.cam.handheld("034", 0.004, 0.15, seed=34)
    B.cam.move("035", (MK1.x - 0.45, MK1.y - 1.25, 1.62), (MK1.x - 0.5, MK1.y - 1.15, 1.62), (MK1.x - 1.1, MK1.y + 0.8, 1.5), (MK1.x - 1.1, MK1.y + 0.75, 1.52), 24, 25, 0, 0)   # front 3/4: both faces + the mark
    B.cam.handheld("035", 0.005, 0.2, seed=35)
    B.cam.move("036", (TX(26.2) + 0.1, 26.2, 1.8), (TX(25.7) + 0.1, 25.7, 1.75), (TX(19.5), 19.5, 1.35), (TX(22.5), 22.5, 1.45), 26, 28, 0, 0)   # walking toward us, marked trunks on both sides
    B.cam.handheld("036", 0.005, 0.2, seed=36)
    hardcuts(B); notes_check(B)


# =================================================================== 037-041  prints, the watcher, fireflies
@block("037-041", name="A2_watched")
def A2_watched(B):
    I = forest_base(B, rain=0.26)
    if C.bpy is None: return
    s37, s38, s39, s40, s41 = (B.range(s) for s in ("037", "038", "039", "040", "041"))
    P = forest_pair(B, (TX(43.4) - 0.55, 43.4), 180, (TX(42.6) + 0.35, 42.6), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    # ---- 037 LOW CU muddy ground: small prints in a straight line + burned rings; the torch follows them
    a0, a1 = s37
    walk_to(sp, a0 + 4, (TX(48.6) - 0.55, 48.6), 0.95, ts=11); walk_to(rp, a0 + 10, (TX(47.2) + 0.35, 47.2), 0.95, ts=11)
    sp.look(a0, (TX(46) + 0.3, 46.0, 0.0), 1.0); sp.expr(a0, "focus")
    sp.accent({"chest.pitch": [(a0, 6), (a1, 6)], "spine.pitch": [(a0, 6), (a1, 6)]})
    # ---- 038 POV between trunks: something tall stands still between the trees... beam returns: gone
    b0, b1 = s38
    SH = V(I["marks"]["shape_in_trees"])                                  # (-8.92, 40)
    Y38 = 36.4
    POV = V((TX(Y38) - 0.2, Y38, 1.95))
    tele(sp, b0, (TX(Y38) + 0.6, Y38 - 0.7), 230); tele(rp, b0, (TX(Y38) - 0.4, Y38 - 1.0), 240)
    tele(sp, b1 + 1, (TX(Y38) + 0.35, Y38 + 0.4), 230); tele(rp, b1 + 1, (TX(Y38) - 0.3, Y38 - 0.3), 240)
    SH = V(find_spot(B, I, POV, (SH.x, SH.y), rad=4.0) + (0.0,))
    print("A2 038 herobrine spot", tuple(round(v, 2) for v in SH))
    hb, hp = B.cast("herobrine", (SH.x, SH.y), math.degrees(math.atan2(POV.x - SH.x, -(POV.y - SH.y))) % 360)
    hp.look(1, POV, 1.0)
    f_gone = b0 + 34                                                       # while the beam is away (scare <= 1.5 s)
    t38 = 2.2; f38 = B.f("038", t38)                                       # then cut to Rocky's face: "it's GONE"
    rp.expr(b0, "scared"); rp.expr(f38 + 2, "eek"); rp.brow(f38 + 3, 1.0); rp.take(f38 + 3, 0.8); shiver(rp, f38 + 6, b1, 1.4)
    rp.look(b0, (SH.x, SH.y, 1.8), 1.0); rp.look(f38 + 8, (SH.x + 1.5, SH.y - 1.0, 1.7), 1.0)
    key_vis(B, C.char_objects(hb), b0, f_gone)
    for nd in getattr(hb, "eye_nodes", []):
        key_sock(nd.inputs[1], [(1, 0.0), (b0, 14.0), (f_gone, 0.0)], "CONSTANT")
    if getattr(hb, "eye_light", None) is not None:
        key_energy(hb.eye_light, [(1, 0.0), (b0, 0.25), (f_gone, 0.0)], "CONSTANT")
    # ---- 039 CU Rocky grabs Steve's shoulder, points; Steve looks: nothing
    c0, c1 = s39
    rp.expr(c0, "eek"); rp.take(c0 + 1, 1.0)
    rp.grab([(c0 + 2, 0), (c0 + 8, 1), (c1 - 6, 1), (c1, 0)], "R", lambda f: chest_pt(sp, f, -0.2, -0.05, 1.42), pole=(-0.7, 0.3, -1.0))
    point_at(rp, c0 + 10, c1, (SH.x, SH.y, 1.8), side="L", ease=5)
    rp.look(c0, (SH.x, SH.y, 1.8), 1.0)
    sp.look(c0 + 14, (SH.x, SH.y, 1.8), 1.0); sp.expr(c0 + 14, "worried"); sp.brow(c0 + 30, 0.6)
    sp.look(c0 + 40, rp, 1.0); sp.expr(c0 + 42, "focus")
    shiver(rp, c0 + 10, c1, 1.4)
    # ---- 040 MS bushes ahead: dozens of small glowing dots blink; Rocky freezes, grabs Steve
    d0, d1 = s40
    SP40, RP40 = (0.55, 56.4), (-0.35, 56.9)
    tele(sp, d0, SP40, 215); tele(rp, d0, RP40, 210)
    BU = V(I["marks"]["bushes"]) + V((0.8, 0.5, 0.6))
    sp.look(d0, BU, 1.0); rp.look(d0, BU, 1.0); rp.expr(d0, "scared"); sp.expr(d0, "worried")
    rp.take(d0 + 14, 1.2); rp.expr(d0 + 14, "eek")
    rp.grab([(d0 + 18, 0), (d0 + 24, 1), (s41[0] + 20, 1), (s41[0] + 28, 0)], "R", lambda f: chest_pt(sp, f, -0.22, -0.05, 1.32), pole=(-0.7, 0.3, -1.0))
    rp.crouch([(d0 + 16, 0), (d0 + 24, 1), (s41[0] + 16, 1), (s41[0] + 30, 0)], depth=4.0, lean=8)
    sp.accent({"chest.pitch": [(d0 + 14, 0), (d0 + 20, -3), (d1, -2)]})
    # ---- 041 the dots rise: FIREFLIES drift up around them; Steve laughs silently; Rocky waves, shaky smile
    e0, e1 = s41
    sp.expr(e0 + 10, "laugh"); sp.laugh(e0 + 12, e0 + 50)
    sp.look(e0 + 54, rp, 0.9); sp.expr(e0 + 56, "smile")
    rp.expr(e0 + 22, "phew"); rp.expr(e0 + 34, "smile")
    rp.wave(e0 + 34, e1, "R", 2.2, 70, 30)
    rp.look(e0 + 8, BU + V((-1.0, -1.0, 1.0)), 1.0)
    sp.look(e0 + 6, BU + V((-1.4, -1.6, 1.3)), 0.9)
    torch_layer(sp, [(1, a1, TORCH_LOW), (a1 - 2, e0 + 8, TORCH_POSE), (e0 + 8, B.n, TORCH_HIGH)])
    keylight(B, st, {"037": 4, "038": 0, "039": 6, "040": 7, "041": 8}, side=1, rgb=(255, 190, 130))
    keylight(B, ro, {"037": 3, "038": 12, "039": 12, "040": 9, "041": 9}, side=-1, rgb=(190, 205, 240))
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.2, 37)
    # Rocky's beam in the POV: a spot from the camera, swings away (dark) and back
    beam = bpy.data.lights.new("a2_pov_beam", "SPOT"); beam.spot_size = math.radians(30); beam.spot_blend = 0.4
    beam.color = (0.82, 0.86, 1.0); beam.shadow_soft_size = 0.05
    bo = link(bpy.data.objects.new("a2_pov_beam", beam)); bo.location = POV + V((0.15, 0.0, 0.05))
    d = (V((SH.x, SH.y, 1.6)) - POV); yaw0 = math.degrees(math.atan2(d.x, -d.y))
    sw = smoothstep_keys([(b0, 0.0), (b0 + 22, 0.0), (b0 + 28, -55.0), (b0 + 38, -55.0), (b0 + 45, 0.0), (b1, 0.0)])
    rim = shot_light(B, "a2_hb_rim", SH + (POV - SH).normalized() * 1.6 + V((0.9, 0, 2.3)), {"038": 140}, (150, 170, 230), 0.3)
    key_energy(rim.data, [(1, 0.0), (b0, 140.0), (f_gone, 0.0)], "CONSTANT")
    tilt = math.degrees(math.atan2(d.z, d.xy.length))
    carry(bo, b0, b1, lambda f: (bo.location, (90 + tilt, 0, yaw0 + sw(f) + 180)))
    key_energy(beam, [(1, 0.0), (b0, 900.0), (b1 + 1, 0.0)], "CONSTANT")
    # fireflies: blink (040), then rise and drift round the pair (041)
    ff = I["props"]["fireflies"]; f_loc = ff.location.copy()
    fm = bpy.data.materials.get("firefly")
    if fm:
        r = random.Random(40); keys = [(1, 0.0), (d0 - 1, 0.0)]
        for f in range(d0, B.n + 1, 3): keys.append((f, 25.0 * (0.25 + 0.75 * r.random()) if f < e0 else 30.0 * (0.7 + 0.3 * r.random())))
        key_sock(fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], keys, "LINEAR")
    rise = smoothstep_keys([(e0, 0.0), (e0 + 50, 1.0), (B.n, 1.15)])
    tgt = V((0.0, 57.2, 0.9))
    carry(ff, d0, B.n, lambda f: (f_loc.lerp(tgt, 0.7 * rise(f)) + V((0, 0, 0.9 * rise(f) + 0.05 * math.sin(f * 0.2))), (0, 0, 6 * rise(f))))
    ff.scale = (1, 1, 1)
    # cameras
    t37 = 1.6
    B.cam.move("037", (TX(50.6) + 1.0, 50.6, 0.42), (TX(50.5) + 0.97, 50.5, 0.44), (TX(45.6) + 0.4, 45.6, 0.05), (TX(46.0) + 0.35, 46.0, 0.12), 22, 23, 0, 0, t0=0.0, t1=t37)
    B.cam.move("037", (TX(50.4) + 0.1, 50.4, 1.45), (TX(50.1) + 0.1, 50.1, 1.42), (TX(47.0) - 0.1, 47.0, 1.05), (TX(47.8) - 0.1, 47.8, 1.1), 30, 32, 0, 0, t0=t37)   # the pair, torch on the prints
    seg_cuts(B, "037", [t37])
    shot_light(B, "a2_prints_glow", (TX(46.5) + 0.2, 46.5, 0.8), {"037": 22}, (255, 180, 110), 0.3)
    B.cam.handheld("037", 0.004, 0.2, seed=37)
    B.cam.move("038", POV, POV + V((0.02, 0.0, 0.0)), (SH.x, SH.y, 1.6), (SH.x, SH.y, 1.6), 100, 112, 0, 0, t0=0.0, t1=t38)
    RP38 = V((TX(Y38) - 0.4, Y38 - 1.0, 0.0)); FR38 = V((-math.sin(math.radians(60)), math.cos(math.radians(60)), 0.0))
    B.cam.move("038", RP38 + FR38 * 1.7 + V((0.15, 0, 1.8)), RP38 + FR38 * 1.6 + V((0.15, 0, 1.8)), RP38 + V((0, 0, 1.65)), RP38 + V((0, 0, 1.68)), 30, 32, 0, -2, t0=t38)
    seg_cuts(B, "038", [t38])
    B.cam.handheld("038", 0.006, 0.35, seed=38)
    B.cam.move("039", (TX(Y38) - 0.5, Y38 + 2.4, 1.8), (TX(Y38) - 0.45, Y38 + 2.3, 1.8), (TX(Y38) - 0.1, Y38 - 0.1, 1.7), (TX(Y38), Y38 - 0.05, 1.7), 30, 32, 0, 0)
    B.cam.shake("039", 0.1, 0.02, 0.3)
    B.cam.move("040", (2.7, 60.4, 1.05), (2.6, 60.25, 1.08), (0.1, 56.6, 1.3), (0.1, 56.6, 1.35), 40, 44, 0, 0)
    B.cam.handheld("040", 0.004, 0.2, seed=40)
    B.cam.move("041", (3.2, 61.2, 1.7), (3.05, 61.0, 1.72), (0.1, 56.6, 1.45), (0.1, 56.6, 1.6), 34, 34, 0, 0)
    B.cam.handheld("041", 0.004, 0.2, seed=41)
    hardcuts(B); notes_check(B)


# =================================================================== 042-043  the rivals' pit
@block("042-043", name="A2_pit")
def A2_pit(B):
    I = forest_base(B, rain=0.28)
    if C.bpy is None: return
    s42, s43 = B.range("042"), B.range("043")
    PIT = V(I["marks"]["pit"])                                            # cover centre (0, 55): hole x -1..1, y 54..56
    P = forest_pair(B, (0.95, 51.6), 180, (-0.15, 51.0), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    a0, a1 = s42
    IN = (PIT.x - 0.35, PIT.y - 0.05)
    f_step = walk_to(rp, a0 + 2, IN, 1.25)
    f_fall = f_step + 2
    walk_to(sp, a0 + 1, (1.25, 53.4), 1.1)
    sp.look(a0, (1.0, 60.0, 1.6), 0.7); rp.look(a0, (TX(60), 60, 1.8), 0.8); rp.expr(a0, "worried")
    rp.expr(f_fall, "shock"); rp.take(f_fall, 1.6); rp.brow(f_fall + 1, 1.0)
    rp.pose_layer([(f_fall, 0), (f_fall + 4, 1), (s43[0] + 26, 1), (s43[0] + 32, 0)],
                  lambda f: {"armL.abd": 70, "armR.abd": 70, "armL.fwd": 30, "armR.fwd": 30, "armL.elbow": 30, "armR.elbow": 30})
    sp.turn(f_fall + 4, f_fall + 12, 230); sp.look(f_fall + 5, rp, 1.0); sp.expr(f_fall + 6, "shock")
    # ---- 043 the sign (white eyes in a net); Steve pulls Rocky out (pop!); both muddy, annoyed -> laugh
    b0, b1 = s43
    tele(sp, b0, (PIT.x - 1.4, PIT.y - 0.4), 90)
    f_pop = b0 + 30; LAND = (PIT.x - 0.2, PIT.y - 1.6)
    rp.look(b0, sp, 1.0); rp.expr(b0, "angry"); rp.expr(b0 + 2, "worried")
    sp.grab([(b0 + 4, 0), (b0 + 12, 1), (f_pop + 4, 1), (f_pop + 9, 0)], "L", lambda f: (lambda q: V((q.x - 0.5, q.y - 0.05, max(0.8, rp.Z(f) + 1.6))))(rp.P(f)), pole=(0.7, 0.3, -1.0))
    sp.crouch([(b0 + 6, 0), (b0 + 12, 1), (f_pop - 2, 1), (f_pop + 6, 0)], depth=5.0, lean=30)
    sp.accent({"spine.pitch": [(b0 + 10, 0), (b0 + 16, 14), (f_pop - 4, 6), (f_pop, -8), (f_pop + 8, 0)], "chest.pitch": [(b0 + 16, 0), (f_pop - 2, 8), (f_pop + 2, -6), (f_pop + 10, 0)]})
    sp.expr(b0 + 10, "focus"); sp.brow(b0 + 12, -0.5)
    rp.jump(f_pop, f_pop + 14, LAND, h=0.35, ant=2, rec=7)
    _ys, _yc = yaw_to(LAND, (PIT.x - 1.4, PIT.y - 0.4)), yaw_to(LAND, (-2.9, 51.0))
    rp.turn(f_pop + 14, f_pop + 22, _ys + 0.5 * ((_yc - _ys + 180) % 360 - 180))
    sp.turn(f_pop + 10, f_pop + 18, yaw_to((PIT.x - 1.4, PIT.y - 0.4), LAND))
    rp.expr(f_pop + 16, "angry"); rp.look(f_pop + 16, sp, 1.0)
    sp.expr(f_pop + 20, "laugh"); rp.expr(b1 - 22, "laugh")
    sp.laugh(f_pop + 22, b1); rp.laugh(b1 - 24, b1)
    rp.pose_layer([(f_pop + 22, 0), (f_pop + 28, 1), (b1 - 26, 1), (b1 - 22, 0)], lambda f: {"armL.fwd": 10, "armR.fwd": 10, "armL.abd": 22, "armR.abd": 22, "armL.elbow": 20, "armR.elbow": 20})
    # vertical offset: drop into the pit (gravity) and pop out
    g = smoothstep_keys([(1, 0.0), (f_fall, 0.0), (f_fall + 2, -0.25), (f_fall + 5, -0.95), (f_fall + 7, -0.88), (f_fall + 9, -0.95),
                         (f_pop + 1, -0.95), (f_pop + 6, 0.0)])
    ground_offset(rp, g)
    torch_layer(sp, [(1, B.n, TORCH_POSE)])
    keylight(B, st, {"042": 9, "043": 8}, side=1, rgb=(255, 190, 130))
    keylight(B, ro, {"042": 14, "043": 11}, side=-1, rgb=(190, 205, 240))
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.2, 42)
    cov = I["props"]["pit_cover"]; key_vis(B, [cov], 1, f_fall + 1)
    # leaf burst + falling leaf cover pieces
    lm = FLAT("a2_leaf", (96, 74, 34), 0.9); rr = random.Random(42)
    for k in range(14):
        lf = boxes("a2_leaf%d" % k, [((0, 0, 0), (0.12, 0.09, 0.01), lm)], shadow=False)
        ang = rr.uniform(0, 6.283); sp_ = rr.uniform(0.6, 1.6); up = rr.uniform(1.2, 2.4); rot = rr.uniform(-8, 8)
        x0 = V((PIT.x + rr.uniform(-0.6, 0.6), PIT.y + rr.uniform(-0.6, 0.6), -0.02))
        def fn(f, x0=x0, ang=ang, sp_=sp_, up=up, rot=rot):
            t = max(0.0, (f - f_fall) / 24.0)
            p = x0 + V((math.cos(ang) * sp_ * t, math.sin(ang) * sp_ * t, up * t - 2.2 * t * t))
            p.z = max(p.z, 0.01 if math.hypot(p.x - PIT.x, p.y - PIT.y) > 1.1 else -0.9)
            return (p, (rot * 20 * t, rot * 14 * t, rot * 30 * t))
        carry(lf, f_fall, min(B.n, f_fall + 40), fn)
        key_vis(B, [lf], f_fall, f_fall + 40)
    # mud on Rocky after the pit
    md = FLAT("a2_mud", (62, 44, 30), 0.95); px = ro.px
    for (bn, loc, sz) in (("shin.L", (2 * px, -2.2 * px, 4 * px), (4.4 * px, 0.4 * px, 5 * px)), ("shin.R", (-2 * px, -2.2 * px, 5 * px), (4.4 * px, 0.4 * px, 6 * px)),
                          ("chest", (1.5 * px, -2.2 * px, 15 * px), (3 * px, 0.4 * px, 2.5 * px))):
        if bn in ro.arm.data.bones:
            mo = boxes("a2_mud_" + bn, [((0, 0, 0), sz, md)], shadow=False); attach(mo, ro, bn, loc); key_vis(B, [mo], f_pop, B.n)
    # cameras
    B.cam.move("042", (1.9, 58.4, 1.35), (1.85, 58.1, 1.3), (0.3, 52.6, 1.25), (-0.1, 54.4, 0.95), 28, 30, 0, 0)
    B.cam.shake("042", (f_fall - a0) / 24.0, 0.035, 0.5)
    C43 = V((-2.9, 51.0, 1.5)); SIGN = V(I["marks"]["pit_sign"]) + V((0, 0, 1.3)); PAIR = V((-0.75, 54.3, 0.95))
    B.cam.static("043", C43, SIGN, 24, t0=0, t1=0.6)
    shot_light(B, "a2_sign_key", SIGN + V((-0.9, -0.9, 0.5)), {"043": 30}, (230, 235, 255), 0.25)
    MID43 = V((-0.76, 53.85, 1.05))
    B.cam.move("043", (-3.06, 51.95, 1.5), (-3.0, 52.05, 1.5), MID43, MID43 + V((0, 0, 0.08)), 28, 30, 0, 0, t0=0.6)   # both faces + the sign (probe-tested)   # both faces: annoyed -> laugh
    seg_cuts(B, "043", [0.6])
    B.cam.shake("043", (f_pop - b0) / 24.0 + 0.1, 0.02, 0.3)
    hardcuts(B); notes_check(B)


# =================================================================== 044-046  the log bridge, the eyes on the far bank
@block("044-046", name="A2_bridge")
def A2_bridge(B):
    I = forest_base(B, rain=0.34, fog=0.018)
    if C.bpy is None: return
    s44, s45, s46 = B.range("044"), B.range("045"), B.range("046")
    BX = I["marks"]["bridge_mid"][0]; TOP = 0.48
    log = I["props"]["log_bridge"]; L0 = log.location.copy()
    P = forest_pair(B, (BX + 0.02, 65.0), 180, (BX - 0.05, 62.2), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    a0, a1 = s44
    # Steve: already on the log, crosses with the L arm out for balance, hops down on the far bank
    f3 = walk_to(sp, a0 + 1, (BX, 70.9), 1.5, ts=10)
    sp.jump(f3, f3 + 12, (BX + 0.1, 72.3), h=0.2, ant=3, rec=5)
    f4 = f3 + 12
    sp.pose_layer([(1, 1), (f3 + 4, 1), (f3 + 10, 0)], lambda f: {"armL.abd": 62 + 8 * math.sin(f * 0.3), "armL.elbow": 14})
    sp.expr(a0, "worried"); sp.look(a0, (BX, 72, 0.6), 0.8)
    gS = lambda f: TOP * (1.0 - smoother(max(0.0, min(1.0, (f - f3 - 5) / 4.0))))
    # Rocky: hops on, then crawls (deep crouch, hands on the log) - slow
    r1 = walk_to(rp, a0 + 2, (BX, 63.0), 1.2)
    rp.jump(r1, r1 + 12, (BX, 64.0), h=0.22, ant=3, rec=5)
    r2 = r1 + 12
    r_end = s45[1] - 18
    rp.walk(r2 + 4, r_end, (BX, 70.9), ts=14)
    rp.expr(r2, "scared"); rp.look(r2, (BX, 73.5, 0.9), 1.0)
    rp.crouch([(r2, 0), (r2 + 8, 1), (r_end + 2, 1), (s46[0] + 4, 0)], depth=8.0, lean=38)
    rp.pose_layer([(r2 + 2, 0), (r2 + 10, 1), (r_end, 1), (s46[0] + 2, 0)],
                  lambda f: {"armL.fwd": 62 + 6 * math.sin(f * 0.4), "armR.fwd": 62 - 6 * math.sin(f * 0.4), "armL.elbow": 24, "armR.elbow": 24, "armL.abd": 8, "armR.abd": 8})
    f_creak = min(a1 - 10, r2 + 4 + int((67.0 - 64.0) / (70.9 - 64.0) * (r_end - r2 - 4)))
    rp.take(f_creak + 1, 1.2); rp.expr(f_creak + 1, "eek"); rp.brow(f_creak + 2, 1.0)
    sp.turn(f4 + 2, f4 + 12, 0); sp.look(f4 + 4, rp, 1.0); sp.expr(f4 + 6, "worried")
    sink = smoothstep_keys([(1, 0.0), (f_creak, 0.0), (f_creak + 3, -0.09), (f_creak + 6, -0.05), (f_creak + 10, -0.07), (B.n, -0.07)])
    def gR(f):
        on = smoother(max(0.0, min(1.0, (f - r1 - 5) / 4.0)))
        off = smoother(max(0.0, min(1.0, (f - r_end - 3) / 4.0)))
        return (TOP + sink(f)) * on * (1.0 - off)
    ground_offset(sp, gS); ground_offset(rp, gR)
    rp.jump(r_end + 2, r_end + 14, (BX + 0.2, 72.4), h=0.18, ant=3, rec=5)
    # ---- 046 Rocky reaches the bank: drops to his knees, kisses the mud; Steve drags him up
    c0, c1 = s46
    rp.expr(c0 + 6, "relief"); rp.look(c0 + 8, (BX + 0.3, 73.4, 0.0), 1.0)
    rp.crouch([(c0 + 8, 0), (c0 + 16, 1), (c0 + 44, 1), (c0 + 56, 0)], depth=10.0, lean=58)
    rp.accent({"head.pitch": [(c0 + 22, 0), (c0 + 28, 14), (c0 + 32, 6), (c0 + 36, 14), (c0 + 44, 0)]})
    rp.expr(c0 + 26, "phew"); rp.expr(c0 + 56, "smile")
    sp.walk(c0 + 4, c0 + 22, (BX - 0.62, 72.5), ts=10); sp.turn(c0 + 22, c0 + 30, 90)
    sp.grab([(c0 + 32, 0), (c0 + 38, 1), (c0 + 58, 1), (c0 + 64, 0)], "L", lambda f: chest_pt(rp, f, -0.3, 0.0, 1.25), pole=(0.7, 0.3, -1.0))
    sp.expr(c0 + 30, "smirk"); sp.accent({"spine.pitch": [(c0 + 38, 6), (c0 + 50, -6), (c0 + 60, 0)]})
    rp.look(c0 + 58, sp, 1.0)
    torch_layer(sp, [(1, B.n, TORCH_POSE)])
    # ---- 045 the WHITE EYES on the far bank watch them cross ... then blink out
    e0, e1 = s45
    C45 = V((BX + 2.6, 64.2, 1.5))
    EY = V(find_spot(B, I, C45, (BX + 4.4, 76.5), rad=3.0) + (0.0,))
    print("A2 045 herobrine spot", tuple(round(v, 2) for v in EY))
    hb, hp = B.cast("herobrine", (EY.x, EY.y), yaw_to(EY, (BX, 67.0)))
    hp.look(1, (BX, 67.0, 0.8), 1.0)
    f_blink = e0 + 52
    key_vis(B, C.char_objects(hb), e0, f_blink + 1)
    for nd in getattr(hb, "eye_nodes", []):
        key_sock(nd.inputs[1], [(1, 0.0), (e0, 22.0), (f_blink - 3, 22.0), (f_blink - 2, 0.0), (f_blink, 22.0), (f_blink + 1, 0.0)], "CONSTANT")
    if getattr(hb, "eye_light", None) is not None:
        key_energy(hb.eye_light, [(1, 0.0), (e0, 0.5), (f_blink + 1, 0.0)], "CONSTANT")
    keylight(B, st, {"044": 10, "045": 6, "046": 9}, side=1, rgb=(255, 190, 130))
    keylight(B, ro, {"044": 14, "045": 9, "046": 10}, side=-1, rgb=(190, 205, 240))
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.2, 44)
    carry(log, 1, B.n, lambda f: (L0 + V((0, 0, sink(f))), tuple(math.degrees(a) for a in log.rotation_euler)))
    B.weather("044", rain=0.36, fog=0.018, lightning=(1.2,)); B.weather("045", rain=0.36, fog=0.02); B.weather("046", rain=0.34, fog=0.018)
    # cameras
    t44 = 1.6
    track_pair(B, "044", [rp], (-1.0, 2.5, 0.75), look_z=0.7, lens=24, lag=0.2)
    B.cam.move("044", (BX - 2.1, 72.6, 1.45), (BX - 2.0, 72.3, 1.45), (BX, 67.5, 1.2), (BX, 68.2, 1.1), 38, 42, -3, -2, t0=0.0, t1=t44)   # Steve crosses toward us
    seg_cuts(B, "044", [t44])
    B.cam.handheld("044", 0.005, 0.2, seed=44)
    t45 = (f_blink + 4 - e0) / 24.0                                       # eyes blink out -> back to Rocky, unaware, crawling
    track_pair(B, "045", [rp], (-0.9, 2.3, 0.75), look_z=0.7, lens=26, lag=0.3)
    B.cam.move("045", C45, C45 + V((0.05, 0.25, 0.02)), EY + V((-0.3, -0.8, 1.5)), EY + V((-0.1, -0.3, 1.62)), 70, 85, 0, 0, t0=0.0, t1=t45)
    seg_cuts(B, "045", [t45])
    shot_light(B, "a2_hb_moon", EY + V((-1.2, -2.2, 2.6)), {"045": 90}, (150, 170, 235), 0.3)
    B.cam.handheld("045", 0.003, 0.15, seed=45)
    B.cam.move("046", (BX + 0.22, 75.2, 0.6), (BX + 0.24, 75.1, 0.62), (BX + 0.12, 72.8, 0.6), (BX + 0.12, 72.8, 0.7), 26, 27, 0, 0, t0=0.0, t1=2.1)   # low, in front: he kisses the mud (probe-tested)
    B.cam.move("046", (BX + 1.12, 74.6, 1.4), (BX + 1.07, 74.5, 1.42), (BX - 0.08, 72.6, 1.3), (BX - 0.08, 72.6, 1.32), 24, 25, 0, 0, t0=2.1)          # Steve hauls him up: both faces
    seg_cuts(B, "046", [2.1])
    B.cam.handheld("046", 0.004, 0.2, seed=46)
    hardcuts(B); notes_check(B)


# =================================================================== 047  KNOCK... KNOCK... from the dark
@block("047", name="A2_knock")
def A2_knock(B):
    I = forest_base(B, rain=0.5, fog=0.02, grade="storm")
    if C.bpy is None: return
    a0, a1 = B.range("047")
    P = forest_pair(B, (TX(101.5) + 0.4, 101.5), 180, (TX(100.8) - 0.4, 100.8), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    walk_to(sp, a0 + 1, (TX(104.4) + 0.4, 104.4), 1.3); walk_to(rp, a0 + 1, (TX(104.0) - 0.35, 104.0), 1.3)
    k1, k2, k3 = a0 + 34, a0 + 52, a0 + 70
    for p_, d in ((sp, 0), (rp, 1)):
        p_.take(k1 + 1 + d, 0.8); p_.expr(k1 + 2 + d, "scared"); p_.look(k1 + 4, (TX(124), 124.0, 1.6), 1.0)
    rp.grab([(k2, 0), (k2 + 6, 1), (a1, 1)], "R", lambda f: chest_pt(sp, f, -0.22, -0.05, 1.32), pole=(-0.7, 0.3, -1.0))
    rp.take(k2 + 1, 0.6); sp.take(k3 + 1, 0.5); sp.brow(k3 + 2, 1.0)
    shiver(rp, k1 + 6, a1, 1.2)
    sp.blink(a0 + 20); rp.blink(a0 + 26)
    torch_layer(sp, [(1, B.n, TORCH_POSE)])
    keylight(B, st, {"047": 6}, side=1, rgb=(255, 190, 130)); keylight(B, ro, {"047": 7}, side=-1, rgb=(190, 205, 240))
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.25, 47)
    B.weather("047", rain=0.55, fog=0.022, lightning=(2.6,))
    t47 = 1.8
    B.cam.move("047", (TX(109) - 1.4, 109.0, 1.25), (TX(108.6) - 1.37, 108.6, 1.28), (TX(104), 104.0, 1.45), (TX(104), 104.0, 1.48), 26, 28, 0, 0, t0=0.0, t1=t47)
    B.cam.move("047", (TX(105.9) - 0.15, 105.9, 1.5), (TX(105.75) - 0.15, 105.75, 1.5), (TX(104.2), 104.2, 1.42), (TX(104.2), 104.2, 1.45), 28, 31, 0, 0, t0=t47)   # frozen faces
    seg_cuts(B, "047", [t47])
    B.cam.handheld("047", 0.004, 0.2, seed=47)
    hardcuts(B); notes_check(B)


# =================================================================== 048  the source: a loose shutter on a small hut
@block("048", name="A2_shutter")
def A2_shutter(B):
    I = B.set("wick_hut")
    if C.bpy is None: return
    B.sets.make_wet(I); hut_window_lights(I)
    wx_init(B, (0, 0, 8), (110, 110, 16), (140, 150, 180))
    B.weather("048", rain=0.48, fog=0.015, wind=0.4)
    B.grade("storm")
    a0, a1 = B.range("048")
    P = forest_pair(B, (0.85, -8.4), 180, (-0.2, -9.0), 180)
    st, sp, ro, rp = P["st"], P["sp"], P["ro"], P["rp"]
    walk_to(sp, a0 + 1, (1.45, -3.3), 1.9); walk_to(rp, a0 + 3, (0.55, -3.75), 1.9)
    sp.look(a0, (2.6, -0.1, 2.0), 1.0); rp.look(a0, (2.6, -0.1, 2.0), 1.0)
    sp.expr(a0, "worried"); rp.expr(a0, "scared")
    sp.expr(a0 + 50, "relief"); rp.expr(a0 + 54, "phew"); sp.exhale(a0 + 52, 1.0); rp.exhale(a0 + 56, 1.4)
    rp.look(a0 + 60, sp, 0.8); sp.look(a0 + 64, rp, 0.8); sp.expr(a0 + 66, "smile")
    torch_layer(sp, [(1, B.n, TORCH_POSE)])
    keylight(B, st, {"048": 6}, side=1, rgb=(255, 190, 130)); keylight(B, ro, {"048": 7}, side=-1, rgb=(190, 205, 240))
    B.bake()
    flicker(P["tl"], 1, B.n, 20.0, 0.25, 48)
    shut = I["props"]["shutter"]; z0 = shut.rotation_euler.z
    keys = []
    for k, f in enumerate(range(1, B.n + 1, 22)):                       # bangs shut, swings open in the wind
        keys += [(f, z0 + R(70)), (f + 9, z0 + R(74)), (f + 15, z0 + R(4)), (f + 16, z0), (f + 18, z0 + R(8)), (f + 21, z0 + R(60))]
    key_val(shut, "rotation_euler", [(f, v) for f, v in keys if f <= B.n + 21], index=2)
    # 048: the kids hurry toward the warm glow (faces, scared) -> cut: the banging shutter is the "knock"; relief
    t48, t48b = 1.5, 2.4
    B.cam.move("048", (1.15, -1.35, 1.55), (1.1, -1.5, 1.55), (0.6, -7.0, 1.45), (0.85, -4.6, 1.45), 32, 34, 0, 0, t0=0.0, t1=t48)
    B.cam.move("048", (4.4, -3.4, 1.5), (4.3, -3.2, 1.5), (2.4, -0.3, 1.5), (2.45, -0.3, 1.5), 26, 30, 0, 0, t0=t48, t1=t48b)   # the source: a banging shutter
    B.cam.move("048", (1.3, -1.1, 1.55), (1.25, -1.2, 1.55), (0.95, -3.5, 1.5), (0.95, -3.5, 1.52), 28, 30, 0, 0, t0=t48b)        # relief, they look at each other
    seg_cuts(B, "048", [t48, t48b])
    shot_light(B, "a2_hut_glow_faces", (1.0, -0.6, 1.9), {"048": 30}, (255, 190, 120), 0.3)
    B.cam.handheld("048", 0.004, 0.2, seed=480)
    hardcuts(B); notes_check(B)
