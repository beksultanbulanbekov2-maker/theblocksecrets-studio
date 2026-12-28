@echo off
REM ===== SH22 "Low IQ vs High IQ vs GRANDPA IQ" - RTX render (OptiX GPU) - vertical Short 1080x1920 =====
REM Finished frames are skipped: if the window closes or the laptop restarts, just run this file again.
REM While "assembling MP4" runs, do NOT close the window and do NOT let the laptop sleep.
cd /d "%~dp0"
set "BL="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" set "BL=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined BL if exist "%ProgramFiles%\Steam\steamapps\common\Blender\blender.exe" set "BL=%ProgramFiles%\Steam\steamapps\common\Blender\blender.exe"
if not defined BL for /f "delims=" %%B in ('where blender.exe 2^>nul') do set "BL=%%B"
if not defined BL (
  echo Blender 4.2 or newer was not found. Install Blender or edit this file: set "BL=C:\path\to\blender.exe"
  pause
  exit /b 1
)
echo Using "%BL%"
"%BL%" -b --factory-startup -P "%~dp0render_SH22.py"
if exist "%~dp0out\SH22.mp4" (echo DONE: out\SH22.mp4) else (echo Not finished yet - run RENDER_SH22.bat again.)
