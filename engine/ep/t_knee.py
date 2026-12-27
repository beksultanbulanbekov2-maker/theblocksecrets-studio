import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import eng
reset(); eng.SHOT_N = 60
plaza_set("day", seed=4)
v = Char("vinn", (-6, 0, 0), 90); rest(v, 1); locomote(v, 1, 60, [(-8, 0, 0), (8, 0, 0)], run=True)
b = Char("blaze", (-6, 3, 0), 90); rest(b, 1); locomote(b, 1, 60, [(-6, 3, 0), (2, 3, 0)], run=False)
cam = Cam(40, fstop=8); cam.at(1, (-3, -12, 2.2), (-3, 1.5, 2.0)); cam.at(60, (3, -12, 2.2), (3, 1.5, 2.0))
render_frames(sys.argv[-1], 0, 640, 360, 12, 60, only=[16, 19, 22, 25, 28, 31])
