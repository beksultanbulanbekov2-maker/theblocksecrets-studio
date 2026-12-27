"""SH23 "He Thought He Caught a GIANT Fish..." - wordless comedy Short (vertical 1080x1920, 24 fps), MS34 style (1 block = 1 unit).
Geography (shared by every shot): blocky pond along X (x -7..7, y -2..2), grassy block mound in the middle (x -4..4, y -3..3,
top platform z=3 for |x|<2, cobble boulder on top). Pip fishes from the west bank (x=-8, faces +x), Rocky from the east bank
(x=+8, faces -x). ONE line runs from Pip's rod tip over the boulder on the mound top (hooks tangled there) to Rocky's rod tip."""
from sets import *
import eng

MAJ, MIN = [0, 4, 7], [0, 3, 7]
K = 0.46                              # old-scale -> block-scale factor for character-relative offsets
PIPX, ROCKX = -8.0, 8.0
PS, RS = PIPX + 0.6, ROCKX - 0.35     # struggle positions (after sliding toward the water)
TOP = 3.0                             # mound platform height
KNOT = (0.0, 0.4, 4.17)               # tangled hooks on the boulder top (boulder top 4.1; keeps the line above the mound edge)

def mound_h(i, j):
    """column (block x in [i,i+1], y in [j,j+1]) height"""
    dx = abs(i + 0.5); h = 3 if dx < 2 else (2 if dx < 3 else 1)
    if j == 2: h -= 1
    if j == -3 and dx >= 2.5: h -= 1
    return max(0, h)

def flowers23(x, y, rnd, used):
    """like eng.flowers but never two flowers in the same block cell (coincident boxes rendered black)"""
    for _ in range(rnd.randint(3, 7)):
        fx, fy = round(x + rnd.uniform(-2, 2)) + 0.5, round(y + rnd.uniform(-2, 2)) + 0.5
        c = rnd.choice([(230, 40, 40), (245, 215, 50), (240, 240, 240), (120, 90, 220), (255, 130, 180)])
        if (fx, fy) in used or (-7 < fx < 7 and -2 < fy < 2) or (-4 < fx < 4 and -3.5 < fy < 3.5) or (-10.5 < fx < -3.5 and -4.2 < fy < -2.7) or (4.9 < fy < 6.1) or (-7.1 < fy < -5.9 and abs(fx) > 9.9): continue
        used.add((fx, fy))
        sbox((0.12, 0.12, 0.5), (fx, fy, 0.25), BLK("stem", "leaves")); sbox((0.3, 0.3, 0.3), (fx, fy, 0.6), wool(c))

def _iron(): return BLK("ironpost", "iron", None, (0.55, 0.56, 0.6), rough=0.5, metal=0.6)
def rc(X, dx, dy, dz, Y=0.0): return (X + dx * K, Y + dy * K, dz * K)

def world(sky="day", lily=True, key_z=20):
    mc_light((0, 0, 1), key_dir=(55, 0, key_z), key=3.2, rim=False, sky=1.1)   # key_z -20 front-lights a character facing -x (Rocky)
    G = BLK("grassb", "grass_side", "grass_top"); DIRT = BLK("dirt", "dirt"); SAND = BLK("sand23", "sand")
    for (sx, sy, cx, cy) in ((60, 140, -37, 0), (60, 140, 37, 0), (14, 60, 0, -32), (14, 60, 0, 32)):
        sbox((sx, sy, 1.0), (cx, cy, -0.5), G)
    sbox((14, 4, 0.2), (0, 0, -1.1), SAND)
    box((14, 4, 0.88), (0, 0, -0.56), BLK("water", "water", rough=0.05, emit=0.25, alpha=0.9), bevel=False, name="water")
    for i in range(-4, 4):
        for j in range(-3, 3):
            h = mound_h(i, j)
            if h <= 0: continue
            sbox((1, 1, 1), (i + 0.5, j + 0.5, h - 0.5), G)
            sbox((1, 1, h), (i + 0.5, j + 0.5, (h - 1) / 2 - 0.5), DIRT)
    CB = BLK("cobble23", "cobble"); ST = BLK("stone23", "stone")
    sbox((0.9, 0.9, 1.1), (0, 0.4, TOP + 0.55), CB); sbox((0.4, 0.4, 0.3), (0.65, 0.9, TOP + 0.15), ST); sbox((0.3, 0.3, 0.25), (-0.6, 1.1, TOP + 0.125), ST)
    rnd = random.Random(23)
    for p in ((-13, 7), (-6, 8), (1, 10), (7, 8), (14, 7), (-15, -9), (15, -10), (-18, 2), (19, -2), (5, -14), (-7, -15), (11, 14), (-11, 14)):
        tree(p, abs(p[0] * 3 + p[1]) % 40, 1.0)
    used = set()
    for p in ((-13, -6), (-9, 4.6), (5.5, -4.5), (12, -5), (-10, 3.5), (-5, 3.6), (5, 3.6), (10, 3.5), (-2.5, 3.6), (2.5, -4.6)):
        flowers23(p[0], p[1], random.Random(int(p[0] * 13 + p[1] * 7)), used)
    LEAF = BLK("leafb", "leaves")          # flower hedges: leaf-block rows with small wool flowers
    for (x0, x1, y) in ((-13, -3, 5), (3, 13, 5), (-16, -10, -7), (10, 16, -7)):
        for x in range(x0, x1):
            sbox((1, 1, 1), (x + 0.5, y + 0.5, 0.5), LEAF)
            if (x * 7 + y) % 3 != 1:
                c = ((230, 50, 50), (250, 215, 60), (240, 240, 240), (200, 110, 230))[(x * 5 + y) % 4]
                sbox((0.32, 0.32, 0.32), (x + 0.5 + ((x * 3) % 5 - 2) * 0.08, y + 0.5 - 0.3, 1.0), wool(c))
    reed = BLK("reed", "leaves", None, (0.75, 1.0, 0.6))
    for i in range(30):
        x = rnd.uniform(-6.8, 6.8)
        if abs(x) < 4.4: continue
        y = rnd.choice([-1, 1]) * rnd.uniform(1.75, 1.95); h = rnd.uniform(0.35, 0.7)
        sbox((0.05, 0.05, h), (x, y, -0.12 + h / 2), reed)
    if lily:
        lp = BLK("lily", "leaves", None, (0.55, 0.95, 0.45))
        for (x, y) in ((-6.0, -1.1), (-5.3, 1.2), (5.6, -1.0), (6.1, 1.0), (-6.3, 0.7)):
            sbox((0.5, 0.5, 0.03), (x, y, -0.105), lp)
    for (x, y, col) in ((PIPX - 0.8, -1.0, (60, 120, 200)), (ROCKX + 0.9, 1.1, (200, 70, 50))):
        sbox((0.5, 0.32, 0.28), (x, y, 0.14), wool(col)); sbox((0.52, 0.34, 0.06), (x, y, 0.29), _iron())

