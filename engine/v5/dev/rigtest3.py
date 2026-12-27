import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *; from rig import Char; from anim import Perf
import bpy
reset()
a = Char("rocky", (-1.6, 0.6), 20); b = Char("pip", (-1.0, -0.6), 90)
pa = Perf(a, 60, (-1.6, 0.6), 20, 2); pa.wave(5, 55, "R")
pb = Perf(b, 60, (-1.0, -0.6), 90, 1); pb.walk(3, 58, (1.2, -0.6))
pa.bake(); pb.bake()
g = bpy.data.meshes.new("g"); g.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)])
go = link(bpy.data.objects.new("g", g)); go.data.materials.append(FLAT("gr",(110,170,80)))
sky(); sun((50, 0, -30))
cam = Cam(40); cam.at(1, (-0.6, -4.6, 1.1), (-0.6, 0, 0.8))
setup_render(960, 540, 12, motion_blur=0)
out = sys.argv[sys.argv.index("--") + 1]
for f in [int(x) for x in sys.argv[sys.argv.index("--") + 2].split(",")]:
    S().frame_set(f); S().render.filepath = f"{out}_{f:03d}.png"; bpy.ops.render.render(write_still=True)
