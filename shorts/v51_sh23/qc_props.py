"""SH23 QC: character mesh inside boulder voxels / ground blocks; rods+lines passing through the OTHER characters; camera inside geometry.
usage: python qc_props.py -- [out.json]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh23, bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
pip, rocky, pp, pr, pg, props = sh23.build_scene()
chars = [pip, rocky, pg.ch]
world = bpy.data.objects["world"]
solid = {}
for (x, y), h in {(-1, 1): 2, (-1, 2): 3, (-1, 3): 2, (0, 1): 3, (0, 2): 3, (0, 3): 2}.items():
    solid[(x, y)] = h
rep = dict(boulder=[], rod_hits=[], cam=[])
sc = bpy.context.scene
for f in range(1, sh23.N + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); trees = {}
    for ch in chars:
        ob = ch.body; ev = ob.evaluated_get(dg); me = ev.to_mesh(); mw = ob.matrix_world
        vs = [mw @ v.co for v in me.vertices]
        n = 0
        for p in vs:
            k = (int(p.x // 1), int(p.y // 1))
            if k in solid and p.z < solid[k] - 0.01 and (p.x - k[0]) > 0.01 and (p.x - k[0]) < 0.99 and (p.y - k[1]) > 0.01 and (p.y - k[1]) < 0.99: n += 1
        if n: rep["boulder"].append((f, ch.kind, n))
        trees[ch.kind] = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    for k in ("pip", "rocky", "grandpa"):
        for part in ("_rod", "_line"):
            pts = [V(p.co[:3]) for p in props[k + part].data.splines[0].points]
            for other in trees:
                if other == k: continue
                for a, b in zip(pts, pts[1:]):
                    d = b - a; L = d.length
                    if L < 1e-5: continue
                    hit = trees[other].ray_cast(a, d.normalized(), L)
                    if hit[0] is not None: rep["rod_hits"].append((f, k + part, other)); break
    # camera inside a solid block?
    c = sc.camera.matrix_world.translation
    k = (int(c.x // 1), int(c.y // 1))
    if (k in solid and c.z < solid[k]) or c.z < 0.15: rep["cam"].append(f)
for key, v in rep.items(): print(key, len(v), v[:40])
if len(sys.argv) > sys.argv.index("--") + 1: json.dump(rep, open(sys.argv[sys.argv.index("--") + 1], "w"))
