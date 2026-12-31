"""ACT A4 - FOG: the rivals follow the light (shots 062-076, global 4788-5993).
Also holds the SHARED HELPERS used by act_A5.py and act_B1.py (props held by bones, Rocky's helmet lamp, Steve's torch /
gift lantern / compass, per-shot lights, value keys, post-bake height offsets, exposure wrapper).

Story (storyboard v5): fog rolls in -> rivals Brick + Fuse argue -> they mock muddy Rocky and race ahead with the REWARD
poster -> an amber light swings in the fog, they walk to it hypnotised -> Steve runs after them -> the amber light snaps off,
WHITE EYES rush in -> STINGER -> fog thins: only the net + shovel lie in the grass -> Rocky: "HE took them!" -> Rocky
wants to go home -> Steve's compass lid (two brothers) -> Rocky recommits (lamp ON) -> mine mouth in moonlight ->
ridge: a dark shape arms out = a dead tree ... then two white eyes blink beside it.
Props continuity (whole A4-B1): Steve = torch in L hand (orange) + Wick's gift lantern in R hand + iron compass on his
chest; Rocky = white helmet lamp (SPOT light + emissive lens)."""
import math, random
from common import block, black, fade, caption, SHOT, FPS
import common as C

try:
    import bpy
    from mathutils import Vector as V, Matrix, Euler
    from core import S, R, c8, link, FLAT, fcurves, smooth, smoother, lerp
except ImportError:
    bpy = None

