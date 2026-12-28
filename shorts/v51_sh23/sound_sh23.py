"""SH23 audio via /home/user/musiclab mixer: score per section with hits on key beats, SFX synced to the action frames,
footsteps on the real plant frames (qc_foot.json from footqc2), ambience. -> audio/SH23_audio.wav (+ register, credits)
run with the audioenv python."""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "audio"); os.makedirs(A, exist_ok=True)
FPS = 24; N = 636; DUR = N / FPS
qc = json.load(open(os.path.join(H, "qc_foot.json"))); st = qc["steps"]
SHOTS = [(1, 60), (61, 144), (145, 228), (229, 324), (325, 356), (357, 396), (397, 468), (469, 540), (541, 596), (597, 636)]
def shot_of(f): return next(i for i, (a, b) in enumerate(SHOTS) if a <= f <= b)
ON = {"pip": {0, 1, 3, 4, 5, 6, 7, 9}, "rocky": {2, 3, 4, 6, 7, 9}}          # shots where each one is on screen
PAN = {"pip": -0.35, "rocky": 0.35}
m = Mix(DUR, fps=FPS, seed=23)
t = lambda f: (f - 1) / FPS
# ---------------- music: calm 0-0.4 s -> tense tug-of-war -> chase (yank, reel, bonk) -> comedic payoff
m.music("tense", 0.0, t(326), hits=[t(229)], gain=-5, seed=5, fade_in=0.05, fade_out=0.4)
m.music("chase", t(324), t(470), hits=[t(336), t(430)], gain=-4, seed=8, fade_in=0.1, fade_out=0.5)
m.music("comedic", t(468), DUR, hits=[t(580)], gain=-5, seed=12, fade_in=0.3, fade_out=0.6)
m.amb("amb_birds", 0, DUR, gain=-11)
m.amb("amb_stream", 0, DUR, gain=-15)
# ---------------- hook: rod snaps down
m.sfx("fishing_reel", frame=10, gain=-4, pan=-0.2)
m.sfx("whoosh", frame=11, gain=-8, pan=-0.2)
m.sfx("splash", frame=11, gain=-10, pan=0.2)
m.sfx("cartoon_bloop", frame=12, gain=-8, pan=-0.2)
m.sfx("cloth", frame=13, gain=-10)
# ---------------- tug of war: winner heaves (swish + rod creak), loser yanked (cloth), small splash at the snag spot
EV = [("both", 30), ("P", 78), ("R", 108), ("P", 140), ("R", 170), ("P", 200), ("R", 242), ("P", 270), ("R", 298)]
for ev, f in EV:
    sh = shot_of(f)
    for who in ("pip", "rocky"):
        win = ev == "both" or (ev == "P") == (who == "pip")
        g = 0 if sh in ON[who] else -9
        if win:
            m.sfx("swish", frame=f + 4, gain=-12 + g, pan=PAN[who]); m.sfx("wood_creak", frame=f + 6, gain=-11 + g, pan=PAN[who])
        else:
            m.sfx("cloth", frame=f + 3, gain=-11 + g, pan=PAN[who])
    if ev != "both": m.sfx("splash", frame=f + 1, gain=-15 if shot_of(f) != 3 else -9, pan=0.0)
# ---------------- final yank, burst, tangle flies and lands
m.sfx("cloth", frame=330, gain=-9)
m.sfx("wood_creak", frame=333, gain=-7)
m.sfx("splash", frame=336, gain=-2); m.sfx("splash", frame=338, gain=-8, pan=0.2)
m.sfx("whoosh", frame=344, gain=-6)
m.sfx("body_fall", frame=342, gain=-13, pan=-0.4); m.sfx("body_fall", frame=343, gain=-13, pan=0.4)
m.sfx("item_drop", frame=356, gain=-6)
m.sfx("pop", frame=352, gain=-12)
for k, f in enumerate(range(362, 416, 13)):                  # frantic reeling
    m.sfx("fishing_reel", frame=f, gain=-8, pan=-0.3 if k % 2 else 0.3, pitch=1.5 if k % 2 else 0.5)
# ---------------- bonk + stars
m.sfx("bonk", frame=430, gain=0); m.sfx("boing", frame=431, gain=-6)
m.sfx("stinger_bonk", frame=430, gain=-8)
m.sfx("magic", frame=433, gain=-16)
# ---------------- realisation
m.sfx("pop", frame=482, gain=-12, pan=-0.2); m.sfx("pop", frame=484, gain=-13, pan=0.2)
m.sfx("stinger_fail", frame=503, gain=-7)
# ---------------- grandpa's real catch
m.sfx("bubble", frame=552, gain=-10, pan=-0.2)
m.sfx("whoosh", frame=561, gain=-7)
m.sfx("splash", frame=563, gain=-5, pan=0.1)
m.sfx("splash", frame=580, gain=-6, pan=0.25); m.sfx("squish", frame=582, gain=-11, pan=0.25)
m.sfx("jingle_win", frame=588, gain=-10)
m.sfx("cartoon_bloop", frame=599, gain=-9)
m.sfx("ui_swish", frame=600, gain=-12)
# ---------------- footsteps on the real plant frames (louder when on screen)
for who in ("pip", "rocky"):
    on = [f for f in st[who] if 1 <= f <= N and shot_of(int(round(f))) in ON[who]]
    off = [f for f in st[who] if 1 <= f <= N and shot_of(int(round(f))) not in ON[who]]
    m.steps(on, "grass", gain=-6 if who == "pip" else -4, pan=PAN[who])
    m.steps(off, "grass", gain=-17, pan=PAN[who])
for (o, l) in st.get("pip_jumps", []) + st.get("rocky_jumps", []): m.sfx("land", frame=l, gain=-8)
rep = m.render(os.path.join(A, "SH23_audio.wav"))
m.write_register(os.path.join(A, "SH23_audio_register.json"))
open(os.path.join(A, "SH23_credits.txt"), "w").write(m.credits() + "\n")
print(rep); print(m.credits())
