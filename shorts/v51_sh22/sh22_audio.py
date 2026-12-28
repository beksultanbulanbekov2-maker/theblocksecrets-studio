"""SH22 audio via /home/user/musiclab mixer: original score (comedic -> reveal -> comedic tail) with hits on the key beats,
SFX on the real action frames (footsteps from the step planner), ambience. No words.
usage: audioenv/bin/python sh22_audio.py EVENTS_JSON OUTDIR"""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix
ev = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
FPS = 24; N = 624; DUR = N / FPS
st = ev["steps"]; J = ev["jumps"]["pip"]
SPL1, SPL2, YANK, CATCH = ev["pip_dunk"], ev["pip_faint_splash"], 404, 446
m = Mix(DUR, fps=FPS, seed=22)
# ---- music: playful/comedic bed with hits; reveal cue for Grandpa; comedic tail
m.music("comedic", 0.0, YANK / FPS + 0.15, hits=[SPL1 / FPS, 297 / FPS], gain=-5, seed=4, fade_in=0.1, fade_out=0.25)
m.music("victory", (YANK + 2) / FPS, 540 / FPS + 0.2, hits=[CATCH / FPS], gain=-6, seed=9, fade_in=0.05, fade_out=0.3)
m.music("comedic", 541 / FPS, DUR, hits=[SPL2 / FPS], gain=-6, seed=12, fade_in=0.05, fade_out=0.6)
m.amb("amb_birds", 0, DUR, gain=-11)
m.amb("amb_stream", 0, DUR, gain=-17)
# ---- shot 1-2: hook shimmer, Pip's take + point
m.sfx("magic", frame=3, gain=-10, pan=0.0)
m.sfx("cartoon_bloop", frame=52, gain=-8, pan=-0.1)
m.sfx("whoosh", frame=59, gain=-14, pan=-0.2)
for (off, land) in J[:2]:                       # two cocky hops back
    m.sfx("cloth", frame=off, gain=-14); m.steps([land], "grass", gain=-6)
# ---- shot 3: run, jump, splash
m.steps([f for f in st["pip"] if 100 <= f <= 123], "grass", gain=-3, pan=-0.1)
off, land = J[2]
m.sfx("jump", frame=off, gain=-6); m.sfx("whoosh", frame=off + 3, gain=-10)
m.sfx("splash", frame=SPL1, gain=-2); m.sfx("splash", frame=SPL1 + 2, gain=-8, pan=0.2)
m.sfx("bubble", frame=SPL1 + 10, gain=-10)
# ---- shot 4: wading (wet steps), hop out, shake, Kai laughs (non-verbal giggle bed)
m.steps([f for f in st["pip"] if 150 <= f <= 199], "wet", gain=-6, pan=-0.15)
off, land = J[3]
m.sfx("splash", frame=off, gain=-10, pan=-0.2); m.sfx("land", frame=land, gain=-6, pan=-0.2)
for f in (211, 216, 221): m.sfx("cloth", frame=f, gain=-13, pan=-0.2)     # dog-shake
m.sfx("laugh_group", frame=154, gain=-13, pan=0.3)
# ---- shot 5: temple tap
m.sfx("swish", frame=229, gain=-15, pan=0.2); m.sfx("ui_click", frame=234, gain=-12); m.sfx("ding", frame=240, gain=-12)
m.steps([f for f in st["pip"] if 225 <= f <= 245], "grass", gain=-9, pan=-0.2)
# ---- shot 6: bridge (block pops + wood steps)
for i in range(3):
    pf = ev[f"pop{i}"]
    m.sfx("swish", frame=pf - 3, gain=-16); m.sfx("block_place_wood", frame=pf, gain=-3); m.sfx("pop", frame=pf + 1, gain=-13)
kai_g = [f for f in st["kai"] if 265 <= f < 300 or f >= 368]
kai_w = [f for f in st["kai"] if 300 <= f < 368]
m.steps(kai_g, "grass", gain=-5, pan=0.1); m.steps(kai_w, "wood", gain=-5, pan=0.1)
m.steps([f for f in st["kai"] if 150 <= f < 230], "grass", gain=-9, pan=0.25)
# ---- shot 7-8: rub hands, YANK (reel + whoosh), flight
for f in (387, 391, 395): m.sfx("rustle", frame=f, gain=-16)
m.sfx("fishing_reel", frame=YANK - 1, gain=-4); m.sfx("whoosh", frame=YANK + 2, gain=-5)
m.sfx("stinger_surprise", frame=YANK + 1, gain=-9)
m.sfx("whoosh", frame=428, gain=-8, pan=0.3); m.sfx("magic", frame=424, gain=-14)
# ---- shot 9: catch, raise, smug
m.sfx("pickup", frame=CATCH, gain=-4); m.sfx("magic", frame=CATCH + 9, gain=-9); m.sfx("ding", frame=CATCH + 12, gain=-10)
m.sfx("swish", frame=CATCH + 34, gain=-15)
m.sfx("ui_click", frame=CATCH + 40, gain=-16); m.sfx("ui_click", frame=CATCH + 47, gain=-16)   # brow wiggles
# ---- shot 10: shock, wobble, faint, splash
m.sfx("stinger_reveal", frame=541, gain=-10)
m.steps([f for f in st["pip"] if f > 550], "grass", gain=-7, pan=-0.15)
m.sfx("swish", frame=581, gain=-11); m.sfx("body_fall", frame=SPL2 - 2, gain=-9)
m.sfx("splash", frame=SPL2, gain=-2); m.sfx("bubble", frame=SPL2 + 12, gain=-10)
m.sfx("cartoon_bloop", frame=604, gain=-12)
rep = m.render(os.path.join(out, "SH22_audio.wav"))
m.write_register(os.path.join(out, "SH22_audio_register.json"))
open(os.path.join(out, "SH22_credits.txt"), "w").write(m.credits() + "\n")
print(rep); print(m.credits())
