import os, json, glob, subprocess
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(D + "/audio/timeline.json")); N = TL["frames"]
order = open(D + "/../kitep/DOOMSDAY_EP1_RTX_KIT/engine/shots.txt").read().split()
avail = {}
for s in order:
    for p in glob.glob(D + f"/prev/{s}/f*.png"): avail[int(os.path.basename(p)[1:6])] = p
keys = sorted(avail); out = D + "/prev/anim"; os.makedirs(out, exist_ok=True)
subs = [(s["f0"], s["f1"], Image.open(D + "/kitov/" + s["img"]).resize((640, 360))) for s in TL["subs"]]
ovs = [(o["f0"], o["f1"], Image.open(D + "/kitov/" + o["img"]).resize((640, 360))) for o in TL["overlays"]]
vig = Image.open(D + "/kitov/vignette.png").resize((640, 360))
import bisect
lst = open(out + "/list.txt", "w"); k = 0
for f in range(1, N + 1, 12):           # 2 images per second
    i = bisect.bisect_right(keys, f) - 1; src = avail[keys[max(i, 0)]]
    im = Image.open(src).convert("RGBA").resize((640, 360)); im.alpha_composite(vig)
    for f0, f1, o in subs + ovs:
        if f0 <= f < f1: im.alpha_composite(o)
    p = out + "/a%05d.jpg" % k; im.convert("RGB").save(p, quality=88); lst.write(f"file '{p}'\nduration 0.5\n"); k += 1
lst.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + "/list.txt", "-i", D + "/audio/soundtrack.wav",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", "-crf", "26", "-c:a", "aac", "-b:a", "160k", "-shortest",
                "/home/user/mc_build/deliver/DOOMSDAY_EP1/DOOMSDAY_EP1_ANIMATIC_preview.mp4"], check=True)
print("frames", k, "missing-before", keys[0])
