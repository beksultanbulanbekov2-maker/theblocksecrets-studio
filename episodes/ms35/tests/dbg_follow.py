import sys, os
sys.path.insert(0, "/tmp/claude-0/s/085304137031/scratchpad/ms35")
os.environ["MS35_OCCQC"]="0"
import common as C, bpy
sys.argv=[sys.argv[0],"--","/tmp/x"]
src=open("/tmp/claude-0/s/085304137031/scratchpad/ms35/tests/smoke_api.py").read().split("reg = dict")[0]
exec(src)
B=C.build_block(dict(shots=["009","010"],build=build,kind="scene",name="smoke",act="A1",setup=None))
sp=B.perfs[0]
for f in (91,93,117):
    bpy.context.scene.frame_set(f); print(f, tuple(round(v,2) for v in B.cam.ob.location), tuple(round(v,2) for v in sp.P(f)), sp.Y(f), B.chars["steve"].arm.location[:])
from mathutils import Vector as V
for f in (93,):
    bpy.context.scene.frame_set(f); m=B.cam.ob.matrix_world; fw=m.to_quaternion()@V((0,0,-1))
    print("FWD", fw, "to steve", (V((0,2,1.2))-m.to_translation()).normalized(), "lens", B.cam.data.lens, "camobj", bpy.context.scene.camera.name)
    print([o.name for o in bpy.context.scene.objects if o.type=="CAMERA"])
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); co=B.cam.ob.matrix_world.to_translation()
d=(V((0,2,1.4))-co)
o=co.copy()
for i in range(6):
    hit,loc,n,idx,ob,mx=sc.ray_cast(dg,o,d.normalized(),distance=10)
    print("HIT",hit, ob.name if ob else None, tuple(round(v,2) for v in loc), ob.hide_render if ob else None)
    if not hit: break
    o=loc+d.normalized()*0.01

from mathutils import Vector as V
co=B.cam.ob.matrix_world.to_translation()
for o in sc.objects:
    if o.type!="MESH": continue
    bb=[o.matrix_world@V(c) for c in o.bound_box]
    mn=V((min(v.x for v in bb),min(v.y for v in bb),min(v.z for v in bb))); mx=V((max(v.x for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
    if all(mn[k]-0.5<co[k]<mx[k]+0.5 for k in range(3)): print("CONTAINS", o.name, tuple(round(v,1) for v in mn), tuple(round(v,1) for v in mx), o.hide_render)
C.setup_block_render(B,"preview", 320, 180)
sc.frame_set(93)
for tag, hide in (("none", []), ("norain", ["ms35_rain"]), ("nofog", ["ms35_fog"]), ("nograss", ["forest_grass"])):
    for o in sc.objects: o.hide_render = o.name in hide if o.name in ("ms35_rain","ms35_fog","forest_grass") else o.hide_render
    sc.render.filepath="/tmp/claude-0/s/085304137031/scratchpad/ms35/tests/dbg_%s.png"%tag; bpy.ops.render.render(write_still=True)
