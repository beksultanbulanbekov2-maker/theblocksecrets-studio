"""MS35 approval stills: Herobrine (classic community look, our own v5.3 skin, glowing white eyes) + Steve (his brother).
SHOT=full | close | pair.  python hb2.py -- OUT W H SPP"""
import sys, os, math
HOOK = "/tmp/claude-0/s/085304137031/scratchpad/v52/hook"
sys.path.insert(0, HOOK); sys.path.insert(0, os.path.dirname(HOOK))
import bpy
os.environ.setdefault("HOOK_COLDSAT", "0.65")
from mathutils import Vector as V, Matrix
import hook as H
from core import *
from rig import Char
from anim import Perf
from h35 import fog, plight, night_sky, moonlight

A_DIR = os.path.join(os.path.dirname(HOOK), "assets", "skin53")


def glow_eyes(ch, strength=14.0, light=0.35):
    """emissive white eyes on every face sheet (mask texture) + a tiny cold light in front of the face"""
    mfile = os.path.join(A_DIR, f"herobrine_{ch.skinvar}_eyemask.png")
    for o in list(ch.exprs.values()):
        m = o.data.materials[0]; nt = m.node_tree; n = nt.nodes; l = nt.links
        if "eyemask" in n: continue
        b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.name = "eyemask"
        t.image = bpy.data.images.load(mfile, check_existing=True); t.interpolation = "Closest"; t.extension = "CLIP"
        try: t.image.colorspace_settings.name = "Non-Color"
        except Exception: pass
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength
        l.new(t.outputs["Color"], mu.inputs[0]); l.new(mu.outputs[0], b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = (0.92, 0.96, 1.0, 1)
    if light > 0:
        L = bpy.data.lights.new(ch.name + "_eyeglow", "POINT"); L.energy = light; L.color = (0.85, 0.92, 1.0); L.shadow_soft_size = 0.05
        lo = link(bpy.data.objects.new(ch.name + "_eyeglow", L))
        lo.parent = ch.arm; lo.parent_type = "BONE"; lo.parent_bone = "head"
        bl = ch.arm.data.bones["head"]
        lo.matrix_parent_inverse = (ch.arm.matrix_world @ bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted()
        lo.location = (0, -14.0 * ch.px, 29 * ch.px)


def make(kind, pos, yaw, expr="neutral", look=None, pose=None, brow=0.0, seed=1):
    ch = Char(kind, (pos[0], pos[1]), yaw, style="v53", skinvar="B")
    p = Perf(ch, 10, (pos[0], pos[1]), yaw, seed=seed)
    if pose: p.pose_layer([(1, 1), (10, 1)], lambda f: pose)
    p.expr(1, expr)
    if brow: p.brow(1, brow)
    if look is not None: p.look(1, tuple(look), 1.0)
    p.bake()
    return ch, p


def world():
    reset()
    H.build_forest()
    night_sky(zen=(3, 5, 10), hor=(12, 16, 24), light=0.2, stars=False)
    moonlight((38, 0, 160), 2.6, (140, 165, 225), 1.5)
    fog((0, 10, 6), (60, 70, 12), 0.045, (150, 165, 190), 0.5)
    plight((0.5, 6.0, 6.0), 200, (120, 140, 200), 4.0, "coldamb")
    plight((3.0, 1.0, 5.0), 120, (120, 140, 200), 4.0, "coldamb3")


def camera(loc, look, lens, roll=0.0):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_start = 0.03; c.clip_end = 500; c.sensor_width = 36; c.sensor_fit = "HORIZONTAL"
    o = link(bpy.data.objects.new("cam", c)); S().camera = o; o.rotation_mode = "QUATERNION"
    o.location = V(loc); o.rotation_quaternion = H.look_q(V(loc), V(look), roll)


HANG = {"armR.fwd": 4, "armR.elbow": 6, "armR.abd": 4, "armL.fwd": 4, "armL.elbow": 6, "armL.abd": 4}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    out, Wd, Hd, spp = a[0], int(a[1]), int(a[2]), int(a[3])
    shot = os.environ.get("SHOT", "full")
    world()
    if shot in ("full", "close"):
        hb, _ = make("herobrine", (0.3, 7.0), 0, look=(0.0, 3.0, 1.0), pose=HANG)
        glow_eyes(hb)
        plight((0.3, 9.6, 2.2), 150, (120, 140, 210), 0.8, "hb_backglow")     # fog halo behind: silhouette
        plight((-1.2, 5.0, 2.3), 150, (160, 178, 230), 0.4, "hb_key")          # cold moon key on the face side
        if shot == "full": camera((0.1, 4.3, 0.5), (0.3, 7.0, 1.2), 28, -2)
        else: camera((0.16, 5.55, 1.6), (0.3, 7.0, 1.62), 40, -3)
    else:
        st, _ = make("steve", (-0.55, 6.0), 38, expr="worried", brow=0.8, look=None,
                     pose={"armR.fwd": 34, "armR.elbow": 40, "armR.abd": 6, "armL.fwd": 10, "armL.elbow": 16, "armL.abd": 5}, seed=2)
        hb, _ = make("herobrine", (0.85, 6.25), -42, look=None, pose=HANG, seed=4)
        glow_eyes(hb, light=0.5)
        plight((0.2, 8.8, 2.4), 120, (120, 140, 210), 0.8, "pair_backglow")
        plight((-0.4, 4.6, 1.9), 30, (150, 170, 230), 0.4, "steve_key")
        plight((1.6, 4.9, 2.2), 45, (150, 170, 230), 0.4, "hb_key2")
        camera((0.05, 3.3, 1.35), (0.15, 6.1, 1.45), 32, 0)
    H.setup(Wd, Hd, spp, mb=0.0)
    S().frame_set(2); S().render.filepath = out
    bpy.ops.render.render(write_still=True); print("WROTE", out)
