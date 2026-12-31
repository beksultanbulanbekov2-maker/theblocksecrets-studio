"""MS35 act A3 - THE LANTERN KEEPER (shots 049-061): Wick's hut. A kind old man (too kind): soup, amber lanterns, moths,
the hook's music-box tune, Mo's yellow button, the giant shadow in the lightning, the gift lantern, the eye in the window."""
import os, math, random
import common as C
from common import block, black, caption, fade
from act_A_lib import *

if C.bpy is not None:
    import mkskin_ms35 as MK

DOOR_X = (0.0, 1.0)          # door opening in the front wall (y 0..1, z 0..2)
TORCH_POSE = lambda f: {"armR.fwd": 38, "armR.elbow": 62, "armR.abd": 10}
BOWL_POSE = lambda f: {}


def hut_base(B, inside=True, rain=0.45):
    I = B.set("wick_hut")
    if C.bpy is None: return I
    B.sets.make_wet(I); hut_window_lights(I)
    wx_init(B, (0, 0, 8), (110, 110, 16), (140, 150, 180))
    for s in B.shots: B.weather(s, rain=(0.0 if inside else rain), fog=(0.004 if inside else 0.015), wind=0.35)   # no rain streaks inside the room
    B.grade("night")
    return I


def door_cut(B, I, f_open=None, f_close=None, swing=-100):
    """cut the door block out of the front wall; a hinged plank door (hinge at x=0, opens inward)."""
    fw = I["props"]["front_wall"]
    cut_faces(fw, (DOOR_X[0] + 0.02, -0.02, 0.02), (DOOR_X[1] - 0.02, 1.02, 1.98))
    dm = FLAT("a3_door", (92, 64, 40), 0.8); dk = FLAT("a3_door_dark", (60, 40, 26), 0.8)
    dr = boxes("a3_door", [((0.5, 0.5, 1.0), (0.96, 0.08, 1.96), dm), ((0.5, 0.45, 1.5), (0.8, 0.02, 0.06), dk), ((0.5, 0.45, 0.5), (0.8, 0.02, 0.06), dk),
                           ((0.82, 0.43, 1.0), (0.06, 0.04, 0.06), FLAT("a3_knob", (40, 40, 40), 0.4))])
    hg = link(bpy.data.objects.new("a3_door_hinge", None)); hg.location = (DOOR_X[0] + 0.02, 0.5, 0.0)
    dr.parent = hg; dr.location = (-0.02, -0.5, 0.0)
    keys = [(1, 0.0)]
    if f_open: keys += [(f_open, 0.0), (f_open + 10, swing * 0.9), (f_open + 14, swing)]
    if f_close: keys += [(f_close, swing), (f_close + 8, 0.0)]
    key_val(hg, "rotation_euler", [(f, R(v)) for f, v in keys], index=2)
    return hg


def bowl(name):
    bw = FLAT("a3_bowl", (120, 84, 52), 0.7); sp = FLAT("a3_soup", (196, 120, 50), 0.5)
    return boxes(name, [((0, 0, 0.04), (0.22, 0.22, 0.08), bw), ((0, 0, 0.083), (0.18, 0.18, 0.01), sp)])


def alpha_plane(name, file, size, dark=True):
    ob = image_plane(name, file, size)
    m = ob.data.materials[0]; n = m.node_tree.nodes; l = m.node_tree.links
    t = [x for x in n if x.type == "TEX_IMAGE"][0]; b = n["Principled BSDF"]
    l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    try: m.blend_method = "BLEND"
    except Exception: pass
    ob.visible_shadow = False
    return ob


def wick_cast(B, pos, yaw, lantern=True, energy=18.0):
    wk, wp = B.cast("wick", pos, yaw)
    lan = None
    if lantern:
        lan = MK.lantern("wick_lantern", 0.75, energy, 2.2); MK.hold_lantern(wk, lan, "R")
        wp.pose_layer([(1, 1), (100000, 1)], lambda f: {"armR.fwd": 24, "armR.elbow": 46, "armR.abd": 8})
    return wk, wp, lan


