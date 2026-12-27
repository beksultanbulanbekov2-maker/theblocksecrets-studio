"""10-second demo: Pip walks on grass (footsteps), camera whip (whoosh), bonk on the head,
falls into the pond (splash), birds + stream ambience, happy score with hit points.
    audioenv/bin/python demo_mix.py   -> demos/demo_mix.wav + demos/demo_mix_register.json + demos/demo_mix_credits.txt"""
import os, json
from mixer import Mix

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(10.0, fps=24, seed=7)
m.music("playful", 0.0, 10.0, hits=[4.0, 6.5], gain=0, seed=3)
m.amb("amb_birds", 0, 10, gain=-4)
m.amb("amb_stream", 5.5, 10, gain=-8)
m.steps(range(6, 90, 9), "grass", gain=-2, pan=-0.15)       # walk 0.25 s .. 3.6 s
m.sfx("whoosh", t=3.75, gain=-3, pan=0.3)                    # camera whip
m.sfx("punch", t=4.0, gain=-1)                               # bonk lands on the hit point
m.sfx("boing", t=4.05, gain=-6) if "boing" in {v["category"] for v in m.idx["sounds"].values()} else None
m.sfx("cloth", t=4.3, gain=-6)
m.steps([5.0 * 24 + i * 5 for i in range(4)], "grass", gain=-1, pan=0.1)   # stumbling run
m.sfx("jump", t=6.1, gain=-4)
m.sfx("splash", t=6.5, gain=0, pan=0.05)                      # into the pond on hit 2
m.sfx("bubble", t=7.3, gain=-8)
m.sfx("pop", t=8.6, gain=-6)
rep = m.render(os.path.join(HERE, "demos", "demo_mix.wav"))
m.write_register(os.path.join(HERE, "demos", "demo_mix_register.json"))
open(os.path.join(HERE, "demos", "demo_mix_credits.txt"), "w").write(m.credits() + "\n")
print(json.dumps(rep))
print(m.credits())
