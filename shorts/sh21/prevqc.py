"""Rule-10 QC render: every 12th frame of the whole short at 360x640 4spp (2 parallel procs) + contact sheets.
usage: python3 qc.py [every=12] [W=360] [H=640] [spp=4] [shot ids...]
-> q05/fXXXXX.png (global frame numbers), q05/sheet_XX.jpg (8x3 grid with frame numbers + time)"""
import os, sys, re, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, "..", "bpy52", "bin", "python")
a = sys.argv[1:]; every = int(a[0]) if a else 12; W = int(a[1]) if len(a) > 1 else 360; H = int(a[2]) if len(a) > 2 else 640; spp = a[3] if len(a) > 3 else "4"
ids = re.findall(r'\("(s\d\d[a-z]?)", *[\d.]+, *s', open(os.path.join(D, "shots.py")).read())
only = a[4:] or ids
out = os.path.join(D, os.environ.get("QCOUT", "q05")); os.makedirs(out, exist_ok=True)
def run(sid):
    r = subprocess.run([B, os.path.join(D, "render_shot.py"), "--", sid, out, str(W), str(H), spp, f"every={every}"], capture_output=True, text=True)
    bad = "Traceback" in r.stdout + r.stderr
    open(os.path.join(out, f"log_{sid}.txt"), "w").write((r.stdout + r.stderr)[-6000:])
    return sid, bad
with ThreadPoolExecutor(2) as ex:
    for sid, bad in ex.map(run, only): print(sid, "ERROR (see log)" if bad else "ok", flush=True)
fs = sorted(glob.glob(os.path.join(out, "f*.png"))); cols, rows = 8, 3; tw, th = 240, int(240 * H / W)
for k in range(0, len(fs), cols * rows):
    sh = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
    for i, f in enumerate(fs[k:k + cols * rows]):
        im = Image.open(f).convert("RGB").resize((tw, th)); n = int(os.path.basename(f)[1:-4])
        dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 92, 14], fill=(0, 0, 0)); dr.text((3, 2), f"{n} {n / 24:.1f}s", fill=(255, 255, 0))
        sh.paste(im, ((i % cols) * tw, (i // cols) * th))
    sh.save(os.path.join(out, "sheet_%02d.jpg" % (k // (cols * rows))), quality=85)
print("frames", len(fs), "sheets", (len(fs) + cols * rows - 1) // (cols * rows))