# grips solved offline (tmp/solve.py): arm (x, z), elbow x; left arm = mirrored
GR = {"relax": ((-33, -37, -41), (-39, -68, -13)), "yank": ((-58, -28, -25), (-36, -55, -57)),
      "strain": ((-26, -43, -59), (-25, -70, -35)), "heave": ((-45, -48, -93), (-23, -67, -88))}
def grip(c, f, g, **kw):
    r, l = GR[g]
    pose(c, f, armR=(r[0], 0, r[1]), elbowR=(r[2], 0, 0), armL=(l[0], 0, -l[1]), elbowL=(l[2], 0, 0), **kw)

def headfix(c):
    c.fx["head"].keyframe_insert("rotation_euler", frame=1)

def life(c, f0, f1, period=12, amp=1.0, seed=0):
    """constant secondary motion on the additive fx layers: head tilt/nod/turn with overshoot+settle, side weight shift"""
    rnd = random.Random(seed * 31 + len(c.kind)); f = f0; k = 0; ch = c.fx["chest"]
    while f <= f1 + period:
        sg = 1 if k % 2 else -1
        v = (rnd.uniform(-7, 7) * amp, rnd.uniform(5, 10) * amp * sg, rnd.uniform(-12, 12) * amp)
        fxkey(c, "head", f, tuple(x * 1.25 for x in v)); fxkey(c, "head", f + 3, v)
        ch.rotation_euler.y = R(3.5 * amp * -sg); ch.keyframe_insert("rotation_euler", frame=f + 2, index=1)
        f += period + rnd.randint(-2, 2); k += 1

def bob(c, f0, f1, every=6, deg=7):
    """head nods on the beat (whistling)"""
    f = f0; k = 0
    while f <= f1:
        fxkey(c, "head", f, (deg if k % 2 else -deg * 0.4, 0, 3 if k % 2 else -3)); f += every; k += 1

class Rod:
    """fishing rod that always passes through both hands (constraints), bendable toward the line"""
    def __init__(self, ch, length=1.3):
        self.ch = ch; L = length / 3.0
        mk = {s: emp("handmk", (0, 0, -0.7), parent=ch.elbow[s]) for s in (1, -1)}
        self.root = emp("rod")
        c1 = self.root.constraints.new("COPY_LOCATION"); c1.target = mk[-1]
        c2 = self.root.constraints.new("TRACK_TO"); c2.target = mk[1]; c2.track_axis = "TRACK_Y"; c2.up_axis = "UP_Z"
        grip_m = M("rodgrip", (70, 45, 30), 0.2, 12, 0.7); wood = M("rodwood", (196, 140, 70), 0.12, 10, 0.5); red = M("rodred", (210, 40, 35))
        box((0.05, L + 0.17, 0.05), (0, (L - 0.17) / 2, 0), grip_m, parent=self.root, bevel=False)
        reel = emp("reel", (0, 0.07, -0.06), parent=self.root)
        box((0.1, 0.08, 0.08), (0, 0, 0), _iron(), parent=reel, bevel=False); box((0.025, 0.025, 0.06), (0.06, 0, 0.0), red, parent=reel, bevel=False)
        self.reel = reel
        self.s1 = emp("rodseg1", (0, L, 0), parent=self.root); box((0.034, L, 0.034), (0, L / 2, 0), wood, parent=self.s1, bevel=False)
        box((0.045, 0.025, 0.045), (0, L * 0.5, 0), red, parent=self.s1, bevel=False)
        self.s2 = emp("rodseg2", (0, L, 0), parent=self.s1); box((0.024, L, 0.024), (0, L / 2, 0), wood, parent=self.s2, bevel=False)
        self.tip = emp("rodtip", (0, L, 0), parent=self.s2)
        self.bend(1, 6)
    def bend(self, f, deg):
        self.s1.rotation_euler = (R(-deg * 0.4), 0, 0); self.s1.keyframe_insert("rotation_euler", frame=f)
        self.s2.rotation_euler = (R(-deg * 0.6), 0, 0); self.s2.keyframe_insert("rotation_euler", frame=f)
    def spin(self, f0, f1, turns):
        self.reel.rotation_euler = (0, 0, 0); kf(self.reel, "rotation_euler", f0)
        self.reel.rotation_euler = (R(360 * turns), 0, 0); kf(self.reel, "rotation_euler", f1)

def LINE_MAT(): return E("fishline", (255, 248, 222), 2.2)

class Line:
    """fishing line through anchor objects; parabolic sag per span (keyed); segments follow via Stretch To"""
    def __init__(self, anchors, subs=8, w=0.018):
        self.spans = []; mat = LINE_MAT(); pts = [anchors[0]]
        for a, b in zip(anchors, anchors[1:]):
            mids = []
            for i in range(1, subs):
                t = i / subs; e = emp("lp")
                ca = e.constraints.new("COPY_LOCATION"); ca.target = a; ca.use_offset = True
                cb = e.constraints.new("COPY_LOCATION"); cb.target = b; cb.influence = t
                e["t"] = t; mids.append(e)
            self.spans.append(mids); pts += mids + [b]
        for p, q in zip(pts, pts[1:]):
            me = bpy.data.meshes.new("ls"); h = w / 2
            vs = [(-h, 0, -h), (h, 0, -h), (h, 1, -h), (-h, 1, -h), (-h, 0, h), (h, 0, h), (h, 1, h), (-h, 1, h)]
            me.from_pydata(vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(mat)
            o = bpy.data.objects.new("lineseg", me); S().collection.objects.link(o)
            c = o.constraints.new("COPY_LOCATION"); c.target = p
            s = o.constraints.new("STRETCH_TO"); s.target = q; s.rest_length = 1.0; s.volume = "NO_VOLUME"; s.keep_axis = "PLANE_Z"
        for k in range(len(self.spans)): self.sag(k, 1, 0.0)
    def sag(self, span, f, amount):
        for e in self.spans[span]:
            e.location = (0, 0, -4 * amount * e["t"]); e.keyframe_insert("location", frame=f)

def knot_obj(loc=KNOT):
    """tangled hooks + two bobbers"""
    e = emp("knot", loc); lm = LINE_MAT(); rnd = random.Random(5)
    for i in range(9):
        box((0.2, 0.018, 0.018), (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), rnd.uniform(-0.03, 0.04)), lm, rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)), parent=e, bevel=False)
    for (x, col) in ((-0.11, (230, 40, 40)), (0.12, (240, 240, 240))):
        b = emp("bob", (x, -0.03, 0.03), parent=e)
        box((0.09, 0.09, 0.055), (0, 0, 0.028), M(f"bob{col}", col), parent=b, bevel=False); box((0.09, 0.09, 0.055), (0, 0, -0.028), M("bobw", (245, 245, 245)), parent=b, bevel=False)
    for (x, r) in ((-0.03, 30), (0.04, -40)):
        box((0.016, 0.016, 0.12), (x, 0.01, -0.01), _iron(), rot=(0, r, 0), parent=e, bevel=False)
    return e

