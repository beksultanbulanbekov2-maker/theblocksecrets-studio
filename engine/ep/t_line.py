import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eng import *
reset(); world_sky("day"); sun()
ground(80, (120, 160, 90))
kinds = ["kid", "cit0", "vinn", "blaze", "frost", "zephyr", "oldvinn", "grim", "man"]
cs = []
for i, k in enumerate(kinds):
    c = Char(k, (-12 + i * 3, 0, 0), scale=0.9 if k == "kid" else 1.0, cit=1); cs.append(c)
    rest(c, 1)
pose(cs[2], 1, armR=(0, -150, 0), legL=(25, 0, 0))
locomote(cs[3], 1, 40, [(-3, 0, 0), (-3, -6, 0)], run=True)
cam = Cam(28); cam.at(1, (0, -26, 5), (0, 0, 2.6))
S().frame_set(8)
setup_render(960, 400, 8, 40); S().render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
