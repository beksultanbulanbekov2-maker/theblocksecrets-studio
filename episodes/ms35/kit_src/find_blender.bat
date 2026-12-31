@echo off
rem Sets BL = path of blender.exe (Blender 4.2+ / 5.x). Override: set BLENDER=C:\path\to\blender.exe
set "BL="
if defined BLENDER if exist "%BLENDER%" set "BL=%BLENDER%"
if not defined BL for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("%ProgramW6432%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("%LOCALAPPDATA%\Programs\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("%ProgramFiles(x86)%\Steam\steamapps\common\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("C:\Program Files (x86)\Steam\steamapps\common\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for /d %%D in ("D:\SteamLibrary\steamapps\common\Blender*") do if exist "%%D\blender.exe" set "BL=%%D\blender.exe"
if not defined BL for %%X in (blender.exe) do if not "%%~$PATH:X"=="" set "BL=%%~$PATH:X"
if defined BL goto :eof
echo.
echo Blender 4.2 or newer was not found automatically.
echo Drag blender.exe onto this window (or type its full path) and press Enter:
set /p "BL="
if defined BL set "BL=%BL:"=%"
goto :eof
