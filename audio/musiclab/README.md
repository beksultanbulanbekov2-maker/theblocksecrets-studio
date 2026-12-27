# musiclab — @TheBlockSecrets audio system (rebuilt 2026-12-27)

Original music + REAL recorded SFX + scene mixer for the Minecraft-style animation channel.
Replaces the procedural "synth beep" SFX. Everything here is either our own work or CC0.

```
musiclab/
  composer.py            original procedural score -> GeneralUser GS sampled instruments -> mastered WAV
  mixer.py               Mix class: music + footsteps + action SFX + ambience + voices, ducking, -14 LUFS, TP check after AAC
  demo_mix.py            10 s demo scene (music + steps + whoosh + bonk + splash + birds/stream)
  soundfonts/GeneralUser-GS.sf2   (31 MB, v2.0.3)
  sfx/<category>/<id>.flac + sfx/index.json   893 processed sounds, 77 categories
  licenses/              GeneralUser GS licence + README, SFX_LICENCES.md (table), oga/<slug>.txt per pack
  dl/oga/<slug>/page.html + meta.json   archived licence evidence (raw archives are NOT in the backup)
  tools/                 oga_fetch.py, extract_all.py, build_library.py, add_stingers.py, check_audio.py, asr_check.py
  demos/                 <mood>.wav (20 s), stinger_*.wav, demo_mix.wav (+ register/credits), spectrogram PNGs
```

## Python environment
Any Python 3.11+ venv with: `numpy scipy soundfile pyloudnorm pedalboard tinysoundfont py7zr faster-whisper matplotlib`
(`pip install --no-deps tinysoundfont` — its pyaudio dependency is only for live playback and fails to build; offline rendering does not need it).
ffmpeg must be on PATH (used to verify true peak after AAC). No apt/libfluidsynth needed: tinysoundfont renders SF2 itself.
Current env: `/tmp/claude-0/s/085304137031/scratchpad/audioenv/bin/python` (scratch, may vanish → recreate with the list above).

## Music — composer.py
```python
from composer import compose, stinger, write_wav, MOODS
y = compose("happy", seconds=30, seed=1, hits=[5.0, 12.5], tempo=None, key=None)   # (N,2) float32 44.1k, ~-16 LUFS bed
write_wav("out.wav", y);  s = stinger("fail")   # fail | success | surprise | magic | bonk | reveal
```
CLI: `python composer.py demos` (all 14 moods + stingers → demos/), `python composer.py chase 45 out.wav 3 10.5,22`.

* 14 moods: happy, playful, sneaky, tense, sad (=emotional), warm, epic, night, build, chase, victory, comedic, magic, mystery.
  Each mood = tempo, key, mode (major/minor/dorian/lydian/mixolydian/harmonic), chord progression, instrumentation
  (lead/comp/pad/bass/drums/keys/guitar/brass), bass style (root-5, oom-pah, walking, driving 8ths, pedal), comp style
  (strum, off-beat, stabs, arpeggio, ostinato, spiccato 16ths, fingerpick), drum pattern, melodic rhythm cells, swing.
* Composition: chords voiced with nearest-voice leading; melody = seeded 2-bar motif in A A' B A'' form, chord tones on
  strong beats, stepwise passing tones, phrase endings resolve; intro/lift/cadence intensity curve; final bar always resolves
  to the tonic. Humanised timing (±6–8 ms) and velocity.
* `hits=[seconds]`: orchestra hit + timpani + crash land exactly on the given time, with a snare pickup before it — use for
  bonks, reveals, cuts.
* Rendering: every part is a stem rendered through GeneralUser GS (real sampled piano, guitars, pizzicato, strings, brass,
  woodwinds, mallets, GM drum kits incl. brush/orchestral kits). Stems are auto-levelled by mix role, panned, sent to a
  reverb bus, then mastered with pedalboard (HPF, low shelf, mud cut, air shelf, glue compressor 2:1, limiter) and
  loudness-normalised to -16 LUFS (bed level; mixer sets the final -14).
* NOT chiptune: no square/saw oscillators are used anywhere.

