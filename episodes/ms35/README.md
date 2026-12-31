# MS35 production framework — "We Went Looking for HEROBRINE"

Horizontal video: 1920x1080, 24 fps, **12,516 frames (8:41.5)**, 157 storyboard shots
(`/home/user/mc_build/STORYBOARD_MS35.md`, v5). The engine is `scratchpad/v52` (core / rig / anim / world / s53 / h35).
Sets come from `ms35/sets35.py`. The extra cast comes from `v52/mkskin_ms35.py`, which `rig.py` installs on import.
Python: `scratchpad/bpy52/bin/python` (Blender 5.2 as a module). The code also runs on Blender 4.2+.

## Files
| file | what it does |
|---|---|
| `mktimeline.py` | Parses the storyboard into `timeline.json`. Re-run it after any storyboard edit. |
| `timeline.json` | For every shot: `id`, `seq`, `start`/`end` (**global 0-based frames, inclusive**), `frames`, `dur`, `tags`, plus the camera / positions / action / faces / vfx / caption / sfx / transition / purpose text. For every sequence: env / light / weather / music and its frame range. |
| `common.py` | Shot API: registry, Block, cast, camera, weather, grade, captions, fades, QC. |
| `act_<SEQ>.py` | One file per sequence. Each registers blocks, e.g. `act_H.py` (done), `act_A1.py`, … `act_E.py`. |
| `render.py` | Renders any shot range to PNGs named by global frame (`g00000.png`). |
| `assemble.py` | Builds an MP4 from PNGs: fades, captions (LuckiestGuy text strips), soundtrack. |
| `tests/smoke_api.py` | API smoke test: dark_forest set, steve / herobrine / brick / wick, dolly + follow + handheld + shake, rain + fog + lightning, storm grade. |

## Blocks: how an act is written
A **block** is one Blender scene. It covers one or more *consecutive* shots that share a set and continuous action.
- Frames inside a block are **local**: 1..`B.n`. Local frame 1 is global frame `B.start`.
- `render.py` converts local frames to global ones automatically.

```python
# act_A2.py
from common import block, black, caption, fade

@block("033-036")                       # storyboard shot numbers (or "A2" = the whole sequence)
def forest_marks(B):
    I = B.set("dark_forest")            # sets35 location -> SetInfo (marks, paths, cams, lights, props, solids)
    (x, y), yaw = B.mark("mark_tree_1")
    st, sp = B.cast("steve", (x, y - 3), 0)            # rig.Char (v5.3 skin, var B) + anim.Perf(n = B.n)
    ro, rp = B.cast("rocky", (x + 1, y - 3.5), 10)
    a0, a1 = B.range("033")                            # local frame range of a shot (inclusive)
    sp.walk(a0 + 4, a1 - 6, (x, y - 1)); sp.expr(B.f("033", 1.2), "worried")   # B.f(shot, seconds) -> local frame
    B.bake()                                           # bake every Perf (needed before follow cameras)
    B.cam.dolly("033", (4, -6, 1.6), (3, -4, 1.5), (x, y, 1.3), None, 28, 32)
    B.cam.handheld("033", amp=0.008, rot=0.3)
    B.cam.follow("034", sp, offset=(1.4, -2.2, 1.5), lens=30, lag=0.3)
    B.setcam("035", "trail_low")                       # a checked camera from the set
    B.cam.orbit("036", (x, y, 1.2), 3.5, -30, 20, 1.6, lens=35)
    B.cam.shake("036", 1.5, amp=0.04, dur=0.6)         # thunder hit 1.5 s into the shot
    B.weather("033", rain=0.4, fog=0.03)
    B.weather("036", rain=0.9, fog=0.04, lightning=[1.5], wind=0.5)
    B.grade("storm")                                   # night | storm | cave | dawn (+ keyword overrides)

black("037")                                           # black frames (caption only)
caption("045", "STEVE?!", t0=0.3, t1=1.8)              # override / add an overlay caption
fade("150", "out", 18)
```

### Camera (`B.cam`; every move takes `shot` plus optional `t0`/`t1` seconds inside the shot)
- `static(shot, loc, look, lens, roll)`
- `move` = `dolly` = `crane`: `(shot, loc0, loc1, look0, look1, lens0, lens1, roll0, roll1, ease)`. Any end value can be `None`, which means "hold the start value". Eases: smooth / linear / in / out / snap.
- `push(shot, loc, look, dist, lens0, lens1)`: push in (a negative `dist` pulls out), optionally zooming.
- `orbit(shot, center, radius, a0, a1, z, lens)`: angles in degrees; 0 means the camera sits on the −y side.
- `follow(shot, perf, offset, look_off, lens, local=True, lag)`: tracking shot in the character's facing frame.
- `handheld(shot, amp, rot)`: noise added on top of the move. `shake(shot, t, amp, dur, rot)`: an impact.