# ============================================================================ shared helpers
if bpy is not None:
    import sets35 as S35
    import mkskin_ms35 as MK
    import world as W

    # ---- framework wrapper: per-block exposure (setup_render resets exposure to 0 after the build) -------------
    if not getattr(C, "_ms35_exposure_wrap", False):
        _orig_sbr = C.setup_block_render

        def _sbr(B, *a, **k):
            m = _orig_sbr(B, *a, **k)
            ex = getattr(B, "exposure", None)
            if ex is not None: S().view_settings.exposure = ex
            return m
        C.setup_block_render = _sbr
        C._ms35_exposure_wrap = True

    # ---- framework wrapper: in-shot cuts (same code/flag as act_B2): frames in B._extra_cuts get CONSTANT camera keys
    # after Cam.finish, so a cut inside a shot does not smear the frame before it (motion blur START). Other blocks: no-op.
    if not getattr(C, "_ms35_cut_wrap", False):
        C._ms35_cut_wrap = True
        _orig_cam_finish = C.Cam.finish

        def _cam_finish_cuts(self, *a, **k):
            r = _orig_cam_finish(self, *a, **k)
            cuts = set(getattr(self.B, "_extra_cuts", ()) or ())
            if cuts:
                for idb in (self.ob, self.data):
                    for fc in fcurves(idb):
                        for kp in fc.keyframe_points:
                            if int(round(kp.co.x)) in cuts: kp.interpolation = "CONSTANT"
            return r
        C.Cam.finish = _cam_finish_cuts

    def mid_of(p1, p2, f):
        a, b = p1.P(f), p2.P(f); return V(((a.x + b.x) / 2, (a.y + b.y) / 2, 0))

    def keyval(owner, path, keys, interp="LINEAR", index=-1):
        """keys [(frame, value)] on owner.path (e.g. a light's 'energy', a socket's 'default_value')"""
        for f, v in sorted(keys):
            if index >= 0:
                getattr(owner, path)[index] = v; owner.keyframe_insert(path, index=index, frame=f)
            else:
                setattr(owner, path, v); owner.keyframe_insert(path, frame=f)
        idb = owner.id_data
        for fc in fcurves(idb):
            if fc.data_path.endswith(path):
                for k in fc.keyframe_points: k.interpolation = interp

    def bparent(ob, ch, bone, loc=(0, 0, 0), rot=(0, 0, 0), at="mid"):
        """parent ob to a bone; loc/rot in the character's REST armature space (metres / degrees).
        at='mid' -> loc is relative to the bone's rest midpoint, 'head'/'tail' likewise, 'abs' -> absolute rest coords.
        (independent of the armature's current world matrix, unlike common.bone_parent)"""
        bl = ch.arm.data.bones[bone]
        base = {"mid": (bl.head_local + bl.tail_local) * 0.5, "head": bl.head_local, "tail": bl.tail_local}.get(at, V((0, 0, 0)))
        ob.parent = ch.arm; ob.parent_type = "BONE"; ob.parent_bone = bone
        ob.matrix_parent_inverse = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        ob.rotation_mode = "XYZ"; ob.location = V(base) + V(loc); ob.rotation_euler = tuple(R(a) for a in rot)
        return ob

    def emis_mat(name, rgb, strength):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c8(rgb), 1); b.inputs["Emission Color"].default_value = (*c8(rgb), 1)
        b.inputs["Emission Strength"].default_value = strength
        return m

    def emis_key(m, keys, interp="LINEAR"):
        keyval(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", keys, interp)

    def light_key(lo, keys, interp="LINEAR"):
        keyval(lo.data, "energy", keys, interp)

    def boxes(name, items):
        d = W.Decor()
        for (c, s, m) in items: d.box(c, s, m)
        return d.build(name)

    # ---- Steve's torch (orange): built along rest -Y from the fist (vertical when the elbow is bent ~85 deg) ---------
    def torch_prop(name="steve_torch", lit=True):
        wd = FLAT("ms35_torch_wood", (122, 86, 48), 0.85); coal = FLAT("ms35_torch_coal", (36, 30, 26), 0.9)
        fm = emis_mat(name + "_flame", (255, 150, 40), 14.0 if lit else 0.0)
        ob = boxes(name, [((0, -0.17, 0), (0.06, 0.48, 0.06), wd), ((0, -0.43, 0), (0.075, 0.06, 0.075), coal),
                          ((0, -0.475, 0), (0.09, 0.06, 0.09), fm)])
        ob.visible_shadow = False
        L = bpy.data.lights.new(name + "_L", "POINT"); L.energy = 12.0 if lit else 0.0; L.color = c8((255, 150, 60)); L.shadow_soft_size = 0.05
        lo = link(bpy.data.objects.new(name + "_L", L)); lo.parent = ob; lo.location = (0, -0.55, 0)
        return dict(obj=ob, light=lo, mat=fm)

    def hold_torch(ch, tp, side="L"):
        return bparent(tp["obj"], ch, "hand." + side, (0, 0, -0.01))

    TORCH_ARM = dict(fwd=18, abd=10, elbow=78, twist=0)

    def torch_pose(p, keys, side="L", fwd=8, elbow=62, abd=22):
        """keep the torch-holding forearm forward (torch upright). keys [(f, w)]"""
        p.pose_layer(keys, lambda f: {f"arm{side}.fwd": fwd, f"arm{side}.elbow": elbow, f"arm{side}.abd": abd, f"arm{side}.twist": 0})

    def lantern_pose(p, keys, side="R", fwd=12, elbow=30, abd=6):
        p.pose_layer(keys, lambda f: {f"arm{side}.fwd": fwd, f"arm{side}.elbow": elbow, f"arm{side}.abd": abd})

    def gift_lantern(ch, name="gift_lantern", side="R", energy=26.0, glow=2.6):
        ob = MK.lantern(name, scale=0.75, energy=energy, glow=glow)
        MK.hold_lantern(ch, ob, side, 0.02)
        lo = bpy.data.objects[ob["light"]]
        m = ob.data.materials[0]
        return dict(obj=ob, light=lo, mat=m)

    # ---- compass on Steve's chest (face forward) ---------------------------------------------------------------
    def chest_compass(ch, name="steve_compass"):
        cp = S35.compass_prop(name, d=0.12, open_lid=0.0, cord=False)
        px = ch.px; bl = ch.arm.data.bones["chest"]
        bparent(cp["root"], ch, "chest", (0, -2.02 * px, 17.6 * px), (90, 0, 0), at="abs")
        # cord: two thin strips from the compass up over the collar
        cm = FLAT("cmp_cord", (50, 38, 28), 0.8)
        cd = boxes(name + "_cordw", [((-0.9 * px, -2.03 * px, 20.6 * px), (0.012, 0.01, 5.6 * px), cm),
                                     ((0.9 * px, -2.03 * px, 20.6 * px), (0.012, 0.01, 5.6 * px), cm)])
        bparent(cd, ch, "chest", (0, 0, 0), (0, 0, 0), at="abs")
        cp["cordw"] = cd
        return cp

    # ---- Rocky's helmet lamp: SPOT (fog-visible beam) + emissive lens; key with lamp_keys ------------------------
    def helmet_lamp(ch, name="rocky_lamp", energy=260.0, size=34, pitch=-8):
        px = ch.px
        L = bpy.data.lights.new(name, "SPOT"); L.energy = energy; L.color = c8((235, 242, 255)); L.spot_size = R(size)
        L.spot_blend = 0.9; L.shadow_soft_size = 0.03
        lo = link(bpy.data.objects.new(name, L))
        bparent(lo, ch, "head", (0, -5.2 * px, 32.0 * px), (-90 + pitch, 0, 0), at="abs")
        lm = emis_mat(name + "_lens", (240, 246, 255), 10.0)
        lm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c8((60, 62, 68)), 1)   # dark glass when off
        lens = boxes(name + "_lens", [((0, 0, 0), (1.7 * px, 0.15 * px, 1.7 * px), lm)]); lens.visible_shadow = False
        bparent(lens, ch, "head", (0, -5.08 * px, 32.0 * px), (0, 0, 0), at="abs")
        # soft face bounce (the beam lights the fog right in front of the face) - tiny, cold
        bL = bpy.data.lights.new(name + "_bounce", "POINT"); bL.energy = 6.0; bL.color = c8((200, 215, 255)); bL.shadow_soft_size = 0.3
        bo = link(bpy.data.objects.new(name + "_bounce", bL))
        bparent(bo, ch, "head", (0, -12.0 * px, 29.0 * px), (0, 0, 0), at="abs")
        return dict(light=lo, lens=lens, mat=lm, bounce=bo, energy=energy)

    def lamp_keys(lp, keys):
        """keys [(f, level 0..1+)] -> spot energy, lens emission, bounce (CONSTANT so flicker/clicks are crisp)"""
        e = lp["energy"]
        light_key(lp["light"], [(f, e * v) for f, v in keys], "CONSTANT")
        emis_key(lp["mat"], [(f, 10.0 * v) for f, v in keys], "CONSTANT")
        light_key(lp["bounce"], [(f, 6.0 * v) for f, v in keys], "CONSTANT")

    def lamp_lens_scale(lp, keys, scale_fn, extra=()):
        """QC: re-key only the lens emission as level * scale_fn(f) (close-ups where the lens glow blows out);
        the beam/bounce stay as lamp_keys set them. `extra` = frames where the scale changes."""
        def lev(f):
            v = keys[0][1]
            for ff, vv in sorted(keys):
                if ff <= f: v = vv
            return v
        fr = sorted(set([f for f, _ in keys] + list(extra)))
        emis_key(lp["mat"], [(f, 10.0 * lev(f) * scale_fn(f)) for f in fr], "CONSTANT")

    def flicker(f0, f1, seed=1, lo=0.15, base=1.0, rate=2):
        """flicker keys between f0..f1 (ends back at base)"""
        r = random.Random(seed); out = []
        for f in range(f0, f1, rate):
            out.append((f, base if r.random() < 0.45 else r.uniform(0.0, lo)))
        out.append((f1, base)); return out

    # ---- per-shot lights (face key / rim), keyed on only inside the given shots --------------------------------
    def shot_light(B, shots, pos, energy, rgb=(150, 170, 230), radius=0.6, kind="POINT", size=2.0, name="shotL"):
        L = bpy.data.lights.new(name, kind); L.color = c8(rgb)
        if kind == "AREA": L.size = size
        else: L.shadow_soft_size = radius
        lo = link(bpy.data.objects.new(name, L)); lo.location = pos
        keys = [(1, 0.0)]
        for sh in ([shots] if isinstance(shots, str) else shots):
            a, b = B.range(sh); keys += [(a, energy), (b + 1, 0.0)]
        light_key(lo, keys, "CONSTANT")
        return lo

    def aim(lo, target):
        d = V(target) - lo.location; lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = d.to_track_quat("-Z", "Y")

    # ---- post-bake root height offset (wading, standing in a cart, landing on a sand pile) ---------------------
    def zoff(ch, fn, n):
        fc = None
        for c in fcurves(ch.arm):
            if c.data_path == "location" and c.array_index == 2: fc = c
        for k in fc.keyframe_points:
            k.co.y += fn(int(round(k.co.x)))
        fc.update()

    def eyes(name, pos, yaw=0.0, s=1.0, strength=40.0):
        return S35.eyes_pair(name, pos, yaw, s, strength)

    def hide_all(B, objs, f_on, f_off=None):
        B.visible([o for o in objs if o is not None], f_on, f_off)

    def char_vis(B, ch, f_on, f_off=None):
        B.visible(C.char_objects(ch), f_on, f_off)

    def steve_kit(B, st, sp, torch=True, lantern=True, compass=True, lan_energy=26.0):
        out = {}
        if torch: out["torch"] = torch_prop(st.name + "_torch"); hold_torch(st, out["torch"], "L")
        if lantern: out["lantern"] = gift_lantern(st, st.name + "_gift", "R", lan_energy)
        if compass: out["compass"] = chest_compass(st, st.name + "_compass")
        return out

    def path_pts(B, name):
        return [(p[0], p[1]) for p in B.setinfo["paths"][name]]