## SFX library — sfx/index.json
Each entry: `file, category, tags, duration, lead_s, pack, author, licence (CC0), source_url, original_file, licence_file`.
`python mixer.py --list` prints the categories. Main ones:
footstep_grass / wood / stone / gravel / snow / leaves / mud / wet, jump, land, body_fall, cloth, swish, whoosh (peak-aligned,
`lead_s`), air_burst, punch, impact, impact_wood, block_place_wood / stone, block_break_wood / stone, dig, rock_fall,
crunch_impact, splash, bubble, squish, fishing_reel, wood_creak, door_open / close, chest_open, latch, keys, eat, pop, boing,
cartoon_bloop, slide_pop, pickup, coins, item_drop, rummage, rustle, drag, hammer, chop, metal_hit, glass_break, paper, ding,
magic, fire_whoosh, jingle, jingle_win, ui_click / confirm / error / swish, laugh_group (non-verbal giggle),
stinger_fail / success / surprise / magic / bonk / reveal (OUR own, composer.py),
amb_birds, amb_stream, amb_wind, amb_fire, amb_night, amb_rain, amb_water.
Aliases in mixer.py: bonk→punch, whip→whoosh, birds→amb_birds, fail→stinger_fail, crunch→eat, sparkle→magic, ...

Processing (tools/build_library.py): resample 44.1 kHz, split multi-step recordings into single steps (onsets) and the
multi-whoosh file at envelope minima (+ ±3 semitone variants), trim silence, level-normalise (SFX by active RMS −18 dBFS,
footsteps −24, ambiences −26 LUFS, max 90 s), 5 ms fades, FLAC 16-bit.