def sprite(name, file, size, loc, parent=None, cam=None):
    o = plane(size, size, loc, IMG(name, file, file, 1.6, alpha=True), parent=parent, rot=(0, 0, 0), name="spr")
    if cam:
        c = o.constraints.new("TRACK_TO"); c.target = cam; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    return o

def dizzy_stars(ch, cam, f0, f1, n=4, r=0.3, z=1.35, size=0.16, speed=3.2):
    """flat stars circling above the head, always facing the camera (never edge-on), slow orbit (r/size in world units)"""
    ring_ = emp("starring", (0, 0, z), parent=ch.fx["head"]); s = 1 / ch.root.scale[0]
    for i in range(n):
        a = i / n * 2 * math.pi
        sprite("star23", "sh23_star.png", size * s, (r * s * math.cos(a), r * s * math.sin(a), 0), ring_, cam)
    ring_.scale = (0.001,) * 3; kf(ring_, "scale", max(1, f0 - 1)); ring_.scale = (1, 1, 1); kf(ring_, "scale", f0 + 3)
    if f1: kf(ring_, "scale", f1 - 4); ring_.scale = (0.001,) * 3; kf(ring_, "scale", f1)
    ring_.rotation_euler = (0, 0, 0); kf(ring_, "rotation_euler", 1)
    ring_.rotation_euler = (0, 0, speed * 300 / FPS); kf(ring_, "rotation_euler", 301); linear(ring_)
    return ring_

def sweat(ch, f, n=5, seed=0):
    hp = ch.headpos(f)
    burst(f, (hp.x, hp.y, hp.z + 0.1), n, [M("sweat", (150, 215, 255), 0.05, 4, 0.1, emit=0.6)], speed=1.3, size=(0.035, 0.06), life=14, grav=6, seed=seed, up=0.9)

def dirt_kick(f, loc, seed=0, n=6):
    burst(f, loc, n, [BLK("dirt", "dirt"), M("grass", (90, 160, 70))], speed=1.1, size=(0.04, 0.08), life=12, grav=7, seed=seed, up=0.8)

def notes(ch, cam, f0, f1, every=10, seed=0):
    rnd = random.Random(seed); f = f0
    while f < f1 - 6:
        hp = ch.headpos(f)
        o = sprite("note23", "sh23_note.png", 0.16, (hp.x + 0.15, hp.y - 0.22, hp.z - 0.05), None, cam)
        o.scale = (0.001,) * 3; kf(o, "scale", max(1, f - 1)); o.scale = (1, 1, 1); kf(o, "scale", f + 2); kf(o, "location", f)
        o.location = (hp.x + rnd.uniform(0.25, 0.5), hp.y - 0.3, hp.z + rnd.uniform(0.35, 0.55)); kf(o, "location", f + 18); kf(o, "scale", f + 14)
        o.scale = (0.001,) * 3; kf(o, "scale", f + 20)
        f += every

def pip_setup(loc=(PIPX, 0, 0), rotz=90):
    c = cast("pip", loc, rotz); headfix(c); life(c, 1, eng.SHOT_N, 11, 0.8, 1); r = Rod(c, 1.3); return c, r
def rocky_setup(loc=(ROCKX, 0, 0), rotz=-90):
    c = cast("rocky", loc, rotz); headfix(c); life(c, 1, eng.SHOT_N, 13, 0.8, 2); r = Rod(c, 1.6); return c, r

def stance_fish(c, f, z=0.0):
    pose(c, f, legL=(-6, 0, 0), legR=(8, 0, 0), kneeL=(10, 0, 0), kneeR=(6, 0, 0), chest=(0, 0, 0), z=z)
def stance_brace(c, f, lean=24, z=-0.22, slide=0):
    pose(c, f, legL=(-38 - slide, 0, 0), legR=(-22 + slide, 0, 0), kneeL=(30, 0, 0), kneeR=(42, 0, 0), chest=(lean, 0, 0), hip=(0, 0, 0), head=(-lean * 0.5, 0, 0), z=z)
def stance_yanked(c, f):
    pose(c, f, legL=(-30, 0, 0), legR=(22, 0, 0), kneeL=(20, 0, 0), kneeR=(8, 0, 0), chest=(-30, 0, 0), head=(18, 0, 0), z=-0.1)
def sit(c, f):
    pose(c, f, legL=(-88, 0, 4), legR=(-84, 0, -4), kneeL=(8, 0, 0), kneeR=(14, 0, 0), chest=(4, 0, 0), z=-1.32)