# =================================================================== 049  the door opens: WICK
@block("049", name="A3_door")
def A3_door(B):
    I = hut_base(B, inside=False, rain=0.5)
    if C.bpy is None: return
    a0, a1 = B.range("049")
    f_open = a0 + 14
    door_cut(B, I, f_open=f_open)
    st, sp = B.cast("steve", (-0.9, -1.3), 140); compass_on_chest(B, st)          # staggered (not in one line) so the side camera sees both faces
    ro, rp = B.cast("rocky", (0.4, -2.3), 178)
    tor, tl, tfl = torch("steve_torch", 18.0); follow_hand(tor, st, "R", (0, 0, 0.02))
    sp.pose_layer([(1, 1), (B.n, 1)], TORCH_POSE)
    lamp, lens, L = helmet_lamp(B, ro, [(1, 1)])
    wk, wp, lan = wick_cast(B, (0.5, 1.9), 0, energy=24.0)
    wp.walk(f_open + 4, f_open + 26, (0.5, -0.2), ts=11)                               # steps out onto the step
    wp.expr(a0, "smile"); wp.expr(f_open + 14, "happy"); wp.look(f_open + 6, sp, 0.8); wp.look(f_open + 30, rp, 0.8)
    wp.wave(f_open + 26, a1, "L", 1.8, 40, 60)                                        # beckons them in
    wp.accent({"chest.pitch": [(1, 12), (B.n, 12)], "head.pitch": [(1, -6), (B.n, -6)]})   # hunched
    for p_ in (sp, rp):
        p_.look(a0, (0.5, 0.0, 1.6), 1.0); p_.expr(a0, "worried")
    sp.take(f_open + 1, 0.5); rp.take(f_open + 1, 1.0); rp.expr(f_open + 2, "eek")
    sp.expr(f_open + 24, "relief"); rp.expr(f_open + 30, "smile"); rp.exhale(f_open + 32, 1.0)
    shiver(rp, a0, f_open, 1.0)
    gl = I["lights"]["door_glow"]; key_energy(gl, [(1, 0.0), (f_open, 0.0), (f_open + 10, 80.0)])
    keylight(B, st, {"049": 10}, side=1, rgb=(255, 190, 130)); keylight(B, ro, {"049": 12}, side=-1, rgb=(190, 205, 240))
    keylight(B, wk, {"049": 10}, side=1, rgb=(255, 170, 90))
    B.bake()
    flicker(tl, 1, B.n, 18.0, 0.2, 49)
    # 3/4 side from beside the hut window: both faces + the door opening + Wick stepping out
    B.cam.move("049", (3.0, -1.55, 1.62), (2.85, -1.45, 1.62), (0.0, -0.45, 1.5), (0.15, -0.35, 1.55), 20, 21, 0, 0)
    B.cam.handheld("049", 0.005, 0.2, seed=49)
    hardcuts(B); notes_check(B)


def interior(B, I):
    """interior lighting tweaks + ceiling lanterns flicker; returns dict"""
    lans = I["props"]["ceiling_lanterns"]
    for i, d in enumerate(lans):
        lo = d["light"]; flicker(lo, 1, B.n, lo.data.energy, 0.12, 100 + i)
    return dict(lans=lans)