# ============================================================================ A4 blocks
# global fog colour for A4 (grey-green)
FOG_RGB = (150, 168, 165)


def _fog(B, center=(0, 14, 6), size=(70, 70, 14)):
    B.wx = C.Weather(B); B.wx.ensure_fog(center, size, FOG_RGB, 0.45)


@block("062-068", name="A4_fog_rivals")
def A4_fog_rivals(B):
    """fog rolls in, the rivals argue, mock Rocky, follow the amber lure; Steve runs; white eyes rush in; STINGER"""
    I = B.set("fog_forest"); B.exposure = 1.25
    _fog(B)
    r062, r063, r064, r065, r066, r067, r068 = [B.range(s) for s in ("062", "063", "064", "065", "066", "067", "068")]
    # ---------------- Steve + Rocky
    st, sp = B.cast("steve", (0.35, -6.2), 180)
    ro, rp = B.cast("rocky", (-1.25, -7.0), 180)
    kit = steve_kit(B, st, sp); lamp = helmet_lamp(ro)
    torch_pose(sp, [(1, 1), (B.n, 1)]); lantern_pose(sp, [(1, 0.7), (B.n, 0.7)])
    a, b = r062
    sp.walk(a, a + 50, (0.45, -0.4)); rp.walk(a + 3, a + 55, (-1.15, -1.3))
    sp.expr(a, "worried"); rp.expr(a, "scared")
    sp.look(a + 52, (-6, 4, 1.6)); sp.look(a + 66, (6, 6, 1.6)); sp.look(a + 80, (1, 10, 1.6))
    rp.look(a + 56, (5, 5, 1.8)); rp.look(a + 70, (-5, 6, 1.6)); rp.look(a + 84, (0.5, 8, 1.6))
    rp.take(a + 60, 0.6); sp.blink(a + 62)
    rp.crouch([(a + 58, 0), (a + 66, 0.5), (B.n, 0.5)], depth=1.2, lean=6)          # Rocky shrinks a little in the fog
    # 063-065: off camera, waiting (heads track the rivals)
    sp.look(r063[0], (1.5, 10, 1.4)); rp.look(r063[0], (1.5, 10, 1.4))
    # 066: Steve RUNS after them (rivals gone ahead), Rocky follows sweeping the beam
    a, b = r066
    sp.expr(a, "shock"); rp.expr(a, "scared")
    sp.walk(a + 2, b - 4, (1.05, 6.4), run=True); rp.walk(a + 8, b, (-0.45, 5.0), run=True)
    rp.look(a + 8, (-3, 14, 1.0)); rp.look(a + 30, (4, 13, 1.0)); rp.look(a + 52, (2.5, 14, 1.4))
    sp.look(a + 4, (2.5, 14, 1.6))
    # 067-068: frozen terror (STINGER)
    sp.look(r067[0], (1.0, 16, 1.8)); rp.look(r067[0], (0.0, 16, 1.8))
    sp.expr(r067[0] + 6, "scared"); rp.expr(r067[0] + 4, "eek")
    sp.take(r068[0] + 2, 1.2); rp.take(r068[0] + 1, 1.4); sp.expr(r068[0], "eek"); rp.expr(r068[0], "eek")
    rp.pose_layer([(r068[0], 0), (r068[0] + 5, 1), (B.n, 1)], lambda f: {"armL.fwd": 30, "armL.elbow": 55, "armL.abd": 10,
                                                                         "armR.fwd": 28, "armR.elbow": 58, "armR.abd": 10})
    lamp_keys(lamp, [(1, 1.0)] + flicker(r066[0] + 40, r066[0] + 52, 3) + [(r068[0], 1.0)])

    # ---------------- rivals
    br, bp = B.cast("brick", (2.3, 12.6), 10)
    fu, fp = B.cast("fuse", (1.0, 13.2), -10)
    sh = MK.prop_shovel("brick_shovel", 0.62); bparent(sh, br, "hand.R", (0, 0, -0.01), (-90, 0, 0))
    nt = MK.prop_net("fuse_net", 0.62); bparent(nt, fu, "hand.L", (0, 0, -0.01), (90, 0, 0))
    pq = S35.poster_quad("brick_poster", "poster_reward", (0, 0, 0), "-y", 0.30, 0.40)
    bparent(pq, br, "hand.L", (0, -0.03, -0.20), (0, 0, 0))
    # 063: walk in from the fog arguing (Fuse holds the net high, Brick waves a hand)
    a, b = r063
    fp.walk(a, a + 46, (0.75, 10.6)); bp.walk(a + 4, a + 50, (1.75, 9.6))
    fp.look(a, bp); bp.look(a, fp)
    fp.expr(a, "angry"); bp.expr(a, "angry")
    for k, f in enumerate(range(a + 4, b - 6, 9)):
        fp.expr(f, "talk" if k % 2 else "angry"); bp.expr(f + 4, "angry" if k % 2 else "talk")
    fp.pose_layer([(1, 1), (r065[0] + 4, 1), (r065[0] + 16, 0.35)],
                  lambda f: {"armL.fwd": 40 + 6 * math.sin(f * 0.25), "armL.elbow": 92, "armL.abd": 6, "armL.twist": 0})
    bp.accent({"armR.fwd": [(a + 52, 0), (a + 58, 30), (a + 64, 5), (a + 70, 32), (a + 78, 0)],
               "armR.elbow": [(a + 52, 0), (a + 58, 50), (a + 78, 0)], "chest.pitch": [(a + 52, 0), (a + 58, -6), (a + 78, 0)]})
    fp.accent({"head.pitch": [(a + 56, 0), (a + 60, -8), (a + 66, 4), (a + 72, 0)], "chest.yaw": [(a + 56, 0), (a + 62, -10), (a + 76, 0)]})
    torch_pose(bp, [(1, 1), (B.n, 1)], side="R", fwd=14, elbow=70)                                  # shovel up over the shoulder
    # 064: they spot S&R, Fuse points + laughs, Brick waves the poster: it's OURS, then they race ahead
    a, b = r064
    fp.look(a + 2, (-0.75, -1.3, 1.4)); bp.look(a + 4, (0.45, -0.4, 1.4))
    fp.expr(a + 8, "smirk"); bp.expr(a + 10, "smirk")
    fp.pose_layer([(a + 10, 0), (a + 16, 1), (a + 44, 1), (a + 52, 0)],
                  lambda f: {"armR.fwd": 84, "armR.abd": 6, "armR.elbow": 6 + 4 * math.sin(f * 0.9), "armR.twist": 0})
    fp.laugh_big(a + 20, a + 50)
    bp.wave(a + 16, a + 50, "L", cycles_hz=2.2, abd=70, fwd=40)
    bp.laugh_relief(a + 24, a + 52, seed=3, amp=0.8)
    fp.expr(a + 54, "grin"); bp.expr(a + 54, "grin")
    fp.look(a + 54, None); bp.look(a + 54, None)
    fp.walk(a + 58, b - 2, (1.55, 12.9), run=True); bp.walk(a + 56, b - 4, (2.35, 12.5), run=True)
    # 065: freeze -> hypnotised slow walk to the light
    a, b = r065
    fp.expr(a + 6, "oh"); bp.expr(a + 4, "oh"); fp.take(a + 4, 0.7); bp.take(a + 3, 0.7)
    fp.look(a + 2, (4.5, 26, 2.0)); bp.look(a + 2, (4.5, 26, 2.0))
    fp.expr(a + 30, "sleepy"); bp.expr(a + 26, "sleepy")
    fp.walk(a + 36, r067[1], (2.2, 15.9), ts=13); bp.walk(a + 32, r067[1], (3.0, 15.3), ts=13)
    hang = lambda f: {"armL.fwd": 4, "armL.elbow": 6, "armL.abd": 3, "armR.fwd": 4, "armR.elbow": 6, "armR.abd": 3,
                      "head.pitch": -5, "chest.pitch": -3}
    fp.pose_layer([(a + 26, 0), (a + 40, 1), (B.n, 1)], hang)
    bp.pose_layer([(a + 24, 0), (a + 38, 1), (B.n, 1)], hang)
    for c_ in (fu, br): char_vis(B, c_, 1, r068[0])
    hide_all(B, [sh, nt, pq], 1, r068[0])

    # ---------------- the amber lure + white eyes
    lure = I["props"]["amber_lure"]; lo = lure["obj"]
    base = V(lo.location)
    for f in range(1, B.n + 1, 2):
        t = f / FPS; lo.location = base + V((0.6 * math.sin(t * 2.1), 0, 0.15 * math.sin(t * 4.2)))
        lo.rotation_euler = (0, R(18 * math.sin(t * 2.1 + 0.5)), 0); lo.keyframe_insert("location", frame=f); lo.keyframe_insert("rotation_euler", frame=f)
    snap = B.f("067", 0.55)
    emis_key(lure["mat"], [(1, 0.0), (r065[0] - 1, 0.0), (r065[0] + 2, 12.0), (snap - 1, 12.0), (snap, 0.0)], "CONSTANT")
    light_key(lure["light"], [(1, 0.0), (r065[0] - 1, 0.0), (r065[0] + 2, 70.0), (snap - 1, 70.0), (snap, 0.0)], "CONSTANT")
    ey = I["props"]["eyes"]; eo = ey["obj"]; eo.scale = (1.5, 1.5, 1.5)
    e0 = V((-3.5, 20.0, 1.9)); e1 = V((1.2, 16.6, 1.75))
    for f in range(1, B.n + 1):
        u = smooth((f - snap - 2) / 16.0); eo.location = e0.lerp(e1, u); eo.keyframe_insert("location", frame=f)
    eo.rotation_euler = (0, 0, R(29))
    emis_key(ey["mat"], [(1, 0.0), (snap + 1, 0.0), (snap + 2, 40.0), (r068[0] - 1, 40.0), (r068[0], 0.0)], "CONSTANT")
    I["props"]["net_shovel"].hide_render = True                                                    # shown in A4b

    # ---------------- weather / light
    B.weather("062", fog=0.006, fog_to=0.03)
    B.weather("063", fog=0.03); B.weather("064", fog=0.03); B.weather("065", fog=0.032)
    B.weather("066", fog=0.034); B.weather("067", fog=0.036); B.weather("068", fog=0.045, fog_to=0.09)
    shot_light(B, ["062"], (3.4, 1.0, 2.6), 60, (150, 175, 230), 1.0, name="k062")
    shot_light(B, ["063", "064"], (3.8, 7.0, 2.6), 90, (150, 175, 230), 1.0, name="k063")
    shot_light(B, ["065"], (-1.0, 12.5, 2.4), 60, (150, 175, 230), 1.0, name="k065")
    shot_light(B, ["066"], (2.8, 5.5, 2.4), 60, (150, 175, 230), 1.0, name="k066")
    shot_light(B, ["067"], (5.0, 9.0, 3.0), 60, (150, 175, 230), 1.2, name="k067")
    shot_light(B, ["068"], (0.6, 8.0, 2.2), 30, (150, 175, 230), 0.8, name="k068")
    B.grade("night", tint=(0.78, 0.95, 1.0), sat=0.6)

    # ---------------- camera
    B.bake()
    B.cam.dolly("062", (4.4, 4.6, 1.75), (3.5, 3.1, 1.55), (0.0, -3.4, 1.3), (-0.1, -1.0, 1.35), 24, 26)
    B.cam.handheld("062", 0.006, 0.25)
    B.cam.dolly("063", (1.5, 5.6, 1.35), (1.3, 6.5, 1.4), (1.3, 11.2, 1.25), (1.25, 10.2, 1.3), 30, 33)
    B.cam.handheld("063", 0.006, 0.3, seed=2)
    B.cam.dolly("064", (1.0, 6.2, 1.3), (1.1, 6.8, 1.3), (1.2, 10.2, 1.3), (1.8, 11.6, 1.35), 32, 30)
    B.cam.handheld("064", 0.006, 0.3, seed=4)
    # 065 (QC): faces first - front 3/4 from the lure side (the amber light on their glassy faces), then 1.4 s from behind
    B.cam.move("065", (4.3, 16.9, 1.7), (4.1, 16.6, 1.7), (1.9, 12.9, 1.5), (2.1, 13.3, 1.45), 32, 34, t0=0.0, t1=2.15)
    B.cam.dolly("065", (1.6, 10.0, 1.3), (1.8, 10.9, 1.35), (3.2, 20.0, 1.7), (3.4, 21.0, 1.8), 26, 28, t0=2.2)
    B._extra_cuts = (B.f("065", 2.2) - 1,)
    B.cam.follow("066", sp, offset=(1.2, -3.2, 1.55), look_off=(0, 0, 1.15), lens=28, lag=0.25)
    B.cam.handheld("066", 0.012, 0.6, seed=5)
    B.cam.dolly("067", (4.6, 11.2, 1.5), (4.4, 11.8, 1.55), (0.2, 17.6, 1.6), (1.4, 16.4, 1.65), 28, 32)
    B.cam.push("068", (0.85, 8.9, 1.62), (0.35, 5.8, 1.5), 0.5, 30, 36)
    B.cam.shake("068", 0.08, amp=0.035, dur=0.7)


