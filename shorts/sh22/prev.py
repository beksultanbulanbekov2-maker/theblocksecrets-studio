"""quick blocking preview: python3 prev.py EVERY W H SPP shot... -> prev/<shot>/ + prev/sheet_<shot>.jpg"""
import sys, os, subprocess, glob, re
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/../bpy52/bin/python"
ev, W, H, spp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]; ids = sys.argv[5:]
def run(sid):
    out = D + "/prev/" + sid; os.makedirs(out, exist_ok=True)
    for f in glob.glob(out + "/*.png"): os.remove(f)
    r = subprocess.run([B, D + "/render_shot.py", "--", sid, out, W, H, spp, "every=%d" % ev], capture_output=True, text=True)
    if "Traceback" in r.stdout + r.stderr: return sid, (r.stdout + r.stderr)[-2500:]
    fs = sorted(glob.glob(out + "/*.png")); cols = 8; w, h = int(W), int(H); rows = (len(fs) + cols - 1) // cols
    sh = Image.new("RGB", (cols * w, rows * h))
    for i, f in enumerate(fs):
        im = Image.open(f).convert("RGB"); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 60, 12], fill=(0, 0, 0)); dr.text((2, 1), sid + " " + os.path.basename(f)[1:-4], fill=(255, 255, 0))
        sh.paste(im, ((i % cols) * w, (i // cols) * h))
    sh.save(D + "/prev/sheet_%s.jpg" % sid, quality=82); return sid, "ok %d" % len(fs)
with ThreadPoolExecutor(2) as ex:
    for sid, msg in ex.map(run, ids): print(sid, msg, flush=True)
