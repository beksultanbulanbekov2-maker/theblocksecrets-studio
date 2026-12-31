"""MS35 thumbnail: foggy night forest; Pip (eek) right-third foreground lit by an amber lantern from behind/right;
Herobrine (our design) large on the left, white eyes, looking toward the amber light; upper-left kept dark for text."""
import sys, os, math
HOOK = "/tmp/claude-0/s/085304137031/scratchpad/v52/hook"
sys.path.insert(0, HOOK); sys.path.insert(0, os.path.dirname(HOOK))
import bpy
from mathutils import Vector as V
import hook as H
os.environ.setdefault("HOOK_COLDSAT", "0.65" if os.environ.get("V2") else "0.4")
sys.path.insert(0, os.path.join(os.path.dirname(HOOK), "herobrine2"))
from core import *
from rig import Char
from anim import Perf
import world as W
from h35 import fog, plight, night_sky, moonlight

E = lambda k, d: float(os.environ.get(k, d))
PIP = V((E("PX", 0.75), E("PY", 4.3), 0))
HBP = V((E("HX", -1.05), E("HY", 6.2), 0))
LAN = V((E("LX", 2.3), E("LY", 10.5), 1.55))
CAM = V((E("CX", 0.0), E("CY", 1.9), E("CZ", 1.15)))
LOOK = V((E("TX", 0.05), E("TY", 6.0), E("TZ", 1.55)))
LENS = E("LENS", 24)


def build():
    reset()
    H.build_forest()
    night_sky(zen=(3, 5, 10), hor=(12, 16, 24), light=0.2, stars=False)
    moonlight((38, 0, 160), 2.6, (140, 165, 225), 1.5)
    fog((0, 10, 6), (60, 70, 12), 0.045, (150, 165, 190), 0.5)
    plight((0.5, 6.0, 6.0), 200, (120, 140, 200), 4.0, "coldamb")
    plight((3.0, 1.0, 5.0), 120, (120, 140, 200), 4.0, "coldamb3")
    # Herobrine, large, eyes on, turned toward the amber light (protective)
    if os.environ.get("V2"):
        import hb2
        hbc, _ = hb2.make("herobrine", (HBP.x, HBP.y), E("HYAW", 28), pose=hb2.HANG, seed=4)
        hb2.glow_eyes(hbc, strength=16.0, light=0.5)
        plight((HBP.x - 0.6, HBP.y - 1.6, 2.3), E("HBKEY", 60), (160, 178, 230), 0.4, "hb_key")
        plight((HBP.x, HBP.y + 2.2, 2.2), 110, (120, 140, 210), 0.8, "hb_backglow")
    else:
        hb, eyes, eye_m, eye_gl, harm, Hh = H.herobrine()
        hb.location = HBP; hb.rotation_euler = (0, 0, math.radians(E("HYAW", 28)))
        bsdf = eye_m.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Emission Strength"].default_value = 24
        bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1); eye_gl.energy = 4.0
        harm.rotation_euler = (math.radians(E("ARMX", -20)), 0, math.radians(-10))
    # amber lantern held by a vague hunched shadow (no face)
    lan, lan_L, lan_m = H.lantern_amber()
    lan.location = LAN + V((0, 0, 0.42)); lan.rotation_euler = (0, math.radians(12), math.radians(20)); lan_L.energy = 220
    sh = H.FLAT("lm_shadow", (8, 8, 10), 0.95, 0.02); d = W.Decor()
    bx = LAN + V((0.55, 0.35, 0))
    d.box((bx.x, bx.y, 0.75), (0.5, 0.4, 1.5), sh)                     # body
    d.box((bx.x - 0.12, bx.y - 0.05, 1.62), (0.55, 0.45, 0.35), sh)   # hunched back
    d.box((bx.x - 0.35, bx.y - 0.15, 1.7), (0.34, 0.34, 0.34), sh)    # head bowed forward
    d.box((bx.x - 0.35, bx.y - 0.1, 1.55), (0.6, 0.12, 0.12), sh)     # arm toward the lantern
    d.build("lantern_man")
    # amber spill on Pip from behind/right
    plight(tuple(PIP + V((1.1, 1.2, 1.4))), E("AMB", 45), (255, 150, 50), 0.4, "amber_rim")
    plight(tuple(PIP + V((0.5, -1.0, 1.2))), E("FILL", 6), (150, 170, 220), 0.6, "pip_fill")
    plight(tuple(PIP + V((0.8, -0.8, 1.5))), E("KEY", 22), (255, 160, 70), 0.3, "pip_key")
    # Pip: terrified, arms up, leaning away, face to camera
    ch = Char(os.environ.get("HERO", "pip"), (PIP.x, PIP.y), E("PYAW", 15), style="v53")
    p = Perf(ch, 10, (PIP.x, PIP.y), E("PYAW", 15), seed=3)
    p.pose_layer([(1, 1), (10, 1)], lambda f: {"armR.fwd": E("AFWD", 70), "armR.elbow": E("AELB", 95), "armR.abd": E("AABD", 18),
                                              "armL.fwd": E("AFWD", 70), "armL.elbow": E("AELB", 95), "armL.abd": E("AABD", 18), "spine.pitch": -8})
    p.expr(1, os.environ.get("EXPR", "eek")); p.brow(1, 0.9); p.look(1, tuple(CAM), 1.0)
    p.bake()
    # camera
    c = bpy.data.cameras.new("cam"); c.lens = LENS; c.clip_start = 0.03; c.clip_end = 500; c.sensor_width = 36; c.sensor_fit = "HORIZONTAL"
    o = link(bpy.data.objects.new("cam", c)); S().camera = o; o.rotation_mode = "QUATERNION"
    o.location = CAM; o.rotation_quaternion = H.look_q(CAM, LOOK, E("ROLL", -4))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    build()
    H.setup(Wd, Hd, spp, mb=0.0)
    S().frame_set(int(E("FR", 5))); S().render.filepath = out
    bpy.ops.render.render(write_still=True); print("WROTE", out)
