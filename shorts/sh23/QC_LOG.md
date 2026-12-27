# SH23 QC LOG (rule 10)
Final pass (after coordinator cast.py setup_render fix — all earlier PNGs deleted and re-rendered):
- q05: every 12th frame, 360x640 4spp, 57 frames, 3 sheets (q05/sheet_00..02.jpg) — all viewed.
- Bonk zone: s09 local 9–21 + s09b 1–19, every 2nd frame, 270x480 4spp (prev/bonk) — viewed (pre-fix look; geometry/timing identical).
- s13 turn re-check every 2nd frame 30–40 after fix.
Issues found & fixed at source (shots.py):
1. s03 close-up head cut at right → Cam 38→30mm, pulled back.
2. s05 Rocky head at top edge → Cam 32→28mm, look raised.
3. s05/s08 Rocky (faces -x) face in shadow with key from +x → world(key_z=-20) for those shots.
4. s06 Pip at bottom edge (overhead) → camera shifted -x, look -0.8.
5. s07 Pip framing tight → 26mm, look shifted.
6. s04b reveal: Rocky too small → crane end moved close to Rocky.
7. s09b flash lit large grass patch → peak 120, size 0.3; white VSE flash removed (user: no effects).
8. s09/s09b line sag 0.7 → 0.22 (line hung as a big loop through the boulder).
9. s10/s11 Pip face hidden by cap → camera lowered/wider (24–25mm), head tilts reduced.
10. s10 closing shot raised camera so both faces read.
11. s12 Grandpa entered cut by left edge → start x -8.3, camera look starts on him.
12. s13 Grandpa cut/aimed at old coords → camera re-aimed; 155° turn in 4 frames smeared → 8 frames.
13. mixdown.py O(N*k) convolution hung >10 min → cumulative-sum moving average (2 s).
Audio: soundtrack −14.3 LUFS integrated, peak −6.3 dBFS (TP ≤ −1 OK). ASR (faster-whisper base.en) on soundtrack: '' (no words).
Kit: kit/SH23_RTX_KIT.zip 1.18 MB, extracted clean, all 15 shots render frame 1 in bpy 5.2, assemble → MP4 h264+aac 26.35 s.
Accepted: motion blur smears on yank/fly frames (s01 f13, s07/s08 yank, s09b landing), s04b crane passes boulder blurred ~0.2 s.
