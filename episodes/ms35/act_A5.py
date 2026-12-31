"""ACT A5 - THE MINE ENTRANCE IN THE STORM: Steve is taken (MIDPOINT). Shots 077-086, global 5994-6737.
Storm hits -> they run into the mine -> lightning: Herobrine's silhouette outside -> Rocky's lamp flickers (plant) ->
Steve's gift lantern glows by itself, he stares (glassy) -> POV: an amber light waves far in the tunnel -> Rocky turns:
Steve is walking away -> Steve's light shrinks, Rocky runs -> the amber light goes out (STINGER) -> Steve's compass on
the rails ("STEVE?!") -> Rocky alone at the entrance: hangs the compass round his neck and steps into the dark.
Helpers come from act_A4.py."""
import math
from common import block, FPS
import common as C
from act_A4 import bpy

if bpy is not None:
    from act_A4 import (keyval, bparent, emis_key, light_key, torch_prop, hold_torch, torch_pose, lantern_pose, gift_lantern,
                        chest_compass, helmet_lamp, lamp_keys, flicker, shot_light, eyes, hide_all, char_vis, steve_kit,
                        lamp_tap, rest_world, zoff)
    from mathutils import Vector as V, Matrix
    from core import R, smooth, smoother, c8, link
    import sets35 as S35


def _storm(B, I, flashes):
    """static rain outside the mouth (falls), wet blocks, cold fog, lightning (area flash + bolt + sun flicker)"""
    S35.add_rain(I, 1.0, fall=(1, B.n))
    S35.make_wet(I)
    S35.add_lightning(I, frames=[f for f in flashes])
    B.wx = C.Weather(B); B.wx.ensure_fog((0, 14, 7), (110, 90, 14), (140, 150, 180), 0.45)


