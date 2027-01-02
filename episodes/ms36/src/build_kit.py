"""Build the self-contained MS36 HOOK TEST kit:  python3 build_kit.py
-> ms36/kit/MS36_HOOK_TEST_KIT/  +  /home/user/mc_build/deliver/MS36/MS36_HOOK_TEST_KIT.zip
Copies (never edits) the sources: ms36 acts/common/sets/vfx/cast/timeline/assets + the v52 engine modules/assets.
Sound: ms36/audio/MS36_hook_audio.ogg (coordinator's hook mix) if present + always the music-only fallback
(/home/user/musiclab/ms36/MS36_music.wav, 0-10 s -> OGG)."""
import os, shutil, subprocess, zipfile

D = os.path.dirname(os.path.abspath(__file__))          # .../scratchpad/ms36
SCR = os.path.dirname(D); V52 = os.path.join(SCR, "v52"); SRC = os.path.join(D, "kit_src")
K = os.path.join(D, "kit", "MS36_HOOK_TEST_KIT")
ZIP = "/home/user/mc_build/deliver/MS36/MS36_HOOK_TEST_KIT.zip"
MUSIC = "/home/user/musiclab/ms36/MS36_music.wav"
ENG = os.path.join(K, "engine"); EM = os.path.join(ENG, "ms36"); EV = os.path.join(ENG, "v52")
IGN = shutil.ignore_patterns("__pycache__", "*.pyc", "_*preview*.png", "*.blend1", "*.py", "*.log", "*.jpg")

if os.path.exists(K): shutil.rmtree(K)
os.makedirs(EM); os.makedirs(EV)

# ---- ms36 (the film): only the modules the hook blocks need
acts = sorted(f for f in os.listdir(D) if f.startswith("act_") and f.endswith(".py"))
assert acts == ["act_A.py", "act_H.py"], acts
for f in ["common.py", "sets36.py", "vfx36.py", "lib36.py", "quad.py", "perf36.py", "mkskin_ms36.py", "timeline.json"] + acts:
    shutil.copy2(os.path.join(D, f), EM)
shutil.copytree(os.path.join(D, "assets"), os.path.join(EM, "assets"), ignore=IGN)
for f in ("common.py", "timeline.json"):                   # doc strings name the storyboard's server path -> strip (copies only)
    p = os.path.join(EM, f); t = open(p, encoding="utf-8").read().replace("/home/user/mc_build/", "")
    open(p, "w", encoding="utf-8").write(t)

# ---- v52 (engine)
for f in ("core.py", "rig.py", "anim.py", "world.py", "s53.py", "mkskin53.py", "mkskin_ms35.py"):
    shutil.copy2(os.path.join(V52, f), EV)
shutil.copytree(os.path.join(V52, "assets"), os.path.join(EV, "assets"), ignore=IGN)

# ---- kit driver + helpers
shutil.copy2(os.path.join(SRC, "kit_ms36.py"), ENG)


def crlf(src, dst, bom=False):
    t = open(src, encoding="utf-8").read().replace("\r\n", "\n").replace("\n", "\r\n")
    open(dst, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(t)


crlf(os.path.join(SRC, "find_blender.bat"), os.path.join(ENG, "find_blender.bat"))
crlf(os.path.join(SRC, "keepawake.ps1"), os.path.join(ENG, "keepawake.ps1"))
crlf(os.path.join(SRC, "RENDER_MS36_HOOK.bat"), os.path.join(K, "RENDER_MS36_HOOK.bat"))
crlf(os.path.join(SRC, "QUICK_TEST.bat"), os.path.join(K, "QUICK_TEST.bat"))
crlf(os.path.join(SRC, "README_MS36_HOOK.txt"), os.path.join(K, "README_MS36_HOOK.txt"), bom=True)

# ---- sound
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", MUSIC, "-t", "10.0", "-map", "0:a", "-c:a", "libvorbis", "-q:a", "8",
                os.path.join(K, "MS36_music_hook.ogg")], check=True)
hook = os.path.join(D, "audio", "MS36_hook_audio.ogg")
if os.path.exists(hook): shutil.copy2(hook, K); print("hook audio: included", hook)
else: print("hook audio: NOT present -> the kit uses the music-only fallback")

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
for b in ("RENDER_MS36_HOOK.bat", "QUICK_TEST.bat", os.path.join("engine", "find_blender.bat")):
    raw = open(os.path.join(K, b), "rb").read()
    assert b"\n" not in raw.replace(b"\r\n", b""), b + " is not CRLF"

# ---- ZIP (one top folder MS36_HOOK_TEST_KIT)
os.makedirs(os.path.dirname(ZIP), exist_ok=True)
if os.path.exists(ZIP): os.remove(ZIP)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for r, _, fs in os.walk(K):
        for f in sorted(fs):
            p = os.path.join(r, f); z.write(p, os.path.relpath(p, os.path.dirname(K)))
n = sum(len(fs) for _, _, fs in os.walk(K))
print("kit", K, "files", n, "| zip", ZIP, "%.1f MB" % (os.path.getsize(ZIP) / 1e6))
