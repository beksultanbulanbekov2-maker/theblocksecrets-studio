"""rod hold calibration: left fist = butt (near belly), right fist forward on the rod. Finds FK pairs so (R-L) = rod dir * 0.2 m"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from core import *
from rig import Char
from anim import Rx, Ry, Rz
from mathutils import Vector as V
from mathutils.kdtree import KDTree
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
        m = ch.arm.pose.bones["hand." + sd].matrix
        return (m.translation + m.to_3x3() @ V((0, 1.3 * px, 0))) / px
    G = {}
    for sd in "LR":
        G[sd] = []
        for fwd in range(0, 171, 10):
            for abd in range(-80, 31, 10):
                for tw in range(-90, 91, 45):
                    for el in range(0, 136, 15):
                        G[sd].append(((fwd, abd, tw, el), grip(sd, fwd, abd, tw, el)))
    kd = KDTree(len(G["L"]))
    for i, (_, g) in enumerate(G["L"]): kd.insert(g, i)
    kd.balance()
    res = {}
    # name: (rod elevation, preferred R height px, R forward min)
    T = {"hold": (30, 16.0), "reel": (38, 17.0), "heave": (58, 20.0), "high": (75, 24.0)}
    for name, (elev, zR) in T.items():
        d = V((0.0, -math.cos(math.radians(elev)), math.sin(math.radians(elev))))
        best = None
        for (pR, gR) in G["R"]:
            if gR.y > -3.5: continue
            tL = gR - d * (0.2 / px)
            co, i, dist = kd.find(tL)
            c = dist + 0.15 * abs(gR.z - zR) + 0.4 * abs(gR.x + 4.2) + 0.3 * abs(tL.x + 3.6) + 0.002 * (abs(pR[2]) + abs(G["L"][i][0][2]))
            if tL.y > -1.8: c += 3        # butt hand must stay in front of the belly
            if best is None or c < best[0]: best = (c, pR, G["L"][i][0], round(dist, 2), tuple(round(v, 1) for v in gR), tuple(round(v, 1) for v in co))
        res[name] = {"R": {"pose": best[1]}, "L": {"pose": best[2]}, "err": best[3], "gR": best[4], "gL": best[5]}
    out[kind] = res; print(kind, res, flush=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
json.dump(out, open("calib.json", "w"), indent=1)
