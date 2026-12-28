"""SH21 audio via /home/user/musiclab mixer: warm mornings -> sneaky/mystery night -> sad CU -> warm/happy ending.
SFX on the animation's real frames (steps.json from dev/steps.py = plant frames)."""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, "audio")
st = json.load(open(os.path.join(A, "steps.json")))
FPS = 24; T = 828 / FPS
m = Mix(T, fps=FPS, seed=21)
s = lambda f: f / FPS
# ---- music
m.music("warm", 0.0, s(232), hits=[s(33), s(118)], gain=-6, seed=4, fade_in=0.2, fade_out=0.6)
m.music("sneaky", s(226), s(326), gain=-8, seed=5, fade_in=0.4, fade_out=0.5)
m.music("mystery", s(322), s(496), hits=[s(429)], gain=-8, seed=6, fade_in=0.4, fade_out=0.7)
m.music("sad", s(492), s(556), gain=-7, seed=7, fade_in=0.4, fade_out=0.5)
m.music("warm", s(552), T, hits=[s(612), s(729), s(812)], gain=-5, seed=8, fade_in=0.4, fade_out=1.2)
# ---- ambience
m.amb("amb_birds", 0, s(232), gain=-12)
m.amb("amb_night", s(228), s(553), gain=-11)
m.amb("amb_birds", s(552), T, gain=-12)
# ---- footsteps on plant frames
for nm, chars in st.items():
    for k, d in chars.items():
        surf = "grass" if nm == "s04" else "gravel"
        m.steps(d["steps"], surf, gain=-9 if k == "pip" else -7, pan=0.0)
        for off, land in d["jumps"]:
            m.sfx("land", frame=land, gain=-10)
# ---- action sfx
m.sfx("door_open", frame=3, gain=-9, pan=-0.2)        # s01 Pip opens door
m.sfx("paper", frame=36, gain=-12)                     # sign noticed
m.sfx("cartoon_bloop", frame=33, gain=-9)              # take
m.sfx("door_open", frame=74, gain=-9, pan=-0.2)        # s02 door
m.sfx("cartoon_bloop", frame=118, gain=-9)             # take day 2
m.sfx("jump", frame=140, gain=-11); m.sfx("boing", frame=148, gain=-14)   # happy hop
m.sfx("swish", frame=176, gain=-15)                    # hands to chest day 3
m.sfx("cloth", frame=221, gain=-13)                    # nod
m.sfx("rustle", frame=285, gain=-9, pan=-0.3)          # Pip dives behind hedge
m.sfx("rustle", frame=296, gain=-12, pan=-0.3)
m.sfx("cloth", frame=410, gain=-12)                    # Rocky lowers sign
m.sfx("block_place_wood", frame=429, gain=-6)          # sign planted
m.sfx("rustle", frame=500, gain=-15, pan=-0.2)         # hedge leaves in CU
m.sfx("door_open", frame=557, gain=-8, pan=0.2)        # s08 Rocky double door
m.sfx("cloth", frame=590, gain=-12)                    # stretch
m.sfx("cartoon_bloop", frame=612, gain=-8)             # Rocky sees the sign
for i, f in enumerate(range(671, 699, 5)):             # Pip's big wave
    m.sfx("swish", frame=f, gain=-16, pan=-0.2)
m.sfx("pop", frame=663, gain=-10)                      # Rocky take
m.sfx("magic", frame=729, gain=-13)                    # head pat sparkle
m.sfx("laugh_group", frame=732, gain=-15)              # non-verbal giggles
m.sfx("jump", frame=796, gain=-11); m.sfx("land", frame=812, gain=-9)
m.sfx("ding", frame=800, gain=-14)                     # end card heart
rep = m.render(os.path.join(A, "SH21_audio.wav"))
m.write_register(os.path.join(A, "SH21_asset_register.json"))
open(os.path.join(A, "SH21_credits.txt"), "w").write(m.credits() + "\n")
print(rep); print(m.credits())