@block("077-085", name="A5_storm_taken")
def A5_storm_taken(B):
    I = B.set("mine_entrance"); B.exposure = 1.35
    rr = {s: B.range(s) for s in ("077", "078", "079", "080", "081", "082", "083", "084", "085")}
    fl1 = B.f("077", 0.9); fl2 = B.f("078", 1.5); fl3 = B.f("083", 0.5)
    _storm(B, I, [fl1, fl2, fl3])
    st, sp = B.cast("steve", (0.95, 7.0), 180)
    ro, rp = B.cast("rocky", (-0.6, 6.0), 180)
    kit = steve_kit(B, st, sp, lan_energy=26.0); lamp = helmet_lamp(ro)
    torch_pose(sp, [(1, 1), (rr["080"][0], 1), (rr["080"][0] + 10, 0.4), (B.n, 0.4)])
    # ---- 077: storm hits, they run into the mine
    a, b = rr["077"]
    sp.expr(a, "scared"); rp.expr(a, "eek")
    sp.walk(a, b - 4, (0.95, 17.4), run=True, ts=5); rp.walk(a + 3, b, (-0.6, 16.8), run=True, ts=5)
    rp.take(fl1 + 2, 0.7); sp.take(fl1 + 3, 0.5)
    rp.pose_layer([(fl1, 0), (fl1 + 5, 1), (b, 1), (b + 8, 0)], lambda f: {"armR.fwd": 150, "armR.abd": 20, "armR.elbow": 70, "armR.twist": 40})
    mo = I["lights"]["moon"]; light_key(mo, [(1, 1.4), (a + 30, 0.15)])
    # ---- 078: inside: they turn, panting; lightning shows Herobrine outside facing the mine
    a, b = rr["078"]
    sp.walk(a, a + 30, (1.55, 21.6), run=True, ts=5); rp.walk(a, a + 32, (-1.0, 20.9), run=True, ts=5)
    sp.turn(a + 30, a + 42, 0); rp.turn(a + 32, a + 44, 0)
    sp.exhale(a + 40, 1.3); rp.exhale(a + 42, 1.5)
    sp.expr(fl2 + 2, "shock"); rp.expr(fl2 + 1, "eek"); sp.take(fl2 + 2, 0.9); rp.take(fl2 + 1, 1.0)
    hb, hp = B.cast("herobrine", (-1.8, 13.0), 180)
    hp.look(1, (0.0, 21.0, 1.6))
    char_vis(B, hb, fl2, b + 1)
    for nd in hb.eye_nodes: keyval(nd.inputs[1], "default_value", [(1, 0.0), (fl2 - 1, 0.0), (fl2, 90.0)], "CONSTANT")
    keyval(hb.eye_light, "energy", [(1, 0.0), (fl2 - 1, 0.0), (fl2, 3.0), (b + 1, 0.0)], "CONSTANT")
    shot_light(B, ["078"], (-1.0, 15.2, 2.6), 0.0, (150, 175, 230), 0.8, name="hbrim")
    light_key(bpy.data.objects["hbrim"], [(1, 0.0), (fl2 - 1, 0.0), (fl2, 60.0), (fl2 + 6, 18.0), (b, 18.0), (b + 1, 0.0)], "LINEAR")
    # ---- 079: Rocky's lamp flickers, he slaps the helmet, it steadies
    a, b = rr["079"]
    rp.expr(a + 4, "scared"); rp.look(a + 6, (-0.4, 17.5, 2.9), 0.6)
    lamp_tap(rp, a + 40, "R", hold=2); rp.expr(a + 46, "worried")
    sp.look(a + 10, rp)
    # ---- 080: the gift lantern glows brighter by itself; Steve turns to it, stares (glassy)
    a, b = rr["080"]
    sp.turn(a + 2, a + 14, 180); sp.expr(a + 18, "sleepy")
    lantern_pose(sp, [(1, 0.7), (a + 10, 0.7), (a + 22, 1), (rr["082"][1], 1), (rr["083"][0] + 10, 0.85)], fwd=58, elbow=40)
    lan_pos = lambda f: rest_world(sp, f, (-0.42 * 0.5, -0.52, 0.95))
    sp.look(a + 20, lan_pos)
    # ---- 081 POV / 082: the light in the tunnel; Steve walks away; Rocky turns, alarm
    sp.look(rr["081"][0], (0.3, 55, 1.8))
    a, b = rr["082"]
    sp.walk(a + 6, b, (0.75, 25.4), ts=12)
    rp.turn(a + 16, a + 28, 150); rp.look(a + 16, sp); rp.expr(a + 20, "shock"); rp.take(a + 26, 0.9)
    rp.accent({"armL.fwd": [(a + 30, 0), (a + 38, 40), (b, 30)], "armL.elbow": [(a + 30, 0), (a + 38, 20), (b, 20)]})
    # ---- 083: Steve's light shrinks into the dark; Rocky runs after him
    a, b = rr["083"]
    sp.walk(a, b, (-0.45, 34.0), ts=10)
    rp.walk(a + 2, b, (0.9, 26.2), run=True, ts=5); rp.expr(a, "scared")
    # ---- 084: the amber light goes out ahead; darkness; only Rocky's flickering beam
    a, b = rr["084"]
    rp.walk(a, a + 24, (0.2, 29.0), run=True, ts=5); rp.expr(a + 14, "eek"); rp.take(a + 15, 1.2)
    out = a + 14
    char_vis(B, st, 1, out)
    for k in ("torch", "lantern"):
        o = kit[k]
        hide_all(B, [o["obj"]], 1, out)
        light_key(o["light"], ([(1, 26.0), (rr["080"][0], 26.0), (rr["080"][0] + 30, 80.0), (out - 1, 80.0), (out, 0.0)] if k == "lantern"
                               else [(1, 12.0), (rr["080"][0], 12.0), (rr["080"][0] + 24, 3.0), (out, 0.0)]), "LINEAR")
    emis_key(kit["lantern"]["mat"], [(1, 2.6), (rr["080"][0], 2.6), (rr["080"][0] + 30, 9.0)])
    emis_key(kit["torch"]["mat"], [(1, 14.0), (rr["080"][0], 14.0), (rr["080"][0] + 24, 4.0)])
    # ---- 085: the compass on the rails; Rocky squats, picks it up, stands: grief
    a, b = rr["085"]
    cp = I["props"]["compass_on_rails"]; croot = cp["root"]
    cpos = V((0.8, 31.0, 0.37))
    from act_A4 import boxes
    from core import FLAT
    chock = boxes("rail_chock", [((0.8, 31.0, 0.17), (0.62, 0.34, 0.34), FLAT("chock_wood", (70, 50, 34), 0.85)), ((0.8, 31.0, 0.345), (0.66, 0.38, 0.03), FLAT("chock_iron", (60, 60, 66), 0.5))])
    croot.location = (0.8, 31.0, 0.362)
    rp.walk(a + 4, a + 22, (0.5, 30.05), ts=10); rp.look(a + 4, cpos); rp.expr(a + 6, "shock")
    pick = a + 40
    rp.crouch([(a + 22, 0), (pick - 4, 1), (pick + 6, 1), (pick + 22, 0)], depth=5.0, lean=34)
    hc = S35.compass_prop("rocky_compass_hand", d=0.15, open_lid=0.0, cord=False)
    bparent(hc["root"], ro, "hand.R", (0, -0.03, -0.07), (90, 0, 180))
    hide_all(B, [hc["root"], hc["needle"], hc["lid"], hc["face"]], pick)
    hide_all(B, [croot, cp["needle"], cp["lid"], cp["face"]] + ([cp["cord"]] if cp.get("cord") else []), out, pick)
    rp.grab([(a + 24, 0), (pick, 1), (pick + 2, 1), (pick + 12, 0.0)], "R", lambda f: cpos, tip=True)
    rp.pose_layer([(pick + 8, 0), (pick + 20, 1), (B.n, 1)],
                  lambda f: {"armR.fwd": 46, "armR.elbow": 70, "armR.abd": 10, "armR.twist": 20})
    rp.look(pick + 14, lambda f: rest_world(rp, f, (-0.25, -0.45, 1.25)))
    rp.expr(pick + 18, "sad"); rp.look(b - 18, (0.5, 60, 1.8)); rp.expr(b - 14, "worried")
    lamp_keys(lamp, [(1, 1.0)] + flicker(rr["079"][0] + 6, rr["079"][0] + 40, 7) + [(rr["079"][0] + 40, 0.15), (rr["079"][0] + 41, 1.0)]
              + flicker(rr["084"][0] + 16, rr["084"][1], 9, base=0.85) + [(rr["085"][0], 0.9)])
    # ---- second amber light far in the tunnel (081-083)
    lure = S35.amber_lantern("tunnel_lure", (0.3, 55.0, 2.4), 1.0, 0.0, 0.0, 0.0)
    lo = lure["obj"]; base = V(lo.location)
    for f in range(1, B.n + 1, 2):
        t = f / FPS; lo.location = base + V((0.9 * math.sin(t * 2.6), 0, 0.2 * math.sin(t * 5.2)))
        lo.keyframe_insert("location", frame=f)
    on0, on1 = rr["081"][0], out
    emis_key(lure["mat"], [(1, 0.0), (on0 - 1, 0.0), (on0 + 4, 14.0), (on1 - 1, 14.0), (on1, 0.0)], "CONSTANT")
    light_key(lure["light"], [(1, 0.0), (on0 - 1, 0.0), (on0 + 4, 90.0), (on1 - 1, 90.0), (on1, 0.0)], "CONSTANT")
    # ---- weather / per-shot lights
    B.weather("077", fog=0.008); B.weather("085", fog=0.006)
    B.weather("077", lightning=[0.9]); B.weather("078", lightning=[1.5]); B.weather("083", lightning=[0.5])
    shot_light(B, ["077"], (3.0, 8.0, 3.0), 120, (150, 175, 230), 1.2, name="k077")
    shot_light(B, ["078"], (0.2, 25.0, 2.6), 30, (150, 175, 230), 1.0, name="k078")
    shot_light(B, ["079"], (-0.5, 18.4, 2.2), 35, (150, 175, 230), 0.8, name="k079")
    shot_light(B, ["080", "081"], (1.5, 23.4, 2.0), 15, (150, 175, 230), 0.8, name="k080")
    shot_light(B, ["082"], (-1.0, 24.6, 2.4), 35, (150, 175, 230), 1.0, name="k082")
    shot_light(B, ["084"], (0.5, 30.6, 2.4), 14, (150, 175, 230), 0.6, name="k084")
    shot_light(B, ["085"], (2.0, 32.0, 1.9), 45, (150, 175, 230), 0.8, name="k085")
    B.grade("storm")
    B.bake()
    B.notes.append("IK err rocky %s" % rp.ik_err[:4])
    # ---- camera
    B.cam.move("077", (4.6, 9.0, 1.95), (3.4, 11.2, 2.1), (-0.2, 8.5, 1.3), (0.3, 17.5, 1.55), 22, 22)
    B.cam.handheld("077", 0.012, 0.6, seed=21); B.cam.shake("077", 0.95, amp=0.05, dur=0.6)
    B.cam.dolly("078", (1.8, 28.0, 1.5), (1.6, 27.4, 1.5), (0.6, 6.0, 1.8), (-1.0, 12.0, 1.7), 24, 34)
    B.cam.shake("078", 1.55, amp=0.04, dur=0.6)
    B.cam.push("079", (-0.65, 18.3, 1.8), (-1.0, 20.9, 1.85), 0.35, 30, 34)
    B.cam.handheld("079", 0.006, 0.4, seed=22)
    B.cam.dolly("080", (1.35, 23.5, 1.2), (1.4, 23.2, 1.22), (1.55, 21.4, 1.0), (1.55, 21.5, 1.2), 32, 38)
    # 081 (QC): POV down the tunnel 1.4 s, then the reverse: Steve glassy-eyed with the lantern, Rocky + his beam beside
    B.cam.move("081", (1.52, 22.05, 1.66), (1.45, 22.4, 1.65), (0.4, 70, 1.7), (0.35, 70, 1.6), 30, 33, t0=0.0, t1=1.4)
    B.cam.move("081", (0.45, 25.0, 1.8), (0.45, 24.8, 1.78), (0.3, 21.3, 1.5), (0.3, 21.3, 1.5), 26, 27, t0=1.45)
    B._extra_cuts = (B.f("081", 1.45) - 1,)
    B.cam.handheld("081", 0.006, 0.3, seed=23)
    B.cam.dolly("082", (-1.3, 26.8, 1.65), (-1.25, 26.4, 1.6), (-0.6, 21.0, 1.7), (-0.2, 22.0, 1.6), 26, 28)
    B.cam.move("083", (-1.4, 17.4, 2.0), (-1.2, 18.6, 1.95), (0.4, 40.0, 1.4), (0.4, 40.0, 1.4), 24, 26)
    B.cam.shake("083", 0.55, amp=0.03, dur=0.5)
    B.cam.move("084", (0.35, 31.4, 1.95), None, (0.25, 27.6, 1.4), (0.15, 28.6, 1.85), 30, 32, t1=0.9)
    B.cam.handheld("084", 0.01, 0.6, seed=24); B.cam.shake("084", 0.62, amp=0.03, dur=0.6)
    B.cam.dolly("085", (2.2, 33.6, 1.35), (2.6, 32.9, 1.55), (0.6, 30.3, 1.05), (0.5, 30.0, 1.5), 24, 26)


