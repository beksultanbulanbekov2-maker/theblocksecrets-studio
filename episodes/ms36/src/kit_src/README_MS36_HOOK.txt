MS36 "The Enderman Who Was Afraid of Water" - HOOK TEST RENDER KIT (first 10 seconds)
=====================================================================================
Video: 1920x1080, 24 fps, 240 frames = 10.0 s, with sound and the "3 DAYS EARLIER" caption.
Shots: 001 storm + waterfall wide, 002 Ender's hand sizzles in the rain, 003 his eyes, 004 black card,
005 first 2 s of the sunny meadow.

WHAT TO DO
1. Right-click the ZIP > "Extract All". Do not run anything from inside the ZIP.
   About 1 GB of free space is enough.
2. (Optional, a few minutes) Double-click QUICK_TEST.bat. It renders 3 test frames into the "test" folder
   and shows how long one frame takes on your GPU.
3. Double-click RENDER_MS36_HOOK.bat.
   - It finds Blender 4.2 or newer by itself (5.2 is what we tested with).
     If it cannot find it, drag blender.exe onto the window and press Enter.
   - It renders the 240 frames into the "frames" folder (GPU: OptiX, otherwise CUDA).
   - The window title shows the progress and the time left.
   - The very first frame can take a few extra minutes (the GPU prepares itself). This is normal.
   - Then Blender builds the video by itself:
       out\MS36_HOOK_TEST.mp4          <- the video
       out\MS36_HOOK_TEST_backup.mkv   <- the same video, backup file type
   - At the end the window says DONE.

HOW LONG IT TAKES (ESTIMATE)
- Same final quality as the MS35 kit: 32 samples per pixel (adaptive) + denoiser, rain, mist and motion blur.
- On an RTX laptop GPU we expect roughly 7-20 seconds per frame -> about 30-80 minutes for the 240 frames,
  plus a minute or two to build the video. QUICK_TEST.bat shows the real time per frame on your laptop.

IMPORTANT
- Keep the charger plugged in and do not let the laptop sleep until the window says DONE.
- If it stops for any reason, just double-click RENDER_MS36_HOOK.bat again - finished frames are kept.

WHAT TO SEND BACK
- out\MS36_HOOK_TEST.mp4
- If something went wrong: render_log.txt (in this folder).

FILES
RENDER_MS36_HOOK.bat   the render (double-click)
QUICK_TEST.bat         optional 3-frame GPU test
MS36_hook_audio.ogg    hook sound mix (if this file is missing, MS36_music_hook.ogg = music only is used)
MS36_music_hook.ogg    music only, first 10 s (fallback)
engine\                the scene code (ms36 = this film, v52 = the character / world engine); do not change anything here
