# rig v5 — TheBlockSecrets Minecraft-style engine (2026-12-27)

New engine for Shorts. It replaces the `shb` cast and anim code (which had mcpix noise, plaid textures, rigid box limbs and robotic key poses).
Python: `/tmp/claude-0/s/085304137031/scratchpad/bpy52/bin/python` (bpy 5.2, CPU Cycles).

## Files
| file | what |
|---|---|
| `mkassets.py` | Builds the friendly 16x16 face sheets: `face_*` (skin, fringe, eye whites, nose, blush/beard), `pupil_*_{C,L,R,U}`, `blink_*`, `expr_*_<name>` (pixel brows + mouth). Also builds softened block textures in `assets/blk/` (lower contrast, so the ground is not noisy). Run with `python3 mkassets.py`. |
| `core.py` | `reset()`, `FLAT()` clean flat material, `CHECK()` 2-tone check in rest space, `SHEET()` pixel sheet, `BLK()` block face, `WATER()`, `sky()` gradient sky (camera rays see it brighter than the light it casts), `sun()`, `Cam` (`at(f, loc, look, lens)`, `finish(handheld)`), `setup_render(W,H,spp,...)`. Render look: Standard view, no look, no DOF, no bloom/vignette/grade, OIDN denoise, persistent data, light motion blur. |
| `rig.py` | `Char(kind, loc, yaw)`: a real Armature plus ONE skinned body mesh per character. Limbs are ring-subdivided 4x12x4 px tubes with smooth weights and dual-quaternion skinning, so elbows, knees and spine bend smoothly with no gaps. Bones: hips, spine, chest, neck, head, upperarm/forearm/hand .L/.R, thigh/shin/foot .L/.R. Outfits (caps, hats, hoods, stripes, zip, overalls) are part of the same skinned mesh. Face planes are bone-parented to `head`. `SPEC` holds identities: pip, rocky (miner), grandpa (clean 2-tone check), kai, bolt. |
| `anim.py` | `Perf(ch, n_frames, pos, yaw, seed)` is the human-like performance layer. It is baked to keys on every frame. |
| `world.py` | `Vox` voxel grid → one mesh with only the visible faces (UV per face). Builders: `ground`, `pond`, `path_line`, `oak`, `hills`, `Decor` (geometric flowers, grass tufts, lily pads), `clouds`. Ground top is z=0. |
| `t5.py` | 5-second test scene (template for new shorts). `python t5.py -- OUTDIR W H SPP [all \| frames=1,30,...]` |
| `dev/footqc.py` | QC: reads evaluated meshes and reports foot sliding (sole vertices in contact in consecutive frames) and ground penetration. |
| `dev/qc_video.sh` | QC: ffprobe, blackdetect, freezedetect, contact sheet. |

## Units / conventions
1 block = 1.0. Character height: Pip 1.5, Rocky 2.15, Grandpa 1.8, Kai 1.6, Bolt 1.7 (32 px tall each).
Yaw: front = (sin yaw, −cos yaw). yaw 0 faces the camera at −Y, yaw 90 faces +X. Positive yaw turns the character to its own left.

## Perf API
```python
p = Perf(char, N, (x, y), yaw, seed)
p.walk(f0, f1, (x, y), ts=9, run=False, lead="L"|"R")  # f0 may be negative (already walking at frame 1)
p.turn(f0, f1, yaw, steps=True)       # turn in place, re-planting the feet with small steps
p.look(f, target, amount=1.0)          # target (x,y,z) | other Perf | None; eyes lead, head/neck/chest follow on springs
p.wave(f0, f1, "R"); p.laugh(f0, f1)
p.expr(f, "neutral|happy|laugh|smirk|sad|worried|angry|shock|focus|talk|oh"); p.blink(f)
p.pose_layer([(f, weight), ...], lambda f: {"armR.fwd": 30, "armR.elbow": 90, ...})   # eased override
p.add(lambda f: {"chest.pitch": ..., "hips.dz": ...})                               # additive layer
p.bake()   # bake every Perf AFTER all of them are authored (look-at may target another Perf)
```
Channels (degrees, hips.d* in px): hips.pitch/roll/yaw/dx/dy/dz, spine.*, chest.*, neck.pitch/yaw, head.pitch/yaw/roll,
arm{L,R}.fwd / abd / twist / elbow / wrist.