@block("086", name="A5_rocky_choice")
def A5_rocky_choice(B):
    """Rocky alone at the entrance, storm behind: out at the storm, back into the dark; compass round his neck; steps in"""
    I = B.set("mine_entrance"); B.exposure = 1.35
    a, b = B.range("086")
    fl = B.f("086", 0.7)
    _storm(B, I, [fl])
    for o in [I["props"]["compass_on_rails"][k] for k in ("root", "needle", "lid", "face", "cord") if I["props"]["compass_on_rails"].get(k)]:
        o.hide_render = True
    light_key(I["lights"]["moon"], [(1, 0.15)])
    ro, rp = B.cast("rocky", (0.5, 19.6), 75)
    lamp = helmet_lamp(ro); lamp_keys(lamp, [(1, 0.9)] + flicker(a + 12, a + 22, 4, base=0.9))
    hc = S35.compass_prop("rocky_compass_hand", d=0.15, open_lid=0.0, cord=False)
    bparent(hc["root"], ro, "hand.R", (0, -0.03, -0.07), (90, 0, 180))
    cc = chest_compass(ro, "rocky_compass")
    swap = a + 50
    hide_all(B, [hc["root"], hc["needle"], hc["lid"], hc["face"]], 1, swap)
    hide_all(B, [cc["root"], cc["needle"], cc["lid"], cc["face"], cc["cordw"]], swap)
    rp.pose_layer([(1, 1), (a + 22, 1), (a + 30, 0)], lambda f: {"armR.fwd": 40, "armR.elbow": 66, "armR.abd": 10, "armR.twist": 20})
    rp.expr(a, "worried"); rp.look(a, (3.5, 15.0, 1.9)); rp.take(fl + 1, 0.6)
    rp.turn(a + 16, a + 28, 180); rp.look(a + 16, (0.5, 40.0, 1.8)); rp.expr(a + 18, "scared")
    # hang it round the neck: both hands up over the helmet, then down to the chest
    up = lambda s: (lambda f: rest_world(rp, f, (s * 0.12, -0.22, 2.32)))
    dn = lambda s: (lambda f: rest_world(rp, f, (s * 0.10, -0.24, 1.35)))
    rp.grab([(a + 26, 0), (a + 36, 1), (a + 42, 1), (a + 46, 0)], "R", up(-1), tip=True, pole=(-0.9, 0.3, -0.3))
    rp.grab([(a + 26, 0), (a + 36, 1), (a + 42, 1), (a + 46, 0)], "L", up(1), tip=True, pole=(0.9, 0.3, -0.3))
    rp.grab([(a + 42, 0), (a + 48, 1), (a + 52, 1), (a + 60, 0)], "R", dn(-1), tip=False)
    rp.grab([(a + 42, 0), (a + 48, 1), (a + 52, 1), (a + 60, 0)], "L", dn(1), tip=False)
    rp.expr(a + 52, "focus"); rp.exhale(a + 52, 1.0)
    rp.accent({"head.pitch": [(a + 56, 0), (a + 60, 6), (a + 64, 0)]})
    rp.walk(a + 64, b, (0.45, 23.4), ts=9)
    B.weather("086", fog=0.007, lightning=[0.7])
    shot_light(B, ["086"], (1.4, 23.2, 2.4), 30, (150, 175, 230), 1.0, name="k086")
    shot_light(B, ["086"], (1.8, 17.6, 2.2), 45, (150, 175, 230), 1.0, name="k086f")
    shot_light(B, ["086"], (1.9, 21.6, 2.0), 60, (150, 175, 230), 1.0, name="k086b")
    B.grade("storm")
    B.bake()
    B.cam.dolly("086", (2.6, 18.4, 1.7), (2.4, 26.0, 1.7), (0.4, 19.4, 1.8), (0.5, 21.5, 1.95), 30, 24)
    B.cam.shake("086", 0.75, amp=0.03, dur=0.5)
