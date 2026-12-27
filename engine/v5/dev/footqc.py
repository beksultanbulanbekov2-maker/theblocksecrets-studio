"""foot sliding / ground penetration QC from evaluated skinned meshes"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import t5, bpy
from core import S
from mathutils import Vector as V
pip, rocky, pp, pr = t5.build_scene()
dg = bpy.context.evaluated_depsgraph_get()
for ch in (pip, rocky):
    ob = ch.body
    idx = {}
    for sd in "LR":
        g = ob.vertex_groups["foot." + sd].index
        idx[sd] = [v.index for v in ob.data.vertices if any(e.group == g and e.weight > 0.95 for e in v.groups)]
    prev = {}; slides = []; pen = 0; contacts = 0
    for f in range(1, 121):
        S().frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        me = ob.evaluated_get(dg).to_mesh(); mw = ob.matrix_world
        for sd in "LR":
            ps = {i: mw @ me.vertices[i].co for i in idx[sd]}
            zmin = min(p.z for p in ps.values())
            if zmin < -0.012: pen += 1
            if sd in prev:
                common = [i for i in ps if ps[i].z < 0.004 and prev[sd][i].z < 0.004]
                if common:
                    contacts += 1
                    d = max((ps[i].xy - prev[sd][i].xy).length for i in common)
                    if d > 0.006: slides.append((f, sd, round(d, 4)))
            prev[sd] = ps
        ob.evaluated_get(dg).to_mesh_clear()
    print(ch.kind, "contact-frame pairs", contacts, "penetration frames", pen, "slides>6mm", len(slides), slides[:20])
