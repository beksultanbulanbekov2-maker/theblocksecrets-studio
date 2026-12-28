"""search FK arm poses so both fists hold a rod: R fist target + L fist = R + dir*0.2"""
import sys, os, math, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from core import *
from rig import Char
from anim import Rx, Ry, Rz
from mathutils import Vector as V
reset()
out = {}
for kind in ("pip", "rocky", "grandpa"):
    ch = Char(kind, style="v51"); px = ch.px
    for b in ch.bones: ch.set_bone(b, Rx(0))
    def grip(sd, fwd, abd, tw, el, wr=6):
        s = 1 if sd == "L" else -1
        ch.set_bone("upperarm." + sd, Rx(-fwd) @ Ry(-s * abd) @ Rz(tw))
        ch.set_bone("forearm." + sd, Rx(-max(0.0, el))); ch.set_bone("hand." + sd, Rx(-wr))
        bpy.context.view_layer.update()
        pb = ch.arm.pose.bones["hand." + sd]; m = pb.matrix
        return (m.translation + m.to_3x3() @ V((0, 1.3 * px, 0))) / px   # px units, armature space
    # precompute grids
    G = {}
    for sd in "LR":
        G[sd] = []
        for fwd in range(0, 181, 10):
            for abd in range(-80, 41, 10):
                for tw in range(-90, 91, 30):
                    for el in range(0, 136, 15):
                        G[sd].append(((fwd, abd, tw, el), grip(sd, fwd, abd, tw, el)))
    res = {}
    # pose targets (px, armature space; char faces -Y; R hand is at -x) : (R grip, rod elevation deg)
    T = {"hold": (V((-3.5, -6.5, 15.0)), 30), "heave": (V((-3.5, -5.0, 19.0)), 60), "high": (V((-3.5, -4.5, 24.0)), 78),
         "reel": (V((-3.5, -7.0, 16.5)), 40)}
    for name, (tR, elev) in T.items():
        d = V((0.3, -math.cos(math.radians(elev)), math.sin(math.radians(elev)))).normalized()
        tL = tR + d * (0.2 / px)
        best = {}
        for sd, tgt in (("R", tR), ("L", tL)):
            def cost(e):
                (fwd, abd, tw, el), g = e
                return (g - tgt).length + 0.002 * (abs(tw) + abs(abd)) + 0.002 * el
            e = min(G[sd], key=cost); best[sd] = dict(pose=e[0], err=round((e[1] - tgt).length, 2))
        res[name] = best
    out[kind] = res
    print(kind, res, flush=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
json.dump(out, open("calib.json", "w"), indent=1)
