"""build kit/MS35_HOOK_TEST (self-contained) + ZIP"""
import os, shutil, subprocess, zipfile
D = os.path.dirname(os.path.abspath(__file__)); V52 = os.path.dirname(D)
K = os.path.join(D, "kit", "MS35_HOOK_TEST")
if os.path.exists(K): shutil.rmtree(K)
os.makedirs(os.path.join(K, "overlays"))
for f in ("core.py", "rig.py", "anim.py", "world.py", "s53.py", "h35.py", "mkskin53.py"): shutil.copy(os.path.join(V52, f), K)
shutil.copy(os.path.join(D, "hook.py"), K)
shutil.copytree(os.path.join(V52, "assets"), os.path.join(K, "assets"), ignore=shutil.ignore_patterns("*.ttf", "*.otf", "_*preview*.png"))
shutil.copy(os.path.join(D, "kit_src", "render_MS35_HOOK.py"), K)
shutil.copy(os.path.join(D, "kit_src", "RENDER_MS35_HOOK_TEST.bat"), K)
txt = open(os.path.join(D, "kit_src", "README_MS35_HOOK.txt"), encoding="utf-8").read().replace("\r\n", "\n").replace("\n", "\r\n")
open(os.path.join(K, "README_MS35_HOOK.txt"), "w", encoding="utf-8-sig", newline="").write(txt)
shutil.copy(os.path.join(D, "kit_src", "caption_next_morning.png"), os.path.join(K, "overlays"))
shutil.copy(os.path.join(D, "audio", "asset_register.json"), K)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(D, "audio", "hook_audio.wav"), "-c:a", "libvorbis", "-q:a", "9",
                os.path.join(K, "MS35_HOOK_audio.ogg")], check=True)
zp = "/home/user/mc_build/deliver/test/MS35_HOOK_TEST_RTX_KIT.zip"
os.makedirs(os.path.dirname(zp), exist_ok=True)
if os.path.exists(zp): os.remove(zp)
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(K):
        if "__pycache__" in r: continue
        for f in fs:
            p = os.path.join(r, f); z.write(p, os.path.relpath(p, os.path.dirname(K)))
print("kit", K, "zip", zp, "%.1f MB" % (os.path.getsize(zp) / 1e6))
