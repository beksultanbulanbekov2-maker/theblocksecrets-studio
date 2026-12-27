import sys, bpy; sys.path.insert(0, "/tmp/claude-0/s/085304137031/scratchpad/ep")
from eng import *; import eng, shots_b
reset(); eng.SHOT_N = 144; shots_b.s10d(144)
setup_render(320, 180, 2) if False else None
S().frame_set(40); bpy.context.view_layer.update()
cam = S().camera; cp = cam.matrix_world.translation
near = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render: continue
    d = (o.matrix_world.translation - cp).length
    sc = max(o.matrix_world.to_scale())
    near.append((round(d, 1), o.name, round(sc, 2), [round(v, 1) for v in o.matrix_world.translation]))
near.sort(); [print(x) for x in near[:12]]
