"""qcscene.py OUT.jpg shot1 shot2 ... : 1 frame per second, 8 per row, labeled"""
import sys, os, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/../bpy52/bin/python"
out, shots = sys.argv[1], sys.argv[2:]
def run(sid):
    o = D + "/prev/" + sid; os.makedirs(o, exist_ok=True)
    for f in glob.glob(o + "/*.png"): os.remove(f)
    r = subprocess.run([B, D + "/render_shot.py", "--", sid, o, "320", "180", "3", "every=24"], capture_output=True, text=True)
    if "Traceback" in r.stdout + r.stderr: return sid + " ERROR\n" + (r.stdout + r.stderr)[-1500:]
    return sid + " ok"
with ThreadPoolExecutor(2) as ex:
    for msg in ex.map(run, shots): print(msg)
tiles = []
for sid in shots:
    for f in sorted(glob.glob(D + "/prev/" + sid + "/*.png")):
        im = Image.open(f).convert("RGB"); ImageDraw.Draw(im).text((3, 3), sid + " " + os.path.basename(f)[1:-4], fill=(255, 255, 0)); tiles.append(im)
cols = 8; rows = (len(tiles) + cols - 1) // cols
sh = Image.new("RGB", (cols * 320, rows * 180))
for i, im in enumerate(tiles): sh.paste(im, ((i % cols) * 320, (i // cols) * 180))
sh.save(out, quality=75); print("tiles", len(tiles))