if bpy is not None:
    def lamp_world(p, f, fwd=0.9):
        """world point just in front of Rocky's helmet lamp (estimate from root + yaw; for tap IK targets)"""
        px = p.ch.px; P = p.P(f); yw = R(p.Y(f))
        loc = V((0, -(5.4 + fwd) * px, 31.2 * px))
        rot = Matrix.Rotation(yw, 3, "Z")
        return V((P.x, P.y, p.Z(f))) + rot @ loc

    def lamp_tap(p, f, side="R", hold=4):
        """hand up to the helmet lamp: reach (6 f), tap, back down (8 f)"""
        p.grab([(f - 7, 0), (f, 1), (f + hold, 1), (f + hold + 9, 0)], side, lambda ff: lamp_world(p, ff, 0.6),
               pole=((0.9 if side == "L" else -0.9), 0.2, -0.4))
        p.impact(f, 0.35)

    def rest_world(p, f, loc):
        """rest-space point (metres, armature space) -> world estimate at frame f (ignores pose)"""
        P = p.P(f); rot = Matrix.Rotation(R(p.Y(f)), 3, "Z"); return V((P.x, P.y, p.Z(f))) + rot @ V(loc)


@block("069-073", name="A4_aftermath")
def A4_aftermath(B):
    """fog thins: net + shovel in the grass; Rocky 'HE took them!'; Rocky turns to go home (lamp off); Steve's compass
    lid (the two brothers); Rocky sighs, lamp ON, walks back to Steve"""
    I = B.set("fog_forest"); B.exposure = 1.25
    _fog(B)
    r069, r070, r071, r072, r073 = [B.range(s) for s in ("069", "070", "071", "072", "073")]
    ns = I["props"]["net_shovel"]; ns.location = (0.5, 3.6, 0)
    for k in ("amber_lure",): emis_key(I["props"][k]["mat"], [(1, 0.0)]); light_key(I["props"][k]["light"], [(1, 0.0)])
    emis_key(I["props"]["eyes"]["mat"], [(1, 0.0)])
    st, sp = B.cast("steve", (1.05, 6.4), 180)
    ro, rp = B.cast("rocky", (-0.45, 5.0), 180)
    kit = steve_kit(B, st, sp); lamp = helmet_lamp(ro)
    lantern_pose(sp, [(1, 0.7), (B.n, 0.7)])
    # ---- 069: they walk up slowly, stop before the net and shovel, shock
    a, b = r069
    sp.expr(a, "scared"); rp.expr(a, "scared")
    sp.walk(a + 6, a + 62, (1.35, 13.4), ts=11); rp.walk(a + 10, a + 66, (0.05, 12.9), ts=11)
    sp.look(a, (2.4, 15.8, 0.1)); rp.look(a + 4, (2.0, 16.0, 0.1))
    sp.expr(a + 64, "shock"); rp.expr(a + 66, "eek"); sp.take(a + 64, 0.8); rp.take(a + 66, 0.9)
    torch_pose(sp, [(1, 1), (r070[0] + 6, 1), (r070[0] + 18, 0.85), (r072[0], 0.85), (r072[0] + 8, 0.0), (r073[0] + 10, 0.0), (r073[0] + 22, 1)])
    # ---- 070: Rocky points where the eyes came from, mimes "HE took them!"; Steve crouches by the net with the torch
    a, b = r070
    sp.walk(a + 2, a + 22, (1.95, 14.55)); sp.look(a + 4, (3.0, 15.8, 0.0))
    sp.crouch([(a + 20, 0), (a + 32, 1), (b - 10, 1), (b + 4, 0)], depth=4.0, lean=30)
    sp.expr(a + 24, "worried")
    rp.turn(a + 4, a + 14, -55)                                                 # face north-west (the eyes' direction)
    rp.look(a + 4, (-3.5, 20.0, 1.9))
    rp.pose_layer([(a + 12, 0), (a + 18, 1), (a + 46, 1), (a + 52, 0)],
                  lambda f: {"armR.fwd": 88, "armR.abd": 4, "armR.elbow": 4, "armR.twist": 0})
    rp.accent({"armR.fwd": [(a + 18, 0), (a + 22, 8), (a + 26, -4), (a + 30, 8), (a + 34, 0)]})
    rp.expr(a + 14, "angry"); rp.look(a + 46, sp)
    rp.wave_big(a + 52, b - 4, hz=1.6); rp.expr(a + 52, "shock")
    rp.accent({"head.yaw": [(a + 56, 0), (a + 61, 14), (a + 66, -14), (a + 71, 12), (a + 76, -10), (a + 82, 0)]})
    # ---- 071: Rocky shakes his head, turns and walks back the way they came; clicks his lamp OFF
    a, b = r071
    sp.look(a, rp); sp.expr(a + 6, "sad")
    rp.expr(a, "scared"); rp.accent({"head.yaw": [(a, 0), (a + 5, -16), (a + 10, 16), (a + 15, -16), (a + 20, 12), (a + 26, 0)]})
    rp.look(a, None)
    rp.walk(a + 22, a + 70, (-0.1, 8.6), ts=10); rp.expr(a + 30, "sad")
    lamp_tap(rp, a + 78, "R")
    # ---- 072: Steve follows a few steps, lifts his compass, opens the lid (two brothers), holds it out to Rocky
    sp.walk(r071[0] + 30, r071[1] - 4, (0.7, 10.2), ts=10)
    a, b = r072
    rp.look(a + 10, sp, 0.8); rp.expr(a + 12, "sad")
    sp.look(a + 2, None); sp.expr(a + 4, "sad")
    px = st.px; cloc = (0, -2.02 * px - 0.012, 17.6 * px)
    hand_f = a + 10
    p_chest = rest_world(sp, hand_f, cloc)
    yw = R(sp.Y(hand_f)); rot = Matrix.Rotation(yw, 3, "Z")
    p_up = rest_world(sp, a + 30, (0.08, -0.42, 0.98)); p_out = rest_world(sp, a + 66, (-0.04, -0.5, 1.0))
    comp = S35.compass_prop("steve_compass_hand", d=0.12, open_lid=0.0, cord=False); co = comp["root"]; co.rotation_mode = "XYZ"
    def cpose(f):
        if f <= hand_f + 2: return p_chest, (R(90), 0, yw)
        if f <= a + 30:
            u = smoother((f - hand_f - 2) / (a + 30 - hand_f - 2)); return p_chest.lerp(p_up, u), (R(90 - 55 * u), 0, yw)
        if f <= a + 54: return p_up, (R(35), 0, yw)
        if f <= a + 66:
            u = smoother((f - a - 54) / 12.0); return p_up.lerp(p_out, u), (R(35 + 45 * u), 0, yw + R(-25 * u))
        return p_out, (R(80), 0, yw + R(-25))
    for f in range(1, B.n + 1):
        l_, r_ = cpose(f); co.location = l_; co.rotation_euler = r_
        co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_euler", frame=f)
    lid = comp["lid"]; keyval(lid, "rotation_euler", [(1, 0.0), (a + 32, 0.0), (a + 42, -1.95)], "BEZIER", index=0)
    nd = comp["needle"]; keyval(nd, "rotation_euler", [(1, 0.0), (a + 34, 0.0), (a + 48, R(-200)), (a + 60, R(-160))], "BEZIER", index=2)
    hide_all(B, [co, comp["needle"], comp["lid"], comp["face"]], hand_f + 2)
    for o in (kit["compass"]["root"], kit["compass"]["needle"], kit["compass"]["lid"], kit["compass"]["face"], kit["compass"]["cordw"]):
        B.visible([o], 1, hand_f + 2)
    sp.grab([(hand_f - 9, 0), (hand_f, 1), (B.n, 1)], "R", lambda f: V(cpose(f)[0]) + V((0, 0, -0.02)), tip=False)
    sp.look(a + 26, lambda f: V(cpose(f)[0]))
    sp.blink(a + 44); sp.expr(a + 46, "worried")
    sp.look(a + 60, rp, 0.85)
    sp.accent({"head.pitch": [(a + 60, 0), (a + 66, 6), (a + 80, 4)], "chest.pitch": [(a + 60, 0), (a + 66, 4), (a + 84, 2)]})
    # ---- 073: Rocky turns back, sighs, taps the lamp ON, walks back next to Steve
    a, b = r073
    rp.turn(a + 2, a + 14, 200); rp.look(a + 2, sp); rp.expr(a + 8, "sad")
    rp.exhale(a + 12, 1.2); rp.expr(a + 30, "focus")
    lamp_tap(rp, a + 34, "R")
    rp.walk(a + 44, b - 2, (-0.35, 9.6), ts=9)
    sp.look(a + 8, rp); sp.expr(a + 36, "smile")
    sp.accent({"head.pitch": [(a + 38, 0), (a + 42, 7), (a + 47, 0)]})          # thankful nod
    lamp_keys(lamp, [(1, 1.0), (r071[0] + 78, 1.0), (r071[0] + 79, 0.0), (r073[0] + 34, 0.0), (r073[0] + 35, 0.35),
                     (r073[0] + 37, 0.0), (r073[0] + 39, 1.15), (r073[0] + 46, 1.0)])
    # ---- weather / light
    B.weather("069", fog=0.03, fog_to=0.016); B.weather("070", fog=0.016); B.weather("071", fog=0.016)
    B.weather("072", fog=0.015); B.weather("073", fog=0.015)
    shot_light(B, ["069"], (3.6, 17.4, 2.4), 70, (150, 175, 230), 1.0, name="k069")
    shot_light(B, ["070"], (4.0, 12.0, 2.6), 70, (150, 175, 230), 1.0, name="k070")
    shot_light(B, ["071"], (1.4, 6.2, 2.4), 70, (150, 175, 230), 1.0, name="k071")
    shot_light(B, ["072"], (0.1, 8.6, 1.9), 25, (150, 175, 230), 0.6, name="k072")
    shot_light(B, ["073"], (3.0, 7.6, 2.6), 70, (150, 175, 230), 1.0, name="k073")
    B.grade("night", tint=(0.78, 0.95, 1.0), sat=0.6)
    # ---- camera
    B.bake()
    # 069 (QC): 1 s establishing wide, then a long-lens tracking shot on the two of them walking up
    B.cam.dolly("069", (3.4, 19.6, 0.75), (3.35, 19.45, 0.78), (2.0, 13.2, 0.7), (1.8, 13.1, 0.8), 24, 25, t0=0.0, t1=0.55)
    B.cam._set("069", lambda f, u: (V((2.9, 19.0, 1.05)), mid_of(sp, rp, f) + V((0, 0, 1.0)), 45, 0.0), t0=0.6)
    B.cam.handheld("069", 0.005, 0.25, seed=7)
    B._extra_cuts = (B.f("069", 0.6) - 1,)
    B.cam.dolly("070", (4.7, 12.3, 1.35), (4.4, 12.9, 1.3), (1.2, 14.2, 1.15), (1.1, 14.4, 1.05), 28, 30)
    B.cam.handheld("070", 0.006, 0.3, seed=8)
    B.cam.dolly("071", (0.9, 6.3, 1.55), (0.7, 5.6, 1.5), (0.0, 12.0, 1.45), (-0.1, 8.8, 1.45), 28, 30)
    B.cam.dolly("072", (1.25, 8.2, 1.36), (1.6, 7.9, 1.5), (0.68, 10.0, 1.2), (0.85, 9.95, 1.4), 34, 30)
    B.cam.handheld("072", 0.003, 0.2, seed=9)
    B.cam.dolly("073", (3.3, 7.9, 1.5), (3.1, 8.5, 1.5), (0.0, 8.9, 1.35), (0.2, 9.8, 1.35), 28, 28)


