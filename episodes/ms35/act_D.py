"""ACT D - TWIST (shots 131-143, global 10134-11339): the white eyes were protecting them all along.
D1 131-134 cavern: Herobrine kneels, the compasses point at each other, he steps into the light (BROTHER?!), taps Rocky's lamp white.
D2 135 flashback (6 vignettes, white card border, white flash cuts; vignette 0 sepia).
D3a 136-140 cavern: Rocky lowers his arms, a last moth scare, Kai hugs Steve, the brothers' hug, Rocky gives Steve his compass.
D3b 141-143 cavern: the rivals' shame, Mo on Herobrine's shoulder, everyone leaves the cracked lantern behind.
Helpers: act_B2 (+ act_C crack_overlay).
Deviations from the storyboard text (story logic): Steve's compass is worn by Rocky since A5/B1, so in 132 the needles of
ROCKY's chest compass (Steve's) and Herobrine's point at each other, and in 140 Rocky gives it back (no clink in 139).
The helmet lamp stays on Rocky's helmet (134: Herobrine taps it there). 137 is staged in the cavern (moths from the crack)."""
import math, random
from common import block, black, caption, fade
import common as C
from act_B2 import *
import act_B2 as L2

try:
    import bpy
    from mathutils import Vector as V
except ImportError:
    bpy = None

HB0 = (4.6, 35.2)          # where act C leaves Herobrine (facing +y)
RK0 = (4.1, 36.55)         # Rocky shielding the kids (facing -y)
ST1 = (4.85, 37.25)        # Steve after he got up
STAND = {"kai": (2.09, 37.3), "fuse": (-1.09, 37.3), "brick": (-4.04, 38.49), "mo": (-6.34, 40.71)}


def bone_parent_local(ob, ch, bone, loc=(0, 0, 0)):
    """like C.bone_parent but independent of the armature object's current world matrix"""
    from mathutils import Matrix as _Mx
    ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
    bl = ch.arm.data.bones[bone]
    ob.matrix_parent_inverse = (bl.matrix_local @ _Mx.Translation((0, bl.length, 0))).inverted()
    ob.location = loc


def chest_compass2(ch, name=None):
    cp = chest_compass(ch, name)
    bone_parent_local(cp["root"], ch, "chest", (0, -2.2 * ch.px, 20.6 * ch.px))
    return cp


def rocky_lamp2(ch, energy=60.0, emit=6.0):
    so, em = rocky_lamp(ch, energy, emit)
    px = ch.px
    bone_parent_local(so, ch, "head", (0, -5.3 * px, 32.8 * px))
    lens = bpy.data.objects.get(ch.name + "_lamplens")
    if lens is not None: bone_parent_local(lens, ch, "head", (0, -5.05 * px, 32.8 * px))
    return so, em


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


