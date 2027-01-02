"""Cut/normalise extra CC0 sounds for MS36 into sfx36/*.flac + register.json (sources in dl/oga/<slug>/meta.json)."""
import soundfile as sf, numpy as np, json, os
from scipy.signal import resample_poly
D = "/home/user/musiclab/dl/oga"; O = "/home/user/musiclab/sfx36"; SR = 44100
def load(p):
    y, sr = sf.read(p, always_2d=True, dtype="float32")
    if sr != SR: y = resample_poly(y, SR, sr, axis=0).astype(np.float32)
    if y.shape[1] == 1: y = np.repeat(y, 2, 1)
    return y[:, :2]
def norm(y, peak_db=-3.0):
    p = np.abs(y).max() + 1e-9; return y * (10 ** (peak_db / 20) / p)
def fade(y, a=0.005, b=0.05):
    n = len(y); ia, ib = int(a * SR), int(b * SR)
    y[:ia] *= np.linspace(0, 1, ia)[:, None]; y[n - ib:] *= np.linspace(1, 0, ib)[:, None]; return y
REG = []
def put(name, src_rel, y, slug):
    meta = json.load(open(f"{D}/{slug}/meta.json"))
    sf.write(f"{O}/{name}.flac", fade(norm(y)), SR)
    REG.append(dict(id=name, file=f"{name}.flac", source=src_rel, pack=meta["title"], author=meta["author"],
                    licence=meta["chosen_license"], url=meta["url"]))
y = load(f"{D}/rain-long-thunder/rain-thunder.ogg"); put("thunder_roll", "rain-thunder.ogg 21.0-31.5s", y[int(21.0*SR):int(31.5*SR)], "rain-long-thunder")
put("thunder_crack", "rain-thunder.ogg 21.6-25.0s", y[int(21.6*SR):int(25.0*SR)], "rain-long-thunder")
for i in range(1, 6):
    put(f"sizzle_{i}", f"steam hisses - Marker #{i}.wav", load(f"{D}/steam-release-sounds/x/steam hisses - Marker #{i}.wav"), "steam-release-sounds")
for i, f in enumerate(["teleport_01.ogg", "teleport_02.ogg"], 1):
    put(f"teleport_{i}", f, load(f"{D}/50-cc0-sci-fi-sfx/x/{f}"), "50-cc0-sci-fi-sfx")
put("heartbeat_slow", "heartbeat_slow_0.wav", load(f"{D}/heartbeat-sounds/heartbeat_slow_0.wav"), "heartbeat-sounds")
put("heartbeat_fast", "heartbeat_fast_0.wav", load(f"{D}/heartbeat-sounds/heartbeat_fast_0.wav"), "heartbeat-sounds")
put("whimper_1", "Sad Dog.wav", load(f"{D}/dog-sounds/x/Dog/Sad Dog.wav"), "dog-sounds")
put("whimper_2", "Sad Dog 1.wav", load(f"{D}/dog-sounds/x/Dog/Sad Dog 1.wav"), "dog-sounds")
for i, f in enumerate(["Dog.wav", "Dog 1.wav", "Dog 2.wav"], 1):
    put(f"dog_{i}", f, load(f"{D}/dog-sounds/x/Dog/{f}"), "dog-sounds")
json.dump(REG, open(f"{O}/register.json", "w"), indent=1); print(len(REG), "sounds")