### Licences (all CC0) — details in licenses/SFX_LICENCES.md
62 OpenGameArt packs, all used under **CC0 1.0** (verified on each page's "License(s)" field; page HTML archived).
Main authors: Kenney (RPG Audio, Interface Sounds, UI SFX, Music Jingles), qubodup (footsteps, punches, wood, splashes, doors,
rustles, wet towel), rubberduck (100 CC0 SFX ×2, metal&wood, breaking/falling, water/slime, RPG), TinyWorlds, Thimras (park
ambiences), artisticdude, pyranostudios, isaiah658, AntumDeluge, PagDev, Bashar3A, Wolfgang_, RandomMind, Oiboo, StarNinjas,
Aeva, EZduzziteh, bart, Someoneman, Almitory, You're Perfect Studio, themightyglider, wubitog, cogitollc, farfadet46, Fupi,
wobbleboxx, Nocturnal_Vanguard, pauliuw, Musheran, Bobjt, PWL, HaelDB, mikeask, Macro, syncopika, w.forster.
CC0 needs no attribution; `Mix.credits()` still prints a courtesy line. The old system's Oculus Audio Pack (CC BY 4.0) was
NOT re-downloaded (not reachable without login) — nothing in this library needs a CC-BY credit right now.
Rejected: little-grunts (ASR heard counted words), silly-sound-effects voices ("blah", "uah" read as words), "Well Done" voice,
NES/square-wave jingles (chiptune), Kenney Voiceover pack (words; downloaded only as an ASR positive control, not in sfx/).

### Music licence
GeneralUser GS v2.0.3 by S. Christian Collins — "You may use GeneralUser GS without restriction for your own music creation,
private or commercial ... including the ability to make profit from musical recordings" (licenses/GeneralUser-GS_LICENSE.txt).
Source: https://github.com/mrbumpy409/GeneralUser-GS (main branch zip) · sha256 of the .sf2:
`9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe`.
The compositions themselves are generated by our code → original works of the channel.

## Mixer — mixer.py
```python
from mixer import Mix
m = Mix(duration, fps=24, seed=0)
m.music("happy", start, end, hits=[...], gain=0, seed=0)      # composes exactly end-start seconds, fades
m.music_file(path, start, gain, credit=...)                   # pre-rendered cue
m.steps(frames, "grass", gain=-3, pan=0)                      # one footstep per video frame (alternating L/R level/pitch)
m.sfx("punch", frame=100, gain=0, pan=0.2)                     # or t=seconds; category = random variant, never same twice
m.amb("birds", start, end, gain=-4)                           # long beds preferred, equal-power crossfade loops
m.vox(path, t=2.0)                                            # voices: music ducks -9 dB, ambience -4 dB under them
m.duck(sfx_db=-3.5, vox_db=-9)                                # change auto ducking
rep = m.render("out.wav")   # -> {'lufs': -14.0x, 'tp_wav', 'ceiling', 'tp_aac'}  (encodes AAC 160k, decodes, re-limits until TP<=-1.5)
m.credits(); m.write_register("asset_register.json")          # every used file: pack, author, licence, URL
```
Each SFX gets ±0.6 semitone / ±1.2 dB random variation (natural, no machine-gun repeats); whooshes are placed so their
peak lands on the given frame (`lead_s`). True-peak limiter = 4× oversampled look-ahead.

## Verification done 2026-12-27 (numbers from tools/check_audio.py, pyloudnorm, ffmpeg ebur128)
* 14 mood demos (20 s) and 6 stingers: all -16.0 ±0.3 LUFS (surprise stinger -18.1), true peak ≤ -1.0 dBFS, no silent seconds.
  Spectrograms (demos/*.png) inspected: harmonic content, hit accents at 7.0/14.5 s visible, clean endings.
  Listening was not possible on the server — the musical result must be judged by ear by the user.
* demos/demo_mix.wav: -14.06 LUFS (pyloudnorm), WAV TP -3.4 dBTP, after AAC 160k: ffmpeg -14.1 LUFS / TP -2.9 dBFS.
* ASR (faster-whisper small): demo_mix raw transcript = "Thanks for watching!" with avg_logprob -1.04 and first-word
  probability ≈0 → Whisper's known music hallucination; guard verdict CLEAN. Positive control (Kenney voice lines mixed into
  the demo) → guard verdict WORDS (detected "two, three, four ..."), so the guard does catch real speech.

## Restore from scratch
1. Download the backup `musiclab_backup.tgz` (Drive) → `tar xzf musiclab_backup.tgz -C /home/user`.
2. If the soundfont is missing: download https://github.com/mrbumpy409/GeneralUser-GS/archive/refs/heads/main.zip,
   copy `GeneralUser-GS.sf2` to soundfonts/, check sha256 above.
3. If sfx/ is missing: `python -I tools/oga_fetch.py <slugs from licenses/oga/*.txt>` → `python -I tools/extract_all.py`
   → `python -I tools/build_library.py` → `python tools/add_stingers.py`.
4. `python composer.py demos && python demo_mix.py` to regenerate the demos (deterministic seeds).

## Known limitations (honest)
* Footstep_grass has 6 base variants (Fantozzi grass/sand L/R) + leaves/mud; variation comes from random pitch/gain.
* Kenney.nl's own site refused automated downloads (HTTP 403), so Kenney packs only came via their OpenGameArt mirrors
  (RPG, Interface, UI, Jingles). Kenney "Impact Sounds" (more footsteps) is not on OGA and was not obtained.
* No CC0 slide-whistle or trombone recordings were found: the comedic "fail" is our own sad-trombone stinger
  (GeneralUser GS trombone with pitch-bend wobble), "slide_pop" + "boing" cover cartoon accents.
* park_ambience_wind.wav download stopped at ~94 % (69.5 of 74 MB); only the first 90 s are used, which decoded fine.
* Cartoon vocal efforts: only a non-verbal group giggle passed; character voices must come from the main pipeline.

## Backups
* `/home/user/musiclab_backup.tgz` (~117 MB): everything except raw downloaded archives and the 20 s mood demo WAVs
  (regenerate with `python composer.py demos`). Includes sfx/ (FLAC), the soundfont, licences, licence evidence pages.
* `/home/user/musiclab_code_backup.tgz` (~0.3 MB): code + README + licences + sfx/index.json + evidence pages only —
  for uploads limited to ~10 MB; restore sfx with the tools (step 3 above) and the soundfont from GitHub (step 2).
