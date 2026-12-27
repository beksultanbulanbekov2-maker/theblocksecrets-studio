# SH22 QC LOG — "Low IQ vs High IQ vs GRANDPA IQ"
Final style: approved Minecraft game look. Standard view transform, no DOF, no grade/glow/vignette. Lighting is mc_light(key_dir=(55,0,20), key=3.2, rim=False, sky=1.1).
Length: 675 frames = 28.125 s, 14 shots.

## Automated checks
- Soundtrack: -14.0 LUFS integrated; sample peak -3.5 dBFS. After AAC 256k encode: -14.0 LUFS, peak -3.7 dBFS (TP limit is -1).
- ASR (faster-whisper base.en): only vocal exclamations ("AHH!", "Ooh!"); no real words. This is a no-dialogue short, so that is expected.
- Kit test in bpy 5.2.4 from a clean unzip, run from a different working directory:
  - frame 1 of all 14 shots rendered with no Traceback;
  - all 48 frames of s01 rendered, then assemble_ep.py built an MP4 (h264 + aac) that decodes without errors;
  - the label pop was checked frame by frame in that MP4.

## Visual (rule-10) checks
- Every 12th frame (61 frames), 360x640 4spp, 3 sheets (q05/sheet_00..02.jpg). All viewed after the engine look fix (eng.setup_render override).
- Consecutive frames also viewed for the s04 dive/splash (frames 1,2,3,4,5,6,8,10) and the s01 label pop (frames 1-6, 21).

## Issues found and fixed (at the source)
1. **Chest lid:** a full dark slab covered the top. Replaced with thin rim strips and corner posts.
2. **Camera framing:**
   - s04 / s05 / s06: heads cut or framing too tight. Wider lenses and re-aimed cameras.
   - s07: the bridge camera now looks at Kai's face. It moved to the NW and widens at the end.
   - s08: the lid blocked the camera; camera re-angled.
   - s10: the camera was inside Kai's head; moved to a top-down insert.
   - s11: Bolt's back covered Kai; camera re-angled.
   - s12: the splash and gems covered Grandpa's face; new 44 mm camera, landing spot moved, catch arm out to the side.
   - s14: Bolt's raised arms covered his face; arms lowered.
3. **s14:** Kai was cut at the left edge. New 22 mm camera; both characters are now fully in frame.
4. **s04 (after the switch to bigger heads):** Bolt's head was cut at the top on the first frames. The camera now starts higher and tilts down.
5. **s13:** the gem bundle floated in mid-air after Grandpa's hand went for the cup. It now moves from his hand to his lap on frames 3-7.
6. **s12 / s13:** gem emission tinted Grandpa's face cyan. Diamond emission lowered from 3.2/5.0/2.2 to 0.9/1.6/0.5, sparkles from 8 to 3. The chest glow and its light were lowered as well.
7. **s07:** sun glare on the water appeared as a white blob. Water roughness raised from 0.22 to 0.45.
8. **Label pop in assemble_ep.py:** setting transform.origin made the overlay invisible in Blender 5.2. Replaced with scale plus an offset_y keyframe. Verified in the MP4.
9. **mixdown.py:** the target is set to -13.6 because the soft limiter costs about 0.4 dB. Result: -14.0 LUFS.

## Accepted (natural) moments
- s13 ~24.5 s: the cup covers Grandpa's face for about 0.4 s during the sip.
- s04 frames 1-2: Bolt enters from the left edge in a blurred dive.
- s12 ~22.4 s: the gem burst passes in front of Grandpa's body for about 0.3 s.
- Grandpa's face is pale because his skin texture is white-bearded. It is not lighting.

## Not verified
- The final 1080p RTX render: it has not come back to us, so the final file is not checked.
- Motion has only been checked through sampled frames plus the consecutive-frame strips. A full 24 fps playback check was not possible without a full render.
