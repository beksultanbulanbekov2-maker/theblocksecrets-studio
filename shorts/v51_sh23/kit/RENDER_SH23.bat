@echo off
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
if "%SH_NOPAUSE%"=="" if "%1"=="" pause
