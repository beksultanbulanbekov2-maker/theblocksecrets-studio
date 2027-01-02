"""MS36 hook test mix (0-10 s). Event times in seconds (global); override SIZZLE etc. via env when act_H timing is final."""
import sys, os, json, numpy as np
sys.path.insert(0, "/home/user/musiclab")
import mixer as MX
from mixer import Mix, _read
E = lambda k, d: float(os.environ.get(k, d))
SIZZLE, FLARE, WHIMPER = E("SIZZLE", 3.1), E("FLARE", 5.1), E("WHIMPER", 1.55)
DUR = 10.0
m = Mix(DUR)
m.music_file("/home/user/musiclab/ms36/MS36_music.wav", 0.0, gain=0.0, credit="Original arrangement of E. Grieg 'In the Hall of the Mountain King' (public domain) + original theme")
REG = {r["id"]: r for r in json.load(open("/home/user/musiclab/sfx36/register.json"))}
used = []
def ext(i, t, gain=0.0, bus="sfx", length=None, fade=0.05):
    y = _read(f"/home/user/musiclab/sfx36/{i}.flac").copy()
    if length: n = int(length * MX.SR); y = y[:n]; f = int(fade * MX.SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    m._place(bus, y, t, gain); used.append(REG[i])
# storm section 0-6.0
m.amb("rain", 0.0, 6.0, gain=-3.0, fade=0.3)
m.amb("amb_water", 0.0, 6.0, gain=-1.0, fade=0.3)       # river roar
ext("thunder_roll", 0.05, gain=-4.0, bus="amb", length=5.9)
ext("whimper_2", 0.25, gain=-14.0, length=0.6)
ext("whimper_1", WHIMPER, gain=-4.0, length=1.3)
for t in (1.58, 1.87, 2.17): m.sfx("splash", t=t, gain=-15.0)
ext("heartbeat_slow", 2.2, gain=-8.0); ext("heartbeat_fast", 4.0, gain=-8.0)
ext("sizzle_2", SIZZLE, gain=-5.0, length=1.2)
m.sfx("splash", t=SIZZLE - 0.08, gain=-12.0)
# 6.0 dead silence (black card) -> birds fade in
ext("sizzle_4", FLARE, gain=-14.0, length=0.5)
m.amb("birds", 7.2, 10.0, gain=-6.0, fade=0.8)
m.amb("wind", 8.0, 10.0, gain=-16.0, fade=0.8)
out = sys.argv[1] if len(sys.argv) > 1 else "/home/user/musiclab/ms36/MS36_hook_audio.wav"
# hard silence 6.0-7.2 on all buses
for k in m.bus:
    a, b = int(6.0 * MX.SR), int(7.2 * MX.SR); f = int(0.03 * MX.SR)
    m.bus[k][a:a + f] *= np.linspace(1, 0, f)[:, None]; m.bus[k][a + f:b] = 0
m.render(out, lufs=-14.0)
json.dump(dict(sfx=list(m.used.values()), extra=used, music=m.music_used), open(out.replace(".wav", "_register.json"), "w"), indent=1, default=str)
print("ok", out)
