import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import shots
reset(); shots.SHOTS[7][2](42)
for f in (1, 30):
    S().frame_set(f); bpy.context.view_layer.update()
    for o in S().objects:
        if o.name.startswith("lid"): print(f, o.name, [round(v, 2) for v in o.matrix_world.translation], [round(math.degrees(v)) for v in o.rotation_euler], o.hide_render, len(o.children))
