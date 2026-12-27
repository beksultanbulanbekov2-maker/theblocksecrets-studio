"""quick vertical preview: python3 prev.py OUTNAME every W H spp shot1 shot2 ... -> prev/OUTNAME.jpg (2 blender procs)"""
import sys, os, subprocess, glob, re, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = D + "/../bpy52/bin/python"
name, every, W, H, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; ids = sys.argv[6:]
out = D + "/prev/" + name; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
def run(sid):
    mode = f"every={every}" if not every.startswith("f") else "frames=" + every[1:]
    r = subprocess.run([B, D + "/render_shot.py", "--", sid, out, str(W), str(H), spp, mode], capture_output=True, text=True)
    if "Traceback" in r.stdout + r.stderr: print(sid, (r.stdout + r.stderr)[-2500:])
    return sid
with ThreadPoolExecutor(2) as ex: list(ex.map(run, ids))
fs = sorted(glob.glob(out + "/*.png")); cols = min(8, max(1, len(fs))); rows = (len(fs) + cols - 1) // cols
sh = Image.new("RGB", (cols * W, rows * H), (20, 20, 20))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); n = int(os.path.basename(f)[1:-4]); d = ImageDraw.Draw(im); d.rectangle([0, 0, 70, 12], fill=(0, 0, 0)); d.text((2, 1), f"{n} {n/24:.2f}s", fill=(255, 255, 0))
    sh.paste(im, ((i % cols) * W, (i // cols) * H))
sh.save(D + f"/prev/{name}.jpg", quality=85); print("sheet", name, len(fs))