def tug(c, rod, f0, f1, period=16, phase=0, base_lean=22, amp=10, bend=(45, 65), grunt=None):
    f = f0; k = 0
    while f <= f1:
        back = (k % 2 == 0) ^ bool(phase)
        stance_brace(c, f, lean=base_lean + (amp if back else -amp), z=-0.2 if back else -0.12)
        grip(c, f, "strain" if back else "yank")
        rod.bend(f, bend[1] if back else bend[0])
        expr(c, f, "focus" if back else "worried", 3)
        if grunt and back: sfx(grunt[k // 2 % len(grunt)], (f - 1) / FPS, 0.7)
        f += period // 2; k += 1

def two_line(pr, rr, w=0.018, subs=8):
    kn = knot_obj(); return Line([pr.tip, kn, rr.tip], subs, w), kn

# ================================================================== SHOTS
# s01 HOOK: Pip fishing calmly -> rod bends hard, he is yanked forward (text SOMETHING HUGE!)
def s01(n):
    world(); p, pr = pip_setup(); rk, rr = rocky_setup()
    ln, kn = two_line(pr, rr, 0.016)
    for c in (p, rk): stance_fish(c, 1); grip(c, 1, "relax")
    expr(p, 1, "happy"); blink(p, [6]); pose(p, 5, z=0.035, chest=(-4, 0, 4)); pose(p, 10, z=0.0, chest=(0, 0, 0))
    ln.sag(0, 1, 0.3); ln.sag(1, 1, 0.3)
    pr.bend(1, 8); pr.bend(10, 4); pr.bend(12, 14)
    stance_fish(p, 12); grip(p, 12, "relax")
    place(p, 12, (PIPX, 0, 0)); place(p, 20, (PIPX + 0.32, 0, 0)); place(p, 30, (PIPX + 0.42, 0, 0))
    stance_yanked(p, 16); grip(p, 15, "yank"); pr.bend(15, 70); pr.bend(19, 58); pr.bend(23, 66)
    ln.sag(0, 12, 0.3); ln.sag(0, 15, 0.0)
    expr(p, 14, "shock", 2); pose(p, 13, head=(-8, 0, 0)); pose(p, 17, head=(14, 0, 0))
    stance_brace(p, 34, lean=12, z=-0.15); grip(p, 34, "strain"); expr(p, 34, "worried", 6)
    stance_brace(p, 46, lean=22, z=-0.2); expr(p, 46, "focus", 5); pr.bend(46, 62)
    stance_brace(p, 56, lean=16, z=-0.18); pr.bend(56, 68); place(p, 56, (PIPX + 0.48, 0, 0)); place(p, 60, (PIPX + 0.5, 0, 0))
    pr.spin(13, 30, 6)
    X = PIPX; cam = Cam(32); cam.at(1, rc(X, 4.3, -3.7, 2.7), rc(X, 0.5, 0.1, 2.05)); cam.at(12, rc(X, 4.2, -3.65, 2.7), rc(X, 0.5, 0.1, 2.05))
    cam.at(15, rc(X, 4.3, -3.5, 2.6), rc(X, 1.0, 0.1, 1.95), 34); cam.at(60, rc(X, 4.5, -3.6, 2.55), rc(X, 1.1, 0.1, 1.9), 34); cam.shake(14, 24, 0.06)
    dirt_kick(18, (PIPX + 0.32, 0, 0.05), 1)
    sfx("water_amb", 0.0, 0.5); sfx("birds_amb", 0.0, 0.45)
    sfx("reel_tick", 0.15, 0.5); sfx("reel_zip", 0.5, 0.9); sfx("rod_creak", 0.55, 0.8); sfx("whoosh", 0.48, 0.5); sfx("gasp_pip", 0.58, 0.8)
    sfx("slide_grass", 0.62, 0.6); sfx("grunt_pip1", 1.85, 0.7); sfx("line_strain", 1.3, 0.6)
    TL.setdefault("overlays", []).append(dict(img="hook.png", t0=0.55, t1=2.5))

# s02 low angle: Pip leans back, heels dig in and SLIDE toward the water edge
def s02(n):
    world(); p, pr = pip_setup((PIPX + 0.5, 0, 0)); rk, rr = rocky_setup(); ln, kn = two_line(pr, rr)
    stance_fish(rk, 1); grip(rk, 1, "strain")
    stance_brace(p, 1, lean=18); grip(p, 1, "strain"); expr(p, 1, "focus"); pr.bend(1, 64)
    for k, f in enumerate(range(1, n + 1, 8)):
        stance_brace(p, f, lean=26 if k % 2 == 0 else 18, z=-0.24 if k % 2 == 0 else -0.16, slide=6 if k % 2 else -4)
        grip(p, f, "strain" if k % 2 == 0 else "yank"); pr.bend(f, 68 if k % 2 else 58)
        if k % 2 == 1: dirt_kick(f, (PIPX + 0.5 + 0.02 * k + 0.32, 0.1, 0.04), 10 + k)
    place(p, 1, (PIPX + 0.5, 0, 0)); place(p, n, (PS, 0, 0))
    expr(p, 20, "focus", 4); expr(p, 34, "worried", 4)
    X = PIPX; cam = Cam(26); cam.d.dof.aperture_fstop = 5.6
    cam.at(1, rc(X, 4.0, -3.4, 0.6), rc(X, 1.3, 0.0, 1.75)); cam.at(n, rc(X, 4.1, -3.2, 0.55), rc(X, 1.6, 0.0, 1.75))
    sfx("slide_grass", 0.05, 0.9); sfx("grunt_pip2", 0.3, 0.8); sfx("line_strain", 0.0, 0.7); sfx("slide_grass", 1.0, 0.8); sfx("grunt_pip1", 1.35, 0.8)

# s03 CU: sweat, gritted teeth, heave
def s03(n):
    world(); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup(); ln, kn = two_line(pr, rr)
    stance_fish(rk, 1); grip(rk, 1, "strain")
    stance_brace(p, 1, lean=18); grip(p, 1, "strain"); expr(p, 1, "focus"); pr.bend(1, 60)
    stance_brace(p, 12, lean=30, z=-0.26); grip(p, 12, "heave"); pr.bend(12, 72); expr(p, 10, "focus", 3)
    stance_brace(p, 26, lean=10, z=-0.12); grip(p, 26, "yank"); pr.bend(26, 60); expr(p, 25, "shock", 2)
    stance_brace(p, 36, lean=22, z=-0.2); grip(p, 36, "strain"); expr(p, 34, "focus", 3)
    for f in (4, 14, 28): sweat(p, f, 4, f)
    X = PS; cam = Cam(30); cam.at(1, rc(X, 3.7, -2.4, 2.9), rc(X, 0.4, 0.0, 2.55)); cam.at(n, rc(X, 3.5, -2.3, 2.85), rc(X, 0.4, 0.0, 2.55))
    cam.shake(1, n, 0.025, 2, 3)
    sfx("grunt_pip3", 0.35, 0.9); sfx("line_strain", 0.1, 0.8); sfx("sweat_drop", 0.2, 0.5); sfx("rod_creak", 0.5, 0.7); sfx("gasp_pip", 1.05, 0.5)

def struggle_both(p, pr, rk, rr, n, phase=0):
    tug(p, pr, 1, n + 8, 16, phase, 20, 8)
    tug(rk, rr, 1, n + 8, 16, 1 - phase, 20, 8)

# s04 + s04b: crane up from behind Pip over the mound -> reveal Rocky in the same struggle (hidden cut at the reveal beat)
CRANE = [((-9.7, 0.6, 1.1), (-4.5, 0.0, 1.5), 30), ((-6.6, -0.6, 4.4), (0.0, 0.0, 3.0), 28), ((1.6, -2.3, 4.5), (7.6, 0.0, 1.35), 36)]
def crane(cam, f, u):
    i = min(1, int(u)); t = ease(min(1.0, u - i))
    a, b = CRANE[i], CRANE[i + 1]
    loc = V(a[0]).lerp(V(b[0]), t); look = V(a[1]).lerp(V(b[1]), t); lens = a[2] + (b[2] - a[2]) * t
    cam.at(f, tuple(loc), tuple(look), lens)
def s04(n):
    world(); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr, 0.026)
    struggle_both(p, pr, rk, rr, n)
    cam = Cam(30); cam.d.dof.aperture_fstop = 8
    for f in range(1, n + 1, 4): crane(cam, f, f / n * 1.0)
    sfx("line_strain", 0.0, 0.7); sfx("crane_rise", 0.0, 0.6); sfx("grunt_pip2", 0.4, 0.5)
def s04b(n):
    world(); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr, 0.04)
    struggle_both(p, pr, rk, rr, n + 48)
    cam = Cam(30); cam.d.dof.aperture_fstop = 11
    for f in range(1, n + 1, 3): crane(cam, f, 1.0 + min(1.0, f / (n * 0.75)))
    sfx("reveal_boop", 0.35, 0.8); sfx("grunt_rocky1", 0.75, 0.6); sfx("grunt_pip1", 0.4, 0.4)