# =================================================================== 050-053  soup, the lantern, moths, the music box
@block("050-053", name="A3_soup")
def A3_soup(B):
    I = hut_base(B)
    if C.bpy is None: return
    s50, s51, s52, s53 = (B.range(s) for s in ("050", "051", "052", "053"))
    door_cut(B, I)
    st, sp = B.cast("steve", (-2.05, 4.15), 120); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (-1.75, 2.45), 70)
    wk, wp, _ = wick_cast(B, (-2.2, 5.7), 160, lantern=False)
    wp.accent({"chest.pitch": [(1, 12), (B.n, 12)], "head.pitch": [(1, -6), (B.n, -6)]})
    b_st, b_ro = bowl("a3_bowl_steve"), bowl("a3_bowl_rocky")
    # ---- 050 WIDE: Steve already has a bowl; Wick brings Rocky his (hand-off), both relieved
    a0, a1 = s50
    HO = a0 + 50
    wp.walk(a0 + 4, a0 + 34, (-0.62, 2.7), ts=11)
    wp.turn(a0 + 34, a0 + 40, -100)
    wp.expr(a0, "smile"); wp.look(a0 + 30, rp, 1.0)
    MID = V((-1.17, 2.56, 1.02))
    wcarry = lambda f: chest_pt(wp, f, 0.2, 0.30, 1.0)
    wtgt = lambda f: wcarry(f).lerp(MID, smoother((f - (a0 + 40)) / 8.0))
    wp.grab([(1, 1), (HO + 2, 1), (HO + 8, 0), (B.n, 0)], "R", wtgt, pole=(-0.7, 0.3, -1.0))
    rp.grab([(HO - 8, 0), (HO, 1), (B.n, 1)], "L", lambda f: (MID if f < HO + 6 else chest_pt(rp, f, -0.1, 0.32, 1.05)) + V((0.11, 0, 0)), pole=(0.7, 0.3, -1.0))
    rp.grab([(HO - 8, 0), (HO, 1), (B.n, 1)], "R", lambda f: (MID if f < HO + 6 else chest_pt(rp, f, -0.1, 0.32, 1.05)) + V((-0.11, 0, 0)), pole=(-0.7, 0.3, -1.0))
    sp.grab([(1, 1), (B.n, 1)], "L", lambda f: chest_pt(sp, f, -0.11, 0.30, 1.0), pole=(0.7, 0.3, -1.0))
    sp.grab([(1, 1), (B.n, 1)], "R", lambda f: chest_pt(sp, f, 0.11, 0.30, 1.0), pole=(-0.7, 0.3, -1.0))
    rp.look(a0 + 10, wp, 0.9); rp.expr(a0 + 10, "worried"); rp.expr(HO + 4, "happy"); rp.exhale(HO + 8, 1.2)
    sp.look(a0 + 20, (-3.0, 5.4, 1.0), 0.6); sp.expr(a0 + 6, "relief"); sp.look(HO, rp, 0.8)
    # ---- 051 INSERT the table lantern: flame sways, no wind
    rp.look(s51[0] + 30, (0.0, 3.8, 1.2), 1.0); rp.expr(s51[0] + 44, "worried"); rp.brow(s51[0] + 46, 0.8); rp.blink(s51[0] + 60)
    rp.accent({"head.roll": [(s51[0] + 44, 0), (s51[0] + 56, 7), (s51[1], 6)]})
    # ---- 052 moths circle the ceiling lanterns; one lands on Rocky's bowl; he blows it away
    c0, c1 = s52
    f_land = c0 + 34; f_blow = c0 + 52
    rp.look(c0, (-2.0, 1.8, 3.4), 0.9); rp.look(f_land - 6, chest_pt(rp, f_land, -0.1, 0.32, 1.1), 1.0)
    rp.expr(f_land, "oh"); rp.expr(f_blow, "oh"); rp.accent({"head.pitch": [(f_blow - 4, 0), (f_blow, 10), (f_blow + 8, 0)], "chest.pitch": [(f_blow - 4, 0), (f_blow, 6), (f_blow + 10, 0)]})
    rp.expr(f_blow + 12, "smile")
    # ---- 053 Wick winds the music box, hums the SAME sweet tune, watching the kids
    d0, d1 = s53
    tele(wp, d0, (0.95, 2.72), 180)
    CR = V(I["marks"]["music_box"]) + V((0.14, 0.0, 0.14))
    wp.grab([(d0 + 4, 0), (d0 + 12, 1), (d1 - 10, 1), (d1, 0)], "R", lambda f: CR + V((0.03 * math.cos(f * 0.5), 0.0, 0.03 * math.sin(f * 0.5))), pole=(-0.7, 0.3, -1.0))
    wp.look(d0, CR, 0.9); wp.look(d0 + 30, sp, 0.9); wp.expr(d0, "smile"); wp.expr(d0 + 30, "happy")
    wp.accent({"head.roll": [(d0 + 30, 0), (d0 + 40, 7), (d0 + 52, -5), (d0 + 64, 7), (d1, 0)]})    # sways to the tune
    sp.look(d0, wp, 0.7); rp.look(d0 + 10, wp, 0.7); sp.expr(d0 + 20, "smile"); rp.expr(d0 + 20, "smile")
    keylight(B, st, {"050": 5, "052": 6, "053": 4}, side=1, rgb=(255, 180, 110)); keylight(B, ro, {"050": 6, "051": 10, "052": 10, "053": 4}, side=-1, rgb=(255, 180, 110))
    keylight(B, wk, {"050": 6, "053": 10}, side=1, rgb=(255, 170, 90))
    B.bake()
    interior(B, I)
    # bowls follow the hands
    carry(b_st, 1, B.n, lambda f: (chest_pt(sp, f, 0.0, 0.30, 0.98), (0, 0, sp.Y(f))))
    carry(b_ro, 1, B.n, lambda f: ((wtgt(f) - V((0, 0, 0.04))) if f < HO else (MID - V((0, 0, 0.04)) if f < HO + 6 else chest_pt(rp, f, -0.1, 0.32, 1.01)), (0, 0, 0)))
    steam = boxes("a3_steam", [((0, 0, 0.0), (0.05, 0.05, 0.12), emis("a3_steam_m", (230, 230, 225), 0.6))], shadow=False)
    carry(steam, 1, B.n, lambda f: (chest_pt(sp, f, 0.0, 0.30, 1.12) + V((0.02 * math.sin(f * 0.3), 0, 0.05 * ((f % 24) / 24.0))), (0, 0, f * 4)))
    # table lantern flame sway (051)
    tlan = I["props"]["table_lantern"]; tob = tlan["obj"]; t0 = tob.location.copy()
    carry(tob, s51[0], s51[1], lambda f: (t0, (4.0 * math.sin((f - s51[0]) * 0.31), 3.0 * math.sin((f - s51[0]) * 0.23 + 1.0), 0)))
    _E = tlan["light"].data.energy
    flicker(tlan["light"], 1, s51[0] - 1, _E, 0.35, 51); flicker(tlan["light"], s51[0], s51[1], 5.0, 0.4, 52); flicker(tlan["light"], s51[1] + 1, B.n, _E, 0.35, 53)
    gmat = tlan["mat"]; bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        key_sock(bsdf.inputs["Alpha"], [(1, 1.0), (s51[0], 0.22), (s51[1] + 1, 1.0)], "CONSTANT")
        es = bsdf.inputs["Emission Strength"].default_value
        key_sock(bsdf.inputs["Emission Strength"], [(1, es), (s51[0], 1.2), (s51[1] + 1, es)], "CONSTANT")
        try: gmat.blend_method = "BLEND"
        except Exception: pass
    flm = boxes("a3_flame", [((0, 0, 0.045), (0.045, 0.045, 0.09), emis("a3_flame_m", (255, 214, 120), 14.0)),
                             ((0, 0, 0.11), (0.025, 0.025, 0.05), emis("a3_flame_tip", (255, 240, 200), 18.0))], shadow=False)
    F0 = t0 + V((0, 0, -0.2 - 0.09))
    carry(flm, s51[0], s51[1], lambda f: (F0, (22 * math.sin((f - s51[0]) * 0.27), 16 * math.sin((f - s51[0]) * 0.19 + 1.3), 0)))
    key_vis(B, [flm], s51[0], s51[1] + 1)
    # moths: 6 orbit the ceiling lanterns; one flies down to Rocky's bowl and gets blown away
    mm = emis("a3_moth", (235, 205, 150), 2.6); rr = random.Random(52)
    for k in range(6):
        sc_ = 2.0 if k == 0 else 1.7
        mo = boxes("a3_moth%d" % k, [((0, 0, 0), (0.13 * sc_, 0.035 * sc_, 0.02), mm), ((0, 0, 0.0), (0.03 * sc_, 0.08 * sc_, 0.02), mm)], shadow=False)
        cx, cy = [(-2.0, 1.8), (0.5, 1.8), (-2.0, 3.6), (0.5, 3.6), (2.6, 1.8), (-2.0, 5.4)][k]
        rad = rr.uniform(0.18, 0.32); ph = rr.uniform(0, 6.28); w = rr.uniform(0.25, 0.4); zc = 3.35 + rr.uniform(-0.08, 0.08)
        if k == 0:
            def fn(f, cx=cx, cy=cy, rad=rad, ph=ph, w=w, zc=zc):
                orb = V((cx + rad * math.cos(ph + w * f), cy + rad * math.sin(ph + w * f), zc + 0.05 * math.sin(f * 0.7)))
                land = chest_pt(rp, f, -0.1, 0.32, 1.13)
                if f < f_land - 16: return (orb, (0, 0, math.degrees(ph + w * f)))
                if f < f_land:
                    u = smoother((f - f_land + 16) / 16.0); return (orb.lerp(land, u), (0, 0, 0))
                if f < f_blow: return (land, (0, 0, 20 * math.sin(f * 0.9)))
                u = (f - f_blow) / 10.0; return (land + V((0.3 * u, 0.5 * u, 0.5 * u)), (0, 0, 40 * u))
        else:
            def fn(f, cx=cx, cy=cy, rad=rad, ph=ph, w=w, zc=zc):
                return (V((cx + rad * math.cos(ph + w * f), cy + rad * math.sin(ph + w * f), zc + 0.05 * math.sin(f * 0.7 + ph))), (0, 0, math.degrees(ph + w * f)))
        carry(mo, 1, B.n, fn)
    # music box crank turns
    # cameras
    B.cam.move("050", (-1.55, 6.45, 2.85), (-1.45, 6.4, 2.8), (-0.9, 3.0, 1.5), (-1.0, 3.0, 1.55), 16, 17, 0, 0)
    B.cam.handheld("050", 0.003, 0.15, seed=50)
    TL = V((0.0, 3.8, 0.9))
    t51 = 2.0                                                              # the swaying flame -> Rocky watching it, uneasy
    B.cam.move("051", TL + V((0.85, -0.95, 0.35)), TL + V((0.72, -0.82, 0.3)), TL + V((0, 0, 0.15)), TL + V((0, 0, 0.15)), 36, 42, 0, 0, t0=0.0, t1=t51)
    B.cam.move("051", (-1.06, 3.43, 1.72), (-1.04, 3.4, 1.72), (-1.75, 2.45, 1.68), (-1.75, 2.45, 1.7), 28, 30, 0, 0, t0=t51)   # from the lantern's side: his uneasy face
    seg_cuts(B, "051", [t51])
    B.cam.handheld("051", 0.002, 0.12, seed=51)
    B.cam.move("052", (-0.7, 1.45, 1.85), (-0.4, 1.5, 1.5), (-1.9, 2.6, 3.3), (-1.75, 2.45, 1.4), 26, 30, 0, 0)
    B.cam.handheld("052", 0.003, 0.15, seed=52)
    B.cam.move("053", (-0.55, 4.75, 1.6), (-0.45, 4.6, 1.58), (1.0, 3.05, 1.3), (1.0, 3.0, 1.35), 28, 31, 0, 0)
    B.cam.handheld("053", 0.003, 0.15, seed=53)
    hardcuts(B); notes_check(B)


