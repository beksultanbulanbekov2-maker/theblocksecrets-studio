SH21 "He Found a Sign at His Door Every Morning"  -  RTX render kit
====================================================================
1. Extract the whole folder (do not run it from inside the ZIP).
2. Double-click RENDER_SH21.bat. It finds Blender 4.2 or newer (Program Files, Steam, or PATH) and renders
   828 frames (34.5 s, 1080x1920, 24 fps, 48 samples + OptiX/CUDA GPU + denoiser) into frames\ ,
   then builds out\SH21.mp4 (H.264 + AAC, captions and soundtrack included).
3. Keep the laptop plugged in and do NOT let it sleep or close the lid until the window says DONE
   (Windows Settings > System > Power: Sleep = Never while rendering).
4. If it stops for any reason, just run RENDER_SH21.bat again: finished frames are kept and skipped.
Expected time on an RTX laptop: roughly 3-5 s per frame -> about 45-70 min.
Log: render_log.txt
