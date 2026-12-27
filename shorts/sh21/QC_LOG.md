# SH21 QC LOG (2026-12-26) — final style: Minecraft GAME look (Standard, no look, exposure 0, no DOF), miner Rocky
Automated: 16/16 shots render with no Traceback (plan + QC + clean kit). Soundtrack −14.2 LUFS integrated, true peak −5.9 dBFS, ASR (faster-whisper small, VAD) = 0 segments (wordless). Kit assemble test: H.264 + AAC decode OK.
Eye check: rule-10 sheets q05/sheet_00..03 (every 12th frame, 79 frames, 360x640 4spp) were viewed. Consecutive-frame checks: s15 hug 44–70, s10 plant 28–36, s04 pickup 11–17 and bite 42–44 (270x480 4spp).
## Issues found → fixed at source → re-rendered and re-checked
- Scale: the world was authored on a 2x grid. finalize() now scales the scene to 1 block = 1 unit with tile=1, characters at cast UNIT 0.46. Doors are 1x2 blocks (Pip) and 1.5x3 (Rocky); signs are about 1 block.
- Characters taken out of eng.CHARS for prop contact (s04, s09, s10) get _const_all; lids() was replaced by the blink-sheet hold.
- GAME look was not active: cast.setup_render was never installed into eng, so renders still used MHC, exposure 0.15 and DOF. sh21lib installs it now; full QC was re-run afterwards.
- Hand covering face: s06/s07 CHEST_R lowered; s07 fist-pump lowered; s11 wipe arm drops at frame 31; s13 hand-behind-head re-pathed (raised sideways first).
- s04 bread covered the face while carried and at the bite → hold lowered to chest, bite lowered to mouth level.
- Tears sat on the mouth/eye → moved under the eyes, shorter slide, lower emission.
- s15 hug: Rocky's head was tilted sideways and his face hidden; Pip was hidden behind his arm → rebuilt as a side-by-side hug facing camera. Rocky's arm swings up over Pip's head and settles behind it. A hop that pushed Pip's head into the arm was removed, and so was a sideways slide.
- s10 Rocky's head was cut at the top as he walks in → wider lens and higher look target.
- s16 Rocky's waving hand was cut at the frame edge → camera moved right (now only the fingertip edge reaches it on some frames).
- s09 crouch knees reduced to 36° (limit ≤100°); night moon/fill raised; s07 recomposed as a close-up; extra bush removed in s16.
- Faces: shock holds are ≤11 frames, no angry.
- mixdown.py np.convolve took 20+ min → uniform_filter1d, now 3 s (local copy only).
## Accepted / natural
s01 Pip's head enters at the frame edge (about 0.5 s). s10 Rocky enters in profile, face turned away (sneaking). s11 hand at cheek while wiping tears (brief). s08 night wide shot: Pip is small.

## Round 3 — coordinator framing review (2026-12-26)
Fixes made at the source (shots.py / sh21lib.py). cast.py and mkcast.py were not touched.
- s09 (global 414–475): lens changed to 26 mm; camera pulled back to y −14.2…−13.6 and aimed from x 3.4 to x 1.05. Rocky (back view, silhouette) is now fully in frame for the whole shot. Pip's hiding bush shows at the lower-left as a foreground frame from about 446 onward; this is intended.
- s10 (476–535): Rocky now starts at x −2.75 (was −1.4), and the frame-1 camera aim moved to x −3.0. He no longer enters cut by the right edge.
- s15 (745–816): the crossed-arms pose was replaced by COOL (hands behind the back) at frames 1 and 30. Look-away yaw is now 40° (was 55°), so the face stays visible. Checked with a 540x960 render of frame 750.
- s11 (536–588): tears are smaller (0.07×0.06) and sit at x ±0.30, z 0.30→0.27, i.e. on the cheek under the outer eye, not over the nose or mouth. Checked with 540x960 renders of frames 548, 560 and 572.
- s07 (313–355): fist pump lowered (arm −32/−24°, elbow −70/−78°). The hand stays below the cheek, behind the sign.
- s16 (817–878): camera pulled back to y −11.8…−11.2 and aimed at z 2.75. The waving hands are clear of both edges.
- Every-2nd-frame strips (270x480 2spp): strips/s07_strip.jpg, s09_strip.jpg, s10_strip.jpg, s11_strip.jpg, s15_strip.jpg, s16_strip.jpg. All viewed.
- q05 every-12th frames for s07, s09, s10, s11, s15 and s16 were deleted and re-rendered at 360x640 4spp. q05 now has 79 frames on sheets sheet_00–03, and all were viewed.
- Kit rebuilt (kit/SH21_RTX_KIT.zip, 1.8 MB). In a clean extraction, all 16 shots rendered frame 1 in bpy 5.2 with 0 failures.
- Thumbnail not re-rendered: the s15 hug frame 66 (global 810) poses are unchanged, since COOL only affects frames 1–38.
- Known and accepted: in s11 at about 556–562, Pip's wiping hand briefly covers the right half of his face. The wipe is the story action and lasts about 0.3 s.
