import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import shots
reset(); g = shots.grandpa_seated(); gp = g["gp"]
S().frame_set(1); bpy.context.view_layer.update()
for a in (145, 35, -35, -145, 90, -90):
    g["rod"].rotation_euler = (R(a), 0, 0); bpy.context.view_layer.update()
    d = g["tip"].matrix_world.translation - g["rod"].matrix_world.translation
    front = V((math.sin(math.radians(shots.GROT)), -math.cos(math.radians(shots.GROT)), 0))
    print(a, "fwd %.2f up %.2f" % (d.dot(front) / d.length, d.z / d.length), tuple(round(v, 2) for v in g["tip"].matrix_world.translation))
print("hand", gp.hand(1), gp.hand(-1), "head", gp.headpos())
