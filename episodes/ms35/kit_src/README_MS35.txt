MS35 "We Went Looking for HEROBRINE" - RTX RENDER KIT
=====================================================
Video: 1920x1080, 24 fps, 12,516 frames = 8 min 41.5 s, with sound and captions.

WHAT TO DO
1. Right-click the ZIP > "Extract All". Do not run anything from inside the ZIP.
   Put the folder on a drive with at least 40 GB free space (the frames need about 20-30 GB).
2. (Optional, about 5-10 minutes) Double-click QUICK_TEST.bat. It renders 3 test frames into the "test" folder
   and shows how long one frame takes on your GPU. If the pictures look right, continue.
3. Double-click RENDER_MS35.bat.
   - It finds Blender 4.2 or newer by itself (5.2 is what we tested with).
     If it cannot find it, drag blender.exe onto the window and press Enter.
   - It renders all 12,516 frames into the "frames" folder (GPU: OptiX, otherwise CUDA).
   - The window title shows the progress: "frames done / 12516" and the time left (ETA).
   - The very first frame can take a few extra minutes (the GPU prepares itself). This is normal.
   - When every frame is ready, Blender builds the video by itself (no other program needed):
       out\MS35_FINAL.mp4          <- the video
       out\MS35_FINAL_backup.mkv   <- the same video in a second, safer file type (backup)
   - At the end the window says DONE.

HOW LONG IT TAKES (ESTIMATE)
- Final quality is 32 samples per pixel (adaptive) with the denoiser, plus fog, rain and motion blur.
  (Tested against 64 samples: no visible difference, about 25-30% faster.)
- On a mid-range RTX laptop GPU (for example RTX 4060 / 4070 Laptop) we expect about 7-20 seconds per frame.
  12,516 frames x 7-20 s = about 25-70 hours of rendering (about 1 to 3 days),
  plus about 1-2 hours at the end to build the two video files.
- Run QUICK_TEST.bat first: it shows the real seconds per frame on YOUR laptop.
- This is only an estimate. After the first few minutes the window title shows the real time left.

IMPORTANT
- Plug in the charger and keep it plugged in the whole time.
- Do not let the laptop sleep or shut down, and do not close the lid.
  Windows: Settings > System > Power > Screen and sleep > "When plugged in, put my device to sleep after" = Never.
  (The kit also asks Windows to stay awake while it works, but please set this too.)
- Do not close the black window until it says DONE.
- Windows Update restarts can stop it. That is OK - see below.

IF IT STOPS (power cut, restart, crash, window closed)
- Just double-click RENDER_MS35.bat again. Finished frames are kept; it continues from where it stopped.
- A frame that was cut off in the middle is rendered again automatically.
- If Blender crashes, the bat restarts it by itself (up to 8 times in a row).
- If the video building at the end was interrupted, run RENDER_MS35.bat again - it only rebuilds the video.

WHAT TO SEND BACK
- out\MS35_FINAL.mp4
- If something went wrong: render_log.txt (in this folder).
- Do not delete the "frames" folder until we confirm the video is OK (then you can delete it to free space).

FILES
RENDER_MS35.bat      the render (double-click)
QUICK_TEST.bat       optional 3-frame GPU test
MS35_audio.ogg       soundtrack (-14 LUFS)
credits.txt, asset_register.json   sound sources and licences
engine\              the scene code (ms35 = the film, v52 = the character / world engine); do not change anything here
