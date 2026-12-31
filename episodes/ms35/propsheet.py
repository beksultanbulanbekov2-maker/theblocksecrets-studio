"""prop check still: compass (closed + open lid), amber lantern, white lamp, minecart.  python propsheet.py -- OUT.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import sets35 as K
from core import *
import world as W
from h35 import night_sky, plight
reset(); W.STYLE53 = True
vx = W.Vox(); W.ground(vx, -6, 6, -4, 8, "planks"); vx.build("floor")
c1 = K.compass_prop("cmpA"); c1["root"].location = (-0.18, 0, 0.0); c1["needle"].rotation_euler = (0, 0, 0.6)
c2 = K.compass_prop("cmpB", open_lid=-1.9); c2["root"].location = (0.18, 0, 0.0); c2["needle"].rotation_euler = (0, 0, -0.4)
K.amber_lantern("lanA", (-0.9, 0.8, 1.0), 1.0, 9.0, 8, 0.3)
K.white_lamp("lampW", (0.9, 0.8, 0.0), 8, 10)
K.minecart("cart", (0.0, 2.6, 0.0), 30)
night_sky(zen=(30, 34, 44), hor=(60, 64, 74), light=1.0, stars=False)
plight((0.5, -1.0, 1.5), 40, (230, 235, 255), 0.5)

d = bpy.data.cameras.new("c"); d.lens = 35; o = link(bpy.data.objects.new("c", d)); S_ = bpy.context.scene; S_.camera = o
from mathutils import Vector as V
o.location = (0.0, -1.2, 0.9); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V((0, 0.9, 0.25)) - V(o.location)).to_track_quat("-Z", "Y")
setup_render(960, 540, 32, 1, 1, motion_blur=0, persistent=False)
S_.render.filepath = sys.argv[sys.argv.index("--") + 1]; bpy.ops.render.render(write_still=True)
