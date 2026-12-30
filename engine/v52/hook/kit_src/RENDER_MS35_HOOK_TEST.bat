@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title MS35 HOOK TEST render - do not close, do not let the laptop sleep
set "BL="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("%ProgramFiles(x86)%\Steam\steamapps\common\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" set "BL=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined BL for %%X in (blender.exe) do if not "%%~$PATH:X"=="" set "BL=%%~$PATH:X"
if not defined BL (
  echo Blender 4.2 or newer was not found. Install it from blender.org, or drag blender.exe onto this window and press Enter:
  set /p BL=
)
echo Using: "%BL%"
"%BL%" -b --factory-startup -P "%~dp0render_MS35_HOOK.py" -- %*
echo.
if exist "%~dp0out\MS35_HOOK_TEST.mp4" (echo DONE: %~dp0out\MS35_HOOK_TEST.mp4) else (echo Not finished yet - run RENDER_MS35_HOOK_TEST.bat again, it continues where it stopped.)
if "%SH_NOPAUSE%"=="" pause