@block("074", name="A4_mine_moon")
def A4_mine_moon(B):
    """WIDE the old mine mouth in moonlight; the moon breaks through and shows fresh tracks going in"""
    I = B.set("mine_entrance"); B.exposure = 1.3
    a, b = B.range("074")
    st, sp = B.cast("steve", (0.9, -12.0), 180)
    ro, rp = B.cast("rocky", (-0.5, -12.6), 180)
    kit = steve_kit(B, st, sp); lamp = helmet_lamp(ro); lamp_keys(lamp, [(1, 1.0)])
    torch_pose(sp, [(1, 1), (B.n, 1)]); lantern_pose(sp, [(1, 0.7), (B.n, 0.7)])
    sp.walk(a + 4, a + 64, (0.8, -7.4), ts=11); rp.walk(a + 8, a + 68, (-0.55, -8.0), ts=11)
    sp.look(a + 10, (0.5, 16, 2.5)); rp.look(a + 14, (0.5, 16, 2.5))
    sp.expr(a, "worried"); rp.expr(a, "scared"); rp.look(a + 70, sp); sp.look(a + 74, rp)
    # fresh tracks going into the mine (decals)
    Q = S35.Quads()
    for k, y in enumerate(range(-6, 18, 1)):
        Q.floor(0.5 + 0.25 * math.sin(y * 0.7), y + 0.5, 0.02, 0.9, 0.9, S35.BLK("footprints"), R(90))
    Q.build("fresh_tracks")
    # the moon breaks through
    mo = I["lights"]["moon"]
    try: light_key(mo, [(1, 0.5), (a + 26, 0.5), (a + 56, 2.4)])
    except Exception: pass
    md = S35.moon_disc((0.05, 1.0, 0.34), 420, 22)
    B.weather("074", fog=0.008)
    B.wx.ensure_fog((0, 0, 7), (110, 80, 14), (140, 150, 180))
    shot_light(B, ["074"], (2.5, -9.0, 2.6), 80, (150, 175, 230), 1.0, name="k074")
    shot_light(B, ["074"], (0.7, -4.9, 2.4), 30, (150, 175, 230), 1.0, name="k074f")      # QC: front fill for the faces
    B.grade("night", tint=(0.74, 0.92, 1.1))
    B.bake()
    # 074 (QC): 1.35 s establishing crane on the mine mouth, then a front tracking medium, then the two faces
    B.cam.crane("074", (3.4, -15.2, 0.8), (2.9, -15.8, 1.7), (0.6, -6.0, 1.4), (0.5, 6.0, 2.2), 22, 22, t0=0.0, t1=1.35)
    B.cam._set("074", lambda f, u: (mid_of(sp, rp, f) + V((0.5, 3.1, 1.6)), mid_of(sp, rp, f) + V((0, 0, 1.4)), 28, 0.0), t0=1.4, t1=2.6)
    B.cam.static("074", (0.15, -5.4, 1.55), (0.1, -7.7, 1.42), 32, t0=2.65)
    B.cam.handheld("074", 0.004, 0.2, seed=10)
    B._extra_cuts = (B.f("074", 1.4) - 1, B.f("074", 2.65) - 1)