# s05 Rocky MCU, same strain
def s05(n):
    world(key_z=-20); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr)
    tug(p, pr, 1, n + 8, 16, 0); tug(rk, rr, 1, n + 8, 14, 0, 22, 9, grunt=["grunt_rocky1", "grunt_rocky2"])
    for f in (6, 22): sweat(rk, f, 5, f)
    X = RS; cam = Cam(28); cam.at(1, rc(X, -4.8, -4.4, 3.9), rc(X, -0.7, 0.1, 3.3)); cam.at(n, rc(X, -4.6, -4.2, 3.85), rc(X, -0.7, 0.1, 3.3)); cam.shake(1, n, 0.02, 2, 5)
    sfx("line_strain", 0.0, 0.8); sfx("rod_creak", 0.6, 0.6)

# s06 overhead drone: ONE line, two fishers, tug of war
def s06(n):
    world(); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr, 0.07)
    struggle_both(p, pr, rk, rr, n, 0)
    cam = Cam(25); cam.d.dof.aperture_fstop = 11
    cam.at(1, (-4.4, -0.7, 15.0), (-0.8, 0.0, 0.2), 24); cam.at(n, (-4.2, -0.6, 14.5), (-0.8, 0.0, 0.2), 24)
    sfx("line_strain", 0.0, 0.9); sfx("grunt_pip2", 0.2, 0.5); sfx("grunt_rocky2", 0.55, 0.5); sfx("grunt_pip1", 0.9, 0.5); sfx("grunt_rocky1", 1.25, 0.5)

# s07 Pip: anticipation (deep breath) -> FINAL YANK
def s07(n):
    world(); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr)
    stance_fish(rk, 1); grip(rk, 1, "strain")
    stance_brace(p, 1, lean=12, z=-0.14); grip(p, 1, "yank"); pr.bend(1, 62); expr(p, 1, "focus")
    stance_brace(p, 11, lean=2, z=-0.32); grip(p, 11, "yank"); pose(p, 11, head=(10, 0, 0)); expr(p, 9, "angry", 3)
    stance_brace(p, 16, lean=40, z=-0.18); grip(p, 15, "heave"); pr.bend(16, 85); expr(p, 15, "shock", 2)
    stance_brace(p, n, lean=44, z=-0.2)
    X = PS; cam = Cam(26); cam.at(1, rc(X, 3.8, -3.4, 1.3), rc(X, 0.7, 0.0, 2.1)); cam.at(14, rc(X, 3.65, -3.3, 1.3), rc(X, 0.7, 0.0, 2.15)); cam.at(17, rc(X, 4.1, -3.6, 1.4), rc(X, 0.7, 0, 2.3), 26)
    cam.shake(16, n, 0.07)
    sfx("inhale", 0.05, 0.8); sfx("grunt_big_pip", 0.6, 1.0); sfx("rod_creak", 0.62, 0.8)

# s08 Rocky: final yank -> both get launched (Rocky flies out of frame)
def s08(n):
    world(key_z=-20); p, pr = pip_setup((PS, 0, 0)); rk, rr = rocky_setup((RS, 0, 0)); ln, kn = two_line(pr, rr)
    stance_fish(p, 1); grip(p, 1, "heave")
    stance_brace(rk, 1, lean=4, z=-0.3); grip(rk, 1, "yank"); rr.bend(1, 62); expr(rk, 1, "angry")
    stance_brace(rk, 6, lean=40, z=-0.18); grip(rk, 6, "heave"); rr.bend(6, 85); expr(rk, 5, "focus", 2)
    place(rk, 9, (RS, 0, 0), -90)
    rk.root.rotation_euler.x = 0; kf(rk.root, "rotation_euler", 9, index=0)
    rk.root.rotation_euler.x = R(38); kf(rk.root, "rotation_euler", 16, index=0)
    place(rk, 14, (RS - 0.5, 0, 0.7)); place(rk, n, (RS - 2.2, 0, 2.1))
    pose(rk, 12, legL=(30, 0, 0), legR=(48, 0, 0), kneeL=(40, 0, 0), kneeR=(60, 0, 0), chest=(-10, 0, 0), z=0); grip(rk, 11, "yank"); expr(rk, 11, "shock", 2)
    X = RS; cam = Cam(28); cam.at(1, rc(X, -4.8, -5.0, 3.3), rc(X, -0.9, 0.2, 3.0)); cam.at(n, rc(X, -5.0, -5.2, 3.6), rc(X, -1.8, 0.2, 3.6)); cam.shake(6, n, 0.1)
    sfx("grunt_big_rocky", 0.15, 1.0); sfx("launch_whoosh", 0.38, 1.0); sfx("rod_creak", 0.25, 0.7)

