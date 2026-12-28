"""generic QC from evaluated meshes: foot sliding, ground penetration, character<->character intersection (BVH overlap).
usage: python footqc2.py -- <scene module> [out_json]"""
import sys, os, json, importlib; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
argv = sys.argv[sys.argv.index("--") + 1:]
mod = importlib.import_module(argv[0])
import bpy
from core import S
from mathutils.bvhtree import BVHTree
res = mod.build_scene(); chars, perfs = res[:2], res[2:4]
N = mod.N; rep = {}
idx = {}
for ch in chars:
    ob = ch.body; idx[ch.kind] = {}
    for sd in "LR":
        g = ob.vertex_groups["foot." + sd].index
        idx[ch.kind][sd] = [v.index for v in ob.data.vertices if any(e.group == g and e.weight > 0.95 for e in v.groups)]
prev = {c.kind: {} for c in chars}; st = {c.kind: dict(contacts=0, pen=[], slides=[]) for c in chars}; inter = []
for f in range(1, N + 1):
    S().frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); trees = []
    for ch in chars:
        ob = ch.body; ev = ob.evaluated_get(dg); me = ev.to_mesh(); mw = ob.matrix_world
        for sd in "LR":
            ps = {i: mw @ me.vertices[i].co for i in idx[ch.kind][sd]}
            zmin = min(p.z for p in ps.values())
            if zmin < -0.012: st[ch.kind]["pen"].append((f, sd, round(zmin, 3)))
            pv = prev[ch.kind].get(sd)
            if pv:
                common = [i for i in ps if ps[i].z < 0.004 and pv[i].z < 0.004]
                if common:
                    st[ch.kind]["contacts"] += 1
                    d = max((ps[i].xy - pv[i].xy).length for i in common)
                    if d > 0.006: st[ch.kind]["slides"].append((f, sd, round(d, 4)))
            prev[ch.kind][sd] = ps
        verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
        trees.append(BVHTree.FromPolygons(verts, polys)); ev.to_mesh_clear()
    ov = trees[0].overlap(trees[1])
    if ov: inter.append((f, len(ov)))
for k, v in st.items():
    print(k, "contact pairs", v["contacts"], "penetration frames", len(v["pen"]), v["pen"][:8], "slides>6mm", len(v["slides"]), v["slides"][:12])
print("char-char intersections (frame, tri pairs):", inter)
steps = {}
for p in perfs:
    steps[p.ch.kind] = sorted(round(s_["land"], 2) for sd in "LR" for s_ in p.feet[sd]["steps"] if 1 <= s_["land"] <= N and s_.get("kind") != "jump")
    steps[p.ch.kind + "_jumps"] = [(j["off"], j["land"]) for j in p.jumps]
print("steps", steps)
if len(argv) > 1: json.dump(dict(qc=st, inter=inter, steps=steps), open(argv[1], "w"), indent=1)
