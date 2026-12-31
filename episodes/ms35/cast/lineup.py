"""MS35 cast lineup: LIGHT=neutral | horror.   bpy52 python lineup.py -- OUT W H SPP   (env SHOT=lineup|faces)"""
import sys, os, math
V52 = "/tmp/claude-0/s/085304137031/scratchpad/v52"
sys.path.insert(0, V52); sys.path.insert(0, os.path.join(V52, "hook"))
import bpy
from mathutils import Vector as V, Quaternion
from core import *
from rig import Char
from anim import Perf
import mkskin_ms35 as MS

LIGHT = os.environ.get("LIGHT", "neutral"); SHOT = os.environ.get("SHOT", "lineup")
HANG = {"armR.fwd": 4, "armR.elbow": 8, "armR.abd": 5, "armL.fwd": 4, "armL.elbow": 8, "armL.abd": 5}


def look_q(eye, tgt, roll=0.0):
    d = (V(tgt) - V(eye)).normalized(); q = d.to_track_quat("-Z", "Y")
    return q @ Quaternion((0, 0, 1), math.radians(roll))


def make(kind, x, y, yaw, expr, pose=None, seed=1):
    ch = Char(kind, (x, y), yaw, style="v53", skinvar=os.environ.get("VAR", "B"))
    p = Perf(ch, 10, (x, y), yaw, seed=seed)
    pp = dict(HANG); pp.update(pose or {})
    p.pose_layer([(1, 1), (10, 1)], lambda f: pp)
    p.expr(1, expr)
    p.bake()
    o = ch.blinkp; o.animation_data_clear(); o.scale = (0.001,) * 3
    return ch


def floor(rgb):
    me = bpy.data.meshes.new("floor"); s = 40
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    ob = link(bpy.data.objects.new("floor", me)); ob.data.materials.append(FLAT("floor", rgb, 0.9, 0.05))
    wall = bpy.data.meshes.new("wall"); wall.from_pydata([(-s, 6, 0), (s, 6, 0), (s, 6, 20), (-s, 6, 20)], [], [(0, 1, 2, 3)])
    w = link(bpy.data.objects.new("wall", wall)); w.data.materials.append(FLAT("wall", rgb, 0.95, 0.02))


def plight(pos, energy, rgb, radius=0.2, name="pl"):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = c8(rgb); L.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, L)); o.location = pos; return o


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    reset()
    horror = LIGHT == "horror"
    E = (lambda n, h: h if horror else n)
    cast = [
        ("steve", -3.55, E("neutral", "worried"), {}),
        ("wick", -2.15, E("neutral", "smile"), {"spine.pitch": 10, "chest.pitch": 8, "head.pitch": -12,
                                                "armR.fwd": 38, "armR.elbow": 30, "armR.abd": 8}),
        ("lanternman", -0.55, "neutral", {"armR.fwd": 52, "armR.elbow": 20, "armR.abd": 6, "armL.abd": 14, "armL.fwd": 10,
                                          "chest.pitch": 6, "head.pitch": 8}),
        ("brick", 1.05, E("smirk", "scared"), {"armR.fwd": 20, "armR.elbow": 70, "armR.abd": 4}),
        ("fuse", 2.4, E("smirk", "shock"), {"armL.fwd": 30, "armL.elbow": 60, "armL.abd": 6}),
        ("mo", 3.55, E("happy", "scared"), {}),
    ]
    if SHOT == "faces":
        cast = [(k, x, e, p) for (k, x, e, p) in cast]
    chars = {}
    for i, (k, x, e, pose) in enumerate(cast):
        chars[k] = make(k, x, 0.0, 0.0, e, pose, seed=i + 1)
    S().frame_set(5)
    # props
    lan = MS.lantern("wick_lantern", 1.0, energy=E(6.0, 40.0), glow=E(1.6, 2.6)); MS.hold_lantern(chars["wick"], lan, "R", 0.02)
    big = MS.lantern("lm_lantern", 1.7, energy=E(10.0, 70.0), glow=E(1.8, 3.0)); MS.hold_lantern(chars["lanternman"], big, "R", 0.03)
    sh = MS.prop_shovel("brick_shovel", 0.75); sh.rotation_euler = (math.pi, 0, 0)
    c = sh.constraints.new("COPY_LOCATION"); c.target = chars["brick"].arm; c.subtarget = "hand.R"; c.head_tail = 1.0
    nt = MS.prop_net("fuse_net", 0.8)
    c = nt.constraints.new("COPY_LOCATION"); c.target = chars["fuse"].arm; c.subtarget = "hand.L"; c.head_tail = 1.0
    MS.glow_lantern_man(chars["lanternman"], chest=E(3.0, 25.0), eye=E(0.3, 1.5))
    if not horror:
        floor((150, 154, 160))
        sky((150, 170, 196), (214, 220, 228), light_strength=0.9)
        sun((52, 0, -24), 2.6, (255, 250, 242), 8.0)
    else:
        floor((40, 46, 58))
        sky((6, 9, 16), (16, 22, 34), light_strength=0.25)
        sun((40, 0, 150), 0.35, (130, 150, 210), 3.0)                       # cold moon rim from behind-left
        plight((-1.2, -2.6, 2.6), 60, (120, 140, 210), 1.5, "coldfill")
        plight((2.6, -2.6, 2.4), 140, (120, 140, 210), 1.5, "coldfill2"); plight((4.2, -1.8, 1.8), 60, (120, 140, 210), 1.0, "coldfill3")
        plight((0.0, 4.0, 3.0), 120, (90, 110, 170), 2.0, "back")
    if SHOT == "faces":
        loc, tgt, lens = (0.0, -6.2, 1.45), (0.0, 0.0, 1.45), 30
    elif SHOT == "back":
        loc, tgt, lens = (1.5, 5.6, 1.9), (0.0, 0.0, 1.1), 26
    else:
        loc, tgt, lens = (0.0, -9.2, 1.55), (0.0, 0.0, 1.25), 34
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.05
    co = link(bpy.data.objects.new("cam", cd)); S().camera = co; co.rotation_mode = "QUATERNION"
    co.location = loc; co.rotation_quaternion = look_q(loc, tgt)
    setup_render(Wd, Hd, spp, 1, 10, motion_blur=0.0, persistent=False)
    if horror:
        try:
            import hook as H
            H.setup_grade()
        except Exception as ex: print("grade skipped:", ex)
    S().frame_set(5); S().render.filepath = out
    bpy.ops.render.render(write_still=True); print("WROTE", out)
