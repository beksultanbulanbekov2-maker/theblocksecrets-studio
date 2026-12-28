"""T5b audio via /home/user/musiclab/mixer.py: playful score (hit on Rocky's landing), birds, footsteps on real plant
frames (from footqc2 steps), SFX synced to the action. No monkeypatch: tests the fixed write_register."""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "test2")
qc = json.load(open(os.path.join(H, "qc_b.json")))
st = qc["steps"]; off, land = st["rocky_jumps"][0]
m = Mix(5.0, fps=24, seed=7)
m.music("playful", 0.0, 5.0, hits=[land / 24], gain=-4, seed=3, fade_in=0.15, fade_out=0.5)
m.amb("amb_birds", 0, 5.0, gain=-9)
m.sfx("swish", frame=9, gain=-13, pan=-0.3)                     # Pip raises hand to wave
m.sfx("cartoon_bloop", frame=14, gain=-7, pan=0.25)              # Rocky surprise take
for i, f in enumerate((28, 33, 38, 43, 48, 53)):                 # each swing of the big wave
    m.sfx("swish", frame=f, gain=-15, pan=0.3 if i % 2 else 0.1)
m.sfx("cloth", frame=55, gain=-10, pan=0.2)                      # crouch
m.sfx("jump", frame=off, gain=-6, pan=0.2)                       # take-off
m.sfx("whoosh", frame=off + 2, gain=-10, pan=0.1)
m.sfx("pop", frame=64, gain=-11, pan=-0.25)                      # Pip flinch take
m.sfx("land", frame=land, gain=-4, pan=0.1)                      # landing (squash)
m.sfx("boing", frame=land, gain=-9, pan=0.1)
m.steps([f for f in st["rocky"]], "grass", gain=-5, pan=0.1)     # stagger steps
for f in (74, 79): m.sfx("swish", frame=f, gain=-14, pan=0.15)   # windmilling arms
m.sfx("laugh_group", frame=88, gain=-14)                         # non-verbal giggle under the laugh
rep = m.render(os.path.join(T, "T5b_audio.wav"))
m.write_register(os.path.join(T, "T5b_asset_register.json"))
open(os.path.join(T, "T5b_credits.txt"), "w").write(m.credits() + "\n")
print(rep); print(m.credits())