How the motion is built:
- Footstep planner. Feet stay planted (no sliding). Heel strike and toe-off pivot on the real heel/toe corner of the boot. The swing foot moves on an eased arc.
- Analytic 2-bone leg IK. The pelvis drops automatically when a leg cannot reach.
- Hip bob and lateral weight shift. Pelvis twist and hip drop; the shoulders counter-rotate.
- Arm swing opposite to the legs, with lag. Lean comes from speed and from acceleration (anticipation at start, settle at stop).
- Springs give overlap and follow-through on the arms, head and chest.
- Idle life is always on: breathing, slow weight shift, head micro-motion, arm sway, auto blinks, and blinks on fast head turns.

## Rules learned
- Don't stage two characters facing each other in profile: Minecraft faces are flat squares and disappear in profile. Cheat both toward the camera and use `look(..., amount<1)`.
- A waving arm on the camera side covers the face. Turn the character toward the camera before waving (t5: Pip turns to yaw 22).
- Keep flowers and tufts out of actor paths (the `keep` list in t5).
- Render cost at 1080x1920 on 4 CPU cores: ~60–90 s/frame at 32–48 spp with denoise.

## v5.1 CARTOON (2026-12-28) — user: "Minecraft-like, but cartoony and high quality"
Look comes from albedo + light only (Standard view, no grade/bloom/vignette/contrast look).
* `mkassets51.py` → assets/face51_*, pupil51_* (3x3 iris + white highlight), mouth51_* (14 big shapes), brow51_* (5),
  happy51_* (^ ^ laughing eyes), blink51_*; assets/blk2/ = toy block textures (8x8 big pixels, 2-3 tones, saturated).
  v5 assets are untouched.
* `rig.py`: `Char(kind, style="v51")` → SPEC51 brighter colours, cartoon face layers (brows on their own plane,
  animated up/down), new `hat` bone (caps/hats skinned to it → follow-through). `EX51` maps expression →
  (mouth, brow, eyes, brow lift). Expressions: neutral smile happy grin laugh laugh2 oh shock worried sad smirk talk focus angry.
  `set_bone(..., sq=s)` = volume-preserving bone squash/stretch.
* `anim.py` new (old API unchanged): `jump(f0,f1,to,h,ant,rec)` (crouch → stretch → ballistic arc, both feet tucked →
  squash landing → settle; feet planned/planted), `take(f,amt)` surprise take, `wave_big(f0,f1)` over-the-top two-arm
  wave with body bounce, `stumble(f0,f1)` windmill + damped wobble, `laugh_big(f0,f1)` (head/chest squash pulses +
  mouth flaps laugh/laugh2), `brow(f,lift)` accents, `wave(..., abd=, fwd=)`, `look(f, callable)`.
  Channels `sq.root/sq.chest/sq.head` (root = object scale (1/√s,1/√s,s), IK compensates), auto hat spring
  (`hat.pitch/roll/lift` from head rotation + vertical motion), brow lift spring (overshoot on expression change).
* `core.set_blk_dir("blk2")` switches block textures.
* `t5b.py` = 5 s cartoon test (Pip waves, Rocky's huge wave, hop, stumble, both laugh). Audio `dev/t5b_audio.py`,
  QC `dev/footqc2.py -- t5b dev/qc_b.json` (foot slide / ground penetration / character-character BVH overlap + step frames).
* Outputs: test2/ (frames, T5b_silent.mp4, T5b_with_audio.mp4, audio, register, credits, qc/, compare.jpg).