Every frame gets a keyframe. Cut frames are CONSTANT, so a cut never smears. A local frame with no camera stops the build with an error.

Built-in QC runs automatically and its warnings land in `B.notes`:
- **CAMQC**: the camera is inside set voxels or solids (uses `sets35.check_cam`, checks every 6th frame).
- **OCCLUSION**: a ray from the camera to each character's head is blocked (every 6th frame). Volumes and grass are ignored. Set `MS35_OCCQC=0` to skip it.

### Cast
- Core cast: `steve`, `herobrine`, `rocky` (miner), `kai`, `grandpa`.
- MS35 cast: `wick`, `lanternman` (alias `lantern_man`), `brick`, `fuse`, `mo`, from `v52/mkskin_ms35.py`.
- If a skin atlas is missing, the framework substitutes a stand-in body and prints `PLACEHOLDER`.
- `B.cast("herobrine", ...)` adds glowing white eyes automatically. To open or flare them, keyframe `ch.eye_nodes[*].inputs[1]` (strength) and `ch.eye_light.energy`.
- `B.visible(objs, f_on, f_off)` shows or hides objects. `common.char_objects(ch)` returns every object belonging to a character.
- `common.bone_parent(ob, ch, "hand.R", loc_px)` attaches a prop to a bone.

### Weather (`B.weather(shot, rain=0..1, fog=density, fog_to=, lightning=[seconds], wind=0..1)`)
- **Fog**: a volumetric box whose density is keyed per shot. `fog_to` ramps the density within a shot.
- **Rain**: about 1,800 thin streak quads that follow the camera and fall at 9 m/s. Keys are CONSTANT and the field wraps, so motion blur cannot smear it. Alpha is keyed per shot, so rain can start, stop or get heavier from shot to shot.
- **Lightning**: a double-flicker sun flash at each listed time. Pair it with `B.cam.shake`.
- A set's own hooks can be used instead, e.g. `B.sets.add_rain(B.setinfo)` or `B.sets.apply_weather(I, "storm")`.

### Grade, captions and fades
- `B.grade(preset)` builds the approved cold horror grade in Blender's compositor, so the RTX render matches the server. Chain: bloom → saturation **0.65** + teal multiply (amber and warm pixels keep their colour) → gamma 1.15 → contrast → vignette. `MS35_NOGRADE=1` disables it.
- Captions are not 3D. `assemble.py` draws the storyboard `Caption:` values: non-diegetic ones only, since `(poster) X` / `(book) X` captions are in-world props built by the set. It also draws overrides from `caption()`. Captions use LuckiestGuy, fade in over 6 frames, and are centred.
- Fades are set with `fade(shot, "in"|"out", frames)`.

### Special block kind `"hook"`
A self-contained scene module that builds its own camera and grade. Example: `act_H.py` wraps `v52/hook_v2/hook2.py` with `HOOK_TIMING=sb`, i.e. the storyboard timing of shots 001–007 (60/48/48/48/24/36/36 frames). Register it as:
`@block("001-007", kind="hook", setup=fn(w, h, spp))`

## Render / assemble
```
B=/tmp/claude-0/s/085304137031/scratchpad/bpy52/bin/python
$B render.py -- --list                                        # registry + shots that still have no block
$B render.py -- --shots H --mode preview --every 12           # rule-10 QC: every 12th global frame, 640x360 4spp
$B render.py -- --shots 033-036 --mode final                  # 1920x1080 64spp + OpenImageDenoise, GPU if present
$B render.py -- --shots A2 --frames 2400-2500 --mode check    # 960x540 8spp, a global sub-range
$B assemble.py -- --shots H --dir frames/final --out out/MS35_H.mp4 --audio audio/ms35_mix.wav
```
- Output goes to `frames/<mode>/gNNNNN.png`. Rendering resumes: existing PNGs are skipped. Each output folder gets a `render_log.txt`.
- `--every N` renders the global frames divisible by N plus the last frame of each block.
- The soundtrack (if one is given) starts at global frame 0, so a sub-range assembly stays in sync.

## Status (2026-12-31)
- Act H (001–008) is built and tested in the framework:
  - all 32 sampled frames (every 12th, preview) were checked by eye;
  - a full 360-frame low-resolution assembly decoded correctly (see the agent report).
  - Audio for the storyboard timing is not mixed yet: the hook kit audio uses the 240-frame test timing.
- Acts A1–E: not written yet. They should use `sets35` locations and the API above.
