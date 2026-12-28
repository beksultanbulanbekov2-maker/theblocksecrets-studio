import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sh23, bpy
from mathutils import Vector as V
pip, rocky, pp, pr, pg, props = sh23.build_scene()
for f in range(420, 440):
    bpy.context.scene.frame_set(f)
    out = []
    for ch in (pip, rocky):
        m = ch.arm.matrix_world @ ch.arm.pose.bones["head"].matrix
        c = m @ V((0, 4 * ch.px, 0)); out.append(c)
    print(f, ["(%.2f,%.2f,%.2f)" % tuple(c) for c in out], "dx %.2f dz %.2f" % (out[1].x - out[0].x, out[1].z - out[0].z))
from mathutils.bvhtree import BVHTree
for f in range(424, 438):
    bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); tr = []
    for ch in (pip, rocky):
        ev = ch.body.evaluated_get(dg); me = ev.to_mesh(); mw = ch.body.matrix_world
        tr.append(BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])); ev.to_mesh_clear()
    print("OV", f, len(tr[0].overlap(tr[1])))
