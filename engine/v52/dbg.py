import sys; sys.argv=['x','--','a','1','96','54','1']
exec(open('h35v2.py').read().split("if __name__")[0])
reset(); scene1(); setup_render(960,540,1,1,12,motion_blur=0.0,persistent=False)
from bpy_extras.object_utils import world_to_camera_view
sc=S(); ob=bpy.data.objects['herobrine']; print(ob.location, ob.dimensions)
from mathutils import Vector
for z in (0.5,1.5,2.4): print(world_to_camera_view(sc, sc.camera, Vector((-5.5,16.5,z))))
# raycast from cam to herobrine
dg=bpy.context.evaluated_depsgraph_get(); o=sc.camera.matrix_world.translation; t=Vector((-5.5,16.5,1.9))
hit=sc.ray_cast(dg,o,(t-o).normalized(),distance=(t-o).length); print(hit[0], hit[1], hit[4].name if hit[0] else None)
bpy.context.view_layer.update()
for z in (0.5,1.5,2.4): print('v',world_to_camera_view(sc, sc.camera, Vector((-5.5,16.5,z))))
