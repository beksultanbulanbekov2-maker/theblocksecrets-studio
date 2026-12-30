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

---

# v5.2 — cartoon upgrade (2026-12-30)
This is a copy of v5/v5.1. scratchpad/v5 was not touched. Everything from v5.1 still works; v5.2 is opt-in through `style="v52"`.

## Look
- `python3 mkassets52.py` builds `face52_<k>`. Faces have a short fringe, big 4x5 eye whites and blush, with no nose.
- It also builds `pupil52_<k>_{C,L,R,U}` (3x4 iris, 2 px pupil, white highlight), `blink52_*` and `happy52_*`.
- Mouth sheets are `mouth52_<k>_*`: the v51 set plus `eek` and `phew`, and a bigger laugh.
- Brow sheets are `brow52_<k>_{neutral,up,sad,angry,arch}`.
- It also writes the calm block textures to `assets/blk3/*.png`. Each is 8x8 with a base colour and at most one second tone (about 4–5 %) in big rectangles: no pixel noise, no patterns.
- `rig.py`:
  - `Char(kind, loc, yaw, style="v52")` uses `SPEC52`: brighter, flat, saturated colours. Pip gets a hood and pocket; Rocky the miner gets a lamp and zip.
  - The head is scaled by `HEAD52 = 1.12` (big-head cartoon). Materials are flat with roughness 0.78 and specular 0.12.
  - Expressions are in `EX52` (= `EX51` + `eek`, `phew`, `relief`); mouth shapes are in `MOUTHS52`.
- `world.py`:
  - Blocks use `BLKV("b3_"+tex)`: image × per-block vertex attribute `btint` × tint. `VTINT` sets the per-block tone variation (0.03 recommended) and `ROUGH52` the roughness. Neighbouring blocks stay readable without texture noise.
  - New block types: `roof`, `glass`, `door`, `log_y`.
  - `house(vx, x0, y0, w, d, h, door_x, z0)` builds a cobble base, plank walls, log corners, a 2-high door on the −y face, glass windows and a stepped red roof.
- Still no post: Standard view, no grade, no bloom, no vignette, no DOF. The look comes from the warm sun plus the sky fill only.

## Perf additions (anim.py)
```python
p.grab(keys, "L"|"R", target(f)->Vector, pole=None, tip=True)       # arm IK to a world point; keys=[(f, weight)]
p.hold(keys, prop, {"L": lp, "R": lp}, half, {"L": n, "R": n}, pole=None, until=None, approach=0.0)
#   hand pressed on a prop face: target = prop.T(min(f,until)) @ (lp + n*approach*(1-w)), contact solver keeps the
#   whole hand block (wrist..tip) and the forearm outside the prop box (5 iterations, on the blended FK->IK arm)
p.crouch(keys, depth_px, lean_deg)       # knees bend (pelvis drops, leg IK keeps feet planted), chest leans
p.impact(f, amt)                         # squash + dip on a catch/landing, overshoot recover
p.exhale(f, amt, dur)                    # inhale (chest up) then a big relieved exhale
p.laugh_relief(f0, f1, seed, amp, mouth=True, lean=1.0)   # irregular decaying "ha" pulses (no sine loop) -> p.pulses
p.accent({"chan": [(f, v), ...]})        # eased additive curve per channel
p.head_pitch_lim = (-22, 24)             # head pitch clamp (deg); lower the max to stop faces bowing out of view
p.chest_M[f]                             # world matrix of the chest rest frame (filled during bake)
p.ik_err                                 # [(f, side, metres short)] for grabs that could not reach
```
- Arm IK: an analytic 2-bone solve in chest rest space. It is exact under squash/stretch. The default pole is elbows out and down: `(0.6s, 0.45, -1)`.
- FK→IK blending: quaternion slerp by grab weight. If several grabs are active, the one with the highest weight wins.

`Prop(ob, n)` is an object driven by performers or by a path:
```python
pc = Prop(cake_obj, N)
pc.anchor(f0, f1, perf, local_matrix)    # rigidly follows perf.chest_M (bake that perf first!)
pc.free(f0, f1, fn)                      # fn(f, M0) -> Matrix, M0 = pose at f0-1 (hand-off continuity)
pc.T(f); pc.est(f)                       # world matrix; pose-free estimate (use for look-at before baking)
pc.bake()                                # loc/quat/scale keys, LINEAR
```
Bake order: first the perf the prop is anchored to, then the others, then `pc.bake()`.

## Scene / QC
- `t52.py` is the 5 s horizontal test (1920x1080): the cake bump, the catch and a relieved laugh. Run `python t52.py -- OUTDIR W H SPP [all|frames=..] [part k]`. It is resumable: it writes to `.tmp.png` and then renames, so existing frames are skipped.
- `dev/qc52.py -- t52 dev/qc52.json` checks every frame for:
  - foot slide and ground penetration
  - char↔char BVH overlap, with the touching bones listed
  - char↔prop penetration depth per bone
  - IK tip error and unreachable grabs
  - step frames (these feed the audio script)
  Bevel is disabled during QC so vertex indices match.
- `dev/pv.sh OUTDIR` renders a 640x360 8 spp preview of every 2nd frame and builds 5-column contact sheets.
- `dev/t52_audio.py` runs the musiclab mix:
  - playful run-in that cuts on the bump, then a surprise stinger and silence while the cake is in the air
  - happy theme with an orchestral hit on the catch
  - footsteps from qc52 step frames, SFX on the action frames, birds
  - mastered to −14 LUFS
