"""ACT A1 - VILLAGE, NEXT MORNING (shots 009-031, global 360-2375): Kai is missing; the legend of the white eyes.
Sets: sets35.village (grey drizzle dawn), sets35.steve_interior (018-019). Helpers: act_A_lib.py."""
import math, random
import common as C
from common import block, black, caption, fade
from act_A_lib import *

DAWN_RAIN = 0.32


def village_base(B, rain=DAWN_RAIN, fog=0.010, grade="dawn"):
    """village set + grey-drizzle weather + a soft cold sky fill for faces. returns SetInfo"""
    I = B.set("village")
    if C.bpy is None: return I
    B.sets.make_wet(I)
    wx_init(B, (0, 30, 8), (150, 190, 18), (150, 158, 172))
    for s in B.shots: B.weather(s, rain=rain, fog=fog, wind=0.25)
    B.grade(grade)
    return I


# =================================================================== 009-010  street crane + notice board
@block("009-010", name="A1_street_board")
def A1_street_board(B):
    I = village_base(B)
    a0, a1 = B.range("009"); b0, b1 = B.range("010")
    # loose shutter on Grandpa's window knocking in the wind (rotate the hinge empty)
    sh = I["props"]["shutter"]; z0 = sh.rotation_euler.z
    keys = [(1, z0)]
    f = 6
    while f < B.n:
        keys += [(f, z0 + R(38)), (f + 5, z0 + R(4)), (f + 7, z0 + R(10)), (f + 10, z0)]
        f += 22
    key_val(sh, "rotation_euler", [(k, v) for k, v in keys], index=2)
    # rain running down the poster paper (thin wet streaks sliding down)
    wet = emis("actA_drip", (180, 196, 220), 0.6)
    r = random.Random(4)
    for i in range(9):
        x = r.choice((3.35, 4.65)) + r.uniform(-0.3, 0.3)
        d = boxes("drip_%d" % i, [((0, 0, 0), (0.012, 0.006, 0.07), wet)], shadow=False)
        t0 = b0 + r.randint(-10, 40); dur = r.randint(30, 60); z_a = 2.32; z_b = 1.38
        key_val(d, "location", [(1, (x, 12.905, z_a)), (max(2, t0), (x, 12.905, z_a)), (t0 + dur, (x, 12.905, z_b))], interp="LINEAR")
        key_vis(B, [d], max(2, t0), t0 + dur)
    # 009: wide crane-down over the grey street (<=1.9 s), then cut to Steve walking down it toward the notice board
    st, sp = B.cast("steve", (1.3, 15.9), 0); compass_on_chest(B, st)
    t9 = 1.9; f9 = B.f("009", t9)
    fw9 = walk_to(sp, f9 - 6, (2.55, 12.1), 1.35)
    sp.expr(1, "worried"); sp.look(f9, (4.0, 12.9, 1.8), 0.6); sp.blink(f9 + 10)
    sp.accent({"chest.pitch": [(1, 6), (B.n, 6)]})                                     # hunched against the rain
    sp.turn(fw9, fw9 + 8, 135)
    keylight(B, st, {"009": 9, "010": 0}, side=1)
    key_vis(B, C.char_objects(st) + [o for o in bpy.data.objects if o.name.startswith("steve_compass")], 1, b0)
    B.bake()
    B.cam.crane("009", (2.8, -14.0, 13.0), (2.4, -10.5, 7.0), (-0.5, 22.0, 3.0), (-0.5, 20.0, 1.8), 22, 22, 0, 0, ease="out", t0=0.0, t1=t9)
    B.cam.move("009", (1.6, 10.3, 1.55), (1.65, 10.5, 1.55), (1.5, 15.3, 1.6), (2.0, 13.6, 1.6), 30, 34, 0, 0, t0=t9)
    B.cam.handheld("009", 0.008, 0.15, seed=9)
    seg_cuts(B, "009", [t9])
    # 010: notice board push-in (MISSING: Mo + the new one, Kai)
    B.cam.push("010", (4.25, 8.0, 1.65), (4.0, 13.0, 1.85), 1.9, 30, 36, roll=-1.5)
    B.cam.handheld("010", 0.006, 0.2, seed=10)
    hardcuts(B)


fade("009", "in", 12)


# =================================================================== 011-012  Steve at Kai's door, peeks into the room
@block("011-012", name="A1_kai_door")
def A1_kai_door(B):
    I = village_base(B)
    if C.bpy is None: return
    a0, a1 = B.range("011"); b0, b1 = B.range("012")
    door = I["marks"]["kai_door"]; win = I["marks"]["kai_window_peek"]
    I["lights"]["kai_room"].data.energy = 55                              # Kai's room readable through the glass
    st, sp = B.cast("steve", (door[0] + 1.0, door[1] - 1.4), 50)
    cp, cord = compass_on_chest(B, st)
    stand = (door[0] - 0.42, door[1] - 0.6)                               # just south of the door, knocks with the LEFT fist
    fw = walk_to(sp, a0 + 1, stand, 1.3)
    sp.turn(fw + 1, fw + 8, -90)
    sp.expr(a0, "worried"); sp.look(a0, (door[0] - 1.0, door[1], 1.5))
    f = knock(sp, fw + 9, 3, "L", (door[0] - 0.88, door[1] - 0.12, 1.34))
    sp.look(f + 1, (win[0] - 1.0, win[1], 1.6), 0.4); sp.expr(f + 1, "worried")      # glance at the dark window (nobody)
    sp.accent({"spine.pitch": [(f, 0), (f + 4, 4), (f + 10, 0)]})
    ft = min(f + 6, a1 - 12)
    sp.look(ft - 2, (1.0, 75.0, 2.5), 1.0); sp.expr(ft, "scared")                      # turns to the forest (north) = toward the camera
    sp.turn(ft, min(ft + 10, a1 - 2), 170)
    # 012: at the window (teleport on the cut), peeks in; reverse angle from inside Kai's room
    peek = (win[0] + 0.05, win[1] + 0.05)
    tele(sp, b0, peek, -90)
    sp.look(b0, (-9.0, win[1] + 1.0, 1.5), 0.9); sp.expr(b0, "worried")
    sp.crouch([(b0, 0.3), (b0 + 12, 0.5), (b1 - 10, 0.55), (b1, 0.5)], depth=1.4, lean=10)
    sp.look(b0 + 30, (-10.0, win[1] + 2.0, 1.7), 1.0); sp.expr(b0 + 34, "shock")
    sp.accent({"head.pitch": [(b0 + 30, 0), (b0 + 38, -4), (b1, -3)], "head.roll": [(b0 + 50, 0), (b0 + 60, 6), (b1, 5)]})
    sp.blink(b0 + 22); sp.blink(b0 + 72)
    keylight(B, st, {"011": 16, "012": 14}, side=1)
    # Kai's crayon drawings (readable): trees + the amber light; one has two white eyes, two have a little kid walking to it
    for i, (y, k) in enumerate(((31.4, 0), (32.4, 1), (33.4, 2), (34.4, 3))):
        dq = image_plane("actA_kai_drawing%d" % i, "kai_drawing%d.png" % k, (0.66, 0.66), emit=0.15)
        dq.location = (-9.975, y, 1.6 + 0.25 * (i % 2)); dq.rotation_euler = (R(90), 0, R(90))
    B.bake()
    B.cam.dolly("011", (-4.2, 36.4, 1.62), (-4.62, 35.65, 1.62), (-4.6, 32.9, 1.5), (-4.75, 32.9, 1.55), 30, 34, -2, -2)      # ends on the wall line: his profile at the door       # from the north: profile knock, then he turns to the forest = to us
    B.cam.handheld("011", 0.008, 0.25, seed=11)
    # 012: inside Kai's empty room: Steve's worried face in the window, then pan to the wall of amber drawings, push in
    wpt = (win[0] + 0.2, win[1] + 0.02, 1.42)
    B.cam.static("012", (-7.85, win[1] + 0.12, 1.5), wpt, 30, 0, t1=1.35)
    B.cam.move("012", (-8.35, 32.2, 1.78), (-8.8, 32.5, 1.82), (-10.0, 32.3, 1.84), (-10.0, 32.4, 1.84), 34, 44, 0, -2, ease="out", t0=1.35)   # hard cut to the drawings
    B.cam.static("012", (-7.85, win[1] + 0.05, 1.5), wpt, 34, 0, t0=3.0)                                 # back to his face: he understands
    seg_cuts(B, "012", [1.35, 3.0])
    shot_light(B, "actA_drawings_key", (-8.6, win[1] + 1.2, 2.3), {"012": 30.0}, rgb=(255, 236, 210), radius=0.3)
    B.cam.handheld("012", 0.004, 0.2, seed=12)
    B.weather("012", rain=0.0)
    hardcuts(B); notes_check(B)


# =================================================================== shared forest-edge pieces (013-014, 016-017, 020-021)
def edge_props(B, I):
    """Kai's camera prop (+ screen frames) replacing the set's plain mud camera. returns dict"""
    I["props"]["kai_camera"].hide_render = True; I["props"]["kai_camera"].hide_viewport = True
    kc, rec = kai_camera_prop("kai_cam")
    files = ["scr_amber0.png", "scr_amber1.png", "scr_eyes0.png", "scr_eyes1.png", "scr_eyes2.png",
             "scr_static0.png", "scr_static1.png", "scr_static2.png", "scr_hand.png"]
    scr = screen_planes("kai_scr", files, (0.128, 0.096))
    for o in scr:                                                   # flip-out screen on the back (+y local), facing the holder
        o.parent = kc; o.location = (0, 0.041, 0.0); o.rotation_euler = (0, 0, R(180))
    return dict(cam=kc, rec=rec, scr=scr)


