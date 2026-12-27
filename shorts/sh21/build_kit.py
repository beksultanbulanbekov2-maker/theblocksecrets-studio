"""usage: python3 build_kit.py SHID TITLE  (run inside the short's folder after mixdown)
-> kit/<SHID>_RTX_KIT/ + kit/<SHID>_RTX_KIT.zip  (one ZIP, OGG audio)"""
import os, sys, re, shutil, subprocess, json, zipfile
D = os.path.dirname(os.path.abspath(__file__)); SHID = sys.argv[1]; TITLE = sys.argv[2] if len(sys.argv) > 2 else SHID
K = os.path.join(D, "kit", f"{SHID}_RTX_KIT"); shutil.rmtree(K, ignore_errors=True); os.makedirs(K + "/engine")
for f in ("eng.py", "sets.py", "cast.py", "shots.py", "sh21lib.py", "render_shot.py"):
    shutil.copy(os.path.join(D, f), K + "/engine/")
shutil.copytree(os.path.join(D, "assets"), K + "/engine/assets")
if os.path.isdir(os.path.join(D, "vo")) and os.path.exists(os.path.join(D, "vo", "lines.json")):
    os.makedirs(K + "/engine/vo"); shutil.copy(os.path.join(D, "vo", "lines.json"), K + "/engine/vo/")
ids = re.findall(r'\("(s\d\d[a-z]?)", *[\d.]+, *s', open(os.path.join(D, "shots.py")).read())
open(K + "/engine/shots.txt", "w").write("\n".join(ids) + "\n")
shutil.copytree(os.path.join(D, "kitov"), K + "/overlays")
shutil.copy(os.path.join(D, "assemble_ep.py"), K + "/")
tl = json.load(open(os.path.join(D, "audio", "timeline.json"))); json.dump(tl, open(K + "/timeline.json", "w"))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(D, "audio", "soundtrack.wav"), "-c:a", "libvorbis", "-q:a", "9", K + "/soundtrack.ogg"], check=True)
nfr = tl["frames"]
bat = f"""@echo off
REM ===== {TITLE} ({SHID}) - RTX render (OptiX) - vertical Short 1080x1920 =====
REM Edit the next line if Blender is installed somewhere else:
set BLENDER="C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe"
set W=1080
set H=1920
set SPP=64
cd /d "%~dp0"
if not exist frames mkdir frames
echo [1/3] Rendering {len(ids)} shots ({nfr} frames) on the GPU. Finished frames are skipped,
echo       so you can close this window and run it again any time - it continues.
for /f %%s in (engine\\shots.txt) do (
  echo ---- shot %%s ----
  %BLENDER% -b --factory-startup -P engine\\render_shot.py -- %%s "%~dp0frames" %W% %H% %SPP%
)
echo [2/3] Building {SHID}.mp4 (post FX, text, music, sound)...  DO NOT close this window or sleep the laptop now.
%BLENDER% -b --factory-startup -P assemble_ep.py -- "%~dp0frames" "%~dp0{SHID}.mp4" 1080 1920
echo [3/3] Building the light 720p version...
%BLENDER% -b --factory-startup -P assemble_ep.py -- "%~dp0frames" "%~dp0{SHID}_720p.mp4" 720 1280
echo.
echo DONE: {SHID}.mp4 and {SHID}_720p.mp4 are in this folder.
pause
"""
open(K + f"/RENDER_{SHID}.bat", "w", newline="\r\n").write(bat)
open(K + "/README.txt", "w", newline="\r\n").write(f"""{TITLE} ({SHID}) - RTX kit
1. Extract the whole ZIP to a folder (e.g. Desktop).
2. Double-click RENDER_{SHID}.bat  (Blender 5.2 path is on line 4 - edit it if Blender is elsewhere).
3. Frames go to the 'frames' folder; if the window closes or the laptop restarts, run the bat again - finished frames are skipped.
4. While step [2/3] (building the MP4) runs, do NOT close the window and do NOT let the laptop sleep - otherwise the MP4 is broken.
   If the MP4 does not open: delete it and run the bat again (frames are kept, only the MP4 is rebuilt).
5. Result: {SHID}.mp4 (1080x1920) and {SHID}_720p.mp4 (light, for phone).
""")
z = K + ".zip"
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, _, fs in os.walk(K):
        for f in fs:
            if "__pycache__" in root: continue
            p = os.path.join(root, f); zf.write(p, os.path.relpath(p, os.path.dirname(K)))
print("KIT", z, round(os.path.getsize(z) / 1e6, 1), "MB", "shots", len(ids), "frames", nfr)
