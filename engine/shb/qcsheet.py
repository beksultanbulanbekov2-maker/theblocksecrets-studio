"""usage: qcsheet.py SHOT [every] -> renders preview frames and makes prev/sheet_SHOT.jpg"""
import sys, os, subprocess, glob, re
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/../bpy52/bin/python"
sid = sys.argv[1]; every = int(sys.argv[2]) if len(sys.argv) > 2 else 12
out = D + "/prev/" + sid; os.makedirs(out, exist_ok=True)
for f in glob.glob(out + "/*.png"): os.remove(f)
r = subprocess.run([B, D + "/render_shot.py", "--", sid, out, "384", "216", "3", "every=%d" % every], capture_output=True, text=True)
if "Traceback" in r.stdout + r.stderr:
    print((r.stdout + r.stderr)[-2500:]); sys.exit(1)
fs = sorted(glob.glob(out + "/*.png")); cols = 6; rows = (len(fs) + cols - 1) // cols
sh = Image.new("RGB", (cols * 384, rows * 216))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); ImageDraw.Draw(im).text((4, 4), os.path.basename(f)[1:-4], fill=(255, 255, 0))
    sh.paste(im, ((i % cols) * 384, (i // cols) * 216))
sh.save(D + "/prev/sheet_%s.jpg" % sid, quality=80); print("sheet", sid, len(fs))
