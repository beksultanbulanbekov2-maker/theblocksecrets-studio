"""Build the final self-contained MS35 RTX kit:  python3 build_kit.py
-> ms35/kit/MS35_RTX_KIT/  +  /home/user/mc_build/deliver/MS35/MS35_RTX_KIT.zip
Copies (never edits) the frozen sources: ms35 acts/common/sets/timeline/assets + the v52 engine modules/assets + hook2.py.
Kit-only patch (copied tree only): act_E.make_assets() imports PIL, which Windows Blender does not ship -> it now returns early
when its PNGs already exist (they are shipped in assets/bcde)."""
import os, shutil, subprocess, zipfile, re

D = os.path.dirname(os.path.abspath(__file__))          # .../scratchpad/ms35
SCR = os.path.dirname(D); V52 = os.path.join(SCR, "v52"); SRC = os.path.join(D, "kit_src")
K = os.path.join(D, "kit", "MS35_RTX_KIT")
ZIP = "/home/user/mc_build/deliver/MS35/MS35_RTX_KIT.zip"
ENG = os.path.join(K, "engine"); EM = os.path.join(ENG, "ms35"); EV = os.path.join(ENG, "v52")
IGN = shutil.ignore_patterns("__pycache__", "*.pyc", "_*preview*.png", "*.blend1", "*.py", "*.log", "*.jpg")

if os.path.exists(K): shutil.rmtree(K)
os.makedirs(EM); os.makedirs(os.path.join(EV, "hook_v2"))

# ---- ms35 (the film)
acts = sorted(f for f in os.listdir(D) if f.startswith("act_") and f.endswith(".py"))
for f in ["common.py", "sets35.py", "sets35_index.json", "timeline.json"] + acts:
    shutil.copy2(os.path.join(D, f), EM)
shutil.copytree(os.path.join(D, "assets"), os.path.join(EM, "assets"), ignore=IGN)

# kit-only patch: no PIL in Windows Blender
pe = os.path.join(EM, "act_E.py"); s = open(pe, encoding="utf-8").read()
old = "def make_assets():\n    from PIL import Image, ImageDraw\n"
assert old in s, "act_E.make_assets changed - update the kit patch"
new = ("def make_assets():\n"
       "    if os.path.exists(os.path.join(ASSET, \"drawing_eyes_heart.png\")) and all(\n"
       "            os.path.exists(os.path.join(ASSET, \"kaicam_%03d.png\" % i)) for i in range(60)):\n"
       "        return                                    # RTX kit: assets are shipped, PIL is not needed\n"
       "    from PIL import Image, ImageDraw\n")
open(pe, "w", encoding="utf-8").write(s.replace(old, new, 1))
need = ["drawing_eyes_heart.png"] + ["kaicam_%03d.png" % i for i in range(60)]
miss = [n for n in need if not os.path.exists(os.path.join(EM, "assets", "bcde", n))]
assert not miss, "act_E assets missing: %s" % miss[:5]

# ---- v52 (engine)
for f in ("core.py", "rig.py", "anim.py", "world.py", "s53.py", "h35.py", "h35v2.py", "mkskin53.py", "mkskin_ms35.py"):
    shutil.copy2(os.path.join(V52, f), EV)
shutil.copy2(os.path.join(V52, "hook_v2", "hook2.py"), os.path.join(EV, "hook_v2"))
shutil.copytree(os.path.join(V52, "assets"), os.path.join(EV, "assets"), ignore=IGN)

# ---- kit driver + helpers
shutil.copy2(os.path.join(SRC, "kit_ms35.py"), ENG)


def crlf(src, dst, bom=False):
    t = open(src, encoding="utf-8").read().replace("\r\n", "\n").replace("\n", "\r\n")
    open(dst, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(t)


crlf(os.path.join(SRC, "find_blender.bat"), os.path.join(ENG, "find_blender.bat"))
crlf(os.path.join(SRC, "keepawake.ps1"), os.path.join(ENG, "keepawake.ps1"))
crlf(os.path.join(SRC, "RENDER_MS35.bat"), os.path.join(K, "RENDER_MS35.bat"))
crlf(os.path.join(SRC, "QUICK_TEST.bat"), os.path.join(K, "QUICK_TEST.bat"))
crlf(os.path.join(SRC, "README_MS35.txt"), os.path.join(K, "README_MS35.txt"), bom=True)

# ---- audio + credits
A = os.path.join(D, "audio")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(A, "MS35_audio.wav"), "-map", "0:a", "-c:a", "libvorbis",
                "-q:a", "9", os.path.join(K, "MS35_audio.ogg")], check=True)
crlf(os.path.join(A, "credits.txt"), os.path.join(K, "credits.txt"), bom=True)
shutil.copy2(os.path.join(A, "asset_register.json"), K)

# ---- sanity: no server paths, no caches, bats are CRLF
bad = []
for r, ds, fs in os.walk(K):
    assert "__pycache__" not in r
    for f in fs:
        if f.endswith((".py", ".bat", ".txt", ".json", ".ps1")):
            t = open(os.path.join(r, f), encoding="utf-8", errors="replace").read()
            for pat in ("/tmp/claude", "scratchpad", "/home/user"):
                if pat in t: bad.append((os.path.relpath(os.path.join(r, f), K), pat))
print("server-path mentions:", bad if bad else "none")
for b in ("RENDER_MS35.bat", "QUICK_TEST.bat", os.path.join("engine", "find_blender.bat")):
    raw = open(os.path.join(K, b), "rb").read()
    assert b"\n" not in raw.replace(b"\r\n", b""), b + " is not CRLF"

# ---- ZIP (one top folder MS35_RTX_KIT)
os.makedirs(os.path.dirname(ZIP), exist_ok=True)
if os.path.exists(ZIP): os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for r, _, fs in os.walk(K):
        for f in sorted(fs):
            p = os.path.join(r, f); z.write(p, os.path.relpath(p, os.path.dirname(K)))
n = sum(len(fs) for _, _, fs in os.walk(K))
print("kit", K, "files", n, "| zip", ZIP, "%.1f MB" % (os.path.getsize(ZIP) / 1e6))
