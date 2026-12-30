import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hook, bpy
from mathutils import Vector as V
hook.build_scene()
for f in (184, 190):
    bpy.context.scene.frame_set(f)
    a = bpy.data.objects["hb_arm"]; c = bpy.context.scene.camera
    print(f, "shoulder", tuple(round(x, 2) for x in a.matrix_world.translation), "tip", tuple(round(x, 2) for x in a.matrix_world @ V((0, 0, -1.65 * 1.3))), "cam", tuple(round(x, 2) for x in c.matrix_world.translation), "hb", tuple(round(x,2) for x in bpy.data.objects["herobrine"].location))