@block("075-076", name="A4_ridge")
def A4_ridge(B):
    """a tall dark shape on the ridge, arms out (Rocky grabs Steve) ... just a dead tree; two white eyes blink beside it"""
    I = B.set("fog_forest"); B.exposure = 1.3
    _fog(B, (0, 38, 8), (80, 60, 18))
    r075, r076 = B.range("075"), B.range("076")
    for k in ("amber_lure",): emis_key(I["props"][k]["mat"], [(1, 0.0)]); light_key(I["props"][k]["light"], [(1, 0.0)])
    emis_key(I["props"]["eyes"]["mat"], [(1, 0.0)]); I["props"]["net_shovel"].hide_render = True
    I["props"]["moon_disc"].hide_render = True
    st, sp = B.cast("steve", (1.0, 28.2), 180)
    ro, rp = B.cast("rocky", (-0.55, 27.8), 180)
    kit = steve_kit(B, st, sp); lamp = helmet_lamp(ro); lamp_keys(lamp, [(1, 1.0)])
    torch_pose(sp, [(1, 1), (B.n, 1)]); lantern_pose(sp, [(1, 0.7), (B.n, 0.7)])
    a, b = r075
    sp.walk(a, a + 22, (1.0, 29.9), ts=10); rp.walk(a, a + 24, (-0.45, 29.5), ts=10)
    tree = V((2.5, 50.5, 11.0))
    sp.look(a + 4, tree); rp.look(a + 4, tree)
    sp.expr(a + 20, "scared"); rp.expr(a + 18, "eek"); rp.take(a + 20, 0.8)
    # Rocky grabs Steve's shoulder (left hand) and holds on
    def st_shoulder(f):
        return rest_world(sp, f, (8.6 * st.px, 0.0, 21.0 * st.px))
    rp.grab([(a + 26, 0), (a + 34, 1), (r076[0] + 44, 1), (r076[0] + 54, 0)], "L", st_shoulder, tip=False)
    sp.take(a + 34, 0.4)
    a2, b2 = r076
    eyes_on = a2 + 18
    sp.expr(a2 + 6, "phew"); rp.expr(a2 + 6, "relief"); rp.exhale(a2 + 4, 0.8)
    sp.expr(eyes_on + 4, "shock"); rp.expr(eyes_on + 3, "eek")
    sp.look(eyes_on + 30, rp); rp.look(eyes_on + 28, sp)
    sp.take(eyes_on + 30, 0.6); rp.take(eyes_on + 28, 0.7)
    ey = eyes("ridge_eyes_glow", (4.3, 50.0, 8.85), 180, 1.6, 60)
    emis_key(ey["mat"], [(1, 0.0), (eyes_on, 0.0), (eyes_on + 1, 60.0), (eyes_on + 12, 60.0), (eyes_on + 13, 0.0),
                         (eyes_on + 16, 60.0), (eyes_on + 26, 60.0), (eyes_on + 27, 0.0)], "CONSTANT")
    B.weather("075", fog=0.009); B.weather("076", fog=0.009)
    shot_light(B, ["075", "076"], (0.3, 25.6, 2.4), 45, (150, 175, 230), 0.8, name="k075")
    shot_light(B, ["075"], (0.5, 32.2, 2.4), 35, (150, 175, 230), 0.8, name="k075f")      # QC: front fill (reaction)
    B.grade("night", tint=(0.74, 0.92, 1.1))
    B.bake()
    # 075 (QC): the shape on the ridge over their shoulders (1.55 s), then their scared faces from the front
    B.cam.crane("075", (-1.0, 23.4, 1.5), (-0.85, 24.2, 1.7), (1.6, 40.0, 4.2), (2.3, 48.0, 7.4), 24, 26, t0=0.0, t1=1.55)
    B.cam.move("075", (0.3, 32.5, 1.6), (0.3, 32.3, 1.6), (0.25, 29.7, 1.55), (0.25, 29.7, 1.55), 28, 30, t0=1.6)
    B.cam.handheld("075", 0.004, 0.25, seed=11)
    B._extra_cuts = (B.f("075", 1.6) - 1,)
    B.cam.dolly("076", (0.3, 26.2, 1.15), (0.3, 26.5, 1.15), (3.0, 50.0, 8.2), (3.0, 50.0, 8.4), 30, 33)
    B.cam.handheld("076", 0.004, 0.2, seed=12)
