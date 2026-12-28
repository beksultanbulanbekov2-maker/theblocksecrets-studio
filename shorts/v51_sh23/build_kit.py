"""build kit/SH23/ (self-contained folder) + kit/SH23_RTX_KIT.zip"""
import os, shutil, subprocess, zipfile, glob, json
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, "kit", "SH23")
shutil.rmtree(K, ignore_errors=True); os.makedirs(K + "/engine"); os.makedirs(K + "/overlays")
shutil.copytree(D + "/assets", K + "/engine/assets")
for f in ("sh23.py", "core.py", "rig.py", "anim.py", "world.py", "calib.json", "calib_bend.json"): shutil.copy(os.path.join(D, f), K + "/engine/")
for f in glob.glob(D + "/overlays/*.png"): shutil.copy(f, K + "/overlays/")
shutil.copy(D + "/overlays.json", K + "/overlays/overlays.json")
shutil.copy(D + "/kitsrc/render_SH23.py", K + "/")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", D + "/audio/SH23_audio.wav", "-c:a", "libvorbis", "-q:a", "9", K + "/SH23_audio.ogg"], check=True)
bat = r'''@echo off
REM ===== SH23 "He Thought He Caught a GIANT Fish" - RTX render (OptiX GPU) - vertical Short 1080x1920, 636 frames =====
cd /d "%~dp0"
set BLENDER=
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set BLENDER="%%D\blender.exe"
if not defined BLENDER if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" set BLENDER="%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined BLENDER for /f "delims=" %%B in ('where blender 2^>nul') do set BLENDER="%%B"
if not defined BLENDER (
  echo Blender 4.2+ was not found. Edit this file and set BLENDER to your blender.exe path.
  pause
  exit /b 1
)
echo Using %BLENDER%
echo [1/2] Rendering frames into SH23\frames (finished frames are skipped - you can stop and run again any time)
echo [2/2] Then SH23\out\SH23.mp4 is built.  Do NOT close this window or let the laptop sleep until it says VIDEO DONE.
%BLENDER% -b --factory-startup -P "%~dp0render_SH23.py" -- 48
echo.
echo DONE: out\SH23.mp4
if "%1"=="" pause
'''
open(K + "/RENDER_SH23.bat", "w", newline="\r\n").write(bat)
open(K + "/README.txt", "w", newline="\r\n").write('''SH23 - "He Thought He Caught a GIANT Fish" - RTX kit (Blender 4.2 or newer, 5.2 tested)
1. Keep this whole SH23 folder together (engine, overlays, SH23_audio.ogg, render_SH23.py).
2. Double-click RENDER_SH23.bat. It finds Blender (Program Files\\Blender Foundation\\Blender*, Steam, or PATH).
3. Frames go to SH23\\frames\\f0001.png ... f0636.png (1080x1920, 48 samples + denoise, OptiX GPU; CUDA/HIP/CPU fallback).
   If the window closes or the laptop restarts, just run the bat again - finished frames are skipped.
4. When all frames exist, the video is built in Blender itself: SH23\\out\\SH23.mp4 (H.264 + AAC, 24 fps, 26.5 s).
   While it builds, do NOT close the window and do NOT let the laptop sleep - otherwise the MP4 is broken.
   If the MP4 does not open: delete it and run the bat again (frames are kept, only the MP4 is rebuilt).
Expected time on an RTX laptop: about 3-6 s per frame -> roughly 35-60 minutes for 636 frames.
''')
z = os.path.join(D, "kit", "SH23_RTX_KIT.zip")
if os.path.exists(z): os.remove(z)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for root, _, fs in os.walk(K):
        if "__pycache__" in root or "/frames" in root or "/out" in root: continue
        for f in fs: p = os.path.join(root, f); zf.write(p, os.path.relpath(p, os.path.dirname(K)))
print("KIT", z, round(os.path.getsize(z) / 1e6, 2), "MB")