if bpy is not None:
    from act_C import crack_overlay

    def stand_up(p, f2, f3):
        """a SitPerf seated for the whole block stands up over f2..f3"""
        s = list(p.sits[0]); s[2] = f2; s[3] = f3; p.sits[0] = tuple(s)

    def seg(B, a, b, fn):
        """camera function on local frames a..b (inside a shot). The frames on both sides of the segment are hard
        cuts: the camera keys there are made CONSTANT after the framework keys the camera (no motion-blur smear)."""
        for f in range(a, b + 1): B.cam.fn[f] = (fn, a, b)
        cam = B.cam
        if not hasattr(cam, "_segcuts"):
            cam._segcuts = set(); orig = cam.finish
            def _finish():
                orig()
                for idb in (cam.ob, cam.data):
                    for fc in fcurves(idb):
                        for k in fc.keyframe_points:
                            if int(round(k.co.x)) in cam._segcuts: k.interpolation = "CONSTANT"
            cam.finish = _finish
        cam._segcuts.update({a - 1, b})

    def needle_aim(cp, target_fn, keys, B):
        """key the compass needle (after bake): keys [(f, 'swing'|'aim', amount)] -> rotation_euler.z.
        'aim' points the red tip at target_fn(f) projected on the compass face."""
        nd = cp["needle"]; nd.rotation_mode = "XYZ"
        for f, mode, amt in keys:
            S().frame_set(f)
            if mode == "aim":
                M = cp["root"].matrix_world.inverted(); q = M @ target_fn(f)
                a = math.atan2(-q.x, q.y)
            else:
                a = amt
            nd.rotation_euler = (0, 0, a); nd.keyframe_insert("rotation_euler", index=2, frame=f)

    def cavern_after_c(B, lamp_on_from=None):
        """the cavern as act C leaves it: cracked altar lantern almost dark, amber light low"""
        I = B.set("amber_cavern")
        B.sets.add_fog(I, density=0.010, ground=True)
        L2.cavern_lights(I, dome=0.4, cold=0.45, rows=0.55)
        al = I["props"]["altar_lantern"]
        al["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
        al["light"].data.energy = 6
        crack_overlay(al["obj"], 3.2)
        return I

    def hb_light(B, hb, keys):
        flood = point_light(hb.name + "_flood", (0, 0, 0), 0.0, (225, 235, 255), 0.3)
        bone_parent_local(flood, hb, "head", (0, 9 * hb.px, 40 * hb.px)); key_energy(flood, keys); return flood

    def standing_kids(B, I, sit_until=None, names=("mo", "brick", "fuse", "kai")):
        """the kids: seated -> stand up in front of their stones (sit_until=(f2,f3)) or already standing; returns (ch, p) dicts"""
        chs, ps = {}, {}
        for k in names:
            if sit_until:
                ch, p = sitter(B, k, "seat_" + k, off=0.22); stand_up(p, *sit_until)
                p.walk(sit_until[0] + 2, sit_until[1] + 4, STAND[k], ts=10, face=False)
            else:
                ch, p = B.cast(k, STAND[k], 0)
            chs[k] = ch; ps[k] = p
        return chs, ps

    def cam_overlay(B, lens_keys, border=True, sepia=None, flashes=()):
        """flashback card: white border, sepia tint frames, white flash frames - planes parented to the camera.
        lens_keys [(f, lens)] CONSTANT so the overlay always covers the frame. hide_viewport: ignored by ray QC."""
        cam = B.cam.ob; d = 0.1
        root = link(bpy.data.objects.new("ovl_root", None)); root.parent = cam; root.location = (0, 0, -d)
        hw = d * 18 / 30.0; hh = hw * 9 / 16.0                      # sized for a 30 mm lens; scaled by 30/lens
        def plane(name, cx, cy, w, h, mat):
            me = bpy.data.meshes.new(name)
            me.from_pydata([(cx - w / 2, cy - h / 2, 0), (cx + w / 2, cy - h / 2, 0), (cx + w / 2, cy + h / 2, 0), (cx - w / 2, cy + h / 2, 0)], [], [(0, 1, 2, 3)])
            me.materials.append(mat); o = link(bpy.data.objects.new(name, me)); o.parent = root
            for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
                try: setattr(o, a, False)
                except Exception: pass
            o.hide_viewport = True
            return o
        out = {}
        if border:
            m, _ = L2.emis_mat("ovl_white", (250, 248, 240), 1.6); t = hw * 0.07
            out["border"] = [plane("ovl_bT", 0, hh - t / 2, 2.2 * hw, t, m), plane("ovl_bB", 0, -hh + t / 2, 2.2 * hw, t, m),
                             plane("ovl_bL", -hw + t / 2, 0, t, 2.2 * hh, m), plane("ovl_bR", hw - t / 2, 0, t, 2.2 * hh, m)]
        if sepia:
            m = bpy.data.materials.new("ovl_sepia"); m.use_nodes = True; nt = m.node_tree
            for n in list(nt.nodes):
                if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (1.0, 0.80, 0.52, 1)
            nt.links.new(tr.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
            sp_ = plane("ovl_sepia", 0, 0, 2.3 * hw, 2.3 * hh, m); sp_.location.z = 0.002
            B.visible([sp_], sepia[0], sepia[1]); out["sepia"] = sp_
        if flashes:
            m, _ = L2.emis_mat("ovl_flash", (255, 255, 255), 3.0)
            fl = plane("ovl_flash", 0, 0, 2.3 * hw, 2.3 * hh, m); fl.location.z = 0.004
            fl.hide_render = True; fl.keyframe_insert("hide_render", frame=1)
            for a, b in flashes:
                fl.hide_render = False; fl.keyframe_insert("hide_render", frame=a)
                fl.hide_render = True; fl.keyframe_insert("hide_render", frame=b + 1)
            for fc in fcurves(fl):
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
            out["flash"] = fl
        for f, lens in lens_keys:
            s = 30.0 / lens; root.scale = (s, s, 1); root.keyframe_insert("scale", frame=f)
        for fc in fcurves(root):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
        return out

    def carry(ch, delta_fn, f0, f1):
        """after bake: shift the armature's baked location by delta_fn(f) on [f0, f1] (rides a cart / is carried)"""
        arm = ch.arm; base = {}
        for f in range(f0, f1 + 1):
            S().frame_set(f); base[f] = arm.location.copy()
        for f in range(f0, f1 + 1):
            arm.location = base[f] + delta_fn(f); arm.keyframe_insert("location", frame=f)


# ====================================================================================================== D1 131-134
@block("131-134", name="D1_reveal")
def D1_reveal(B):
    I = cavern_after_c(B); M = I["marks"]
    A = {sh: B.range(sh) for sh in B.shots}
    a131, b131 = A["131"]; a132, b132 = A["132"]; a133, b133 = A["133"]; a134, b134 = A["134"]
    # kids: awake on their stones, stand up while the camera is on Herobrine, turn to face him
    kc, kp = standing_kids(B, I, sit_until=(18, 40))
    for j, (k, p) in enumerate(kp.items()):
        p.expr(1, "worried"); p.turn(46 + 4 * j, 62 + 4 * j, yaw_to(STAND[k], HB0))
        p.look(1, V((HB0[0], HB0[1], 1.4)), 0.7)
        p.expr(a133 + 30, "surprised"); p.expr(a134 + 30, "oh")
    # Rocky: still shielding (continuity with 130), bows when Herobrine reaches for the lamp
    rk, rp = B.cast("rocky", RK0, 0)
    lamp, lamp_em = rocky_lamp2(rk, 0.0)
    rcmp = chest_compass2(rk, "steve_compass_on_rocky")
    shield = lambda f: {"armL.abd": 82, "armR.abd": 82, "armL.fwd": 12, "armR.fwd": 12, "armL.elbow": 8, "armR.elbow": 8,
                        "armL.twist": -60, "armR.twist": 60}
    rp.pose_layer([(1, 1), (a134 + 4, 1), (a134 + 20, 0.55), (b134, 0.55)], shield)
    rp.crouch([(1, 0.35), (a133, 0.35), (a133 + 30, 0.15), (a134 + 6, 0.15), (a134 + 18, 0.6), (a134 + 40, 0.6), (b134, 0.3)], depth=2.4, lean=-4)
    rp.accent({"head.pitch": [(a134 + 6, 0), (a134 + 18, 24), (a134 + 34, 22), (a134 + 46, -6), (b134, 0)],
               "head.roll": [(1, 0), (8, 3), (16, -3), (24, 2), (32, 0)]})
    rp.expr(1, "eek"); rp.expr(30, "worried"); rp.expr(a133 + 26, "shock"); rp.expr(a134 + 10, "scared"); rp.expr(a134 + 26, "surprised")
    rp.expr(a134 + 46, "oh")
    rp.look(1, V((HB0[0], HB0[1], 1.0))); rp.look(a133 + 10, V((4.45, 35.7, 1.7)))
    # Steve: gets up, comes beside Rocky, stares at the compass, then at the face
    st, sp = sitter(B, "steve", "seat_steve", off=0.22); stand_up(sp, 18, 32)
    walk_pts(sp, 20, 66, [(5.05, 38.65), (4.6, 38.1), ST1], ts=10)
    sp.turn(66, 78, yaw_to(ST1, HB0))
    sp.expr(1, "worried"); sp.expr(a132 + 8, "surprised"); sp.expr(a133 + 26, "shock"); sp.expr(a133 + 60, "sad"); sp.expr(a134 + 40, "oh")
    sp.look(1, V((HB0[0], HB0[1], 1.0))); sp.look(a132 + 4, V((4.1, 36.4, 1.35)), 0.8); sp.look(a132 + 40, V((HB0[0], HB0[1], 0.9)))
    sp.look(a133 + 10, V((4.45, 35.7, 1.65)))
    sp.take(a133 + 26, 0.6)
    # Herobrine: kneels, rises into the light, steps forward, taps the lamp
    hb, hp = B.cast("herobrine", HB0, 180)
    hcmp = chest_compass2(hb)
    hp.crouch([(1, 0), (6, 0), (26, 1.0), (a133 + 4, 1.0), (a133 + 34, 0.0)], depth=4.6, lean=10)
    hp.pose_layer([(4, 0), (22, 1), (a133 + 4, 1), (a133 + 30, 0)],
                  lambda f: {"armL.fwd": 52, "armL.abd": 14, "armL.elbow": 64, "armR.fwd": 34, "armR.abd": 18, "armR.elbow": 40})
    hp.walk(a133 + 38, a133 + 62, (4.45, 35.7), ts=11, face=False)
    hp.expr(1, "focus"); hp.expr(12, "sad"); hp.expr(a133 + 50, "worried"); hp.expr(a133 + 72, "smile"); hp.expr(a134 + 50, "smile")
    hp.look(1, V((RK0[0], RK0[1], 1.9))); hp.look(a132, V((ST1[0], ST1[1], 1.6)))
    hp.look(a134, V((RK0[0], RK0[1] - 0.45, 1.95)))
    hp.accent({"head.pitch": [(10, 0), (24, 8), (a132, 6), (a133, 4), (a133 + 30, -4), (a133 + 60, 0)]})
    # tap: right hand to the lamp (positions sampled from Rocky's baked pose)
    rp.bake(); rp.bake = lambda: None
    lamp_pts = sample(B, {"lamp": (rk, "head", (0, -6.2, 32.8))})["lamp"]
    hp.grab([(a134 + 8, 0), (a134 + 20, 1), (a134 + 30, 1), (a134 + 42, 0)], "R", lambda f: lamp_pts[min(max(f, 1), B.n)])
    hp.accent({"chest.pitch": [(a134 + 8, 0), (a134 + 22, 6), (a134 + 30, 6), (a134 + 42, 0)]})
    B.bake()
    kc_k = kc
    # eyes: soften (131), soft in the light (133), pulse at the tap (134)
    tap = a134 + 24
    herobrine_glow(hb, [(1, 22), (10, 22), (44, 6), (a134, 6), (tap, 16), (tap + 12, 6)],
                   [(1, 1.2), (10, 1.2), (44, 0.5), (a134, 0.5), (tap, 1.4), (tap + 12, 0.6)])
    hb_light(B, hb, [(1, 220), (10, 220), (44, 90), (b134, 90)])
    lk = [(1, 0), (tap, 0), (tap + 1, 130)]
    key_energy(lamp, lk, "CONSTANT"); key_val(lamp_em, [(1, 0.0), (tap, 0.0), (tap + 1, 7.0)], "CONSTANT")
    # compass needles: swing, then point at each other (132)
    def other(cp): return lambda f: cp["root"].matrix_world.to_translation()
    sw = [(a132 + 6 + 3 * k, "swing", 0.9 * math.sin(k * 1.9) * (1 - k / 10.0)) for k in range(10)]
    needle_aim(rcmp, other(hcmp), [(1, "swing", 0.3)] + sw + [(a132 + 38, "aim", 0), (b134, "aim", 0)], B)
    needle_aim(hcmp, other(rcmp), [(1, "swing", -0.4)] + [(f, m, -a) for f, m, a in sw] + [(a132 + 40, "aim", 0), (a133 + 40, "aim", 0), (b134, "aim", 0)], B)
    glint = point_light("cmp_glint", tuple(rcmp["root"].matrix_world.to_translation()), 0.0, (235, 242, 255), 0.02)
    bone_parent_local(glint, rk, "chest", (0, -6 * rk.px, 20.6 * rk.px))
    key_energy(glint, [(1, 0), (a132 + 30, 0), (a132 + 40, 6), (b132, 3), (b132 + 1, 0)])
    # contact check for the tap
    S().frame_set(tap); d = (bone_pt(hb, "hand.R", (-6, 0, 10.5)) - lamp_pts[tap]).length
    B.notes.append("CONTACT D1 tap: hand tip -> lamp %.2f m" % d)
    # per-shot faces lights
    kl = area_light("k131", (6.6, 36.4, 1.6), (4.6, 35.2, 1.0), 25, (230, 236, 255), 1.2); shot_energy(B, kl, ["131"], 25)
    kl = area_light("k132", (5.6, 35.4, 2.2), (4.6, 36.8, 1.5), 30, (230, 236, 255), 1.2); shot_energy(B, kl, ["132"], 30)
    kl = area_light("k133", (5.4, 36.8, 2.2), (4.45, 35.7, 1.6), 0, (232, 238, 255), 1.0)
    key_energy(kl, [(1, 0), (a133, 0), (a133 + 40, 4), (a133 + 64, 60), (b133, 60), (b133 + 1, 0)])
    kl = area_light("k134", (3.0, 35.4, 2.6), (4.1, 36.1, 1.9), 20, (230, 236, 255), 1.0); shot_energy(B, kl, ["134"], 20)
    kl = area_light("k134e", (5.8, 35.3, 2.4), (4.2, 36.3, 1.8), 30, (230, 236, 255), 1.2); shot_energy(B, kl, ["134"], 30)
    # cameras
    B.cam.move("131", (1.3, 34.8, 1.5), (1.45, 34.9, 1.45), (4.35, 35.95, 1.35), (4.4, 35.9, 1.3), 24, 26)
    B.cam.move("132", (5.85, 33.8, 1.6), (5.7, 34.0, 1.6), (4.1, 36.55, 1.8), (4.1, 36.55, 1.75), 32, 34)
    B.cam.move("133", (6.55, 36.75, 1.25), (6.4, 36.7, 1.35), (4.6, 35.25, 0.95), (4.45, 35.7, 1.45), 30, 32)
    B.cam.move("134", (6.3, 36.0, 1.7), (6.25, 36.1, 1.7), (4.25, 36.15, 1.6), (4.2, 36.2, 1.62), 32, 34)
    B.grade("cave")
    collqc(B, {"steve": sp, "rocky": rp, "herobrine": hp, **kp}, allow=[("herobrine", "rocky", a134, b134)])
    frameqc(B, {"131": ["herobrine"], "132": ["steve"], "133": ["herobrine"], "134": ["rocky"]})
    cut_constant(B)


# ====================================================================================================== D2 135 flashback
FB_FOREST = (0.0, 0.0, 0.0)
FB_MINE = (300.0, 0.0, 0.0)


@block("135", name="D2_flashback")
def D2_flashback(B):
    import sets35 as S35
    mine = S35.mine_tunnels(origin=FB_MINE)
    for o in (mine["props"]["cart_end"],): o.hide_render = True; o.hide_viewport = True
    I = B.set("dark_forest")
    M = I["marks"]
    V0, V1, V2, V3, V4, V5 = (1, 48), (49, 78), (79, 108), (109, 138), (139, 168), (169, 198)
    flashes = [(1, 2), (37, 38), (49, 50), (79, 80), (109, 110), (139, 140), (169, 170)]
    # ---------------------------------------------------------------- V0 years ago: the young brother saves a small kid
    lure0 = S35.amber_lantern("fb_lure0", (2.15, 33.9, 1.75), 0.8, 12.0, 60.0, 0.0)
    mo0, mp0 = B.cast("mo", (1.7, 31.2), 180, name="mo0"); mp0.__class__ = SitPerf
    mp0.walk(2, 26, (1.95, 32.5), ts=11); mp0.expr(1, "smile"); mp0.look(1, V((2.15, 33.9, 1.5)))
    mp0.walk(28, 40, (1.75, 31.85), ts=8, face=False); mp0.expr(29, "eek"); mp0.take(29, 0.8)
    yb, ybp = B.cast("steve", (0.9, 29.0), 160, name="young")
    hb0, hbp0 = B.cast("herobrine", (0.9, 29.0), 160, name="hb0")
    for p in (ybp, hbp0):
        p.walk(4, 24, (1.55, 31.75), ts=7, run=True)
        p.grab([(20, 0), (26, 1), (36, 1), (42, 0)], "L", lambda f: mp0.shoulder_est(f, "L") + V((0, 0, 0.03)))
        p.walk(28, 40, (1.15, 31.1), ts=8, face=False)
        p.pose_layer([(30, 0), (35, 1), (39, 1), (45, 0.15)], lambda f: {"armR.fwd": 118, "armR.abd": -10, "armR.elbow": 70, "armR.twist": 30})
        p.accent({"chest.pitch": [(30, 0), (35, -10), (48, -6)], "head.yaw": [(30, 0), (35, -12), (48, -6)]})
        p.look(1, V((2.15, 33.9, 1.7)))
    ybp.expr(1, "worried"); ybp.expr(26, "angry"); ybp.expr(33, "scared")
    hbp0.expr(1, "worried"); hbp0.expr(38, "focus")
    # ---------------------------------------------------------------- V1 the hook: his hand stops Kai (sleeve)
    kai1, kp1 = B.cast("kai", (2.75, 18.6), 180, name="kai1")
    kp1.walk(48, 64, (2.75, 19.75), ts=10); kp1.expr(48, "smile"); kp1.expr(64, "surprised"); kp1.take(64, 0.7)
    kp1.look(48, V((3.0, 26.0, 1.4))); kp1.look(66, V((1.9, 19.2, 1.5)))
    hb1, hbp1 = B.cast("herobrine", (2.1, 19.85), 115, name="hb1")
    kp1.bake(); kp1.bake = lambda: None
    sleeve = sample(B, {"s": (kai1, "forearm.L", (6, 0, 13))}, 40, 80)["s"]
    hbp1.grab([(54, 0), (61, 1), (78, 1)], "R", lambda f: sleeve[min(max(f, 40), 80)])
    hbp1.expr(48, "focus"); hbp1.look(48, kp1)
    # ---------------------------------------------------------------- V2 he carves the warning mark
    tx, ty, _ = M["mark_tree_1"]
    hb2, hbp2 = B.cast("herobrine", (tx - 0.05, ty + 0.5), 90, name="hb2")
    dec = V(M["mark_decal_1"])
    hbp2.grab([(80, 0), (86, 1), (108, 1)], "R", lambda f: dec + V((-0.03, 0.12 * math.sin(f * 0.9), 0.1 * math.cos(f * 0.45) - 0.05)))
    hbp2.expr(79, "focus"); hbp2.look(79, dec)
    hbp2.accent({"chest.yaw": [(80, 0), (90, 6), (100, -4), (108, 0)]})
    # ---------------------------------------------------------------- V3 in the fog he chases the amber light away from the rivals
    lure3 = S35.amber_lantern("fb_lure3", (1.6, 47.6, 1.5), 0.8, 12.0, 60.0, 0.0)
    br3, brp3 = B.cast("brick", (0.3, 43.4), 20, name="brick3")
    fu3, fup3 = B.cast("fuse", (2.0, 43.0), -10, name="fuse3")
    for p in (brp3, fup3):
        p.expr(109, "scared"); p.crouch([(109, 0.4), (138, 0.5)], depth=2.0, lean=-6); p.look(109, V((1.6, 47.6, 1.5)))
    hb3, hbp3 = B.cast("herobrine", (2.9, 44.2), 0, name="hb3")
    hbp3.walk(112, 136, (1.75, 47.0), ts=6.5, run=True); hbp3.expr(109, "angry"); hbp3.look(109, V((1.6, 48.5, 1.5)))
    hbp3.pose_layer([(118, 0), (126, 1), (138, 1)], lambda f: {"armR.fwd": 95, "armR.abd": 8, "armR.elbow": 10})
    S35.add_fog(I, density=0.05, ground=True, center=(1.5, 47.0, 2.0), size=(14.0, 14.0, 6.0))
    # ---------------------------------------------------------------- V4 the mine: he taps Rocky's dead lamp from behind
    mx, my = FB_MINE[0] + 0.3, 22.0
    rk4, rkp4 = B.cast("rocky", (mx, my), 0, name="rocky4")
    lamp4, lem4 = rocky_lamp2(rk4, 0.0)
    rkp4.expr(139, "scared"); rkp4.crouch([(139, 0.8), (168, 0.8)], depth=6.0, lean=18); rkp4.look(139, V((mx, my - 4, 1.8)))
    hb4, hbp4 = B.cast("herobrine", (mx - 0.3, my + 0.8), 22, name="hb4")
    rkp4.bake(); rkp4.bake = lambda: None
    top4 = sample(B, {"t": (rk4, "head", (0, 4.6, 31.0))}, 135, 170)["t"]
    hbp4.grab([(142, 0), (150, 1), (156, 1), (162, 0)], "R", lambda f: top4[min(max(f, 135), 170)])
    hbp4.expr(139, "focus"); hbp4.look(139, V((mx, my, 2.1)))
    # ---------------------------------------------------------------- V5 the broken track: he brakes Rocky's minecart
    tz = -8.0
    cart_x0, cart_x1 = FB_MINE[0] - 90.6, FB_MINE[0] - 94.7
    cart = S35.minecart("fb_cart", (cart_x0, 60.5, tz), 90)
    def cart_x(f):
        u = min(1.0, max(0.0, (f - 169) / 26.0)); return cart_x0 + (cart_x1 - cart_x0) * (1 - (1 - u) ** 2.2)
    for f in range(160, 199):
        cart.location = (cart_x(f), 60.5, tz); cart.keyframe_insert("location", frame=f)
    rk5, rkp5 = B.cast("rocky", (cart_x0, 60.5), -90, name="rocky5")
    rkp5.__class__ = SitPerf; rkp5.sit(-10, -5, seat_top=0.24)
    rkp5.expr(169, "eek"); rkp5.pose_layer([(169, 1)], lambda f: {"armL.fwd": 70, "armR.fwd": 70, "armL.abd": 30, "armR.abd": 30, "armL.elbow": 40, "armR.elbow": 40})
    hb5, hbp5 = B.cast("herobrine", (cart_x0 + 0.95, 60.5), -90, name="hb5")
    hbp5.crouch([(169, 0.5), (198, 0.6)], depth=3.0, lean=-18)
    for sd, dy in (("L", -0.32), ("R", 0.32)):
        hbp5.grab([(169, 1), (198, 1)], sd, lambda f, dy=dy: V((cart_x0 + 0.52, 60.5 + dy, 0.66)))
    hbp5.expr(169, "angry")
    # ---------------------------------------------------------------- bake + per-vignette visibility
    B.bake()
    hide_char2(B, "mo0", mo0, *V0); hide_char2(B, "young", yb, 1, 39); hide_char2(B, "hb0", hb0, 39, V0[1] + 1)
    L2.vis(B, [lure0["obj"]], 1, V0[1] + 1)
    key_energy(lure0["light"], [(1, 60), (30, 60), (34, 900), (38, 900), (40, 40)])
    hide_char2(B, "kai1", kai1, *(V1[0], V1[1] + 1)); hide_char2(B, "hb1", hb1, V1[0], V1[1] + 1)
    hide_char2(B, "hb2", hb2, V2[0], V2[1] + 1)
    for nm, ch in (("brick3", br3), ("fuse3", fu3), ("hb3", hb3)): hide_char2(B, nm, ch, V3[0], V3[1] + 1)
    L2.vis(B, [lure3["obj"]], V3[0], V3[1] + 1)
    def lure3_path(f):
        u = max(0.0, (f - 118) / 20.0); return V((1.6 - 0.4 * u, 47.6 + 3.5 * u * u, 1.5 + 0.5 * u))
    for f in range(V3[0], V3[1] + 1):
        lure3["obj"].location = lure3_path(f); lure3["obj"].keyframe_insert("location", frame=f)
    hide_char2(B, "rocky4", rk4, V4[0], V4[1] + 1); hide_char2(B, "hb4", hb4, V4[0], V4[1] + 1)
    key_energy(lamp4, [(1, 0), (152, 0), (153, 120)], "CONSTANT"); key_val(lem4, [(1, 0.0), (152, 0.0), (153, 7.0)], "CONSTANT")
    hide_char2(B, "rocky5", rk5, V5[0], V5[1] + 1); hide_char2(B, "hb5", hb5, V5[0], V5[1] + 1); L2.vis(B, [cart], V5[0] - 9, V5[1] + 1)
    # V5 chars ride at the bottom of the slope (z -8): parent to an empty, Rocky follows the cart
    low = link(bpy.data.objects.new("fb_low", None)); low.location = (0, 0, tz)
    carry(rk5, lambda f: V((cart_x(f) - cart_x0, 0, 0.0)), 160, 198)
    carry(hb5, lambda f: V((cart_x(f) - cart_x0, 0, 0.0)), 160, 198)
    for ch in (rk5, hb5): ch.arm.parent = low
    # white eyes: young brother has none; Herobrine instances glow
    for ch in (hb0, hb1, hb2, hb3, hb4, hb5):
        herobrine_glow(ch, [(1, 18)], [(1, 0.7)])
    herobrine_glow(hb0, [(1, 18), (39, 70), (46, 26)], [(1, 0.7), (39, 3.0), (46, 1.0)])
    # per-vignette light on faces
    kl = area_light("fbk0", (0.0, 31.2, 2.2), (1.6, 31.8, 1.2), 0, (255, 220, 170), 1.5)
    key_energy(kl, [(1, 120), (V0[1], 120), (V0[1] + 1, 0)], "CONSTANT")
    kl = area_light("fbk1", (1.2, 21.2, 2.0), (2.3, 19.6, 1.2), 0, (225, 235, 255), 1.2)
    key_energy(kl, [(1, 0), (V1[0], 80), (V1[1], 80), (V1[1] + 1, 0)], "CONSTANT")
    kl = area_light("fbk2", (3.4, 11.4, 2.0), (4.6, 13.0, 1.5), 0, (225, 235, 255), 1.2)
    key_energy(kl, [(1, 0), (V2[0], 70), (V2[1], 70), (V2[1] + 1, 0)], "CONSTANT")
    kl = area_light("fbk3", (3.4, 42.6, 2.4), (1.6, 45.5, 1.3), 0, (225, 235, 255), 2.0)
    key_energy(kl, [(1, 0), (V3[0], 110), (V3[1], 110), (V3[1] + 1, 0)], "CONSTANT")
    kl = area_light("fbk4", (mx + 1.6, my - 1.2, 2.6), (mx, my + 0.4, 1.8), 0, (225, 235, 255), 1.2)
    key_energy(kl, [(1, 0), (V4[0], 60), (V4[1], 60), (V4[1] + 1, 0)], "CONSTANT")
    kl = area_light("fbk5", (cart_x1 + 1.0, 58.4, tz + 2.6), (cart_x1 + 0.6, 60.5, tz + 1.0), 0, (225, 235, 255), 1.5)
    key_energy(kl, [(1, 0), (V5[0], 90), (V5[1], 90), (V5[1] + 1, 0)], "CONSTANT")
    # cameras (one per vignette; two in V0)
    def lin(l0, l1, k0, k1, lens0, lens1=None):
        lens1 = lens1 or lens0
        return lambda f, u: (V(l0).lerp(V(l1), smooth(u)), V(k0).lerp(V(k1), smooth(u)), lens0 + (lens1 - lens0) * smooth(u), 0.0)
    seg(B, 1, 38, lin((-1.3, 32.3, 1.25), (-1.05, 32.1, 1.25), (1.7, 32.0, 1.0), (1.5, 31.7, 1.05), 28))
    seg(B, 39, 48, lin((-0.05, 32.75, 1.6), (0.05, 32.6, 1.6), (1.15, 31.1, 1.6), (1.15, 31.1, 1.62), 40))
    seg(B, 49, 78, lin((4.25, 21.3, 1.3), (4.1, 21.15, 1.28), (2.5, 19.5, 1.05), (2.45, 19.6, 1.05), 34))
    seg(B, 79, 108, lin((2.6, 11.4, 1.7), (2.8, 11.6, 1.7), (4.8, 13.0, 1.55), (4.8, 13.0, 1.6), 30))
    seg(B, 109, 138, lin((3.6, 40.3, 1.3), (3.3, 40.6, 1.32), (1.6, 46.0, 1.4), (1.5, 47.4, 1.6), 24))
    seg(B, 139, 168, lin((mx + 2.3, my - 1.2, 1.7), (mx + 2.1, my - 1.0, 1.75), (mx - 0.1, my + 0.3, 1.7), (mx - 0.1, my + 0.3, 1.75), 34))
    seg(B, 169, 198, lin((cart_x1 + 1.2, 57.4, tz + 1.3), (cart_x1 + 0.7, 57.6, tz + 1.3), (cart_x0 - 0.4, 60.5, tz + 0.9), (cart_x1 + 0.4, 60.5, tz + 0.9), 24))
    lens_keys = [(1, 28), (39, 40), (49, 34), (79, 30), (109, 24), (139, 34), (169, 24)]
    # overlay scale follows the lens (CONSTANT per vignette; close enough while the lens eases a few mm)
    cam_overlay(B, lens_keys, border=True, sepia=(1, 49), flashes=flashes)
    B.grade("night")
    collqc(B, {"mo0": mp0, "young": ybp, "kai1": kp1, "hb1": hbp1, "hb2": hbp2, "brick3": brp3, "fuse3": fup3, "hb3": hbp3},
           allow=[("young", "mo0", 18, 44), ("hb0", "mo0", 18, 44), ("hb1", "kai1", 50, 80)])
    # mine vignettes: check cameras against the mine set by hand (framework CAMQC only knows the forest)
    for f in (139, 168, 169, 198):
        fn, a, b = B.cam.fn[f]; loc = fn(f, (f - a) / max(1, b - a))[0]
        lz = (loc[0], loc[1], loc[2] - (tz if f >= 169 else 0) + (tz if f >= 169 else 0))
        if not S35.is_free(mine, lz, 0.25, ground=False): B.notes.append("CAMQC D2 mine camera in geometry at f%d %s" % (f, tuple(round(v, 2) for v in lz)))
    frameqc(B, {"135": []})
    cut_constant(B, extra_frames=[38, 48, 78, 108, 138, 168])


# ====================================================================================================== D3a 136-140
HB1 = (4.45, 35.7)


if bpy is not None:
    def uv_plane(name, w, h, u0, u1, mat):
        """vertical paper quad in the XZ plane (faces -y), UVs u0..u1 of the texture"""
        me = bpy.data.meshes.new(name)
        me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(); 
        for i, (u, v) in enumerate(((u0, 0), (u1, 0), (u1, 1), (u0, 1))): uv.data[i].uv = (u, v)
        me.materials.append(mat); return link(bpy.data.objects.new(name, me))

    def hug(p, keys, lift=0):
        p.pose_layer(keys, lambda f: {"armL.fwd": 84 + lift, "armR.fwd": 84 + lift, "armL.abd": -6, "armR.abd": -6,
                                      "armL.elbow": 72, "armR.elbow": 72, "armL.twist": -20, "armR.twist": 20})
        p.accent({"head.roll": [(keys[0][0], 0), (keys[1][0], 10), (keys[-2][0], 10), (keys[-1][0], 0)]})


@block("136-140", name="D3a_reunion")
def D3a_reunion(B):
    I = cavern_after_c(B)
    A = {sh: B.range(sh) for sh in B.shots}
    a136, b136 = A["136"]; a137, b137 = A["137"]; a138, b138 = A["138"]; a139, b139 = A["139"]; a140, b140 = A["140"]
    kc, kp = standing_kids(B, I)
    for k, p in kp.items():
        p.turn(1, 2, yaw_to(STAND[k], HB1), steps=False); p.expr(1, "oh"); p.look(1, V((HB1[0], HB1[1], 1.6)), 0.7)
    # 137 scare: everybody ducks
    for j, (k, p) in enumerate(kp.items()):
        d0 = a137 + 14 + 2 * j
        p.crouch([(d0, 0), (d0 + 6, 1), (a137 + 50, 1), (a137 + 62, 0)], depth=5.0, lean=26)
        p.pose_layer([(d0, 0), (d0 + 6, 1), (a137 + 50, 1), (a137 + 62, 0)],
                     lambda f: {"armL.fwd": 160, "armR.fwd": 160, "armL.abd": 18, "armR.abd": 18, "armL.elbow": 100, "armR.elbow": 100})
        p.expr(d0, "eek"); p.expr(a137 + 62, "phew")
    # Rocky: lowers his arms (136), ducks (137), gives the compass back (140)
    rk, rp = B.cast("rocky", RK0, 0)
    lamp, lamp_em = rocky_lamp2(rk, 130.0, 2.5)
    rcmp = chest_compass2(rk, "steve_compass_on_rocky")
    shield = lambda f: {"armL.abd": 82, "armR.abd": 82, "armL.fwd": 12, "armR.fwd": 12, "armL.elbow": 8, "armR.elbow": 8,
                        "armL.twist": -60, "armR.twist": 60}
    rp.pose_layer([(1, 0.55), (12, 0.55), (60, 0.0)], shield)
    rp.crouch([(1, 0.3), (40, 0.0), (a137 + 14, 0), (a137 + 20, 0.8), (a137 + 50, 0.8), (a137 + 62, 0)], depth=3.0, lean=16)
    rp.accent({"head.pitch": [(1, 0), (20, 16), (44, 14), (60, 0)]})
    rp.expr(1, "shock"); rp.expr(22, "sad"); rp.expr(52, "relief"); rp.expr(a137 + 16, "eek"); rp.expr(a137 + 64, "phew")
    rp.look(1, V((HB1[0], HB1[1], 1.65))); rp.look(a138, V((4.5, 37.4, 1.4)))
    # 140: turn to Steve, lift the compass off, hand it over, stand tall
    rp.turn(a140 + 2, a140 + 10, yaw_to(RK0, ST1))
    rp.look(a140, V((ST1[0], ST1[1], 1.6)))
    rp.pose_layer([(a140 + 6, 0), (a140 + 12, 1), (a140 + 15, 1), (a140 + 19, 0)],
                  lambda f: {"armR.fwd": 60, "armR.abd": -18, "armR.elbow": 118, "armR.twist": -30})
    mid = V(((RK0[0] + ST1[0]) / 2, (RK0[1] + ST1[1]) / 2, 1.2))
    rp.grab([(a140 + 16, 0), (a140 + 23, 1), (a140 + 28, 1), (a140 + 34, 0)], "R", lambda f: mid)
    rp.accent({"spine.pitch": [(a140 + 34, 0), (a140 + 42, -7)], "chest.pitch": [(a140 + 34, 0), (a140 + 42, -6)],
               "sq.chest": [(a140 + 34, 0), (a140 + 42, 0.05)]})
    rp.expr(a140 + 4, "smile"); rp.expr(a140 + 36, "happy")
    # Steve: Kai's hug (138), the brothers' hug (139), hangs the compass on (140)
    st, sp = B.cast("steve", ST1, yaw_to(ST1, HB0))
    sp.expr(1, "oh"); sp.look(1, V((HB1[0], HB1[1], 1.6)))
    sp.crouch([(a137 + 16, 0), (a137 + 22, 0.7), (a137 + 50, 0.7), (a137 + 62, 0)], depth=4.0, lean=22)
    sp.expr(a137 + 18, "eek"); sp.expr(a137 + 62, "phew")
    sp.turn(a138 + 4, a138 + 18, -90); sp.look(a138, V((3.0, 37.5, 1.3))); sp.expr(a138 + 10, "surprised"); sp.expr(a138 + 26, "happy")
    hug(sp, [(a138 + 26, 0), (a138 + 34, 1), (b138 - 6, 1), (b138 + 4, 0)], lift=-10)
    sp.turn(a139 + 4, a139 + 20, 0); sp.look(a139, V((HB1[0], HB1[1], 1.6)))
    sp.expr(a139 + 8, "sad"); sp.expr(a139 + 60, "happy")
    hug(sp, [(a139 + 34, 0), (a139 + 42, 1), (b139 - 8, 1), (b139 + 4, 0)])
    sp.turn(a140 + 2, a140 + 10, yaw_to(ST1, RK0)); sp.look(a140, V((RK0[0], RK0[1], 1.9)))
    sp.grab([(a140 + 21, 0), (a140 + 26, 1), (a140 + 29, 1), (a140 + 34, 0)], "R", lambda f: mid + V((0, 0, 0.04)))
    sp.pose_layer([(a140 + 30, 0), (a140 + 35, 1), (a140 + 40, 1), (a140 + 47, 0)],
                  lambda f: {"armL.fwd": 140, "armR.fwd": 140, "armL.abd": 16, "armR.abd": 16, "armL.elbow": 92, "armR.elbow": 92})
    sp.expr(a140 + 24, "smile"); sp.expr(a140 + 58, "happy")
    sp.turn(a140 + 42, a140 + 52, yaw_to(ST1, (3.4, 37.5))); sp.look(a140 + 44, V((3.4, 37.5, 1.55)))
    # Kai runs to Steve (138), steps back (139)
    kq = kp["kai"]
    walk_pts(kq, a138 + 2, a138 + 26, [(3.0, 37.55), (4.3, 37.45)], ts=6.5, run=True)
    kq.expr(a138, "excited"); kq.expr(a138 + 22, "laugh"); kq.look(a138, sp)
    hug(kq, [(a138 + 24, 0), (a138 + 32, 1), (b138 - 6, 1), (b138 + 4, 0)], lift=-6)
    kq.crouch([(a138 + 24, 0), (a138 + 32, 1), (b138 - 6, 1), (b138 + 6, 0)], depth=3.0, lean=4)
    kq.walk(a139 + 2, a139 + 20, (3.7, 38.0), ts=9, face=False); kq.turn(a139 + 20, a139 + 30, yaw_to((3.7, 38.0), (4.88, 37.0)))
    kq.expr(a139 + 30, "smile"); kq.look(a139 + 20, sp)
    # Herobrine: eyes flare (137), walks to Steve and hugs him (139), steps back (140)
    hb, hp = B.cast("herobrine", HB1, 180)
    hcmp = chest_compass2(hb)
    hp.expr(1, "smile"); hp.look(1, rp)
    hp.look(a137 + 10, V((6.0, 39.0, 6.0))); hp.expr(a137 + 12, "angry"); hp.expr(a137 + 64, "neutral")
    hp.pose_layer([(a137 + 14, 0), (a137 + 22, 1), (a137 + 48, 1), (a137 + 60, 0)],
                  lambda f: {"armL.fwd": 120, "armL.abd": 30, "armL.elbow": 10, "armL.twist": 0})
    hp.look(a138 + 20, V((4.6, 37.4, 1.4))); hp.expr(a138 + 30, "smile")
    hp.walk(a139 + 6, a139 + 30, (4.9, 36.7), ts=10); hp.turn(a139 + 30, a139 + 34, 180)
    hp.look(a139 + 4, sp); hp.expr(a139 + 10, "sad"); hp.expr(a139 + 60, "relief")
    hug(hp, [(a139 + 32, 0), (a139 + 40, 1), (b139 - 8, 1), (b139 + 4, 0)])
    walk_pts(hp, a140 + 2, a140 + 24, [(4.4, 37.05), (3.4, 37.5)], ts=9)
    hp.turn(a140 + 24, a140 + 32, yaw_to((3.4, 37.5), ST1)); hp.look(a140 + 24, sp); hp.expr(a140 + 32, "smile")
    # compass hand-off: Rocky's chest -> Rocky's hand -> Steve's hand -> Steve's chest
    import sets35 as S35
    rh = S35.compass_prop("cmp_rocky_hand", d=3.2 * rk.px, open_lid=0, cord=True); bone_parent_local(rh["root"], rk, "hand.R", (-6 * rk.px, -2.4 * rk.px, 10.0 * rk.px))
    rh["root"].rotation_mode = "XYZ"; rh["root"].rotation_euler = (R(90), 0, 0)
    sh_ = S35.compass_prop("cmp_steve_hand", d=3.2 * rk.px, open_lid=0, cord=True); bone_parent_local(sh_["root"], st, "hand.R", (-6 * st.px, -2.4 * st.px, 10.0 * st.px))
    sh_["root"].rotation_mode = "XYZ"; sh_["root"].rotation_euler = (R(90), 0, 0)
    scmp = chest_compass2(st, "steve_compass")
    t1, t2, t3 = a140 + 12, a140 + 27, a140 + 38
    L2.vis(B, [rcmp["root"]], 1, t1); L2.vis(B, [rh["root"]], t1, t2); L2.vis(B, [sh_["root"]], t2, t3); L2.vis(B, [scmp["root"]], t3)
    B.bake()
    eyes_closed(hb, [(a139 + 52, b139 - 4)])
    herobrine_glow(hb, [(1, 6), (a137 + 12, 6), (a137 + 20, 28), (a137 + 48, 22), (a137 + 62, 6), (a139 + 40, 6), (a139 + 52, 1.5), (b139, 1.5), (b139 + 1, 6)],
                   [(1, 0.6), (a137 + 12, 0.6), (a137 + 20, 6), (a137 + 48, 4), (a137 + 62, 0.6), (a139 + 52, 0.2), (b139 + 1, 0.6)])
    hb_light(B, hb, [(1, 90), (a137 + 12, 90), (a137 + 20, 240), (a137 + 48, 180), (a137 + 62, 90), (a139 + 6, 90), (a139 + 16, 22), (b139, 22), (b139 + 1, 90), (B.n, 90)])
    S().frame_set(a140 + 27)
    B.notes.append("CONTACT D3a hand-off: rocky hand -> steve hand %.2f m" % (bone_pt(rk, "hand.R", (-6, 0, 10)) - bone_pt(st, "hand.R", (-6, 0, 10))).length)
    def other(cp): return lambda f: cp["root"].matrix_world.to_translation()
    # screen grammar: Herobrine (left in the two-shot) -> needle points screen-right; Steve (right) -> screen-left
    needle_aim(hcmp, None, [(1, "swing", 0.0), (a140 + 40, "swing", 0.0), (a140 + 43, "swing", 2.6), (a140 + 46, "swing", -2.3), (a140 + 49, "swing", -1.35), (a140 + 52, "swing", -1.57), (B.n, "swing", -1.57)], B)
    for cp_, t_ in ((hcmp, a140 + 39), (scmp, a140 + 59)):          # lids spring open (eerie, by themselves)
        lid = cp_["lid"]
        for fr_, v_ in ((1, 0.0), (t_, 0.0), (t_ + 3, -1.95), (t_ + 5, -1.7), (B.n, -1.7)):
            lid.rotation_euler[0] = v_; lid.keyframe_insert("rotation_euler", index=0, frame=fr_)
    needle_aim(scmp, None, [(t3, "swing", -0.5), (a140 + 61, "swing", -0.6), (a140 + 64, "swing", 2.5), (a140 + 67, "swing", 1.3), (a140 + 70, "swing", 1.65), (B.n, "swing", 1.57)], B)
    # compass inserts: Herobrine's needle points at Steve, then Steve's needle swings round to Herobrine
    def cam140h(f, u):
        return (V((4.05, 37.44, 1.22)).lerp(V((4.0, 37.45, 1.2)), smoother(u)), V((3.52, 37.49, 1.14)), 40, 0.0)
    def cam140s(f, u):
        return (V((4.24, 37.2, 1.22)).lerp(V((4.28, 37.21, 1.2)), smoother(u)), V((4.75, 37.24, 1.14)), 40, 0.0)
    # 137 moths: down from the crack, whirl over the kids, flee from the white flare back up
    crack = V((6.0, 39.0, 11.0)); ctr = V((2.6, 37.4, 2.3))
    def mp(f, i):
        r = random.Random(50 + i); t0 = a137 + r.uniform(0, 8)
        if f < t0: return None
        u = (f - t0) / 20.0; ph = r.uniform(0, 6.28); rad = r.uniform(0.8, 2.4)
        orb = ctr + V((rad * math.cos(ph + f * 0.18), 0.6 * rad * math.sin(ph + f * 0.18), r.uniform(-0.4, 0.9)))
        if u < 1: return crack.lerp(orb, smoother(u))
        back = (f - (a137 + 26 + r.uniform(0, 6))) / 18.0
        if back <= 0: return orb
        if back > 1: return None
        return orb.lerp(crack + V((r.uniform(-0.4, 0.4), 0, 0)), smoother(back))
    Moths("d_scare", 26, mp, (a137, b137), seed=9)
    # lights
    kl = area_light("k136", (3.0, 35.0, 2.4), (4.1, 36.55, 1.9), 25, (230, 236, 255), 1.0); shot_energy(B, kl, ["136"], 25)
    kl = area_light("k138", (3.2, 38.6, 2.4), (4.6, 37.3, 1.4), 35, (255, 200, 150), 1.4); shot_energy(B, kl, ["138"], 35)
    kl = area_light("k139", (6.2, 35.8, 2.2), (4.9, 37.0, 1.6), 30, (235, 240, 255), 1.4); shot_energy(B, kl, ["139"], 30)
    kl = area_light("k140", (6.2, 35.4, 2.4), (4.5, 36.9, 1.5), 30, (240, 236, 230), 1.4); shot_energy(B, kl, ["140"], 30)
    # cameras
    B.cam.push("136", (3.3, 34.7, 1.75), (4.1, 36.55, 1.65), 0.25, 30, 32)
    B.cam.move("137", (5.75, 36.25, 0.85), (5.85, 36.1, 0.8), (4.45, 35.75, 1.7), (4.4, 35.8, 1.8), 22, 22)
    B.cam.shake("137", 0.8, amp=0.03, dur=0.6)
    B.cam.move("138", (3.4, 39.0, 2.45), (3.5, 38.9, 2.45), (4.0, 37.35, 1.5), (4.5, 37.2, 1.55), 22, 23)
    B.cam.move("139", (7.45, 37.0, 1.55), (7.3, 37.0, 1.55), (4.88, 36.97, 1.35), (4.88, 36.97, 1.4), 24, 26)
    B.cam.move("140", (6.25, 34.85, 1.65), (6.2, 34.95, 1.65), (4.45, 36.9, 1.5), (4.5, 36.95, 1.45), 24, 25)   # clean 3/4: Rocky hands the compass to Steve
    def cam140b(f, u):   # over Rocky's shoulder onto Steve (receives the compass, hangs it on)
        return (V((5.2, 34.9, 1.75)).lerp(V((5.15, 35.0, 1.72)), smoother(u)), V((4.7, 37.15, 1.35)), 32, 0.0)
    seg(B, a140 + 38, a140 + 57, cam140h)
    seg(B, a140 + 58, b140, cam140s)
    B.grade("cave")
    collqc(B, {"steve": sp, "rocky": rp, "herobrine": hp, **kp},
           allow=[("steve", "kai", a138 + 20, b138 + 6), ("steve", "herobrine", a139 + 26, b139 + 6), ("steve", "rocky", a140 + 14, a140 + 40)])
    frameqc(B, {"136": ["rocky"], "138": ["steve"], "139": ["steve", "herobrine"], "140": ["rocky", "steve"]})
    cut_constant(B, extra_frames=[a140 + 37, a140 + 57])


# ====================================================================================================== D3b 141-143
@block("141-143", name="D3b_leave")
def D3b_leave(B):
    I = cavern_after_c(B)
    A = {sh: B.range(sh) for sh in B.shots}
    a141, b141 = A["141"]; a142, b142 = A["142"]; a143, b143 = A["143"]
    HBp = (3.6, 37.6); hyaw = yaw_to(HBp, (1.5, 35.6))
    hb, hp = B.cast("herobrine", HBp, hyaw); chest_compass2(hb)
    fu, fp = B.cast("fuse", (1.9, 35.2), yaw_to((1.9, 35.2), HBp))
    br, bp = B.cast("brick", (1.0, 35.9), yaw_to((1.0, 35.9), HBp))
    st, sp = B.cast("steve", (4.7, 37.0), yaw_to((4.7, 37.0), (1.5, 35.6))); chest_compass2(st, "steve_compass")
    kai, kp_ = B.cast("kai", (4.6, 38.45), yaw_to((4.6, 38.45), (1.5, 35.6)))
    rk, rp = B.cast("rocky", (4.6, 36.2), yaw_to((4.6, 36.2), (1.5, 35.6)))
    lamp, lamp_em = rocky_lamp2(rk, 130.0, 7.0)
    mo, mp = B.cast("mo", (2.3, 38.95), 135); mp.__class__ = SitPerf
    for p in (sp, kp_, rp): p.look(1, V((1.5, 35.6, 1.3)), 0.7); p.expr(1, "smile")
    # 141: Fuse tears the REWARD poster, Brick bows
    fp.pose_layer([(1, 1), (a143 + 4, 1), (a143 + 14, 0)], lambda f: {"armL.fwd": 62, "armR.fwd": 62, "armL.abd": 4, "armR.abd": 4, "armL.elbow": 40, "armR.elbow": 40})
    fp.accent({"armL.abd": [(26, 0), (31, 30), (a143 + 4, 26), (a143 + 14, 0)], "armR.abd": [(26, 0), (31, 30), (a143 + 4, 26), (a143 + 14, 0)]})
    fp.expr(1, "sad"); fp.expr(30, "angry"); fp.expr(46, "sad"); fp.look(1, V((HBp[0], HBp[1], 1.7))); fp.look(20, V((1.9, 35.0, 1.0)))
    fp.impact(29, 0.4)
    bp.expr(1, "sad"); bp.look(1, V((HBp[0], HBp[1], 1.7)))
    bp.accent({"spine.pitch": [(30, 0), (44, 32), (62, 32), (76, 4)], "chest.pitch": [(30, 0), (44, 12), (62, 12), (76, 0)],
               "head.pitch": [(30, 0), (44, 18), (62, 18), (76, 0)]})
    hp.expr(1, "neutral"); hp.look(1, fp); hp.expr(50, "smile"); hp.accent({"head.pitch": [(46, 0), (52, 8), (58, 0)]})
    # 142: Mo takes Herobrine's hand, is lifted onto his right shoulder
    right = V((-math.cos(R(hyaw)), -math.sin(R(hyaw)), 0)); fwh = V((math.sin(R(hyaw)), -math.cos(R(hyaw)), 0))
    mo_at = V((HBp[0], HBp[1], 0)) + right * 0.62 + fwh * 0.12
    mp.walk(a142 + 2, a142 + 22, tuple(mo_at.xy), ts=9); mp.turn(a142 + 22, a142 + 28, yaw_to(tuple(mo_at.xy), HBp))
    mp.expr(a142, "worried"); mp.expr(a142 + 24, "smile"); mp.look(a142, hp); mp.expr(a142 + 60, "happy")
    hp.look(a142, mp); hp.expr(a142 + 18, "smile")
    hp.pose_layer([(a142 + 10, 0), (a142 + 20, 1), (a142 + 34, 1), (a142 + 40, 0)], lambda f: {"armR.fwd": 24, "armR.abd": 16, "armR.elbow": 20})
    mp.pose_layer([(a142 + 18, 0), (a142 + 26, 1), (a142 + 36, 1), (a142 + 40, 0)], lambda f: {"armL.fwd": 50, "armL.abd": 22, "armL.elbow": 10})
    hp.crouch([(a142 + 30, 0), (a142 + 40, 1), (a142 + 46, 1), (a142 + 60, 0)], depth=4.0, lean=14)
    hp.pose_layer([(a142 + 40, 0), (a142 + 50, 1), (b143, 1)], lambda f: {"armR.fwd": 62, "armR.abd": 8, "armR.elbow": 96, "armR.twist": -20})
    mp.turn(a142 + 40, a142 + 52, hyaw, steps=False)
    mp.sit(a142 + 40, a142 + 52, seat_top=0.3)
    # 143: everybody walks out toward the tunnel (south); the cracked lantern stays behind in the dark
    walk_pts(hp, a143 + 6, b143 + 30, [(2.6, 33.5), (1.5, 29.0)], ts=9)
    walk_pts(sp, a143 + 2, b143 + 26, [(3.9, 33.0), (2.7, 28.4)], ts=9)
    walk_pts(kp_, a143 + 10, b143 + 34, [(3.6, 34.0), (3.3, 29.6)], ts=8)
    walk_pts(rp, a143 + 0, b143 + 24, [(4.4, 33.2), (3.9, 27.6)], ts=9)
    walk_pts(bp, a143 + 14, b143 + 36, [(0.7, 33.0), (0.4, 29.4)], ts=9)
    walk_pts(fp, a143 + 8, b143 + 32, [(1.4, 32.6), (0.9, 28.0)], ts=9)
    for p in (sp, kp_, rp, bp, fp): p.expr(a143, "smile")
    hp.expr(a143, "smile")
    B.bake()
    # Mo rides: from the lift on, his root follows Herobrine's right shoulder top
    pts = sample(B, {"sh": (hb, "chest", (-6.0, 0.6, 24.2))}, a142 + 30, B.n)["sh"]
    mo_p = {f: mp.P(f) for f in range(a142 + 30, B.n + 1)}
    def dlt(f):
        w = smoother((f - (a142 + 40)) / 12.0)
        tgt = pts[f] - V((0, 0, 0.3)); base = V((mo_p[f].x, mo_p[f].y, 0))
        arc = V((0, 0, 0.25 * math.sin(math.pi * min(1, max(0, (f - (a142 + 40)) / 12.0)))))
        return (tgt - base) * w + arc
    carry(mo, dlt, a142 + 40, B.n)
    herobrine_glow(hb, [(1, 6)], [(1, 0.6)]); hb_light(B, hb, [(1, 90)])
    # the REWARD poster: whole in Fuse's hands, torn in two at frame 29, paper bits fall
    import sets35 as S35
    pm = S35.BLK("poster_reward")
    whole = uv_plane("poster_whole", 0.56, 0.74, 0, 1, pm)
    hl = uv_plane("poster_L", 0.28, 0.74, 0, 0.5, pm); hr = uv_plane("poster_R", 0.28, 0.74, 0.5, 1, pm)
    px = fu.px
    bone_parent_local(whole, fu, "hand.R", (-6 * px + 0.28, -3.5 * px, 11 * px))
    bone_parent_local(hl, fu, "hand.L", (6 * px - 0.14, -3.5 * px, 11 * px)); bone_parent_local(hr, fu, "hand.R", (-6 * px + 0.14, -3.5 * px, 11 * px))
    for o in (whole, hl, hr):
        o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)
    L2.vis(B, [whole], 1, 29); L2.vis(B, [hl, hr], 29, a143)
    bm, _ = L2.emis_mat("paper_bits", (236, 226, 200), 0.3)
    d = W.Decor(); d.box((0, 0, 0), (0.05, 0.004, 0.04), bm); bme = d.build("paper_bit_src").data
    S().frame_set(29); c0 = bone_pt(fu, "hand.R", (-6, -3, 11)).lerp(bone_pt(fu, "hand.L", (6, -3, 11)), 0.5)
    r = random.Random(3)
    for i in range(14):
        o = link(bpy.data.objects.new("paperbit%02d" % i, bme)); v = V((r.uniform(-0.8, 0.8), r.uniform(-0.6, 0.2), r.uniform(0.2, 1.2)))
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=29)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=a142)
        o.rotation_mode = "XYZ"
        for f in range(29, a142):
            t = (f - 29) / FPS; z = max(0.02, c0.z + v.z * t - 2.0 * t * t)
            o.location = c0 + V((v.x * t * 0.6, v.y * t * 0.6, 0)) + V((0.06 * math.sin(f * 0.5 + i), 0, 0)); o.location.z = z
            o.rotation_euler = (f * 0.3 + i, f * 0.2, i); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for fc in fcurves(o):
            if fc.data_path == "hide_render":
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    # lights
    kl = area_light("k141", (3.4, 36.0, 2.4), (1.5, 35.5, 1.4), 35, (240, 236, 230), 1.4); shot_energy(B, kl, ["141"], 35)
    kl = area_light("k142", (1.8, 36.6, 2.6), (3.4, 37.8, 1.8), 35, (240, 236, 230), 1.4); shot_energy(B, kl, ["142"], 35)
    # cameras
    B.cam.move("141", (2.1, 37.45, 1.3), (2.0, 37.3, 1.3), (1.55, 35.45, 1.4), (1.5, 35.4, 1.35), 26, 27)   # eye level: faces above the torn poster
    B.cam.move("142", (1.6, 36.6, 1.5), (1.15, 36.25, 1.6), (3.1, 37.9, 1.2), (3.4, 37.6, 1.75), 28, 26)
    kl = area_light("d143k", (2.4, 28.6, 2.6), (2.5, 33.5, 1.3), 90, (200, 215, 255), 3.0); shot_energy(B, kl, ["143"], 90)
    B.cam.move("143", (2.4, 27.0, 1.5), (2.3, 26.4, 1.5), (2.5, 34.0, 1.3), (2.4, 33.0, 1.2), 42, 27)
    B.grade("cave")
    collqc(B, {"herobrine": hp, "fuse": fp, "brick": bp, "steve": sp, "kai": kp_, "rocky": rp, "mo": mp},
           allow=[("herobrine", "mo", a142 + 16, B.n)])
    frameqc(B, {"141": ["fuse", "brick"], "142": ["herobrine", "mo"]})
    cut_constant(B)
