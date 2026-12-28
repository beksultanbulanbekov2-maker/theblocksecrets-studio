@echo off
REM ===== TheBlockSecrets: SH21 + SH22 + SH23 - one click, three separate videos =====
REM Renders the three Shorts one after another on the RTX GPU (OptiX), 1080x1920.
REM Result: out\SH21.mp4, out\SH22.mp4, out\SH23.mp4 (three SEPARATE files).
REM If the window closes or the laptop restarts, run this file again - finished frames are skipped.
REM Do NOT let the laptop sleep while it runs (plug in the charger).
cd /d "%~dp0"
set "SH_NOPAUSE=1"
if not exist "%~dp0out" mkdir "%~dp0out"
for %%S in (SH21 SH22 SH23) do (
  echo.
  echo ================= %%S =================
  call "%~dp0%%S\RENDER_%%S.bat"
  if exist "%~dp0%%S\out\%%S.mp4" copy /y "%~dp0%%S\out\%%S.mp4" "%~dp0out\%%S.mp4" >nul
)
echo.
echo ================= RESULT =================
for %%S in (SH21 SH22 SH23) do (
  if exist "%~dp0out\%%S.mp4" (echo READY: out\%%S.mp4) else (echo NOT FINISHED: %%S - run RENDER_ALL.bat again)
)
pause