# s09 side wide: both fly in from left/right toward the top of the mound (heads meet at the last frame)
BONK_Z = 5.0
def fly_pose(c, f):
    pose(c, f, legL=(34, 0, 0), legR=(52, 0, 0), kneeL=(48, 0, 0), kneeR=(64, 0, 0), chest=(-8, 0, 0), head=(-14, 0, 0), z=0); grip(c, f, "yank")
FLY = {"pip": ((-2.4, 0, 2.8), (-1.06, 0, BONK_Z - 1.03), 40), "rocky": ((2.6, 0, 2.4), (1.5, 0, BONK_Z - 1.49), 40)}
def s09(n):
    world(); p, pr = pip_setup(FLY["pip"][0]); rk, rr = rocky_setup(FLY["rocky"][0]); ln, kn = two_line(pr, rr, 0.026)
    ln.sag(0, 1, 0.22); ln.sag(1, 1, 0.22)
    for c, k in ((p, "pip"), (rk, "rocky")):
        a, b, tilt = FLY[k]; fly_pose(c, 1); expr(c, 1, "shock")
        c.root.rotation_euler.x = R(tilt); kf(c.root, "rotation_euler", 1, index=0)
        for f in range(1, n + 1, 2):
            t = (f - 1) / (n - 1); pos = V(a).lerp(V(b), t); pos.z += 0.7 * math.sin(t * math.pi) * (1 - t)
            place(c, f, tuple(pos))
        place(c, n, b)
    cam = Cam(30); cam.d.dof.aperture_fstop = 8; cam.at(1, (0.1, -5.2, 4.5), (0.1, 0.0, 4.3)); cam.at(n, (0.1, -5.0, 4.5), (0.1, 0.0, 4.35))
    sfx("whoosh", 0.0, 0.9, -0.5); sfx("whoosh", 0.05, 0.9, 0.5); sfx("yell_both", 0.0, 0.7)

# s09b BONK -> bounce, fall, land sitting on the mound top, stars
LAND = {"pip": (-0.7, -1.0, TOP), "rocky": (0.75, -1.0, TOP)}
KNOT2 = (0.03, -1.65, TOP + 0.03)
def s09b(n):
    world(); p, pr = pip_setup(FLY["pip"][1]); rk, rr = rocky_setup(FLY["rocky"][1], -90)
    kn = knot_obj(); ln = Line([pr.tip, kn, rr.tip], 8, 0.026); ln.sag(0, 1, 0.22); ln.sag(1, 1, 0.22)
    kn.location = KNOT; kf(kn, "location", 6); kn.location = KNOT2; kf(kn, "location", 14)
    ln.sag(0, 14, 0.12); ln.sag(1, 14, 0.12)
    for c, k, sx in ((p, "pip", -1), (rk, "rocky", 1)):
        a, b, tilt = FLY[k]; fly_pose(c, 1); expr(c, 1, "shock")
        c.root.rotation_euler.x = R(tilt); kf(c.root, "rotation_euler", 1, index=0); place(c, 1, b, 90 if k == "pip" else -90)
        place(c, 4, (b[0] + sx * 0.25, 0, b[2] + 0.25))
        c.root.rotation_euler.x = R(-20); kf(c.root, "rotation_euler", 8, index=0)
        place(c, 8, (LAND[k][0] + sx * 0.15, -0.3, LAND[k][2] + 0.8))
        c.root.rotation_euler.x = 0; kf(c.root, "rotation_euler", 15, index=0)
        place(c, 15, LAND[k], 0); place(c, 18, (LAND[k][0], LAND[k][1], LAND[k][2] + 0.06)); place(c, 21, LAND[k])
        pose(c, 6, legL=(-20, 0, 0), legR=(10, 0, 0), kneeL=(30, 0, 0), kneeR=(30, 0, 0), chest=(14, 0, 0), head=(20, 0, 0), z=0)
        sit(c, 15); sit(c, 30); grip(c, 10, "relax"); grip(c, 30, "relax")
        expr(c, 2, "shock", 1); expr(c, 16, "worried", 4)
        pose(c, 18, head=(0, 20 * sx, 0)); pose(c, 28, head=(0, -16 * sx, 10)); pose(c, 38, head=(0, 14 * sx, -8)); pose(c, n, head=(0, -10 * sx, 6))
    for c in (p, rk):
        h = c.head; h.scale = (1, 1, 1); kf(h, "scale", 1); h.scale = (0.8, 1.15, 1.12); kf(h, "scale", 2); h.scale = (1, 1, 1); kf(h, "scale", 6)
    cam = Cam(26); cam.d.dof.aperture_fstop = 8
    cam.at(1, (0.1, -5.0, 4.5), (0.1, 0.0, 4.35)); cam.at(14, (0.1, -5.4, 4.8), (0.05, -0.5, 3.75)); cam.at(n, (0.08, -5.0, 4.85), (0.03, -0.6, 3.75))
    cam.shake(1, 12, 0.17)
    flash_light(1, (0, -0.4, BONK_Z), (255, 240, 200), 120, 3, 0.3)
    burst(1, (0.03, -0.15, BONK_Z), 10, [E("spark23", (255, 230, 90), 6)], speed=3.5, size=(0.04, 0.08), life=10, grav=1, seed=9)
    dizzy_stars(p, cam.o, 12, 0); dizzy_stars(rk, cam.o, 13, 0)
    sfx("bonk", 0.0, 1.0); sfx("boing", 0.08, 0.6); sfx("thud_land", 0.6, 0.9); sfx("stars_tweet", 0.5, 0.6)

# s10 dazed two-shot: stars circling, then they notice each other -> shock
def aftermath_set(n):
    world(); p, pr = pip_setup(LAND["pip"], 0); rk, rr = rocky_setup(LAND["rocky"], 0)
    kn = knot_obj(KNOT2); ln = Line([pr.tip, kn, rr.tip], 8, 0.018); ln.sag(0, 1, 0.12); ln.sag(1, 1, 0.12)
    for c in (p, rk): sit(c, 1); grip(c, 1, "relax")
    return p, pr, rk, rr, kn