# =================================================================== 054-056  Mo's button, the camera clip, drowsy soup
@block("054-056", name="A3_clues")
def A3_clues(B):
    I = hut_base(B)
    if C.bpy is None: return
    s54, s55, s56 = (B.range(s) for s in ("054", "055", "056"))
    door_cut(B, I)
    st, sp = B.cast("steve", (-0.55, 2.35), -120); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (-1.75, 2.45), 70)
    wk, wp, _ = wick_cast(B, (3.05, 4.25), 90, lantern=False)
    wp.accent({"chest.pitch": [(1, 12), (B.n, 12)], "head.pitch": [(1, -6), (B.n, -6)]})
    b_ro = bowl("a3_bowl_rocky")
    # ---- 054 INSERT shelf (Rocky POV): a yellow raincoat button among jars; Wick's hand slides a jar in front
    a0, a1 = s54
    BT = V(I["marks"]["mo_button"])                                       # (3.6, 3.85, 1.66)
    jar = boxes("a3_hide_jar", [((0, 0, 0.13), (0.2, 0.2, 0.26), FLAT("a3_jarglass", (150, 175, 175), 0.15)),
                                ((0, 0, 0.09), (0.16, 0.16, 0.16), FLAT("a3_jarfill", (196, 120, 40), 0.7))])
    J0 = V((3.54, 3.62, 1.635)); J1 = V((3.54, 3.82, 1.635)); f_sl = a0 + 30
    _sb = I["props"].get("mo_button")
    if _sb is not None: _sb.hide_render = True; _sb.hide_viewport = True
    # readable button for the insert: upright, tilted toward Rocky's POV, yellow with 4 holes (set button stays under it)
    bym = emis("a3_btn_y", (255, 205, 30), 1.1); bhm = FLAT("a3_btn_hole", (60, 40, 10), 0.6)
    btn = boxes("a3_btn_insert", [((0, 0, 0), (0.03, 0.12, 0.12), bym)] + [((-0.017, dy, dz), (0.006, 0.022, 0.022), bhm) for dy in (-0.025, 0.025) for dz in (-0.025, 0.025)], shadow=False)
    btn.location = BT + V((0.12, 0.01, 0.06)); btn.rotation_euler = (0, math.radians(-18), math.radians(-22))
    key_vis(B, [btn], a0, a1 + 1)
    shot_light(B, "a3_shelf_key", (2.9, 3.4, 2.1), {"054": 9}, rgb=(255, 214, 160), radius=0.2)
    wp.grab([(a0 + 18, 0), (f_sl - 4, 1), (f_sl + 16, 1), (f_sl + 24, 0)], "R",
            lambda f: J0.lerp(J1, smoother((f - f_sl) / 14.0)) + V((-0.06, -0.12, 0.14)), pole=(-0.7, 0.3, -1.0))
    wp.look(a0 + 10, J1, 0.8); wp.expr(a0, "smile")
    rp.look(a0, BT, 1.0); rp.expr(a0, "focus"); rp.expr(a0 + 54, "worried"); rp.brow(a0 + 56, 0.9)
    rp.look(a0 + 64, wp, 1.0); rp.accent({"head.roll": [(a0 + 56, 0), (a0 + 66, -8), (a1, -6)]}); rp.blink(a0 + 70)
    # ---- 055 Steve shows Kai's clip to Wick: white eyes. Wick nods gravely, draws two eyes on the window fog, points up
    b0, b1 = s55
    tele(wp, b0, (-1.35, 1.55), 120)
    tele(sp, b0, (-0.3, 2.15), -100)
    kc, kparts = kai_camera_prop("a3_kaicam")
    scr = screen_planes("a3_scr", ["scr_eyes1.png"], (0.13, 0.095))[0]
    sp.grab([(b0, 1), (b0 + 44, 1), (b0 + 52, 0)], "R", lambda f: chest_pt(sp, f, 0.12, 0.38, 1.22), pole=(-0.7, 0.3, -1.0))
    sp.grab([(b0, 1), (b0 + 44, 1), (b0 + 52, 0)], "L", lambda f: chest_pt(sp, f, -0.06, 0.38, 1.22), pole=(0.7, 0.3, -1.0))
    sp.look(b0, chest_pt(sp, b0, 0.03, 0.38, 1.22), 0.8); sp.expr(b0, "worried"); sp.look(b0 + 12, wp, 1.0)
    wp.look(b0, chest_pt(sp, b0, 0.03, 0.38, 1.22), 1.0); wp.expr(b0 + 8, "worried"); wp.brow(b0 + 10, 0.8)
    nod(wp, b0 + 14, 2, 10, 9)
    WG = V((-1.5, 1.02, 1.55))                                            # window fog, inside face
    wp.turn(b0 + 34, b0 + 42, 0)
    wp.grab([(b0 + 40, 0), (b0 + 46, 1), (b0 + 68, 1), (b0 + 72, 0)], "L",
            lambda f: WG + V((-0.16 + 0.32 * (1 if f > b0 + 58 else 0) + 0.05 * math.sin((f - b0) * 0.8), 0.06, 0.04 * math.cos((f - b0) * 0.8))), pole=(0.7, 0.3, -1.0))
    point_at(wp, b0 + 72, b1 + 1, (-6.0, -30.0, 30.0), side="L", ease=5)
    wp.look(b0 + 72, (-6.0, -30.0, 30.0), 0.7); wp.expr(b0 + 70, "worried")
    sp.look(b0 + 46, WG, 1.0); sp.expr(b0 + 60, "focus")
    rp.look(b0, wp, 0.8); rp.expr(b0, "worried")
    # ---- 056 CU Rocky sips soup: relaxes, smiles, eyelids heavy
    c0, c1 = s56
    rp.look(c0, (-0.5, 2.85, 1.45), 0.7)
    sip = lambda f: rp.head_world_est(f) + (chest_pt(rp, f, 0, 0.2, 0) - chest_pt(rp, f, 0, 0, 0)) * 1.0 + V((0, 0, -0.32))
    hold = lambda f: chest_pt(rp, f, -0.1, 0.32, 1.05)
    up = smoothstep_keys([(1, 0.0), (c0 + 6, 0.0), (c0 + 16, 1.0), (c0 + 30, 1.0), (c0 + 40, 0.0)])
    bp = lambda f: hold(f).lerp(sip(f), up(f))
    rp.grab([(1, 1), (B.n, 1)], "L", lambda f: bp(f) + (chest_pt(rp, f, -0.11, 0, 0) - chest_pt(rp, f, 0, 0, 0)), pole=(0.7, 0.3, -1.0))
    rp.grab([(1, 1), (B.n, 1)], "R", lambda f: bp(f) + (chest_pt(rp, f, 0.11, 0, 0) - chest_pt(rp, f, 0, 0, 0)), pole=(-0.7, 0.3, -1.0))
    rp.accent({"head.pitch": [(c0 + 12, 0), (c0 + 18, -10), (c0 + 30, -10), (c0 + 38, 4), (c1, 8)], "chest.pitch": [(c0 + 36, 0), (c1, 6)]})
    rp.expr(c0 + 20, "relief"); rp.expr(c0 + 42, "smile"); rp.expr(c0 + 56, "sleepy")
    rp.accent({"head.roll": [(c0 + 50, 0), (c1, 9)]})
    keylight(B, st, {"055": 7}, side=1, rgb=(255, 180, 110)); keylight(B, ro, {"054": 10, "055": 6, "056": 10}, side=-1, rgb=(255, 180, 110))
    keylight(B, wk, {"054": 6, "055": 10}, side=1, rgb=(255, 170, 90))
    B.bake()
    interior(B, I)
    carry(jar, 1, B.n, lambda f: (J0.lerp(J1, smoother((f - f_sl) / 14.0)), (0, 0, 0)))
    carry(b_ro, 1, B.n, lambda f: (bp(f) - V((0, 0, 0.05)), (0, 0, rp.Y(f))))
    cc = lambda f: chest_pt(sp, f, 0.03, 0.40, 1.22)
    carry(kc, 1, B.n, lambda f: (cc(f), (80, 0, sp.Y(f))))
    carry(scr, 1, B.n, lambda f: (cc(f) + (chest_pt(sp, f, 0, 0.12, 0) - chest_pt(sp, f, 0, 0, 0)) + V((0, 0, 0.02)), (-10, 0, sp.Y(f) + 180)))
    key_vis(B, [kc] + list(kc.children) + [scr], b0, b0 + 52)
    # the fog drawing: two eye marks appear on the glass
    em = emis("a3_fogeye", (210, 220, 230), 0.4)
    e1 = boxes("a3_fogeye1", [((0, 0, 0), (0.09, 0.006, 0.05), em)], shadow=False); e1.location = WG + V((-0.12, 0.0, 0.03))
    e2 = boxes("a3_fogeye2", [((0, 0, 0), (0.09, 0.006, 0.05), em)], shadow=False); e2.location = WG + V((0.14, 0.0, 0.03))
    key_vis(B, [e1], b0 + 54, B.n); key_vis(B, [e2], b0 + 66, B.n)
    # cameras
    t54 = 2.2
    POV54 = V((-1.45, 2.5, 1.78))                                         # Rocky's eyes (true POV, telephoto): the shelf, the button, Wick's hand
    MID54 = V((3.33, 4.05, 1.63))                                         # Wick's sly profile + his hand + the button, one frame
    B.cam.move("054", POV54, POV54 + V((0.03, 0.0, 0.0)), V((3.6, 3.72, 1.72)), V((3.6, 3.74, 1.71)), 160, 172, 0, 0, t0=0.0, t1=t54)   # Rocky's POV, very long lens: the button + the sliding hand (probe-tested)
    B.cam.move("054", (-0.9, 3.1, 1.72), (-0.92, 3.05, 1.72), (-1.75, 2.45, 1.68), (-1.75, 2.45, 1.7), 26, 28, 0, 0, t0=t54)   # Rocky saw it
    seg_cuts(B, "054", [t54])
    B.cam.handheld("054", 0.003, 0.15, seed=54)
    t_cut = (b0 + 36 - b0) / 24.0
    B.cam.move("055", (-0.75, 3.6, 1.65), (-0.78, 3.5, 1.63), (-0.85, 1.9, 1.42), (-0.85, 1.9, 1.42), 26, 28, 0, 0, t0=0.0, t1=t_cut)
    B.cam.move("055", (-1.45, -0.6, 1.72), (-1.47, -0.5, 1.72), (-1.45, 1.6, 1.6), (-1.45, 1.6, 1.68), 38, 42, 0, 0, t0=t_cut)
    shot_light(B, "a3_fog_key", (-1.25, 1.3, 1.95), {"055": 22}, (255, 190, 120), 0.2)
    seg_cuts(B, "055", [t_cut])
    B.cam.handheld("055", 0.003, 0.15, seed=55)
    B.cam.move("056", (-0.4, 2.9, 1.75), (-0.48, 2.86, 1.75), (-1.75, 2.45, 1.72), (-1.75, 2.45, 1.68), 28, 30, 0, 0)
    B.cam.handheld("056", 0.002, 0.12, seed=56)
    hardcuts(B); notes_check(B)