def rec_blink(B, rec, f0, f1, per=12):
    b = rec.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; keys = []
    f = f0
    while f <= f1: keys += [(f, 7.0), (f + per // 2, 0.4)]; f += per
    key_sock(b, keys, "CONSTANT")


# =================================================================== 013-014  the camera in the mud; Rocky arrives
@block("013-014", name="A1_edge_find")
def A1_edge_find(B):
    I = village_base(B)
    if C.bpy is None: return
    a0, a1 = B.range("013"); b0, b1 = B.range("014")
    E = edge_props(B, I); kc = E["cam"]; kc.scale = (1.35, 1.35, 1.35)
    CAMP = (1.25, 61.15)
    st, sp = B.cast("steve", (-3.6, 61.55), -90)
    cp, cord = compass_on_chest(B, st)
    stop = (0.35, 60.85)
    fw = walk_to(sp, a0 + 1, stop, 1.45)
    sp.look(a0, (6.0, 62.0, 1.0), 0.6); sp.expr(a0, "worried")
    sp.look(fw - 22, (CAMP[0], CAMP[1], 0.05), 1.0); sp.expr(fw - 18, "oh")      # spots something in the mud
    face_to(sp, fw + 1, fw + 7, CAMP)
    sp.take(fw + 4, 1.1); sp.expr(fw + 6, "shock"); sp.brow(fw + 6, 0.8)
    sp.crouch([(fw + 10, 0), (a1 - 2, 0.9), (b0 + 4, 1.0), (b0 + 16, 0)], depth=5.0, lean=26)
    # 014: he has the camera (picked up across the cut), stands up holding it in both hands, red dot blinking
    tgt = hands_in_front(sp, [(b0 - 1, 0), (b0, 1), (b1, 1)], z=None, fwd=0.30, sep=0.085)
    sp.look(b0, (CAMP[0], CAMP[1] + 0.2, 0.9), 0.9); sp.expr(b0, "worried")
    ro, rp = B.cast("rocky", (1.4, 53.6), 0)
    umb = umbrella(); follow_hand(umb, ro, "R", (0, 0, -0.02))
    rp.pose_layer([(1, 1), (B.n, 1)], UMB_POSE)
    rstop = (1.75, 58.2)
    fr = walk_to(rp, b0 + 1, rstop, 2.4, run=True)
    rp.expr(b0, "smile"); rp.look(b0, sp, 0.8)
    rp.look(fr - 2, (1.0, 78.0, 6.0), 1.0); rp.expr(fr, "oh")                        # looks up at the dark forest
    rp.take(fr + 2, 1.2); rp.expr(fr + 6, "scared"); rp.brow(fr + 6, 0.9)
    fb = rp.cur_pos
    rp.walk(fr + 12, fr + 30, (fb.x + 0.1, fb.y - 0.95), ts=8.5, face=False)         # two steps back
    shiver(rp, fr + 12, b1, 1.6)
    keylight(B, st, {"013": 9, "014": 7}, side=1)
    keylight(B, ro, {"014": 12}, side=-1)
    B.bake()
    carry(kc, 1, b0 - 1, lambda f: ((CAMP[0], CAMP[1], 0.06), (0, 12, 30)))
    carry(kc, b0, B.n, held(sp, 0.0, 0.30 + 0.02, 17 * st.px, 0, 0, 0))
    rec_blink(B, E["rec"], 1, B.n)
    switch_frames(B, E["scr"], [(1, None)])
    B.cam.move("013", (3.1, 60.2, 0.7), (3.35, 59.85, 1.2), (-1.2, 61.4, 0.95), (0.85, 61.0, 0.62), 24, 26, 2, 1)
    B.cam.handheld("013", 0.008, 0.25, seed=13)
    B.cam.move("014", (2.6, 62.35, 1.7), (2.45, 62.15, 1.7), (0.0, 59.4, 1.45), (-0.2, 59.6, 1.5), 26, 28, 0, 0)
    B.cam.handheld("014", 0.008, 0.3, seed=14)
    hardcuts(B); notes_check(B)


# =================================================================== 015  the village boards up
@block("015", name="A1_boarding")
def A1_boarding(B):
    I = village_base(B)
    if C.bpy is None: return
    a0, a1 = B.range("015")
    # villager 1 boards the west window (-6,43) [outer wall face x=-5]; villager 2 the east window (8,31) [face x=8]
    pmat = FLAT("actA_plank", (104, 76, 46), 0.8); hmat = FLAT("actA_hammer", (40, 40, 44), 0.4)
    jobs = [("villager1", "grandpa", (-4.48, 43.5), -90, -4.97, 43.5, -1, 3),
            ("villager2", "grandpa", (7.48, 31.5), 90, 7.97, 31.5, 1, 9)]
    for (nm, kind, pos, yw, wx, wy, sd, seed) in jobs:
        ch, pf = B.cast(kind, pos, yw, name=nm); silhouette(ch, (66, 62, 72) if nm == "villager1" else (122, 112, 128)); keylight(B, ch, (14 if nm == "villager1" else 34), side=-1, rgb=(255, 190, 120))   # background villagers (not Grandpa clones)
        plank = boxes(nm + "_plank", [((0, 0, 0), (0.05, 1.05, 0.17), pmat)])
        place_static(plank, (wx - 0.025 * sd, wy, 1.48))
        plank2 = boxes(nm + "_plank2", [((0, 0, 0), (0.05, 1.05, 0.17), pmat)])     # already nailed, lower
        place_static(plank2, (wx - 0.025 * sd, wy, 1.18), (0, 0, 0))
        # left hand presses the plank to the wall (left of centre seen from the villager)
        lp = V((wx - 0.06 * sd, wy + 0.28 * sd, 1.5))
        pf.grab([(1, 1), (B.n, 1)], "L", (lambda f, lp=lp: lp), pole=(0.8, 0.2, -1.0))
        ham = boxes(nm + "_hammer", [((0, 0, -0.10), (0.032, 0.032, 0.24), hmat), ((0, 0, -0.22), (0.13, 0.05, 0.05), hmat)])
        follow_hand(ham, ch, "R", (0, 0, 0))
        ph = seed * 0.7
        def swing(f, ph=ph):
            u = max(0.0, math.sin(f * 0.55 + ph)); return {"armR.fwd": 62 + 50 * u ** 0.7, "armR.elbow": 28 + 62 * u, "armR.abd": 12,
                                                         "chest.yaw": 6 * u, "head.pitch": 4 * u}
        pf.pose_layer([(1, 1), (B.n, 1)], swing)
        pf.look(1, (wx, wy, 1.45), 1.0)
    # mother + kid hurry into the house at mo_door (door voxel (8,39): x 8..9, y 39..40), the door slams
    cut_faces(bpy.data.objects["village_world"], (7.96, 38.99, 0.01), (9.04, 40.01, 2.01))
    dmat = FLAT("actA_door", (96, 70, 44), 0.8); kmat = FLAT("actA_knob", (40, 40, 40), 0.4)
    hinge = link(bpy.data.objects.new("mo_door_hinge", None)); hinge.location = (8.02, 39.02, 0.0)
    dp = boxes("mo_door_panel", [((0.03, 0.48, 1.0), (0.07, 0.95, 1.98), dmat), ((-0.03, 0.82, 0.95), (0.05, 0.07, 0.07), kmat)])
    dp.parent = hinge
    mom, pm = B.cast("kai", (6.2, 36.7), 141, name="mother"); silhouette(mom, (118, 104, 122)); keylight(B, mom, 70, side=1)   # anonymous villagers (not Kai/Mo)
    kid, pk = B.cast("mo", (6.6, 36.4), 141, name="kid"); silhouette(kid, (140, 118, 96)); keylight(B, kid, 60, side=1)
    fk = walk_to(pk, a0 + 1, (7.55, 39.2), 2.2, run=True)
    fm = walk_to(pm, a0 + 1, (7.05, 39.55), 2.25, run=True)
    pm.grab([(a0, 1), (fm - 2, 1), (fm + 4, 0), (B.n, 0)], "L", lambda f: chest_pt(pk, f, 0.0, -0.06, 29 * pk.ch.px), pole=(0.6, 0.4, -1.0))
    pm.look(a0, (1.0, 70.0, 2.0), 0.8); pm.look(a0 + 22, (8.5, 39.5, 1.2), 0.9)
    pk.look(a0, (1.0, 70.0, 2.0), 1.0); pk.expr(a0, "scared"); pm.expr(a0, "scared")
    fki = walk_to(pk, fk, (9.3, 39.5), 2.4, run=True); fin = walk_to(pm, max(fm, fk + 5), (9.25, 39.5), 2.4, run=True)
    t_open, t_shut = fk - 14, max(fin, fki) + 2
    key_val(hinge, "rotation_euler", [(1, 0.0), (t_open, 0.0), (t_open + 7, R(-96)), (t_shut, R(-96)), (t_shut + 4, R(3)), (t_shut + 7, 0.0)], index=2)
    key_vis(B, C.char_objects(mom), 1, t_shut + 2); key_vis(B, C.char_objects(kid), 1, t_shut + 2)
    for (nm, loc) in (("win2", (8.7, 31.5, 1.5)), ("win1", (8.7, 41.5, 1.5)), ("hall", (9.6, 39.5, 1.3))):
        lt = shot_light(B, "actA_" + nm, loc, {"015": 140.0}, rgb=(255, 170, 90), radius=0.3)
    B.bake()
    # 3/4 front on the mother + kid running for their door (lit doorway behind them); villager 2 hammering at the left
    t15 = min(2.6, (t_shut + 6 - a0) / 24.0)
    B.cam.move("015", (5.55, 40.7, 1.45), (5.65, 40.6, 1.45), (7.3, 38.2, 1.1), (8.6, 39.45, 1.15), 26, 28, 1, 0, t0=0.0, t1=t15)    # they run past us into the lit door; it slams
    B.cam.move("015", (5.9, 32.6, 1.7), (5.95, 32.5, 1.7), (7.6, 31.6, 1.5), (7.6, 31.55, 1.5), 30, 32, 0, 0, t0=t15)       # the neighbour nails another board
    shot_light(B, "actA_v2fill", (6.1, 32.7, 2.3), {"015": 70.0}, rgb=(200, 210, 240), radius=0.4)       # the neighbour nails another board
    seg_cuts(B, "015", [t15])      # side-on: they dash into the lit door, it slams; the neighbour keeps hammering
    B.cam.handheld("015", 0.008, 0.25, seed=15)
    hardcuts(B); notes_check(B)


UMB_POSE = lambda f: {"armR.fwd": 96, "armR.elbow": 92, "armR.abd": 14, "armR.twist": 0}


# =================================================================== 016-017  the last clip; the compass on the wrist
STEVE_E = (0.3, 60.2)          # Steve at the forest edge reviewing the clip (facing south, the forest behind him)
ROCKY_E = (-0.78, 60.65)
HOLD = dict(rt=0.16, fwd=0.46, z=0.95, tilt=70)   # the clip is held low toward Rocky, screen tilted up -> reads from above


def edge_pair(B, I, rocky=True):
    E = edge_props(B, I); kc = E["cam"]; kc.scale = (1.35, 1.35, 1.35)
    st, sp = B.cast("steve", STEVE_E, 0)
    cp, cord = compass_on_chest(B, st)
    out = dict(E=E, kc=kc, st=st, sp=sp, cp=cp, cord=cord)
    if rocky:
        ro, rp = B.cast("rocky", ROCKY_E, 20)
        umb = umbrella(); follow_hand(umb, ro, "R", (0, 0, -0.02))
        rp.pose_layer([(1, 1), (B.n, 1)], UMB_POSE)
        out.update(ro=ro, rp=rp, umb=umb)
    return out


def hold_camera(sp, kc, keys_both, sep=0.19, right_keys=None, rt=HOLD["rt"], fwd=HOLD["fwd"], z=HOLD["z"]):
    """Steve holds Kai's camera in front of him (centre rt/fwd/z). left hand always; right hand per right_keys"""
    sp.grab(keys_both, "L", lambda f: chest_pt(sp, f, rt - sep, fwd, z), pole=(0.7, 0.3, -1.0))
    sp.grab(right_keys or keys_both, "R", lambda f: chest_pt(sp, f, rt + sep, fwd, z), pole=(-0.7, 0.3, -1.0))
    return lambda f: chest_pt(sp, f, rt, fwd + 0.012, z)


@block("016-017", name="A1_screen")
def A1_screen(B):
    I = village_base(B)
    if C.bpy is None: return
    a0, a1 = B.range("016"); b0, b1 = B.range("017")
    P = edge_pair(B, I); st, sp, ro, rp, kc = P["st"], P["sp"], P["ro"], P["rp"], P["kc"]
    cc = hold_camera(sp, kc, [(1, 1), (B.n, 1)], right_keys=[(1, 1), (b0 + 2, 1), (b0 + 8, 0), (B.n, 0)])
    SC = (STEVE_E[0] - HOLD["rt"], STEVE_E[1] - HOLD["fwd"], HOLD["z"])
    sp.look(1, SC, 0.35); rp.look(1, SC, 1.0)
    rp.accent({"spine.pitch": [(1, 6), (B.n, 6)], "neck.pitch": [(1, 8), (B.n, 8)]})
    t_eyes, t_stat = a0 + 46, a0 + 80
    sp.expr(1, "worried"); rp.expr(1, "worried")
    sp.expr(t_eyes + 2, "scared"); rp.expr(t_eyes + 1, "eek"); rp.take(t_eyes + 1, 1.3)   # no sp.take: the insert camera sits between Steve's arms - his jolt swept an arm over the lens (black frame g1017)
    sp.accent({"head.pitch": [(t_eyes + 2, 0), (t_eyes + 5, -7), (t_eyes + 14, 0)]})
    shiver(rp, t_eyes + 6, a1, 1.2)
    sp.blink(a0 + 20); rp.blink(a0 + 30)
    sp.accent({"head.pitch": [(a0, -4), (a0 + 30, -6), (t_eyes, -5), (t_eyes + 6, -1), (B.n, -2)]})
    # 017: Steve pauses (right thumb press), then lifts his own compass beside the screen
    rp.expr(b0, "scared")
    sp.expr(b0, "scared"); sp.expr(b0 + 26, "shock"); sp.brow(b0 + 26, 0.9)
    cmp2 = B.sets.compass_prop("steve_compass_held", 0.11, -1.9, cord=False)["root"]
    cord2 = boxes("steve_cord_held", [((0, 0.16, 0.012), (0.012, 0.22, 0.012), FLAT("cmp_cord", (50, 38, 28), 0.8))], shadow=False)
    cord2.parent = cmp2
    key_vis(B, [P["cp"]["root"]] + list(P["cp"]["root"].children), 1, b0)                  # chest compass -> hand
    key_vis(B, [cmp2] + list(cmp2.children), b0, B.n)
    lift0, lift1 = b0 + 8, b0 + 22
    def cpos(f):
        u = smoother(max(0.0, min(1.0, (f - lift0) / (lift1 - lift0))))
        z = 0.80 + (0.98 - 0.80) * u + 0.006 * math.sin(f * 0.5) * u                 # little pendulum sway
        return chest_pt(sp, f, HOLD["rt"] + 0.23 + 0.05 * (1 - u), HOLD["fwd"] - 0.03, z + 0.06)
    sp.grab([(b0, 0), (lift0, 1), (B.n, 1)], "R", lambda f: cpos(f) + V((0, 0, -0.14)), pole=(-0.7, 0.3, -1.0))          # compass resting on his palm
    keylight(B, st, {"016": 6, "017": 4}, side=1); keylight(B, ro, {"016": 6}, side=-1)
    scr = shot_light(B, "actA_scrglow", (STEVE_E[0], STEVE_E[1] - 0.5, 1.2), {"016": 2.0, "017": 2.0}, rgb=(190, 210, 255), radius=0.1)
    B.bake()
    carry(kc, 1, B.n, lambda f: (cc(f), (HOLD["tilt"], 0, sp.Y(f))))
    carry(cmp2, b0, B.n, lambda f: (cpos(f), (90 - HOLD["tilt"], 0, sp.Y(f) + 180)))
    rec_blink(B, P["E"]["rec"], 1, B.n)
    seq = [(1, 0)]
    for f in range(4, t_eyes, 9): seq.append((f, 1 if (f // 9) % 2 else 0))
    seq += [(t_eyes, 2), (t_eyes + 5, 3), (t_eyes + 11, 4), (t_eyes + 17, 3), (t_eyes + 24, 4)]
    for k, f in enumerate(range(t_stat, b0 + 10, 3)): seq.append((f, 5 + k % 3))
    seq.append((b0 + 10, 8))
    switch_frames(B, P["E"]["scr"], seq)
    # screen insert: camera on the screen normal, between the screen and Steve's chest (his thumbs + the glow)
    def snorm(f):
        t = R(HOLD["tilt"]); y = R(sp.Y(f)); c = math.cos(t)
        return V((-c * math.sin(y), c * math.cos(y), math.sin(t)))
    # 016 intercut: 3/4 two-shot (they look down at the clip) -> clean screen insert (eyes rush) -> faces react
    tA, tB = 1.3, (t_eyes + 30 - a0) / 24.0
    B.cam.move("016", (1.45, 58.35, 1.55), (1.35, 58.5, 1.55), (-0.15, 60.3, 1.35), (-0.15, 60.3, 1.4), 28, 30, 0, 0, t0=0.0, t1=tA)
    cm = cc(a0 + 40); nm = snorm(a0 + 40)
    B.cam.move("016", cm + nm * 0.34, cm + nm * 0.31, cm, cm, 74, 78, 0, -2, t0=tA, t1=tB)
    B.cam.move("016", (0.95, 58.75, 1.62), (0.9, 58.85, 1.62), (0.05, 60.3, 1.6), (0.0, 60.35, 1.62), 34, 38, 0, 0, t0=tB)
    B.cam.handheld("016", 0.002, 0.2, seed=16)
    seg_cuts(B, "016", [tA, tB])
    # 017: insert of the paused frame with his compass lifted beside it -> Steve's shocked face
    c1 = cc(b0 + 30); n1 = snorm(b0 + 30)
    side = chest_pt(sp, b0, 1.0, 0, 0) - chest_pt(sp, b0, 0, 0, 0)           # toward his right (where the compass comes up)
    tP, tC = 1.0, 2.5
    c1s = cc(b0 + 4); n1s = snorm(b0 + 4)
    B.cam.move("017", c1s + n1s * 0.33, c1s + n1s * 0.31, c1s, c1s, 64, 66, 0, 0, t0=0.0, t1=tP)                   # the paused frame (clean)
    B.cam.move("017", (-0.55, 58.85, 1.35), (-0.5, 58.95, 1.38), (0.12, 59.75, 1.2), (0.12, 59.75, 1.28), 32, 34, 0, 0, t0=tP, t1=tC)  # compass up beside it, face above
    B.cam.move("017", (1.0, 59.0, 1.6), (0.92, 59.12, 1.62), (0.2, 60.25, 1.55), (0.2, 60.25, 1.6), 38, 44, 0, 0, t0=tC)
    B.cam.handheld("017", 0.002, 0.15, seed=17)
    seg_cuts(B, "017", [tP, tC])
    hardcuts(B); notes_check(B)


# =================================================================== 020-021  "THE EYES!" - Rocky hides behind Steve; empty field
@block("020-021", name="A1_rocky_scare")
def A1_rocky_scare(B):
    I = village_base(B)
    if C.bpy is None: return
    a0, a1 = B.range("020"); b0, b1 = B.range("021")
    P = edge_pair(B, I); st, sp, ro, rp, kc = P["st"], P["sp"], P["ro"], P["rp"], P["kc"]
    cc = hold_camera(sp, kc, [(1, 1), (B.n, 1)])
    sc = (STEVE_E[0] - HOLD["rt"], STEVE_E[1] - HOLD["fwd"], HOLD["z"])
    # 020 CU Rocky: points at the screen, mouth wide
    rp.look(1, sc, 1.0); rp.expr(1, "scared"); rp.expr(a0 + 6, "eek"); rp.take(a0 + 4, 1.4); rp.brow(a0 + 6, 1.0)
    point_at(rp, a0 + 6, a1 + 1, sc, side="L", ease=5)
    shiver(rp, a0 + 8, a1, 1.6)
    sp.look(1, sc, 1.0); sp.expr(1, "scared")
    # 021: Rocky has ducked behind Steve's back; Steve turns round to the forest: nothing. Rocky stands, embarrassed
    tele(rp, b0, (STEVE_E[0] + 0.05, STEVE_E[1] - 1.05), 180)
    rp.crouch([(b0 - 1, 0), (b0, 1.0), (b0 + 40, 1.0), (b0 + 56, 0.0)], depth=7.0, lean=34)
    rp.look(b0, (STEVE_E[0], 75.0, 1.4), 1.0); rp.expr(b0, "scared")
    sp.turn(b0 + 4, b0 + 16, 180); sp.look(b0 + 4, (STEVE_E[0], 75.0, 1.5), 1.0); sp.expr(b0 + 4, "worried")
    sp.expr(b0 + 30, "neutral")
    look_around(sp, b0 + 20, b0 + 44, [(-6.0, 72.0, 1.4), (6.0, 72.0, 1.4)], 1.0)
    sp.turn(b0 + 50, b0 + 62, 0); sp.look(b0 + 50, rp, 1.0); sp.expr(b0 + 56, "smirk")
    rp.expr(b0 + 42, "phew"); rp.expr(b0 + 58, "smile")
    rp.look(b0 + 56, sp, 0.9)
    rp.grab([(b0 + 54, 0), (b0 + 62, 1), (b1, 1)], "L", lambda f: chest_pt(rp, f, -0.2, -0.05, 2.05) + V((0, 0, 0.03 * math.sin(f * 0.9))), pole=(0.5, 0.2, -1.0))   # scratches head
    rp.accent({"head.roll": [(b0 + 58, 0), (b0 + 64, 8), (b0 + 70, 3), (b0 + 76, 8)]})
    keylight(B, st, {"020": 4, "021": 8}, side=1); keylight(B, ro, {"020": 12, "021": 9}, side=-1)
    B.bake()
    carry(P["kc"], 1, B.n, lambda f: (cc(f), (HOLD["tilt"], 0, sp.Y(f))))
    rec_blink(B, P["E"]["rec"], 1, B.n)
    switch_frames(B, P["E"]["scr"], [(1, 8)])
    B.cam.push("020", (ROCKY_E[0] - 0.45, ROCKY_E[1] - 2.1, 1.85), (ROCKY_E[0] + 0.15, ROCKY_E[1], 1.75), 0.3, 30, 33, roll=3.0)
    B.cam.shake("020", 0.25, 0.02, 0.4)
    B.cam.move("021", (3.4, 59.4, 1.55), (3.25, 59.75, 1.5), (0.3, 59.9, 1.25), (0.3, 60.1, 1.3), 26, 27, 0, 0)
    B.cam.handheld("021", 0.006, 0.2, seed=21)
    hardcuts(B); notes_check(B)


# =================================================================== 018-019  Steve's room: the old poster, the photo; fist on the compass
@block("018-019", name="A1_steve_room")
def A1_steve_room(B):
    I = B.set("steve_interior")
    if C.bpy is None: return
    B.grade("dawn")
    a0, a1 = B.range("018"); b0, b1 = B.range("019")
    ph = I["props"]["photo"]
    ph.location.z -= 0.36                                     # frame hangs at z 1.49 (in reach)
    PH = V((0.06, 4.3, 1.49))
    st, sp = B.cast("steve", (2.7, 1.5), -50)
    cp, cord = compass_on_chest(B, st)
    stand = (0.5, 4.22)
    fw = walk_to(sp, a0 + 1, stand, 1.7)
    sp.turn(fw, fw + 6, -90)
    sp.look(a0, (0.0, 2.6, 2.0), 0.9); sp.expr(a0, "sad")                    # the MISSING poster
    sp.look(fw + 4, (0.0, 4.3, 1.5), 1.0)
    g0, g1 = fw + 10, fw + 18                                                # hands reach the frame
    lift0, lift1 = g1 + 6, g1 + 26                                           # off the wall -> chest
    def pf(f):
        u = smoother(max(0.0, min(1.0, (f - lift0) / (lift1 - lift0))))
        if f < lift0: return PH
        tgt = chest_pt(sp, f, 0.0, 0.30, 1.18)
        return PH.lerp(tgt, u) + V((0.06 * math.sin(u * math.pi), 0, 0.05 * math.sin(u * math.pi)))
    sp.grab([(g0, 0), (g1, 1), (B.n, 1)], "L", lambda f: pf(f) + V((0.03, -0.27, 0)) if f < lift1 else chest_pt(sp, f, -0.22, 0.30, 1.18), pole=(0.7, 0.3, -1.0))
    sp.grab([(g0 + 2, 0), (g1 + 2, 1), (b0 + 10, 1), (b0 + 20, 0), (B.n, 0)], "R",
            lambda f: pf(f) + V((0.03, 0.27, 0)) if f < lift1 else chest_pt(sp, f, 0.22, 0.30, 1.18), pole=(-0.7, 0.3, -1.0))
    sp.turn(lift0 + 4, lift1 + 6, 90)
    sp.look(lift1 - 2, (1.1, 4.22, 1.05), 1.0)
    sp.expr(lift1, "sad"); sp.brow(lift1, -0.4)
    sp.accent({"head.pitch": [(lift1 - 6, 0), (lift1 + 4, 10), (a1, 12)], "chest.pitch": [(lift1, 0), (a1, 5)]})
    sp.blink(a0 + 40); sp.blink(lift1 + 20)
    # 019: right fist closes on the compass on his chest; looks at the window (forest); a tear; then resolve
    cpw = lambda f: chest_pt(sp, f, 0.0, 0.14, 17.6 * st.px)
    sp.grab([(b0 + 12, 0), (b0 + 22, 1), (B.n, 1)], "R", cpw, pole=(-0.7, 0.4, -1.0))
    sp.look(b0 + 18, (6.6, 7.0, 1.6), 0.8); sp.expr(b0 + 20, "sad")
    sp.accent({"head.pitch": [(b0, 12), (b0 + 20, -2), (B.n, -3)]})
    sp.expr(b0 + 52, "focus"); sp.brow(b0 + 52, -0.8); sp.blink(b0 + 46)
    sp.accent({"chest.pitch": [(b0 + 50, 5), (b0 + 58, -3), (B.n, -3)], "sq.chest": [(b0 + 50, 0), (b0 + 56, 0.04), (b0 + 64, 0)]})
    tear = boxes("steve_tear", [((0, 0, 0), (0.02, 0.01, 0.032), emis("actA_tear", (120, 180, 255), 1.4))], shadow=False)
    px = st.px
    attach(tear, st, "head", (2.2 * px, -4.25 * px, 26.0 * px))
    key_val(tear, "location", [(1, (2.2 * px, -4.25 * px, 26.0 * px)), (b0 + 30, (2.2 * px, -4.25 * px, 26.0 * px)),
                               (b0 + 50, (2.3 * px, -4.25 * px, 23.6 * px))], interp="LINEAR")
    key_vis(B, [tear], b0 + 30, b0 + 51)
    keylight(B, st, {"018": 30, "019": 26}, side=1, rgb=(205, 218, 245))
    shot_light(B, "a1_room_face", (1.5, 5.0, 2.1), {"018": 45}, (215, 225, 250), 0.4)
    B.bake()
    def photo_rot(f):
        if f < lift0: return (0, 0, 0)
        u = smoother(min(1.0, (f - lift0) / (lift1 - lift0)))
        return (0, -40 * u, 0)                               # tilts toward his face
    piv = link(bpy.data.objects.new("photo_pivot", None)); piv.location = PH
    bpy.context.view_layer.update()
    mw = ph.matrix_world.copy(); ph.parent = piv; ph.matrix_parent_inverse = piv.matrix_world.inverted(); ph.matrix_world = mw
    carry(piv, 1, B.n, lambda f: (pf(f), photo_rot(f)))
    t18 = 1.6
    B.cam.move("018", (1.4, 6.2, 1.65), (1.0, 5.9, 1.64), (1.0, 2.6, 1.7), (0.6, 3.6, 1.62), 24, 26, 0, 0, t0=0.0, t1=t18)      # the wall: MISSING poster + photo, he walks in
    B.cam.move("018", (0.42, 3.2, 1.62), (0.42, 3.3, 1.62), (0.22, 4.35, 1.5), (0.3, 4.3, 1.45), 28, 30, 0, 0, t0=t18)          # profile CU: his face beside the photo
    t18c = 2.42                                                            # he lifts the photo off the wall: from along the wall (north) = his face
    B.cam.move("018", (0.35, 5.0, 1.62), (0.36, 4.98, 1.6), (0.32, 4.2, 1.5), (0.33, 4.2, 1.45), 24, 25, 0, 0, t0=t18c)
    seg_cuts(B, "018", [t18, t18c])
    B.cam.handheld("018", 0.004, 0.15, seed=18)
    B.cam.move("019", (1.75, 5.0, 1.6), (1.65, 4.92, 1.6), (0.5, 4.22, 1.5), (0.5, 4.22, 1.52), 38, 44, 0, 0)
    B.cam.handheld("019", 0.003, 0.12, seed=19)
    hardcuts(B); notes_check(B)


# =================================================================== 022-025  Grandpa's porch: the book, the slam, the rule
GP = (-4.3, 1.5)                 # Grandpa on his porch, facing the street (+x)
ST_P = (-2.5, 0.95)              # Steve in front of the porch
RO_P = (-2.3, 2.65)              # Rocky


def book_props(name="grandpa_book"):
    brown = FLAT("actA_book_cover", (92, 46, 30), 0.7); edge = FLAT("actA_book_edge", (226, 208, 168), 0.8)
    closed = boxes(name + "_closed", [((0, 0, 0), (0.24, 0.32, 0.07), brown), ((0.005, 0, 0), (0.22, 0.30, 0.055), edge)])
    opn = boxes(name + "_open", [((0, 0, -0.012), (0.47, 0.31, 0.02), brown)])
    page = image_plane(name + "_page", "book_page.png", (0.44, 0.275), emit=0.15, rough=0.9); page.parent = opn; page.location = (0, 0, 0.001)
    return closed, opn, page


@block("022-025", name="A1_porch")
def A1_porch(B):
    I = village_base(B, rain=0.26)
    if C.bpy is None: return
    s22, s23, s24, s25 = (B.range(s) for s in ("022", "023", "024", "025"))
    gr, gp = B.cast("grandpa", GP, 90)
    st, sp = B.cast("steve", (0.2, 4.6), -125); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (0.9, 5.9), -120)
    umb = umbrella(); follow_hand(umb, ro, "R", (0, 0, -0.02)); rp.pose_layer([(1, 1), (B.n, 1)], UMB_POSE)
    closed, opn, page = book_props()
    TILT = 30
    bc = lambda f: chest_pt(gp, f, 0.0, 0.36, 1.02)                      # open-book centre in front of Grandpa
    def brot(f): return (TILT, 0, gp.Y(f))
    def bpt(f, lx, ly):                                                   # a point on the open page (local, metres)
        return bc(f) + Euler((R(TILT), 0, R(gp.Y(f))), "XYZ").to_matrix() @ V((lx, ly, 0.01))
    EYES = (-0.106, 0.073)
    # ---- 022: Grandpa waves them over urgently (book under his left arm); they hurry in; he opens the book
    a0, a1 = s22
    gp.expr(a0, "worried"); gp.look(a0, (0.5, -1.0, 1.5), 1.0)
    gp.wave(a0 + 2, a0 + 34, "R", 2.6, 80, 30)
    gp.accent({"chest.pitch": [(a0, 0), (a0 + 8, -3), (a0 + 34, 0)]})
    fs = walk_to(sp, a0 + 1, ST_P, 1.9); fr = walk_to(rp, a0 + 4, RO_P, 1.9)
    sp.turn(fs, fs + 6, -90); rp.turn(fr, fr + 6, -95)
    sp.look(a0, gp, 0.9); rp.look(a0, gp, 0.9); sp.expr(a0, "worried"); rp.expr(a0, "worried")
    gp.look(a0 + 30, sp, 0.9)
    f_open = a1 - 34
    # closed book held in the left hand at the side, then both hands bring it up and it opens
    hold_c = lambda f: chest_pt(gp, f, -0.24, 0.12, 0.92)
    hold_c = lambda f: chest_pt(gp, f, -0.26, 0.12, 0.92)
    gp.grab([(1, 1), (B.n, 1)], "L", lambda f: (hold_c(f) if f < f_open - 10 else bpt(f, 0.2, 0.0)) if f < f_open else bpt(f, 0.215, -0.02),
            pole=(0.8, 0.3, -1.0))
    gp.grab([(1, 0), (f_open - 10, 0), (f_open - 4, 1), (B.n, 1)], "R", lambda f: bpt(f, -0.215, -0.02), pole=(-0.8, 0.3, -1.0))
    gp.look(f_open - 6, (GP[0] + 0.36, GP[1], 1.0), 0.75)
    gp.expr(f_open, "focus")
    sp.look(f_open, (GP[0] + 0.36, GP[1], 1.0), 0.9); rp.look(f_open + 3, (GP[0] + 0.36, GP[1], 1.0), 0.9)
    # ---- 023 INSERT: his finger taps the white eyes (R index -> the eyes, 3 taps)
    b0, b1 = s23
    tap = lambda f: bpt(f, EYES[0] - 0.012, EYES[1] - 0.03) + V((0, 0, 0.02 + 0.03 * max(0.0, math.sin((f - b0 - 48) * 0.55))))
    sp.look(b0, (GP[0] + 0.36, GP[1], 1.0), 1.0); sp.expr(b0 + 30, "scared"); rp.expr(b0 + 30, "eek"); sp.blink(b0 + 50)
    rp.accent({"spine.pitch": [(b0, 0), (b0 + 20, 8), (b1, 8)]})              # Rocky leans in to look
    gp.grab([(b0 + 40, 0), (b0 + 48, 1), (b1 - 8, 1), (b1, 0)], "R", tap, pole=(-0.8, 0.6, -0.6))     # the near (right) hand taps: no forearm across the page
    gp.expr(b0, "worried")
    # ---- 024: a gust slams the shutter open, the candle goes out, all three jump
    c0, c1 = s24
    f_slam = c0 + 16
    sh = I["props"]["shutter"]; z0 = sh.rotation_euler.z
    key_val(sh, "rotation_euler", [(1, z0), (f_slam - 3, z0), (f_slam, z0 - R(150)), (f_slam + 3, z0 - R(138)), (f_slam + 6, z0 - R(148)),
                                   (f_slam + 12, z0 - R(145)), (B.n, z0 - R(146))], index=2)
    cl = I["lights"]["candle"]; key_energy(cl.data if hasattr(cl, "data") else cl, [(1, 4.0), (f_slam + 1, 4.0), (f_slam + 4, 0.0)])
    fm = bpy.data.materials.get("candle_flame")
    if fm: key_sock(fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(1, 12.0), (f_slam + 1, 12.0), (f_slam + 4, 0.0)], "LINEAR")
    for p_, amt, d in ((gp, 1.2, 1), (sp, 1.5, 0), (rp, 1.8, 2)):
        p_.take(f_slam + 1 + d, amt); p_.expr(f_slam + 1 + d, "eek")
        p_.look(f_slam + 2 + d, (-5.2, 3.3, 1.5), 1.0)
    sp.expr(f_slam + 20, "scared"); rp.expr(f_slam + 20, "scared"); gp.expr(f_slam + 20, "scared")
    scared_pose(rp, [(f_slam + 2, 0), (f_slam + 8, 1), (c1, 1), (s25[0] + 20, 0)])
    shiver(rp, f_slam + 6, s25[1], 1.4)
    rp.crouch([(f_slam + 1, 0), (f_slam + 7, 1), (c1, 1), (s25[0] + 18, 0)], depth=6.0, lean=12)
    # ---- 025: Grandpa slams the book shut, points at the forest, crosses his arms: NEVER go there
    d0, d1 = s25
    f_shut = d0 + 8
    gp.grab([(d0, 0), (f_shut - 4, 1), (f_shut + 6, 1), (f_shut + 12, 0)], "L", lambda f: bpt(f, 0.06, -0.02) + V((0, 0, 0.08 if f < f_shut else 0.05)),
            pole=(0.8, 0.3, -1.0))
    gp.expr(f_shut, "worried"); gp.brow(f_shut, -0.6); gp.take(f_shut + 1, 0.6)
    gp.look(d0, sp, 1.0)
    point_at(gp, f_shut + 12, f_shut + 40, (2.0, 70.0, 3.0), side="R", ease=6)
    gp.look(f_shut + 14, (2.0, 70.0, 3.0), 0.8)
    gp.look(f_shut + 42, sp, 1.0)
    arms_cross_X(gp, f_shut + 44, d1 + 1)
    shake_head(gp, f_shut + 48, d1 - 4, 14, 2.2)
    sp.look(f_shut + 14, (2.0, 70.0, 3.0), 0.7); sp.look(f_shut + 44, gp, 1.0); sp.expr(f_shut + 46, "worried")
    rp.look(f_shut + 16, (2.0, 70.0, 3.0), 0.8); rp.expr(f_shut + 16, "eek"); rp.look(f_shut + 46, gp, 1.0)
    for p_ in (gp, sp, rp): p_.blink(a0 + 50); p_.blink(d0 + 70)
    keylight(B, gr, {"022": 10, "023": 6, "024": 8, "025": 12}, side=1, rgb=(255, 214, 170))
    keylight(B, st, {"022": 6, "024": 7, "025": 5}, side=-1); keylight(B, ro, {"022": 8, "024": 9, "025": 7}, side=-1)
    B.bake()
    # book: closed (left hand) until it opens, open in front through 023-025 until the slam
    follow_hand(closed, gr, "L", (0, 0, -0.03))
    carry(opn, 1, B.n, lambda f: (bc(f), brot(f)))
    key_vis(B, [closed], 1, f_open); key_vis(B, [opn, page], f_open, f_shut)
    closed2 = boxes("grandpa_book_shut", [((0, 0, 0), (0.24, 0.32, 0.07), FLAT("actA_book_cover", (92, 46, 30), 0.7))])
    follow_hand(closed2, gr, "L", (0, 0, -0.035)); closed2.rotation_euler = (0, 0, R(90))
    key_vis(B, [closed2], f_shut, B.n)
    # cameras
    B.cam.move("022", (-0.7, -1.9, 1.62), (-1.05, -1.3, 1.6), (-3.9, 1.6, 1.4), (-3.9, 1.6, 1.3), 26, 30, 0, 0)
    B.cam.handheld("022", 0.006, 0.2, seed=22)
    nb = Euler((R(TILT), 0, R(90)), "XYZ").to_matrix() @ V((0, 0, 1))
    # 023: clean page insert (finger taps the white eyes) -> Steve + Rocky react -> Grandpa's grave face
    tI, tF = 1.9, 3.1
    c23 = bc(b0 + 20); B.cam.move("023", c23 + nb * 0.62 + V((0, 0, 0.02)), c23 + nb * 0.56, bpt(b0, 0.0, 0.01), bpt(b0, -0.01, 0.02), 56, 60, 0, 0, t0=0.0, t1=tI)   # the page fills the frame (hands out)
    B.cam.move("023", (-4.0, -0.4, 1.6), (-3.95, -0.3, 1.6), (-2.4, 1.8, 1.6), (-2.45, 1.75, 1.6), 26, 28, 0, 0, t0=tI, t1=tF)
    B.cam.move("023", (-2.95, 2.05, 1.6), (-3.05, 2.0, 1.6), (GP[0], GP[1], 1.45), (GP[0], GP[1], 1.45), 30, 33, 0, 0, t0=tF)
    B.cam.handheld("023", 0.002, 0.15, seed=23)
    seg_cuts(B, "023", [tI, tF])
    B.cam.move("024", (-4.45, 3.85, 1.8), (-4.4, 3.8, 1.78), (-3.3, 1.3, 1.45), (-3.3, 1.3, 1.45), 18, 19, 0, 0)
    B.cam.shake("024", (f_slam - c0) / 24.0 + 0.04, 0.035, 0.5)
    B.cam.push("025", (-2.85, 1.85, 1.58), (GP[0], GP[1], 1.45), 0.35, 28, 32, roll=-2.0)      # Steve + Rocky are behind the camera
    B.cam.handheld("025", 0.005, 0.2, seed=25)
    hardcuts(B); notes_check(B)


# =================================================================== 026-027  the rivals: REWARD poster, flex, into the trees
if C.bpy is not None:
    import mkskin_ms35 as MK


def rival_props(B, br, fu):
    sh = MK.prop_shovel("brick_shovel", 0.62)
    bl = br.arm.data.bones["hand.R"]; attach(sh, br, "hand.R", tuple((bl.head_local + bl.tail_local) * 0.5 + V((0, 0, -0.01))), (-90, 0, 0))
    nt = MK.prop_net("fuse_net", 0.62)
    bl = fu.arm.data.bones["hand.L"]; attach(nt, fu, "hand.L", tuple((bl.head_local + bl.tail_local) * 0.5 + V((0, 0, -0.01))), (90, 0, 0))
    return sh, nt


SHOVEL_UP = lambda f: {"armR.fwd": 16, "armR.elbow": 72, "armR.abd": 8}          # shovel resting up on the shoulder
NET_UP = lambda f: {"armL.fwd": 40 + 5 * math.sin(f * 0.21), "armL.elbow": 88, "armL.abd": 6}


@block("026-027", name="A1_rivals")
def A1_rivals(B):
    I = village_base(B, rain=0.22)
    if C.bpy is None: return
    a0, a1 = B.range("026"); b0, b1 = B.range("027")
    br, bp = B.cast("brick", (2.2, 7.9), 160)
    fu, fp = B.cast("fuse", (1.1, 8.5), 165)
    sh, nt = rival_props(B, br, fu)
    bp.pose_layer([(1, 1), (B.n, 1)], SHOVEL_UP); fp.pose_layer([(1, 1), (B.n, 1)], NET_UP)
    # 026: march to the board, Fuse slaps the REWARD poster up
    BOARD = (4.0, 12.9, 1.55)
    ff = walk_to(fp, a0 + 1, (3.75, 12.2), 2.1); fb = walk_to(bp, a0 + 1, (5.35, 12.35), 1.9)
    fp.turn(ff, ff + 6, 180); bp.turn(fb, fb + 6, 200)
    fp.expr(a0, "smirk"); bp.expr(a0, "smirk"); fp.look(a0, (4.0, 13, 1.7), 0.7); bp.look(a0, fp, 0.5)
    for p_ in (fp, bp): p_.accent({"chest.pitch": [(a0, -5), (a1, -5)], "head.pitch": [(a0, -4), (a1, -4)]})      # chests out
    rw = I["props"]["poster_reward"]; rw.hide_viewport = False
    held_pq = B.sets.poster_quad("fuse_poster", "poster_reward", (0, 0, 0), "-y", 0.42, 0.56)
    bl = fu.arm.data.bones["hand.R"]; attach(held_pq, fu, "hand.R", tuple(bl.tail_local + V((0, -0.02, -0.18))), (0, 0, 0))
    f_slap = min(max(ff + 8, a0 + 44), a1 - 22)
    fp.grab([(f_slap - 10, 0), (f_slap - 1, 1), (f_slap + 10, 1), (f_slap + 18, 0)], "R",
            lambda f: V((BOARD[0] + 0.05, BOARD[1] - 0.12 - (0.10 if f < f_slap else 0.0), BOARD[2] + 0.25)), pole=(-0.7, 0.3, -1.0))
    fp.take(f_slap + 1, 0.5); fp.expr(f_slap + 2, "grin"); bp.expr(f_slap + 4, "laugh")
    nod(bp, f_slap + 6, 2, 10, 8)
    bp.turn(f_slap + 4, f_slap + 12, 25); fp.turn(f_slap + 12, f_slap + 20, 115)          # turn round, grinning (faces to the street)
    bp.look(f_slap + 6, (6.0, 10.2, 1.6), 0.6); fp.look(f_slap + 14, bp, 0.8)
    key_vis(B, [held_pq], 1, f_slap); key_vis(B, [rw], f_slap, B.n)
    # 027 (gate): flex for nobody in particular, swing the shovel / the net, stride into the trees
    tele(fp, b0, (0.0, 58.6), 0); tele(bp, b0, (1.15, 58.4), 0)
    flex(bp, b0 + 2, b0 + 26)
    fp.accent({"armL.fwd": [(b0 + 4, 0), (b0 + 12, 70), (b0 + 20, -20), (b0 + 26, 0)], "chest.yaw": [(b0 + 4, 0), (b0 + 12, -14), (b0 + 22, 8), (b0 + 28, 0)]})
    fp.expr(b0, "smirk"); bp.expr(b0, "grin"); fp.look(b0, (0.6, 53.0, 1.6), 0.8); bp.look(b0, (0.6, 53.0, 1.6), 0.8)
    fp.turn(b0 + 26, b0 + 34, 180); bp.turn(b0 + 26, b0 + 34, 180)
    walk_to(fp, b0 + 34, (0.2, 68.0), 2.4); walk_to(bp, b0 + 36, (1.0, 67.6), 2.3)
    keylight(B, br, {"026": 9, "027": 9}, side=1); keylight(B, fu, {"026": 9, "027": 9}, side=-1)
    B.bake()
    # 026: they march TOWARD the camera (3/4 front, smirks) -> cut to the slap, poster readable, they turn round grinning
    t26 = min(2.1, (f_slap - 8 - a0) / 24.0)
    B.cam.move("026", (7.0, 13.6, 1.7), (6.8, 13.4, 1.7), (2.6, 9.6, 1.4), (3.4, 11.0, 1.5), 32, 36, 0, 0, t0=0.0, t1=t26)
    B.cam.move("026", (6.0, 10.2, 1.65), (5.85, 10.4, 1.65), (4.3, 12.4, 1.6), (4.3, 12.4, 1.6), 26, 30, 0, 0, t0=t26)
    seg_cuts(B, "026", [t26])
    B.cam.shake("026", (f_slap - a0) / 24.0 + 0.02, 0.012, 0.25)
    B.cam.move("027", (0.7, 54.6, 1.25), (0.7, 55.6, 1.35), (0.6, 59.0, 1.45), (0.6, 65.0, 1.5), 30, 28, 0, 0)
    B.cam.handheld("027", 0.006, 0.2, seed=27)
    hardcuts(B); notes_check(B)


# =================================================================== 028-031  Steve decides; packing montage; Rocky's lamp; into the forest
def helmet_lamp(B, ro, keys_on, name="rocky_lamp"):
    """WHITE helmet lamp: emissive lens on the helmet front + a spot light along the look direction (head bone)"""
    px = ro.px
    mat = emis(name + "_lens", (235, 240, 255), 0.0)
    lens = boxes(name + "_lensbox", [((0, 0, 0), (2.2 * px, 0.9 * px, 1.6 * px), mat)], shadow=False)
    attach(lens, ro, "head", (0, -4.35 * px, 31.2 * px))
    L = bpy.data.lights.new(name, "SPOT"); L.energy = 0.0; L.spot_size = R(42); L.spot_blend = 0.35; L.color = c8((232, 238, 255))
    L.shadow_soft_size = 0.05
    lo = link(bpy.data.objects.new(name, L)); attach(lo, ro, "head", (0, -5.2 * px, 32.2 * px), (-90 + 8, 0, 0))
    key_energy(L, [(f, 260.0 * v) for f, v in keys_on], "CONSTANT")
    key_sock(mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(f, 5.0 * v) for f, v in keys_on], "CONSTANT")
    return lo, lens


@block("028-029", name="A1_decide_pack")
def A1_decide_pack(B):
    I = village_base(B, rain=0.22)
    if C.bpy is None: return
    a0, a1 = B.range("028"); b0, b1 = B.range("029")
    st, sp = B.cast("steve", (4.65, 11.4), 180); compass_on_chest(B, st)
    # 028: he looks up at Kai's poster, slips the brothers' photo into his pocket, grabs the torch off the post
    pk = (4.65, 12.92, 1.85)
    sp.look(a0, pk, 1.0); sp.expr(a0, "sad"); sp.blink(a0 + 12)
    phm = FLAT("actA_photo_frame", (80, 54, 34), 0.6)
    photo = boxes("pocket_photo", [((0, 0, 0), (0.20, 0.015, 0.15), phm)])
    pimg = B.sets.poster_quad("pocket_photo_img", "photo_brothers", (0, -0.009, 0), "-y", 0.17, 0.12); pimg.parent = photo
    hip = lambda f: chest_pt(sp, f, -0.17, 0.10, 0.82)
    f_pk = a0 + 28
    def ph_pos(f):
        u = smoother(max(0.0, min(1.0, (f - (a0 + 10)) / 18.0)))
        return chest_pt(sp, f, -0.05, 0.30, 1.32).lerp(hip(f), u)
    sp.grab([(1, 1), (f_pk + 4, 1), (f_pk + 10, 0), (B.n, 0)], "L", ph_pos, pole=(0.7, 0.3, -1.0))
    sp.expr(a0 + 30, "focus"); sp.brow(a0 + 30, -0.7)
    tor, tl, tfl = torch("steve_torch", 18.0)
    TP = V((3.98, 11.2, 1.2))                                               # torch stuck on a stake by the board
    stake = boxes("torch_stake", [((0, 0, 0.55), (0.08, 0.08, 1.1), FLAT("actA_stake", (90, 66, 42), 0.8))]); stake.location = (TP.x, TP.y, 0.0)
    f_g = a0 + 44
    sp.look(f_g - 10, TP, 0.8)
    sp.grab([(f_g - 8, 0), (f_g, 1), (B.n, 1)], "L", lambda f: TP + V((0, 0, -0.02)) if f <= f_g else chest_pt(sp, f, -0.36, 0.26, 0.92),
            pole=(0.7, 0.3, -1.0))
    sp.look(f_g + 8, (1.0, 60.0, 2.0), 0.6)
    # 029 montage (inside the shot, camera cuts at m1/m2): a crate by the board, Steve south of it, Rocky east
    m1, m2 = b0 + 26, b0 + 50
    CR = V((2.4, 11.0, 0.0))
    wood = FLAT("actA_crate", (122, 88, 52), 0.8)
    crate = boxes("pack_crate", [((0, 0, 0.45), (0.9, 0.9, 0.9), wood)]); crate.location = CR
    barrel = boxes("pack_barrel", [((0, 0, 0.27), (0.42, 0.42, 0.54), FLAT("actA_barrel", (98, 70, 44), 0.8))]); barrel.location = CR + V((-0.72, -0.62, 0))
    sat = boxes("steve_satchel", [((0, 0, 0.13), (0.38, 0.22, 0.26), FLAT("actA_satchel", (110, 70, 40), 0.8))]); sat.location = CR + V((0.2, -0.12, 0.9))
    bag = boxes("rocky_bag", [((0, 0, 0.16), (0.30, 0.40, 0.32), FLAT("actA_rbag", (58, 70, 52), 0.8))]); bag.location = CR + V((-0.25, 0.12, 0.9))
    key_vis(B, [crate, barrel, sat, bag], b0, B.n)
    bread = boxes("pack_bread", [((0, 0, 0), (0.26, 0.11, 0.10), FLAT("actA_bread", (204, 148, 76), 0.7))])
    rope = boxes("pack_rope", [((0, 0, 0), (0.20, 0.20, 0.07), FLAT("actA_rope", (176, 146, 100), 0.9))])
    kc2, _ = kai_camera_prop("pack_kcam")
    batm = FLAT("actA_bat", (236, 200, 40), 0.5); batc = FLAT("actA_batcap", (30, 30, 34), 0.5)
    bats = [boxes("pack_bat%d" % i, [((0, 0, 0), (0.06, 0.06, 0.13), batm), ((0, 0, 0.07), (0.035, 0.035, 0.02), batc)]) for i in range(3)]
    tm = FLAT("actA_teddy", (156, 104, 62), 0.9); te = FLAT("actA_teddy_eye", (20, 16, 14), 0.5)
    teddy = boxes("pack_teddy", [((0, 0, 0), (0.18, 0.12, 0.18), tm), ((0, 0, 0.15), (0.14, 0.11, 0.13), tm),
                                 ((-0.055, 0, 0.23), (0.045, 0.035, 0.045), tm), ((0.055, 0, 0.23), (0.045, 0.035, 0.045), tm),
                                 ((-0.03, -0.056, 0.16), (0.02, 0.005, 0.02), te), ((0.03, -0.056, 0.16), (0.02, 0.005, 0.02), te)])
    def hop(ob, f0, p0, p1, dur=8, h=0.18, rot=(0, 0, 0)):
        def fn(f):
            u = max(0.0, min(1.0, (f - f0) / dur)); e = smoother(u)
            return (V(p0).lerp(V(p1), e) + V((0, 0, h * math.sin(math.pi * u))), rot)
        carry(ob, max(b0, f0 - 1), min(B.n, f0 + dur + 1), fn)
    top_s = CR + V((0.2, -0.12, 1.16)); top_b = CR + V((-0.25, 0.12, 1.22))
    items = [(bread, b0 + 3), (rope, b0 + 10), (kc2, b0 + 17)]
    for k, (ob, f0) in enumerate(items):
        p0 = CR + V((0.05 + 0.1 * k, -0.62, 1.05)); hop(ob, f0, p0, top_s - V((0, 0, 0.10)), 7, 0.22)
        carry(ob, b0, f0 - 2, lambda f, p0=p0: (p0, (0, 0, 0)))
        key_vis(B, [ob] + list(ob.children), b0, f0 + 8)
    for k, ob in enumerate(bats):
        f0 = m1 + 3 + 6 * k; p0 = CR + V((-0.62, 0.05 + 0.08 * k, 1.05))
        carry(ob, b0, f0 - 2, lambda f, p0=p0: (p0, (0, 0, 0)))
        hop(ob, f0, p0, top_b - V((0, 0, 0.10)), 6, 0.16)
        key_vis(B, [ob] + list(ob.children), m1, f0 + 7)
    # teddy: pops out of Rocky's bag, drops onto the barrel, he snatches it and stuffs it back, looks around
    t1 = m2 + 3; land = CR + V((-0.72, -0.62, 0.56))
    carry(teddy, b0, t1 - 1, lambda f: (top_b - V((0, 0, 0.2)), (0, 0, 0)))
    hop(teddy, t1, top_b, land, 8, 0.25, (0, 0, 30))
    t2 = t1 + 16
    carry(teddy, t1 + 9, t2 - 1, lambda f: (land, (0, 0, 30)))
    hop(teddy, t2, land, top_b - V((0, 0, 0.12)), 7, 0.3)
    key_vis(B, [teddy] + list(teddy.children), t1, t2 + 8)
    ro, rp = B.cast("rocky", (-6.0, 8.0), 90)
    tele(rp, b0, (1.45, 11.12), 90)
    key_vis(B, C.char_objects(ro), b0, B.n)
    tele(sp, b0, (2.6, 10.12), 180)
    sp.grab([(b0, 0), (b0 + 3, 1), (m1, 1), (m1 + 4, 0), (B.n, 0)], "R",
            lambda f: next((o.matrix_world.translation.copy() + V((0, -0.04, 0.05)) for (o, f0) in items if f0 - 3 <= f < f0 + 4), top_s + V((0, -0.08, 0.08))),
            pole=(-0.7, 0.3, -1.0))
    sp.look(b0, top_s, 1.0); sp.expr(b0, "focus")
    rp.grab([(b0, 0), (m1, 0), (m1 + 3, 1), (m2, 1), (m2 + 4, 0), (B.n, 0)], "L",
            lambda f: top_b + V((-0.1, 0, 0.1 + 0.04 * math.sin(f * 0.8))), pole=(0.7, 0.3, -1.0))
    rp.look(m1, top_b, 1.0); rp.expr(m1, "focus")
    rp.look(t1 + 4, land, 1.0); rp.expr(t1 + 3, "eek"); rp.take(t1 + 3, 1.0)
    rp.crouch([(t1 + 6, 0), (t1 + 12, 1), (t2, 1), (t2 + 8, 0)], depth=4.0, lean=30)
    rp.grab([(t1 + 8, 0), (t1 + 13, 1), (t2 + 6, 1), (t2 + 10, 0)], "R", lambda f: land + V((0, 0, 0.12)) if f < t2 else top_b + V((0, -0.05, 0.1)), pole=(-0.7, 0.3, -1.0))
    look_around(rp, t2 + 8, B.n, [(-3.0, 7.0, 1.6), (5.0, 14.0, 1.6), (2.6, 10.1, 1.6)], 1.0); rp.expr(t2 + 10, "smile")
    rp.accent({"head.roll": [(t2 + 10, 0), (t2 + 16, 6), (B.n, 4)]})
    sp.look(m2, rp, 0.6)
    keylight(B, st, {"028": 12, "029": 6}, side=1); keylight(B, ro, {"029": 10}, side=-1)
    B.bake()
    carry(photo, 1, f_pk + 6, lambda f: (ph_pos(f), (0, 0, sp.Y(f))))
    key_vis(B, [photo, pimg], 1, f_pk + 6)
    carry(tor, 1, B.n, lambda f: (TP if f <= f_g else chest_pt(sp, f, -0.36, 0.26, 0.92) + V((0, 0, 0.02)), (0, 0, 0)))
    flicker(tl, 1, B.n, 18.0, 0.2, 28)
    B.cam.move("028", (3.75, 12.5, 1.62), (3.5, 12.45, 1.62), (4.65, 11.4, 1.55), (4.6, 11.4, 1.5), 30, 32, 0, 0)
    B.cam.handheld("028", 0.004, 0.15, seed=28)
    B.cam.move("029", (3.5, 12.45, 1.75), (3.4, 12.3, 1.68), (2.3, 10.6, 1.0), (1.95, 10.7, 1.0), 24, 28, 0, 0)
    B.cam.handheld("029", 0.005, 0.2, seed=29)
    hardcuts(B); notes_check(B)


@block("030-031", name="A1_lamp_into_forest")
def A1_lamp_into_forest(B):
    I = village_base(B, rain=0.20)
    if C.bpy is None: return
    a0, a1 = B.range("030"); b0, b1 = B.range("031")
    st, sp = B.cast("steve", (3.95, 11.15), 50); compass_on_chest(B, st)
    ro, rp = B.cast("rocky", (4.95, 11.05), -50)
    tor, tl, tfl = torch("steve_torch", 18.0)
    follow_hand(tor, st, "R", (0, 0, 0.02))
    sp.pose_layer([(1, 1), (B.n, 1)], lambda f: {"armR.fwd": 34, "armR.elbow": 58, "armR.abd": 8})
    lamp, lens = helmet_lamp(B, ro, [(1, 0), (a0 + 62, 1)])
    # 030: Steve tugs Rocky's sleeve toward the forest; Rocky shakes his head; looks at Kai's poster; sighs; click
    sp.look(a0, rp, 1.0); sp.expr(a0, "focus")
    sleeve = lambda f: chest_pt(rp, f, 0.33, 0.0, 1.05)
    sp.grab([(a0, 0), (a0 + 6, 1), (a0 + 28, 1), (a0 + 34, 0)], "L", lambda f: sleeve(f) + V((0, 0.06 * math.sin(max(0, f - a0 - 8) * 0.5), 0)), pole=(0.7, 0.3, -1.0))
    sp.accent({"chest.yaw": [(a0 + 8, 0), (a0 + 12, 8), (a0 + 18, 0), (a0 + 22, 8), (a0 + 28, 0)]})
    rp.look(a0, sp, 1.0); rp.expr(a0, "worried")
    shake_head(rp, a0 + 6, a0 + 28, 18, 2.6)
    rp.look(a0 + 30, (4.65, 12.92, 1.85), 0.45); rp.expr(a0 + 30, "sad")       # a glance over the shoulder (face stays 3/4 to us)
    rp.exhale(a0 + 44, 1.2)
    rp.grab([(a0 + 54, 0), (a0 + 60, 1), (a0 + 66, 1), (a0 + 72, 0)], "L", lambda f: rp.head_world_est(f) + V((0, 0, 0.18)) + (chest_pt(rp, f, 0, 0.25, 0) - chest_pt(rp, f, 0, 0, 0)), pole=(0.7, 0.3, -1.0))
    rp.expr(a0 + 64, "focus"); rp.brow(a0 + 64, -0.4); rp.look(a0 + 66, sp, 1.0); sp.expr(a0 + 66, "smile")
    # 031 (forest edge, dusk): the two walk into the trees; Grandpa (cheated nearer) watches, shaking his head
    tele(sp, b0, (-0.1, 57.4), 180); tele(rp, b0, (1.1, 57.0), 180)
    walk_to(sp, b0 + 2, (0.2, 66.0), 1.6); walk_to(rp, b0 + 6, (1.2, 65.6), 1.6)
    sp.look(b0, (0.5, 80.0, 2.0), 0.8); rp.look(b0, (0.5, 80.0, 3.0), 0.8); rp.expr(b0, "worried"); sp.expr(b0, "focus")
    gr, gp = B.cast("grandpa", (-3.3, 55.4), 165)
    key_vis(B, C.char_objects(gr), b0, B.n)
    gp.look(b0, sp, 0.8); gp.expr(b0, "sad")
    shake_head(gp, b0 + 20, b0 + 60, 12, 1.6)
    gp.accent({"chest.pitch": [(b0, 4), (B.n, 6)]})
    keylight(B, st, {"030": 9, "031": 4}, side=1); keylight(B, ro, {"030": 22, "031": 4}, side=1); keylight(B, gr, {"031": 12}, side=1)
    sun = I["lights"]["sun"]; sd = sun.data if hasattr(sun, "data") else sun
    e0 = sd.energy; key_energy(sd, [(1, e0), (b0, e0 * 0.65), (B.n, e0 * 0.4)])
    B.bake()
    flicker(tl, 1, B.n, 18.0, 0.2, 30)
    B.cam.move("030", (4.55, 8.85, 1.6), (4.5, 9.1, 1.62), (4.45, 11.1, 1.65), (4.45, 11.1, 1.7), 28, 31, 0, 0)        # front 2-shot, Kai's poster behind
    B.cam.handheld("030", 0.005, 0.2, seed=30)
    # 031: low wide behind them (<=1.9 s, lamp beam into the huge trees) -> Grandpa's sad face, shaking his head
    t31 = 1.9
    B.cam.move("031", (0.5, 54.2, 0.9), (0.55, 54.8, 0.95), (0.6, 64.0, 2.0), (0.6, 66.0, 2.4), 22, 22, 1, 0, t0=0.0, t1=t31)
    B.cam.move("031", (-2.6, 57.3, 1.5), (-2.65, 57.15, 1.5), (-3.3, 55.4, 1.45), (-3.3, 55.4, 1.45), 32, 36, 0, 0, t0=t31)
    seg_cuts(B, "031", [t31])
    B.cam.handheld("031", 0.004, 0.15, seed=31)
    hardcuts(B); notes_check(B)
