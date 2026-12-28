SH23 - "He Thought He Caught a GIANT Fish" - RTX kit (Blender 4.2 or newer, 5.2 tested)
1. Keep this whole SH23 folder together (engine, overlays, SH23_audio.ogg, render_SH23.py).
2. Double-click RENDER_SH23.bat. It finds Blender (Program Files\Blender Foundation\Blender*, Steam, or PATH).
3. Frames go to SH23\frames\f0001.png ... f0636.png (1080x1920, 48 samples + denoise, OptiX GPU; CUDA/HIP/CPU fallback).
   If the window closes or the laptop restarts, just run the bat again - finished frames are skipped.
4. When all frames exist, the video is built in Blender itself: SH23\out\SH23.mp4 (H.264 + AAC, 24 fps, 26.5 s).
   While it builds, do NOT close the window and do NOT let the laptop sleep - otherwise the MP4 is broken.
   If the MP4 does not open: delete it and run the bat again (frames are kept, only the MP4 is rebuilt).
Expected time on an RTX laptop: about 3-6 s per frame -> roughly 35-60 minutes for 636 frames.