def s10(n):
    p, pr, rk, rr, kn = aftermath_set(n)
    for c, sx in ((p, -1), (rk, 1)):
        expr(c, 1, "worried")
        for k, f in enumerate(range(1, 22, 7)): pose(c, f, head=(6, 18 * sx * (1 if k % 2 else -1), 10 * (1 if k % 2 else -1)), chest=(4, 0, 6 * (1 if k % 2 else -1)))
        pose(c, 24, head=(4, 0, -38 * sx), chest=(4, 0, -6 * sx))
        expr(c, 26, "shock", 2); pose(c, 28, head=(-6, 0, -42 * sx))
        pose(c, n, head=(-4, 0, -40 * sx))
        pose(c, 25, z=-1.32, chest=(4, 0, -6 * sx)); pose(c, 28, z=-1.2, chest=(-14, 0, -8 * sx)); grip(c, 28, "strain")
        pose(c, 32, z=-1.34, chest=(6, 0, -6 * sx)); pose(c, 35, z=-1.32); grip(c, 36, "relax")
        pose(c, 39, chest=(14, 0, -12 * sx), head=(-12, 0, -44 * sx)); pose(c, 44, chest=(8, 0, -8 * sx), head=(-6, 0, -40 * sx))
    blink(p, [20]); blink(rk, [21])
    cam = Cam(24); cam.at(1, (0.05, -4.7, 4.25), (0.05, -0.7, 3.95)); cam.at(n, (0.05, -4.5, 4.25), (0.05, -0.7, 3.95))
    dizzy_stars(p, cam.o, 1, 26); dizzy_stars(rk, cam.o, 1, 26)
    sfx("stars_tweet", 0.0, 0.6); sfx("dazed_wobble", 0.0, 0.5); sfx("double_take", 1.0, 0.9)

# s11: both look down at the tangled hooks... beat... slowly look at the camera
def s11(n):
    p, pr, rk, rr, kn = aftermath_set(n)
    for c, sx in ((p, -1), (rk, 1)):
        expr(c, 1, "shock"); pose(c, 1, head=(-4, 0, -40 * sx))
        pose(c, 8, head=(5, 0, -14 * sx)); expr(c, 9, "worried", 4)
        pose(c, 22, head=(6, 0, -12 * sx))
        pose(c, 38, head=(0, 0, 0)); expr(c, 34, "neutral", 6)
        pose(c, n, head=(0, 0, 0))
        pose(c, 4, chest=(4, 0, 0)); pose(c, 10, chest=(11, 0, 4 * sx)); pose(c, 24, chest=(9, 0, 2 * sx))
        pose(c, 31, chest=(22, 0, 0), z=-1.38); pose(c, 38, chest=(6, 0, 0), z=-1.32); pose(c, 44, chest=(9, 0, 0))
    grip(p, 12, "relax"); grip(p, 15, "yank"); pose(p, 15, head=(2, 0, 8)); grip(p, 25, "relax")
    grip(rk, 13, "relax"); grip(rk, 17, "heave"); pose(rk, 17, head=(10, 18, -10)); pose(rk, 22, head=(14, -10, -12)); grip(rk, 27, "relax")
    blink(p, [41]); blink(rk, [42])
    cam = Cam(25); cam.at(1, (0.05, -4.4, 3.85), (0.05, -0.7, 3.95)); cam.at(n, (0.05, -4.2, 3.85), (0.05, -0.7, 3.97))
    sfx("knot_rustle", 0.3, 0.5); sfx("cricket_beat", 0.9, 0.5); sfx("deadpan_boop", 1.55, 0.8)

