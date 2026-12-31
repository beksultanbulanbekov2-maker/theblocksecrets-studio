import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import sets35 as K
from core import *
import world as W
from h35 import night_sky, plight
from mathutils import Vector as V
reset(); W.STYLE53 = True
vx = W.Vox(); W.ground(vx, -3, 3, -3, 3, "planks"); vx.build("floor")
c1 = K.compass_prop("cmpA"); c1["root"].location = (-0.11, 0, 0.0); c1["needle"].rotation_euler = (0, 0, 0.6)
c2 = K.compass_prop("cmpB", open_lid=-1.9, cord=False); c2["root"].location = (0.11, 0, 0.0); c2["needle"].rotation_euler = (0, 0, -0.4)
night_sky(zen=(30, 34, 44), hor=(60, 64, 74), light=1.0, stars=False); plight((0.1, -0.4, 0.6), 6, (230, 235, 255), 0.2)
d = bpy.data.cameras.new("c"); d.lens = 50; o = link(bpy.data.objects.new("c", d)); bpy.context.scene.camera = o
o.location = (0.0, -0.42, 0.33); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V((0, 0.04, 0.03)) - V(o.location)).to_track_quat("-Z", "Y")
setup_render(960, 540, 32, 1, 1, motion_blur=0, persistent=False)
bpy.context.scene.render.filepath = sys.argv[sys.argv.index("--") + 1]; bpy.ops.render.render(write_still=True)
