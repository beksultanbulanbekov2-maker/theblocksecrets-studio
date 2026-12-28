SH22 "Low IQ vs High IQ vs GRANDPA IQ" - RTX kit (vertical YouTube Short 1080x1920, 24 fps, 26.0 s, 624 frames)

1. Extract the whole ZIP (keep the folder structure).
2. Double-click RENDER_SH22.bat. It finds Blender 4.2+ / 5.x (Program Files\Blender Foundation, Steam, or PATH).
3. Frames render on the GPU (OptiX, falls back to CUDA/HIP/CPU) into SH22\frames, 48 samples + denoise.
   Finished frames are skipped, so if the window closes or the laptop restarts, run the .bat again - it continues.
4. When all 624 frames exist it builds SH22\out\SH22.mp4 (H.264 + AAC, text and sound included).
   While it says "assembling MP4": do NOT close the window and do NOT let the laptop sleep or shut down.
   If the MP4 does not open: delete SH22\out and run the .bat again (frames are kept, only the MP4 is rebuilt).
Power: plug the charger in and set Windows power mode to "Best performance"; disable sleep while rendering.
