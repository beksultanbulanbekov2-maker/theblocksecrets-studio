"""ACT E - ENDING (shots 144-157, global 11340-12515): home through the fog, and a final sting.
E1 144 forest edge farewell | E2 145 kids out of the fog | E3 146-148 Grandpa's porch | E4 149-151 doors, Kai's camera, the board
E5 152-153 Steve's room | E6 154 end card (lights go out, Steve's white lamp stays on) | 155 black | E7 156-157 the lantern relights.
Helpers: act_B2 / act_D. New small assets (drawn here with PIL, written to ms35/assets/bcde/): Kai's camera-screen clip
frames and the 'white eyes + heart' drawing."""
import math, random, os
from common import block, black, caption, fade
import common as C
from act_B2 import *
import act_B2 as L2

try:
    import bpy
    from mathutils import Vector as V
except ImportError:
    bpy = None

ASSET = os.path.join(C.HERE, "assets", "bcde")


def yaw_to(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


# ------------------------------------------------------------------ PIL assets (deterministic, regenerated if missing)
def make_assets():
    from PIL import Image, ImageDraw
    os.makedirs(ASSET, exist_ok=True)
    p = os.path.join(ASSET, "drawing_eyes_heart.png")
    if not os.path.exists(p):
        im = Image.new("RGBA", (32, 40), (226, 214, 186, 255)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 31, 39], outline=(150, 130, 100, 255))
        d.rectangle([5, 9, 13, 13], fill=(20, 20, 24, 255)); d.rectangle([18, 9, 26, 13], fill=(20, 20, 24, 255))   # dark face band
        d.rectangle([7, 10, 11, 12], fill=(255, 255, 255, 255)); d.rectangle([20, 10, 24, 12], fill=(255, 255, 255, 255))  # white eyes
        for (x, y) in [(11, 22), (12, 21), (13, 21), (14, 22), (15, 23), (16, 22), (17, 21), (18, 21), (19, 22), (19, 23), (18, 25), (17, 26), (16, 27), (15, 27), (14, 26), (13, 25), (11, 23), (12, 24)]:
            d.point((x, y), fill=(210, 40, 50, 255))
        d.polygon([(11, 22), (15, 24), (19, 22), (19, 24), (15, 29), (11, 24)], fill=(210, 40, 50, 255))
        im.save(p)
    # camera screen clip: 60 frames, 48x36 pixel art (amber light, Kai's sleeve pulled BACK by a dark hand, then Herobrine waves)
    for i in range(60):
        q = os.path.join(ASSET, "kaicam_%03d.png" % i)
        if os.path.exists(q): continue
        im = Image.new("RGB", (48, 36), (14, 18, 24)); d = ImageDraw.Draw(im)
        for x in range(0, 48, 7): d.rectangle([x, 0, x + 2, 26], fill=(22, 30, 30))                # trunks
        d.rectangle([0, 27, 47, 35], fill=(24, 34, 22))
        if i < 34:
            gl = 6 + (i % 4 > 1)
            d.ellipse([34 - gl, 12 - gl, 34 + gl, 12 + gl], fill=(120, 60, 10)); d.rectangle([32, 10, 36, 14], fill=(255, 160, 40))
            ax = 22 + min(i, 14) * 0.5 - max(0, i - 16) * 1.0                                            # Kai's arm reaches, then is pulled back
            d.rectangle([int(ax) - 10, 15, int(ax), 19], fill=(60, 110, 200)); d.rectangle([int(ax), 15, int(ax) + 2, 19], fill=(230, 180, 140))
            if i >= 12:
                hx = int(ax) - 12 - (0 if i > 16 else (16 - i) * 2)
                d.rectangle([hx - 14, 14, hx, 20], fill=(10, 10, 12)); d.rectangle([hx - 3, 13, hx + 2, 21], fill=(20, 20, 24))
        else:
            k = i - 34
            d.rectangle([14, 6, 33, 25], fill=(110, 80, 60)); d.rectangle([14, 6, 33, 11], fill=(60, 40, 28))   # face + hair
            d.rectangle([17, 14, 21, 16], fill=(255, 255, 255)); d.rectangle([26, 14, 30, 16], fill=(255, 255, 255))
            d.rectangle([20, 20, 27, 21], fill=(70, 40, 30)); d.rectangle([10, 26, 37, 35], fill=(30, 140, 140))
            wx = 38 + int(3 * math.sin(k * 0.9))
            d.rectangle([wx, 12, wx + 4, 22], fill=(110, 80, 60))
        if (i // 6) % 2 == 0: d.rectangle([2, 2, 4, 4], fill=(220, 30, 30))                                 # REC dot
        im = im.resize((192, 144), Image.NEAREST); im.save(q)


if bpy is not None:
    from act_D import rocky_lamp2, bone_parent_local, chest_compass2, cam_overlay, carry, seg, needle_aim, hb_light, uv_plane, hug
    from act_C import crack_overlay

    def img_mat(name, path, emit=0.0, seq=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage"); t.interpolation = "Closest"
        t.image = bpy.data.images.load(path, check_existing=True)
        if seq:
            t.image.source = "SEQUENCE"; u = t.image_user; u.frame_duration = seq[0]; u.frame_start = seq[1]; u.frame_offset = -1
            u.use_auto_refresh = True; u.use_cyclic = False
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        b.inputs["Roughness"].default_value = 0.8
        return m

    def fog_end(B, I, shot, density=0.02):
        w = I["weather"]
        B.sets.add_fog(I, density=density, ground=True, center=w["fog_center"], size=w["fog_size"], rgb=w.get("fog_rgb"))


# ====================================================================================================== E1 144 farewell
@block("144", name="E1_farewell")
def E1_farewell(B):
    I = B.set("forest_edge_end"); M = I["marks"]
    fog_end(B, I, "144", 0.022)
    a, b = B.range("144")
    HS = (1.4, 67.4); SS = (0.75, 66.1)
    hb, hp = B.cast("herobrine", HS, yaw_to(HS, SS)); chest_compass2(hb)
    st, sp = B.cast("steve", SS, yaw_to(SS, (0.5, 60.0))); chest_compass2(st, "steve_compass")
    rk, rp = B.cast("rocky", (-1.3, 64.3), yaw_to((-1.3, 64.3), SS)); lamp, lem = rocky_lamp2(rk, 110.0, 7.0)
    kai, kp = B.cast("kai", (-0.6, 63.4), yaw_to((-0.6, 63.4), SS))
    # Steve tugs his brother's hand toward the village, Herobrine stays, shakes his head, points back at the forest
    sp.__class__ = SitPerf
    sp.accent({"spine.pitch": [(1, 8), (10, 14), (18, 4), (26, 0)]})
    sp.turn(18, 30, yaw_to(SS, HS)); sp.expr(1, "worried"); sp.expr(30, "sad"); sp.look(18, hp)
    hp.pose_layer([(1, 1), (16, 1), (22, 0)], lambda f: {"armR.fwd": 40, "armR.abd": 10, "armR.elbow": 10})
    hp.accent({"head.yaw": [(22, 0), (27, 16), (32, -16), (37, 14), (42, 0)]})
    hp.turn(40, 50, yaw_to(HS, (2.4, 75.0))); hp.pose_layer([(44, 0), (50, 1), (58, 1), (62, 0)], lambda f: {"armR.fwd": 92, "armR.abd": 6, "armR.elbow": 4})
    hp.turn(58, 64, yaw_to(HS, SS))
    hp.grab([(62, 0), (68, 1), (74, 1), (78, 0)], "L", lambda f: sp.shoulder_est(f, "L") + V((0, 0, 0.04)))
    hp.walk(76, 90 + 20, (2.0, 70.2), ts=10, face=False)
    hp.expr(1, "sad"); hp.expr(64, "smile"); hp.look(1, sp)
    rp.expr(1, "sad"); kp.expr(1, "sad"); rp.look(1, hp); kp.look(1, hp)
    hp.bake(); hp.bake = lambda: None
    hh = sample(B, {"h": (hb, "hand.R", (-6, 0, 10.5))}, 1, 30)["h"]
    sp.grab([(1, 1), (16, 1), (24, 0)], "L", lambda f: hh[min(max(f, 1), 30)])
    B.bake()
    herobrine_glow(hb, [(1, 10), (70, 10), (b, 1.5)], [(1, 0.8), (70, 0.8), (b, 0.1)])
    kl = area_light("e144k", (3.0, 64.4, 2.4), (1.1, 66.75, 1.5), 70, (200, 215, 255), 2.0); shot_energy(B, kl, ["144"], 60)
    B.cam.move("144", (4.4, 65.0, 1.55), (4.3, 65.3, 1.55), (1.08, 66.75, 1.45), (1.3, 67.2, 1.5), 24, 26)   # profile two-shot, both brothers whole
    B.grade("night")
    collqc(B, {"herobrine": hp, "steve": sp, "rocky": rp, "kai": kp}, allow=[("herobrine", "steve", 1, 80)])
    frameqc(B, {"144": ["steve"]})
    cut_constant(B)


# ====================================================================================================== E2 145 out of the fog
@block("145", name="E2_fog")
def E2_fog(B):
    I = B.set("forest_edge_end")
    fog_end(B, I, "145", 0.018)
    a, b = B.range("145")
    order = [("kai", -0.2, 0), ("mo", 1.1, 10), ("steve", 0.4, 22), ("rocky", -0.5, 34), ("brick", 1.4, 46), ("fuse", 0.2, 54)]
    ps = {}
    for k, x, d in order:
        ch, p = B.cast(k, (x * 0.6 + 0.5, 59.0 + d * 0.06), 0)
        if k == "rocky": rocky_lamp2(ch, 110.0, 7.0)
        if k == "steve": chest_compass2(ch, "steve_compass")
        p.walk(1 + d // 2, b + 40, (0.5 + x * 0.8, 50.5 + d * 0.04), ts=10)
        p.expr(1, "sleepy" if k in ("mo", "kai") else "sad"); p.accent({"head.pitch": [(1, 12), (b, 10)]})
        ps[k] = p
    B.bake()
    kl = area_light("e145k", (-0.3, 50.0, 2.6), (0.5, 55.5, 1.4), 140, (200, 215, 255), 3.0); shot_energy(B, kl, ["145"], 140)
    B.cam.move("145", (-1.2, 54.5, 1.3), (-1.1, 49.5, 1.3), (0.5, 58.5, 1.35), (0.5, 53.0, 1.3), 30, 30)   # backs away ahead of the group
    B.grade("night")
    collqc(B, ps)
    cut_constant(B)


# ====================================================================================================== E3 146-148 porch
@block("146-148", name="E3_porch")
def E3_porch(B):
    I = B.set("forest_edge_end"); M = I["marks"]
    fog_end(B, I, "146", 0.018)
    A = {sh: B.range(sh) for sh in B.shots}
    a146, b146 = A["146"]; a147, b147 = A["147"]; a148, b148 = A["148"]
    GP = (-3.9, 1.2)
    gp, gpp = B.cast("grandpa", GP, 90)
    lan = I["props"]["grandpa_lantern"]
    kids = {"steve": (-1.4, 0.9), "rocky": (-1.3, 2.1), "kai": (-0.3, 0.2), "mo": (-0.4, 1.5), "brick": (0.6, 2.5), "fuse": (0.6, 0.6)}
    ps, cs = {}, {}
    for j, (k, pt) in enumerate(kids.items()):
        ch, p = B.cast(k, (pt[0] + 1.6, pt[1] + 6.0), 0)
        p.walk(1 + 3 * j, 36 + 3 * j, pt, ts=10); p.turn(36 + 3 * j, 44 + 3 * j, yaw_to(pt, GP), steps=False)
        p.expr(1, "sad"); p.look(30, V((GP[0], GP[1], 1.6)))
        fl = 50 + 2 * j
        p.take(fl, 1.0); p.expr(fl, "eek"); p.walk(fl + 1, fl + 10, (pt[0] + 0.35, pt[1] - 0.05), ts=6, face=False)
        p.pose_layer([(fl, 0), (fl + 4, 1), (b146 - 2, 1), (a147 + 30, 0)], lambda f: {"armL.fwd": 70, "armR.fwd": 70, "armL.elbow": 90, "armR.elbow": 90, "armL.abd": 10, "armR.abd": 10})
        p.expr(a147 + 40, "phew")
        ps[k] = p; cs[k] = ch
    rk = cs["rocky"]; lamp, lem = rocky_lamp2(rk, 110.0, 7.0); chest_compass2(cs["steve"], "steve_compass")
    # Rocky steps up so his white lamp lights Grandpa's face (147)
    ps["rocky"].walk(a147 + 34, a147 + 44, (-0.45, 1.05), ts=9); ps["rocky"].walk(a147 + 44, a147 + 52, (-0.55, 0.15), ts=9); ps["rocky"].look(a147 + 34, V((GP[0], GP[1], 1.6)))
    gpp.expr(1, "smile"); gpp.look(1, V((-0.8, 1.2, 1.4))); gpp.expr(56, "surprised")
    gpp.look(a147 + 4, V((-3.4, 0.4, 1.9))); gpp.expr(a147 + 8, "oh")
    gpp.accent({"spine.pitch": [(a147 + 10, 0), (a147 + 20, 10), (a147 + 30, 10), (a147 + 38, 0)], "head.yaw": [(a147 + 10, 0), (a147 + 18, -20), (a147 + 34, -18), (a147 + 42, 0)]})
    gpp.expr(a147 + 44, "smile")
    # 148: steps down, hugs Steve and Rocky, looks over their heads at the forest
    gpp.look(a148, V((-1.4, 0.7, 1.5))); gpp.walk(a148 + 2, a148 + 20, (-2.15, 0.75), ts=9)
    ps["steve"].walk(a148 + 2, a148 + 16, (-1.4, 0.7), ts=9); ps["steve"].turn(a148 + 16, a148 + 22, yaw_to((-1.4, 0.7), (-2.15, 0.75)))
    ps["rocky"].turn(a148 + 6, a148 + 16, yaw_to((-0.55, 0.15), (-2.15, 0.75)))
    hug(gpp, [(a148 + 18, 0), (a148 + 26, 1), (b148, 1)], lift=-14)
    gpp.expr(a148 + 20, "relief"); gpp.look(a148 + 50, V((0.5, 60.0, 4.0))); gpp.expr(a148 + 54, "worried")
    ps["steve"].expr(a148 + 20, "relief"); ps["rocky"].expr(a148 + 20, "relief")
    B.bake()
    em = lan["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    bl = a147 + 26
    key_val(em, [(1, 9.0), (bl, 9.0), (bl + 2, 4.0), (bl + 3, 7.0), (bl + 5, 0.0)], "LINEAR")
    key_energy(lan["light"], [(1, 35), (bl, 35), (bl + 2, 12), (bl + 3, 24), (bl + 5, 0)])
    rb = area_light("e147beam", (-2.0, 2.3, 1.95), (-3.9, 1.2, 1.6), 0, (225, 235, 255), 0.4)
    key_energy(rb, [(1, 0), (bl + 10, 0), (bl + 13, 40), (b147, 40), (b147 + 1, 0)])          # dark for 8 frames only
    mf = area_light("e147moon", (-3.0, -1.5, 3.0), (-3.9, 1.2, 1.5), 12, (170, 190, 255), 3.0); shot_energy(B, mf, ["147"], 12)
    kl = area_light("e146k", (-1.2, -0.6, 2.4), (-0.4, 1.4, 1.3), 40, (200, 215, 255), 2.0); shot_energy(B, kl, ["146", "148"], 40)
    # cameras
    B.cam.move("146", (-1.2, -2.8, 1.7), (-1.25, -2.6, 1.7), (-3.6, 1.3, 1.55), (-2.0, 1.3, 1.35), 24, 22)
    B.cam.move("147", (-2.55, 0.0, 1.75), (-2.65, 0.15, 1.75), (-3.9, 1.2, 1.65), (-3.85, 1.15, 1.65), 40, 44)
    B.cam.move("148", (-1.8, -1.6, 1.5), (-1.75, -1.4, 1.5), (-1.95, 0.75, 1.4), (-1.9, 0.75, 1.45), 24, 25)   # side-on to the hug (both profiles), the kids behind
    a148_, b148_ = B.range("148")
    def cam148b(f, u):   # Grandpa's worried look to the forest, from the front
        return (V((-1.6, 2.6, 1.7)).lerp(V((-1.62, 2.55, 1.7)), smoother(u)), V((-2.37, 0.86, 1.55)), 60, 0.0)
    seg(B, a148_ + 46, b148_, cam148b)
    B.grade("night")
    collqc(B, {"grandpa": gpp, **ps}, allow=[("grandpa", "steve", a148 + 10, b148), ("grandpa", "rocky", a148 + 10, b148)])
    frameqc(B, {"146": ["grandpa"], "147": ["grandpa"], "148": ["grandpa"]})
    cut_constant(B)


# ====================================================================================================== E4 149-151
@block("149-151", name="E4_doors")
def E4_doors(B):
    make_assets()
    I = B.set("forest_edge_end"); M = I["marks"]
    fog_end(B, I, "149", 0.016)
    A = {sh: B.range(sh) for sh in B.shots}
    a149, b149 = A["149"]; a150, b150 = A["150"]; a151, b151 = A["151"]
    kd, md = M["kai_door"], M["mo_door"]
    kai, kp = B.cast("kai", (0.6, 29.8), 180); mo, mp = B.cast("mo", (1.6, 30.2), 180)
    kai_at = (kd[0] + 1.0, kd[1]); mo_at = (md[0] - 1.0, md[1])
    kp.walk(2, 40, kai_at, ts=7, run=True); kp.turn(40, 46, -90 + 180 if False else yaw_to(kai_at, kd))
    mp.walk(4, 46, mo_at, ts=6.5, run=True); mp.turn(46, 52, yaw_to(mo_at, md))
    kp.expr(1, "excited"); mp.expr(1, "excited"); kp.expr(44, "happy"); mp.expr(50, "laugh")
    for p in (kp, mp):
        p.pose_layer([(48, 0), (56, 1), (b149, 1), (a150, 0)], lambda f: {"armL.fwd": 84, "armR.fwd": 84, "armL.elbow": 70, "armR.elbow": 70, "armL.abd": -6, "armR.abd": -6})
    # 150: Kai on his doorstep replays his camera
    kp.turn(a150, a150 + 1, yaw_to(kai_at, (kai_at[0] + 1, kai_at[1] + 0.3)), steps=False)
    kp.pose_layer([(a150, 1), (b150, 1)], lambda f: {"armL.fwd": 62, "armR.fwd": 62, "armL.abd": -12, "armR.abd": -12, "armL.elbow": 64, "armR.elbow": 64})
    kp.expr(a150, "focus"); kp.expr(a150 + 40, "surprised"); kp.expr(a150 + 62, "smile"); kp.accent({"head.pitch": [(a150, 16), (a150 + 60, 16), (a150 + 70, 4)]})
    # 151: Brick and Fuse at the board
    bf = M["board_front"]
    br, bp = B.cast("brick", (3.5, 12.45), 45); fu, fp = B.cast("fuse", (4.5, 12.45), -45)
    fp.grab([(a151 + 4, 0), (a151 + 12, 1), (a151 + 22, 1), (a151 + 30, 0)], "R", lambda f: V((4.05, 12.86, 1.55)))
    bp.grab([(a151 + 30, 0), (a151 + 40, 1), (a151 + 56, 1), (a151 + 64, 0)], "L", lambda f: V((3.95, 12.86, 1.5)))
    fp.expr(a151, "sad"); bp.expr(a151, "sad"); fp.expr(a151 + 60, "smile"); bp.expr(a151 + 64, "smile")
    fp.turn(a151 + 62, a151 + 72, -20); bp.turn(a151 + 64, a151 + 74, 20)
    B.bake()
    hide_char2(B, "brick", br, a151); hide_char2(B, "fuse", fu, a151)
    # doorway parents: dark silhouette arms reaching out of the warm light
    sil = FLAT("sil_dark", (150, 104, 78), 0.8)                     # warm-lit sleeves (were black silhouettes)
    for nm, door, out in (("kai", kd, (1, 0)), ("mo", md, (-1, 0))):
        pl = point_light("e149_%s_door" % nm, (door[0] + 0.9 * out[0], door[1], 2.35), 22.0, (255, 180, 110), 0.3); shot_energy(B, pl, ["149"], 22.0)
    arms = []
    for nm, door, out in (("kai", kd, (1, 0)), ("mo", md, (-1, 0))):
        for dz in (1.05, 1.3):
            d = W.Decor(); d.box((0.32 * out[0], 0, 0), (0.62, 0.14, 0.14), sil); o = d.build("arm_%s_%.2f" % (nm, dz))
            o.location = (door[0], door[1] + (0.18 if dz > 1.1 else -0.18), dz); o.scale = (0.05, 1, 1); o.keyframe_insert("scale", frame=1)
            o.keyframe_insert("scale", frame=40 if nm == "kai" else 46); o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=(52 if nm == "kai" else 58))
            arms.append(o)
    L2.vis(B, arms, 1, a150)
    kf = area_light("e149face", (-3.9, 32.4, 1.9), (-3.1, 33.5, 1.4), 35, (255, 190, 140), 0.8); shot_energy(B, kf, ["149"], 35)
    # Kai's camera with the replay on its screen
    cam_ob = I["props"]["kai_camera"]
    cam_ob.hide_render = True; cam_ob.hide_viewport = True
    scr_m = img_mat("kaicam_screen", os.path.join(ASSET, "kaicam_000.png"), emit=2.5, seq=(60, a150 + 8))
    d = W.Decor(); d.box((0, 0, 0), (0.22, 0.12, 0.15), FLAT("cam_body", (40, 40, 46), 0.5)); body = d.build("kai_cam_body")
    scr = uv_plane("kai_cam_screen", 0.17, 0.12, 0, 1, scr_m); scr.parent = body; scr.location = (0, -0.0605, 0.0); scr.rotation_euler = (0, 0, math.pi)
    body.rotation_mode = "XYZ"
    for f in range(a150, b150 + 1):
        S().frame_set(f)
        hm = (bone_pt(kai, "hand.R", (-6, 0, 10.5)) + bone_pt(kai, "hand.L", (6, 0, 10.5))) * 0.5
        yw = R(kp.Y(f)); fw = V((math.sin(yw), -math.cos(yw), 0))
        body.location = hm + fw * 0.08 + V((0, 0, -0.16)); body.rotation_euler = (0, 0, yw)
        body.keyframe_insert("location", frame=f); body.keyframe_insert("rotation_euler", frame=f)
    L2.vis(B, [body], a150, a151)
    # the board: REWARD poster comes down, the new drawing goes up
    rw = I["props"]["poster_reward"]; rw.hide_viewport = False; L2.vis(B, [rw], a151, a151 + 18)
    dm = img_mat("drawing_eyes_heart", os.path.join(ASSET, "drawing_eyes_heart.png"))
    dr = uv_plane("drawing_eyes_heart", 0.56, 0.7, 0, 1, dm); dr.location = (3.95, 12.86, 1.5); dr.rotation_euler = (0, 0, 0)
    L2.vis(B, [dr], a151 + 40)
    drh = uv_plane("drawing_in_hands", 0.56, 0.7, 0, 1, dm); bone_parent_local(drh, br, "hand.L", (6 * br.px - 0.3, -3.2 * br.px, 10 * br.px))
    L2.vis(B, [drh], a151, a151 + 40)
    kl = area_light("e149k", (1.0, 35.5, 3.0), (1.3, 30.0, 1.2), 60, (200, 215, 255), 3.0); shot_energy(B, kl, ["149"], 60)
    kl = area_light("e150k", (kai_at[0] + 1.4, kai_at[1] - 0.6, 2.2), (kai_at[0], kai_at[1], 1.2), 25, (255, 190, 140), 1.2); shot_energy(B, kl, ["150"], 25)
    kl = area_light("e151k", (4.0, 10.0, 2.4), (4.0, 12.4, 1.4), 60, (200, 215, 255), 2.0); shot_energy(B, kl, ["151"], 60)
    # cameras
    B.cam.move("149", (0.5, 33.6, 1.5), (0.4, 33.3, 1.5), (1.3, 29.5, 1.1), (0.6, 31.0, 1.15), 24, 24)   # kids run TOWARD us, then split to their doors
    def cam149b(f, u):
        return (V((-4.2, 32.4, 1.4)).lerp(V((-4.15, 32.5, 1.4)), smoother(u)), V((-3.2, 33.45, 1.35)), 30, 0.0)
    seg(B, 22, b149, cam149b)
    scr2 = uv_plane("kai_cam_screen2", 0.17, 0.12, 0, 1, scr_m); scr2.parent = body; scr2.location = (0, 0.0605, 0.0)
    L2.vis(B, [scr, scr2], a150, a151)                 # the screens hide with the camera body
    devp = {}
    for f in range(a150, b150 + 1):
        S().frame_set(f); devp[f] = body.matrix_world.translation.copy()
    def cam150(f, u):
        P = kp.P(f); t = smoother(min(1, max(0, (u - 0.6) / 0.3)))
        yw = R(kp.Y(max(f, a150 + 1))); fw = V((math.sin(yw), -math.cos(yw), 0)); rt = V((math.cos(yw), math.sin(yw), 0))
        dv = devp[min(max(f, a150), b150)]
        a_ = V((P.x, P.y, 1.62)) - fw * 0.22 + rt * 0.3; lk_a = V((P.x, P.y, 0.95)) + fw * 0.35                         # high over the shoulder: the replay
        b_ = V((P.x, P.y, 1.3)) + fw * 1.35 - rt * 0.3; lk_b = V((P.x, P.y, 1.28))           # in front: his small smile
        c0 = V((P.x, P.y, 1.2)) + fw * 1.9 - rt * 0.25; c1 = V((P.x, P.y, 1.2)) + fw * 1.6 - rt * 0.2
        return (c0.lerp(c1, smoother(u)), V((P.x, P.y, 1.12)) + fw * 0.25, 32, 0.0)
    B.cam._set("150", cam150)
    B.cam.move("151", (4.0, 10.2, 1.45), (4.0, 10.4, 1.45), (4.0, 12.6, 1.4), (4.0, 12.6, 1.42), 30, 32)   # front: both faces in profile, the board between them
    B.grade("night")
    collqc(B, {"kai": kp, "mo": mp, "brick": bp, "fuse": fp})
    frameqc(B, {"149": ["kai", "mo"], "151": ["fuse", "brick"]})
    cut_constant(B, extra_frames=[21])


# ====================================================================================================== E5 152-153 Steve's room
@block("152-153", name="E5_room")
def E5_room(B):
    import sets35 as S35
    I = B.set("steve_interior"); M = I["marks"]
    A = {sh: B.range(sh) for sh in B.shots}
    a152, b152 = A["152"]; a153, b153 = A["153"]
    wl = I["props"]["white_lamp"]; wl["obj"].hide_render = False; wl["light"].hide_render = False
    photo = I["props"]["photo"]
    st, sp = B.cast("steve", (1.3, 3.5), -90)
    sp.pose_layer([(1, 1), (10, 1), (22, 0.0)], lambda f: {"armR.fwd": 118, "armR.abd": -8, "armR.elbow": 30, "armL.fwd": 112, "armL.abd": -6, "armL.elbow": 34})
    sp.expr(1, "sad"); sp.expr(30, "smile"); sp.look(1, V((0.06, 4.3, 1.85)))
    sp.turn(36, 48, 180 - 30); sp.look(40, V((6.6, 6.8, 1.2))); sp.walk(50, b152 + 20, (3.2, 4.4), ts=12)
    sp.expr(60, "sad")
    hph = photo.copy(); bpy.context.scene.collection.objects.link(hph)
    for c in photo.children:
        cc = c.copy(); bpy.context.scene.collection.objects.link(cc); cc.parent = hph
    B.bake()
    hph.parent = None; bone_parent_local(hph, st, "hand.R", (-6 * st.px - 0.0, -6 * st.px, 11 * st.px))
    hph.rotation_mode = "XYZ"; hph.rotation_euler = (0, 0, R(90))
    L2.vis(B, [hph], 1, 14); L2.vis(B, [photo], 14)
    cmp = S35.compass_prop("sill_compass", d=0.2, open_lid=-1.9, cord=False); cmp["root"].location = M["sill_compass"]
    cmp["root"].rotation_euler = (0, 0, R(8))
    nd = cmp["needle"]; nd.rotation_mode = "XYZ"
    keys = [(1, -2.2), (a153 + 6, -2.2), (a153 + 44, -0.1)] + [(a153 + 44 + 3 * k, 0.07 * (1 if k % 2 else -1) * (1 - k / 12)) for k in range(12)]
    for f, a in keys: nd.rotation_euler = (0, 0, a); nd.keyframe_insert("rotation_euler", index=2, frame=f)
    fl = a153 + 58
    key_energy(wl["light"], [(1, 12), (fl, 12), (fl + 1, 2), (fl + 3, 12), (fl + 4, 4), (fl + 6, 12)], "CONSTANT")
    key_val(wl["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(1, 12), (fl, 12), (fl + 1, 1.5), (fl + 3, 12), (fl + 4, 3), (fl + 6, 12)], "CONSTANT")
    kl = area_light("e152k", (3.4, 2.0, 2.6), (1.3, 3.6, 1.6), 25, (200, 215, 255), 1.5); shot_energy(B, kl, ["152"], 25)
    I["props"]["front_wall"].hide_render = False
    kl = area_light("e152face", (0.5, 2.9, 2.3), (1.3, 3.5, 1.65), 30, (225, 232, 255), 1.0); shot_energy(B, kl, ["152"], 30)
    B.cam.move("152", (0.4, 3.2, 1.75), (0.42, 3.15, 1.75), (1.3, 3.6, 1.62), (1.3, 3.6, 1.6), 20, 20)   # his face as he puts the photo back
    a152_, b152_ = B.range("152")
    def cam152b(f, u):   # then he turns away to the window
        return (V((3.4, 1.0, 1.8)).lerp(V((3.2, 1.3, 1.75)), smoother(u)), V((2.0, 4.0, 1.5)).lerp(V((2.6, 4.4, 1.4)), smoother(u)), 26, 0.0)
    seg(B, 38, b152_, cam152b)
    B.cam.push("153", (7.45, 6.15, 1.32), (7.5, 6.78, 1.0), 0.18, 45, 50)
    B.grade("night")
    collqc(B, {"steve": sp})
    frameqc(B, {"152": ["steve"]})
    cut_constant(B, extra_frames=[37])


# ====================================================================================================== E6 154 end card, 155 black
@block("154", name="E6_endcard")
def E6_endcard(B):
    I = B.set("forest_edge_end")
    fog_end(B, I, "154", 0.012)
    B.weather("154", rain=0.4)
    a, b = B.range("154")
    Ls = I["lights"]
    order = ["kai_doorway", "mo_doorway", "candle", "kai_room"]
    for j, k in enumerate(order):
        if k not in Ls: continue
        lo = Ls[k]; e = lo.data.energy; t = 14 + 16 * j
        key_energy(lo, [(1, e), (t, e), (t + 2, 0)])
    # the west row seen at 45 deg: lit windows / doorways (big warm panels + their own light) go out one by one
    import sets35 as S35
    panels = [((-5.5, 54.5), 2.0, 0.5), ((-5.5, 45.5), 2.0, 0.5), ((-5.5, 43.5), 1.0, 1.5), ((-5.5, 35.5), 1.0, 1.5),
              ((-5.5, 33.5), 2.0, 0.5), ((-5.5, 31.5), 1.0, 1.5)]          # (x,y), height, bottom z  (far -> near)
    for j, ((x, y), h, z0) in enumerate(panels):
        m = S35.own_emis("e154_win%d" % j, (255, 176, 96), 7.0)
        d = W.Decor(); d.box((x + 0.07, y, z0 + h / 2), (0.02, 0.92, h * 0.94), m); d.build("e154_win%d" % j)
        L = point_light("e154_L%d" % j, (x + 0.6, y, z0 + h * 0.6), 14.0, (255, 170, 90), 0.3)
        t = 12 + 13 * j
        key_val(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(1, 7.0), (t, 7.0), (t + 1, 1.5), (t + 2, 4.0), (t + 4, 0.0)])
        key_energy(L, [(1, 14.0), (t, 14.0), (t + 1, 3.0), (t + 2, 8.0), (t + 4, 0.0)])
    B.cam.move("154", (-1.8, 30.2, 2.3), (-1.6, 31.2, 2.2), (-5.5, 36.5, 1.4), (-5.5, 37.5, 1.4), 24, 24)
    B.grade("night")
    cut_constant(B)


fade("154", "out", 16)


# ====================================================================================================== E7 156-157 final sting
@block("155-157", name="E7_sting")
def E7_sting(B):
    I = B.set("amber_cavern")
    B.sets.add_fog(I, density=0.012, ground=True)
    L2.cavern_lights(I, dome=0.12, cold=0.3, rows=0.15)
    A = {sh: B.range(sh) for sh in B.shots}
    a155, b155 = A["155"]; a156_, b156 = A["156"]; a157, b157 = A["157"]
    a156 = a155 + 24          # 1 s of black, then the relight gets the other second of 155
    al = I["props"]["altar_lantern"]; lan = al["obj"]
    crk = crack_overlay(lan, 3.2)
    for ob in crk:
        for ms in ob.data.materials:
            if ms: key_val(ms.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(1, 6.0), (a157 - 1, 6.0), (a157, 0.15)], "CONSTANT")
    em = al["mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    land = a156 + 40
    key_val(em, [(1, 0.15), (land, 0.15), (land + 3, 1.2), (land + 5, 0.3), (land + 9, 1.8), (land + 12, 0.7), (land + 18, 2.6), (a157 - 1, 2.8), (a157, 0.22), (b157, 0.28)])
    key_energy(al["light"], [(1, 3), (land, 3), (land + 3, 90), (land + 5, 10), (land + 9, 160), (land + 12, 40), (land + 18, 300), (a157 - 1, 300), (a157, 10), (b157, 12)])
    S().frame_set(1); zc = -0.2 * 3.2; top = lan.matrix_world @ V((0, 0, zc + 0.165 * 3.2 + 0.03))
    gl = lan.matrix_world @ V((0, -0.1 * 3.2 - 0.02, zc))
    def mp(f, i):
        if f < a156 + 4: return None
        u = min(1.0, (f - (a156 + 4)) / 36.0)
        st = V((4.0, 38.0, 6.0)); ctl = V((2.5, 41.0, 4.5))
        e = smoother(u); p = st * (1 - e) ** 2 + ctl * 2 * e * (1 - e) + top * e * e
        return p + (V((0.12 * math.sin(f * 0.6), 0.1 * math.cos(f * 0.5), 0.05 * math.sin(f * 0.9))) * (1 - e))
    Moths("sting_moth", 1, mp, (a156, b157), scale=1.4, seed=2)
    # 157: in the glass, the Lantern Man's face with one amber eye (faint, like a reflection)
    sheet = os.path.join(C.ENGINE, "assets", "skin53", "wick_B_sly.png")
    m = bpy.data.materials.new("refl_face"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(sheet, check_existing=True); tx.interpolation = "Closest"
    emn = nt.nodes.new("ShaderNodeEmission"); emn.inputs[1].default_value = 1.3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); vk = nt.nodes.new("ShaderNodeValue")
    tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1.0
    tint.inputs[7].default_value = (1.0, 0.42, 0.08, 1.0)
    nt.links.new(tx.outputs["Color"], tint.inputs[6]); nt.links.new(tint.outputs[2], emn.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(tx.outputs["Alpha"], mul.inputs[0]); nt.links.new(vk.outputs[0], mul.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(emn.outputs[0], mx.inputs[2])
    nt.links.new(mul.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    face = uv_plane("refl_face", 0.3, 0.3, 0, 1, m); face.location = gl + V((0, -0.006, 0.02)); face.visible_shadow = False
    vk.outputs[0].default_value = 0.0; vk.outputs[0].keyframe_insert("default_value", frame=1)
    vk.outputs[0].default_value = 0.0; vk.outputs[0].keyframe_insert("default_value", frame=a157 + 6)
    vk.outputs[0].default_value = 1.0; vk.outputs[0].keyframe_insert("default_value", frame=a157 + 24)
    kl = area_light("e156k", (0.5, 41.5, 1.6), (0.5, 45.5, 1.6), 6, (200, 215, 255), 2.0)
    B.cam.static("155", (0.5, 38.5, 1.7), (0.5, 45.5, 1.65), 30)
    B.cam.static("156", (0.5, 40.6, 1.6), (0.5, 45.5, 1.6), 34)
    def cam156(f, u):
        e = smoother(u); return (V((0.5, 38.5, 1.7)).lerp(V((0.5, 40.6, 1.6)), e), V((0.5, 45.5, 1.65)).lerp(V((0.5, 45.5, 1.6)), e), 30 + 4 * e, 0.0)
    for f_ in range(a156, b156 + 1): B.cam.fn[f_] = (cam156, a156, b156)
    # 1 s of black: a black card in front of the lens, fading out over 10 frames
    cm = bpy.data.materials.new("e155_cap"); cm.use_nodes = True; cn = cm.node_tree
    for n in list(cn.nodes):
        if n.type != "OUTPUT_MATERIAL": cn.nodes.remove(n)
    ce = cn.nodes.new("ShaderNodeEmission"); ce.inputs[0].default_value = (0, 0, 0, 1); ce.inputs[1].default_value = 0.0
    ct = cn.nodes.new("ShaderNodeBsdfTransparent"); cmx = cn.nodes.new("ShaderNodeMixShader")
    cn.links.new(ct.outputs[0], cmx.inputs[1]); cn.links.new(ce.outputs[0], cmx.inputs[2]); cn.links.new(cmx.outputs[0], cn.nodes["Material Output"].inputs["Surface"])
    fac = cmx.inputs[0]
    for fr_, v_ in ((1, 1.0), (a156 - 1, 1.0), (a156 + 10, 0.0), (B.n, 0.0)):
        fac.default_value = v_; fac.keyframe_insert("default_value", frame=fr_)
    cap = uv_plane("e155_cap", 0.4, 0.4, 0, 1, cm); cap.parent = B.cam.ob; cap.matrix_parent_inverse.identity()
    cap.location = (0, 0, -0.05); cap.rotation_mode = "XYZ"; cap.rotation_euler = (R(90), 0, 0)
    cap.visible_shadow = False; cap.visible_diffuse = False; cap.visible_glossy = False
    B.cam.push("157", (0.5, 44.0, gl.z + 0.02), (gl.x, gl.y, gl.z), 0.15, 40, 46)
    B.cam.shake("157", 1.9, amp=0.01, dur=0.3)
    B.grade("cave")
    cut_constant(B)
