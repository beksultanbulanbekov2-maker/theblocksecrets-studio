import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *; from rig import Char; from anim import Perf
import bpy
reset()
chars = []
for i, k in enumerate(["pip", "rocky", "grandpa", "kai", "bolt"]):
    c = Char(k, (i * 1.4 - 2.8, 0), 0); chars.append(c)
pp = Perf(chars[0], 60, (-2.8, 0), 0, 1); pp.walk(5, 50, (-2.8, -2.0))
pr = Perf(chars[1], 60, (-1.4, 0), 0, 2); pr.wave(5, 55, "R")
pg = Perf(chars[2], 60, (0, 0), 0, 3); pg.laugh(5, 55)
pk = Perf(chars[3], 60, (1.4, 0), 0, 4); pk.walk(5, 50, (3.4, 0), run=True)
pb = Perf(chars[4], 60, (2.8, 0), 0, 5); pb.turn(5, 25, 120)
for p in (pp, pr, pg, pk, pb): p.bake()
g = bpy.data.meshes.new("g"); g.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)])
go = link(bpy.data.objects.new("g", g)); go.data.materials.append(FLAT("gr",(110,170,80)))
sky(); sun((50, 0, -30))
cam = Cam(35); cam.at(1, (0.2, -9, 1.6), (0.2, 0, 0.9))
setup_render(960, 540, 12, motion_blur=0)
out = sys.argv[sys.argv.index("--") + 1]
for f in [int(x) for x in sys.argv[sys.argv.index("--") + 2].split(",")]:
    S().frame_set(f); S().render.filepath = f"{out}_{f:03d}.png"; bpy.ops.render.render(write_still=True)
