"""footsteps on real foot-plant frames + light music + birds, via /home/user/musiclab/mixer.py"""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, "..", "test")
st = json.load(open(os.path.join(T, "steps.json")))
m = Mix(5.0, fps=24, seed=11)
m.music("playful", 0.0, 5.0, hits=[47 / 24, 64 / 24], gain=-3, seed=5, fade_in=0.2, fade_out=0.6)
m.amb("amb_birds", 0, 5.0, gain=-7)
m.steps([f for f in st["pip"] if f < 45], "grass", gain=-3, pan=-0.25)
m.steps([f for f in st["pip"] if f >= 45], "grass", gain=-9, pan=-0.2)
m.steps([f for f in st["rocky"] if f < 70], "grass", gain=-8, pan=0.2)
m.steps([f for f in st["rocky"] if f >= 70], "grass", gain=-2, pan=0.15)
rep = m.render(os.path.join(T, "T5_audio.wav"))
import mixer as _mx, functools
_mx.json.dump = functools.partial(json.dump, default=float)   # mixer register has numpy float32 values
m.write_register(os.path.join(T, "T5_asset_register.json"))
open(os.path.join(T, "T5_credits.txt"), "w").write(m.credits() + "\n")
print(rep); print(m.credits())
