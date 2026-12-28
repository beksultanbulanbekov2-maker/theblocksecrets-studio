"""build kit/SH21/ (self-contained): engine + scene + assets + overlays (dedup) + OGG audio + render_SH21.py + bat + README"""
import os, shutil, hashlib, json, subprocess
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, "kit", "SH21")
if os.path.exists(K): shutil.rmtree(K)
os.makedirs(os.path.join(K, "overlays"))
for f in ("core.py", "rig.py", "anim.py", "world.py", "sh21.py"):
    shutil.copy(os.path.join(D, f), K)
shutil.copytree(os.path.join(D, "assets"), os.path.join(K, "assets"), ignore=shutil.ignore_patterns("*.ttf", "*.otf"))
for f in ("render_SH21.py", "RENDER_SH21.bat", "README_SH21.txt"):
    shutil.copy(os.path.join(D, "kit_src", f), K)
# overlays: identical consecutive frames -> one strip
from PIL import Image
runs = []; prev = None; cache = {}
for g in range(1, 829):
    im = Image.open(os.path.join(D, "ov", "o%04d.png" % g))
    if im.getchannel("A").getbbox() is None:
        prev = None; continue
    h = hashlib.md5(im.tobytes()).hexdigest()
    if h not in cache:
        fn = "c%03d.png" % len(cache); cache[h] = fn
        im.save(os.path.join(K, "overlays", fn), optimize=True)
    fn = cache[h]
    if prev == h and runs and runs[-1][0] + runs[-1][1] == g: runs[-1][1] += 1
    else: runs.append([g, 1, fn])
    prev = h
json.dump(runs, open(os.path.join(K, "overlays", "overlays.json"), "w"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(D, "audio", "SH21_audio.wav"), "-c:a", "libvorbis", "-q:a", "9",
                os.path.join(K, "SH21_audio.ogg")], check=True)
for p in ("__pycache__",):
    shutil.rmtree(os.path.join(K, p), ignore_errors=True)
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(K) for f in fs)
print("kit", K, "unique overlays", len(cache), "strips", len(runs), "size %.1f MB" % (tot / 1e6))