# s12 button: a tiny fish hops out, flops, lands in Grandpa's bucket (Grandpa strolls by whistling)
def fish_obj():
    e = emp("fish"); b = M("fishblue", (60, 170, 235), 0.1, 10, 0.4); y = M("fishyel", (255, 200, 50)); k = M("fishk", (15, 15, 20))
    box((0.42, 0.16, 0.22), (0, 0, 0), b, parent=e, bevel=False); box((0.3, 0.165, 0.08), (0.02, 0, -0.08), y, parent=e, bevel=False)
    tail = emp("tail", (-0.21, 0, 0), parent=e); box((0.16, 0.05, 0.26), (-0.08, 0, 0), M("fishor", (255, 120, 40)), parent=tail, bevel=False)
    for s in (-1, 1): box((0.06, 0.02, 0.06), (0.13, 0.085 * s, 0.04), k, parent=e, bevel=False)
    for f in range(1, 200, 4):
        tail.rotation_euler = (0, 0, R(35 if (f // 4) % 2 else -35)); kf(tail, "rotation_euler", f)
    return e
FISH_S = 0.7
def bucket_obj(mk):
    e = emp("bucket"); c = e.constraints.new("COPY_LOCATION"); c.target = mk
    ir = _iron(); w = 0.36; h = 0.32
    for (sx, sy, x, y) in ((w, 0.025, 0, -w / 2), (w, 0.025, 0, w / 2), (0.025, w, -w / 2, 0), (0.025, w, w / 2, 0)):
        box((sx, sy, h), (x, y, -0.12 - h / 2), ir, parent=e, bevel=False)
    box((w, w, 0.025), (0, 0, -0.12 - h + 0.01), ir, parent=e, bevel=False)
    box((w - 0.03, w - 0.03, 0.02), (0, 0, -0.12 - 0.06), BLK("water", "water", rough=0.05, emit=0.25, alpha=0.9), parent=e, bevel=False)
    box((0.02, 0.02, 0.15), (0, -w / 2, -0.06), ir, parent=e, bevel=False); box((0.02, 0.02, 0.15), (0, w / 2, -0.06), ir, parent=e, bevel=False)
    box((0.02, w, 0.02), (0, 0, 0.01), ir, parent=e, bevel=False)
    return e
def grandpa_walk(g, f0, f1, p0, p1):
    """walk; the bucket hangs from elbow[1] (pond side in s12) - small swing only"""
    locomote(g, f0, f1, [p0, p1])
    for f in range(f0, f1 + 1, 2):
        sw = math.sin((f - f0) / 14 * 2 * math.pi)
        pose(g, f, armR=(-6 * sw, 0, -10), elbowR=(-6, 0, 0))
def bg_pair(mood="neutral"):
    p, pr = pip_setup(LAND["pip"], 0); rk, rr = rocky_setup(LAND["rocky"], 0)
    for c in (p, rk): sit(c, 1); grip(c, 1, "relax"); expr(c, 1, mood)
    kn = knot_obj(KNOT2); Line([pr.tip, kn, rr.tip], 6, 0.018)
GY = -3.45
def s12(n):
    world(); g = cast("grandpa", (-8.3, GY, 0), 90); headfix(g)
    mk = emp("gmk", (0, 0, -0.7), parent=g.elbow[1]); bucket_obj(mk)
    grandpa_walk(g, 1, n, (-8.3, GY, 0), (-6.9, GY, 0))
    pose(g, 1, head=(0, 0, 20)); pose(g, 30, head=(0, 0, 14)); expr(g, 1, "happy"); bob(g, 1, n + 6)
    bg_pair()
    cam = Cam(28); cam.d.dof.aperture_fstop = 6
    cam.at(1, (-3.7, -4.3, 0.9), (-7.4, -3.4, 0.8), 28); cam.at(14, (-3.72, -4.3, 0.9), (-7.0, -2.7, 0.75), 28); cam.at(n, (-3.5, -4.7, 1.0), (-7.0, -2.8, 0.9), 28)
    fish = fish_obj()
    jump0 = V((-6.1, -1.5, -0.1)); land1 = V((-6.2, -2.55, 0.09))
    fish.scale = (0.001,) * 3; kf(fish, "scale", 5); fish.scale = (FISH_S,) * 3; kf(fish, "scale", 6)
    def arc(fa, fb, a, b, hgt, spin):
        for f in range(fa, fb + 1):
            t = (f - fa) / (fb - fa); pos = a.lerp(b, t); pos.z += hgt * 4 * t * (1 - t); fish.location = pos; kf(fish, "location", f)
            fish.rotation_euler = (spin * t, 0, R(-90)); kf(fish, "rotation_euler", f)
    arc(6, 16, jump0, land1, 0.6, R(360))
    for k in range(2):
        arc(17 + k * 8, 24 + k * 8, land1, land1 + V((0.03, 0.01, 0)), 0.25, R(180))
    fl = 46; S().frame_set(fl); bpy.context.view_layer.update(); tgt = mk.matrix_world.translation.copy() + V((0, 0, -0.2))
    arc(33, fl, land1, tgt, 0.9, R(540))
    fish.scale = (FISH_S,) * 3; kf(fish, "scale", fl); fish.scale = (0.001,) * 3; kf(fish, "scale", fl + 1)
    burst(fl, tuple(tgt + V((0, 0, 0.12))), 7, [M("splash23", (170, 220, 255), 0.05, 4, 0.1, emit=0.5)], speed=1.1, size=(0.03, 0.05), life=10, grav=6, seed=4, up=1.0)
    notes(g, cam.o, 3, n, 11)
    sfx("whistle_a", 0.0, 0.8); sfx("fish_splash", 0.2, 0.8); sfx("fish_flop", 0.68, 0.8); sfx("fish_flop", 1.0, 0.7); sfx("fish_flop", 1.33, 0.7)
    sfx("fish_flip", 1.4, 0.6); sfx("plop_bucket", (fl - 1) / FPS, 1.0); sfx("water_amb", 0.0, 0.4)

# s13 Grandpa tips his hat to us and strolls off. End card WHO WON?
def s13(n):
    world(); g = cast("grandpa", (-6.9, GY, 0), 90); headfix(g)
    mk = emp("gmk", (0, 0, -0.7), parent=g.elbow[1]); bucket_obj(mk)
    grandpa_walk(g, 1, 8, (-6.9, GY, 0), (-6.6, GY, 0))
    place(g, 8, (-6.6, GY, 0), 90); place(g, 13, rotz=-65); rest(g, 13, armR=(-4, 0, -10)); pose(g, 13, head=(0, 0, 0), z=-0.05); pose(g, 17, z=0.0)
    expr(g, 8, "smirk", 4); bob(g, 1, 10); bob(g, 36, n + 6)
    pose(g, 13, armL=(0, 0, 0), elbowL=(0, 0, 0)); pose(g, 15, armL=(-150, 0, 25), elbowL=(-70, 0, 0)); pose(g, 22, armL=(-160, 0, 30), elbowL=(-80, 0, 0), head=(-8, 0, 0), chest=(-6, 0, 0))
    pose(g, 30, armL=(0, 0, 0), elbowL=(0, 0, 0), head=(0, 0, 0), chest=(0, 0, 0)); expr(g, 24, "happy", 3); blink(g, [26])
    place(g, 30, rotz=-65); place(g, 38, rotz=90)
    grandpa_walk(g, 38, n, (-6.6, GY, 0), (-4.9, GY, 0))
    bg_pair("sad")
    cam = Cam(28); cam.d.dof.aperture_fstop = 8
    cam.at(1, (-9.6, -5.7, 1.6), (-6.4, -3.6, 1.55), 30); cam.at(12, (-9.6, -5.7, 1.6), (-4.9, -2.7, 1.75), 30); cam.at(n, (-9.5, -5.65, 1.6), (-4.8, -2.7, 1.76), 30)
    notes(g, cam.o, 38, n, 11, 3)
    sfx("hat_tip", 0.55, 0.6); sfx("ding_wink", 0.8, 0.6); sfx("whistle_b", 1.4, 0.8)
    TL.setdefault("overlays", []).append(dict(img="end.png", t0=0.5, t1=n / FPS + 0.2))

SHOTS = [("s01", 2.5, s01), ("s02", 2.0, s02), ("s03", 1.6, s03), ("s04", 2.0, s04), ("s04b", 1.6, s04b), ("s05", 1.6, s05),
         ("s06", 1.8, s06), ("s07", 1.0, s07), ("s08", 1.0, s08), ("s09", 0.9, s09), ("s09b", 1.9, s09b), ("s10", 2.0, s10),
         ("s11", 2.0, s11), ("s12", 2.4, s12), ("s13", 2.2, s13)]

MUSIC = [("s01", "s04", dict(root=45, prog=((0, MIN), (0, MIN), (1, MAJ), (0, MIN)), bpm=132, pad=0.4, bass=0.7, pulse=0.8, perc=0.6, bright=2400, swell=True)), ("s05", "s09", dict(root=46, prog=((0, MIN), (1, MAJ), (3, MAJ), (5, MAJ)), bpm=150, pad=0.5, bass=0.8, pulse=0.9, perc=0.85, bright=3000, swell=True)), ("s12", "s13", dict(root=48, prog=((0, MAJ), (5, MAJ), (7, MAJ), (0, MAJ)), bpm=112, pad=0.25, bass=0.5, arp=0.6, perc=0.35, bright=3600))]

