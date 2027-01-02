@echo off
setlocal
cd /d "%~dp0"
title MS36 hook quick GPU test (3 frames)
set "KIT=%~dp0"
call "%KIT%engine\find_blender.bat"
if not defined BL goto noblender
if not exist "%BL%" goto noblender
echo Using Blender: "%BL%"
echo Rendering 3 test frames at final quality into the test folder (about 3-10 minutes)...
if exist "%KIT%render_status.txt" del /q "%KIT%render_status.txt"
if exist "%KIT%test\QUICK_TEST_RESULT.txt" del /q "%KIT%test\QUICK_TEST_RESULT.txt"
for %%I in (0 1 2) do "%BL%" -b --factory-startup --python-exit-code 3 -P "%KIT%engine\kit_ms36.py" -- quicktest %%I
echo.
if exist "%KIT%test\QUICK_TEST_RESULT.txt" (type "%KIT%test\QUICK_TEST_RESULT.txt") else (echo The quick test did not finish. Please send render_log.txt.)
echo Each test line should end with OK and name your GPU (OPTIX or CUDA). If it says CPU, the GPU is not being used.
echo.
echo Look at the pictures in the test folder. If they look right, run RENDER_MS36_HOOK.bat.
goto end
:noblender
echo Blender was not found. Install Blender 4.2 or newer from blender.org.
:end
echo.
if "%MS36_NOPAUSE%"=="" pause
endlocal