# =================================================================== 057-060  the shadow in the lightning, they decide to leave, the gift
@block("057-060", name="A3_shadow")
def A3_shadow(B):
    I = hut_base(B, rain=0.5)
    if C.bpy is None: return
    s57, s58, s59, s60 = (B.range(s) for s in ("057", "058", "059", "060"))
    door_cut(B, I)
    st, sp = B.cast("steve", (-2.1, 3.9), 120); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (-1.75, 2.45), 70)
    wk, wp, _ = wick_cast(B, (0.6, 5.55), 180, lantern=False)
    wp.accent({"chest.pitch": [(1, 12), (B.n, 12)], "head.pitch": [(1, -6), (B.n, -6)]})
    # ---- 057 LIGHTNING: Wick's shadow on the back wall is HUGE, long thin fingers, no face -> normal
    a0, a1 = s57
    f_fl = a0 + 30
    wp.look(a0, rp, 0.8); wp.expr(a0, "smile")
    wp.turn(a0 + 4, a0 + 14, 0)
    SW = V((0.5, 6.93, 1.9))
    huge = alpha_plane("a3_shadow_huge", "shadow_huge.png", (2.4, 3.2)); huge.location = SW + V((0.0, 0.0, 0.25)); huge.rotation_euler = (R(90), 0, 0)
    norm = alpha_plane("a3_shadow_norm", "shadow_normal.png", (1.35, 1.8)); norm.location = SW + V((0.15, 0.005, -0.35)); norm.rotation_euler = (R(90), 0, 0)
    key_vis(B, [huge], f_fl, f_fl + 5)
    key_vis(B, [norm], 1, f_fl); key_vis(B, [norm], f_fl + 5, B.n)
    # ---- 058 CU Rocky jerks awake, stares at the wall: normal shadow; Wick smiles
    b0, b1 = s58
    rp.expr(1, "sleepy"); rp.accent({"head.pitch": [(1, 12), (b0 + 6, 12), (b0 + 9, -6), (b0 + 14, 0)]})
    rp.expr(b0 + 7, "shock"); rp.take(b0 + 7, 1.6); rp.look(b0 + 10, SW, 1.0); rp.expr(b0 + 30, "scared")
    wp.look(b0 + 20, rp, 1.0); wp.expr(b0 + 24, "grin")
    # ---- 059 Rocky pulls Steve's sleeve, points to the door, eyes wide; Steve half asleep nods
    c0, c1 = s59
    sp.expr(1, "sleepy"); sp.accent({"head.pitch": [(1, 10), (c0 + 30, 10), (c0 + 40, 0)]})
    rp.turn(c0 + 2, c0 + 10, 150)
    rp.grab([(c0 + 8, 0), (c0 + 14, 1), (c0 + 40, 1), (c0 + 46, 0)], "L", lambda f: chest_pt(sp, f, -0.3, -0.02, 1.15) + V((0, 0, 0.03 * math.sin(f * 0.9))), pole=(0.7, 0.3, -1.0))
    point_at(rp, c0 + 40, c1, (0.5, -1.0, 1.0), side="R", ease=5)
    rp.expr(c0 + 8, "worried"); rp.brow(c0 + 10, 1.0); rp.look(c0 + 10, sp, 1.0); rp.look(c0 + 42, (0.5, 0.0, 1.0), 0.8)
    sp.look(c0 + 18, rp, 0.8); sp.expr(c0 + 36, "worried"); sp.blink(c0 + 26)
    nod(sp, c0 + 50, 2, 8, 10)
    # ---- 060 Wick by the door hands Steve an AMBER lantern as a gift, smiling too wide
    d0, d1 = s60
    tele(wp, d0, (-0.35, 1.6), 118); tele(sp, d0, (0.9, 1.75), -90)       # Wick cheated 3/4 to the camera; tele(rp, d0, (1.75, 2.6), -110)
    gift = MK.lantern("gift_lantern_hand", 0.75, 16.0, 2.2)
    HOF = d0 + 44; GM = V((0.28, 1.68, 1.05))
    wp.grab([(d0, 1), (HOF + 4, 1), (HOF + 10, 0)], "R", lambda f: chest_pt(wp, f, 0.2, 0.3, 1.0).lerp(GM, smoother((f - d0 - 20) / 20.0)) + V((0, 0, 0.32)), pole=(-0.7, 0.3, -1.0))
    sp.grab([(HOF - 8, 0), (HOF, 1), (B.n, 1)], "R", lambda f: (GM if f < HOF + 6 else chest_pt(sp, f, 0.22, 0.32, 1.0).lerp(GM, 1.0 - smoother((f - HOF - 6) / 12.0))) + V((0, 0, 0.32)), pole=(-0.7, 0.3, -1.0))
    wp.expr(d0, "smile"); wp.expr(d0 + 30, "grin"); wp.look(d0, sp, 1.0)
    sp.expr(d0 + 10, "worried"); sp.look(d0 + 4, wp, 1.0); sp.look(HOF + 4, GM, 0.8); sp.expr(HOF + 10, "sleepy")
    rp.expr(d0, "scared"); rp.look(d0, wp, 1.0); shiver(rp, d0 + 6, d1, 1.2)
    keylight(B, st, {"059": 7, "060": 8}, side=1, rgb=(255, 180, 110)); keylight(B, ro, {"058": 12, "059": 9, "060": 6}, side=-1, rgb=(255, 180, 110))
    keylight(B, wk, {"057": 14, "060": 10}, side=1, rgb=(255, 170, 90))
    B.bake()
    interior(B, I)
    gpos = lambda f: (chest_pt(wp, f, 0.2, 0.3, 1.0).lerp(GM, smoother((f - d0 - 20) / 20.0)) if f < HOF else
                      (GM if f < HOF + 6 else chest_pt(sp, f, 0.22, 0.32, 1.0).lerp(GM, 1.0 - smoother((f - HOF - 6) / 12.0)))) + V((0, 0, 0.32))
    carry(gift, d0, B.n, lambda f: (gpos(f), (0, 0, 0)))
    key_vis(B, [gift], d0, B.n)
    # the flash: lightning through the windows + a hard cold light from the window that throws the shadow
    B.weather("057", rain=0.0, fog=0.004, lightning=((f_fl - a0) / 24.0,))
    fl = bpy.data.lights.new("a3_flash", "SPOT"); fl.spot_size = R(70); fl.color = (0.8, 0.86, 1.0); fl.shadow_soft_size = 0.02
    flo = link(bpy.data.objects.new("a3_flash", fl)); flo.location = (0.5, 0.6, 1.8); flo.rotation_euler = (R(-90 + 2), 0, R(180))
    key_energy(fl, [(1, 0.0), (f_fl, 2500.0), (f_fl + 2, 300.0), (f_fl + 3, 2200.0), (f_fl + 5, 0.0)], "CONSTANT")
    # cameras
    B.cam.move("057", (0.05, 3.35, 1.5), (0.1, 3.55, 1.52), (0.55, 6.0, 1.7), (0.55, 6.0, 1.75), 27, 29, 0, 0)      # Wick + the wall right behind him (shadow)
    B.cam.shake("057", (f_fl - a0) / 24.0, 0.03, 0.4)
    B.cam.move("058", (-0.75, 3.35, 1.95), (-0.8, 3.3, 1.95), (-1.75, 2.45, 1.85), (-1.75, 2.45, 1.85), 34, 36, 0, 0)
    B.cam.move("059", (0.35, 2.5, 1.7), (0.25, 2.55, 1.7), (-1.9, 3.2, 1.55), (-1.9, 3.2, 1.55), 26, 28, 0, 0)
    B.cam.handheld("059", 0.004, 0.2, seed=59)
    B.cam.move("060", (0.45, 2.95, 1.62), (0.42, 2.85, 1.62), (-0.3, 1.62, 1.45), (-0.28, 1.62, 1.47), 34, 36, 0, 0)    # single on Wick: the too-wide smile + the lantern handed out of frame
    B.cam.handheld("060", 0.003, 0.15, seed=60)
    hardcuts(B); notes_check(B)


