@echo off
setlocal
cd /d "%~dp0"
title MS36 hook test render - keep this window open
set "KIT=%~dp0"
call "%KIT%engine\find_blender.bat"
if not defined BL goto noblender
if not exist "%BL%" goto noblender
echo Using Blender: "%BL%"
echo.
echo MS36 HOOK TEST - 240 frames (10 seconds) at 1920x1080. See README_MS36_HOOK.txt.
echo Keep the charger plugged in. Do not close this window. Do not let the laptop sleep.
echo If it stops for any reason, just run RENDER_MS36_HOOK.bat again - it continues where it stopped.
echo.
rem keep Windows awake while this window works (does not change your power settings)
echo awake> "%KIT%engine\awake.flag"
start "" /min powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%KIT%engine\keepawake.ps1" -Flag "%KIT%engine\awake.flag" >nul 2>&1
set FAILS=0
set "MS36_KIT_DEVICE="

:renderloop
call :countframes
set BEFORE=%CNT%
if exist "%KIT%render_status.txt" del /q "%KIT%render_status.txt"
"%BL%" -b --factory-startup --python-exit-code 3 -P "%KIT%engine\kit_ms36.py" -- render
set "ST="
if exist "%KIT%render_status.txt" set /p ST=<"%KIT%render_status.txt"
if "%ST%"=="DONE" goto assemble
if "%ST%"=="ERROR_OLD_BLENDER" goto oldblender
if "%ST%"=="MORE" goto nextblock
call :countframes
if %CNT% GTR %BEFORE% set FAILS=0
set /a FAILS+=1
if %FAILS% GEQ 3 set "MS36_KIT_DEVICE=CPU"
if %FAILS% GEQ 3 echo GPU render failed 3 times in a row - trying this part on the CPU (slower).
if %FAILS% GEQ 8 goto stuck
echo.
echo Blender stopped unexpectedly (attempt %FAILS% of 8). Restarting in 15 seconds...
timeout /t 15 /nobreak >nul
goto renderloop

:nextblock
set FAILS=0
set "MS36_KIT_DEVICE="
goto renderloop

:assemble
set AF=0
:asmloop
echo.
echo All frames are rendered. Building out\MS36_HOOK_TEST.mp4 (and a backup out\MS36_HOOK_TEST_backup.mkv) ...
if exist "%KIT%render_status.txt" del /q "%KIT%render_status.txt"
"%BL%" -b --factory-startup --python-exit-code 3 -P "%KIT%engine\kit_ms36.py" -- assemble
set "ST="
if exist "%KIT%render_status.txt" set /p ST=<"%KIT%render_status.txt"
if "%ST%"=="ASSEMBLED" goto done
if "%ST%"=="MORE" goto renderloop
set /a AF+=1
if %AF% GEQ 3 goto stuck
echo Building the video failed (attempt %AF% of 3). Trying again in 15 seconds...
timeout /t 15 /nobreak >nul
goto asmloop

:done
if exist "%KIT%engine\awake.flag" del /q "%KIT%engine\awake.flag"
title MS36 HOOK TEST DONE
echo.
echo ==========================================================
echo  DONE:  %KIT%out\MS36_HOOK_TEST.mp4
echo  Please send this file back:  out\MS36_HOOK_TEST.mp4
echo ==========================================================
goto end

:stuck
if exist "%KIT%engine\awake.flag" del /q "%KIT%engine\awake.flag"
echo.
echo The render stopped several times in a row. Your finished frames are saved.
echo Please restart the laptop and run RENDER_MS36_HOOK.bat again.
echo If it still stops, send render_log.txt (in this folder).
goto end

:oldblender
echo.
echo This Blender is too old. Please install Blender 4.2 or newer (5.2 recommended) from blender.org.
goto end

:noblender
echo.
echo Blender was not found. Install Blender 4.2 or newer from blender.org and run this file again.
goto end

:countframes
set CNT=0
for /f %%N in ('dir /b /a-d "%KIT%frames\g*.png" 2^>nul ^| find /c /v ""') do set CNT=%%N
goto :eof

:end
if exist "%KIT%engine\awake.flag" del /q "%KIT%engine\awake.flag"
echo.
if "%MS36_NOPAUSE%"=="" pause
endlocal