# =================================================================== 061  outside: they walk away; the eye in the window
@block("061", name="A3_exit")
def A3_exit(B):
    I = hut_base(B, inside=False, rain=0.55)
    if C.bpy is None: return
    a0, a1 = B.range("061")
    door_cut(B, I)
    st, sp = B.cast("steve", (0.7, -1.4), 0); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (-0.2, -1.0), 0)
    gift = MK.lantern("gift_lantern_hand", 0.75, 16.0, 2.2); MK.hold_lantern(st, gift, "R")
    sp.pose_layer([(1, 1), (B.n, 1)], lambda f: {"armR.fwd": 24, "armR.elbow": 46, "armR.abd": 8})
    lamp, lens, L = helmet_lamp(B, ro, [(1, 1)])
    walk_to(sp, a0 + 1, (3.4, -4.4), 1.45); walk_to(rp, a0 + 1, (2.6, -4.9), 1.45)
    sp.expr(a0, "sleepy"); rp.expr(a0, "worried"); rp.look(a0 + 30, (-1.5, 0.0, 1.8), 0.8)
    wk, wp, _ = wick_cast(B, (-1.5, 1.45), 0, lantern=False)
    wp.look(1, sp, 1.0); wp.expr(1, "smirk")
    # face in shadow except one amber eye glint
    px = wk.px
    gm = emis("a3_eye_glint", (255, 150, 40), 9.0)
    gl = boxes("a3_eye_glint", [((0, 0, 0), (2.4 * px, 0.4 * px, 1.8 * px), gm)], shadow=False)
    attach(gl, wk, "head", (-1.5 * px, -4.2 * px, 28.0 * px))
    key_sock(gm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(1, 0.0), (a0 + 30, 0.0), (a0 + 36, 9.0)], "LINEAR")
    for nm in ("winL",):
        lt = I["lights"].get(nm)
        if lt: key_energy(lt, [(1, 10.0)])
    keylight(B, wk, {"061": 28}, side=1, rgb=(255, 150, 70)); keylight(B, st, {"061": 20}, side=1, rgb=(255, 170, 90)); keylight(B, ro, {"061": 12}, side=-1, rgb=(190, 205, 240))
    B.bake()
    B.weather("061", rain=0.55, fog=0.015, lightning=(2.4,))
    t61 = 2.0
    B.cam.move("061", (3.3, -7.6, 1.5), (3.25, -7.3, 1.52), (1.4, -2.6, 1.5), (2.4, -3.8, 1.5), 26, 28, -2, -2, t0=0.0, t1=t61)
    B.cam.move("061", (-0.95, -2.9, 1.66), (-1.05, -2.6, 1.66), (-1.38, 1.26, 1.6), (-1.38, 1.26, 1.6), 50, 58, -3, -3, t0=t61)
    seg_cuts(B, "061", [t61])
    shot_light(B, "a3_exit_moon", (1.0, -8.0, 4.5), {"061": 160}, (150, 170, 235), 0.4)
    shot_light(B, "a3_exit_wickface", (-1.3, 1.1, 1.75), {"061": 10}, (255, 150, 70), 0.15)            # a dim amber on Wick's face behind the glass
    B.cam.handheld("061", 0.004, 0.2, seed=61)
    hardcuts(B); notes_check(B)
