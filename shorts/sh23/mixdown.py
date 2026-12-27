"""Mix VO + SFX + music into audio/soundtrack.wav (stereo, ~-14 LUFS) and write kit timeline.json (subs/overlays/flash in frames)."""
import os, json, wave, subprocess, re, numpy as np
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); SR = 44100; FPS = 24

def rd(p):
    w = wave.open(p); ch = w.getnchannels(); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1) if ch > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x)
    return x
def wr(p, st):
    with wave.open(p, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())

order = re.findall(r'\("(s\d\d[a-z]?)", *[\d.]+, *s', open(D + "/shots.py").read())
plans = [json.load(open(D + f"/plan/{s}.json")) for s in order]
total_f = plans[-1]["off"] + plans[-1]["n"]; N = int(total_f / FPS * SR) + SR
L = np.zeros(N); R = np.zeros(N); VO = np.zeros(N); voinfo = json.load(open(D + "/vo/lines.json")) if os.path.exists(D + "/vo/lines.json") else {}
tl = dict(frames=total_f, subs=[], overlays=[], flash=[])
cache = {}
def place(x, t, gain=1.0, pan=0.0, end=None, target="sfx"):
    s = int(t * SR)
    if s >= N: return
    if end is not None:
        e = int(end * SR) - s
        if 0 < e < len(x):
            x = x[:e].copy(); fl = min(len(x), int(0.3 * SR)); x[-fl:] *= np.linspace(1, 0, fl)
    x = x[:N - s]
    if target == "vo": VO[s:s + len(x)] += x * gain
    else:
        L[s:s + len(x)] += x * gain * np.sqrt(0.5 * (1 - pan)) * 1.41; R[s:s + len(x)] += x * gain * np.sqrt(0.5 * (1 + pan)) * 1.41
missing = set()
for p in plans:
    t0 = p["off"] / FPS; t1 = (p["off"] + p["n"]) / FPS
    for ln in p["lines"]:
        x = rd(D + f"/vo/{ln['id']}.wav"); place(x, t0 + ln["t"], 1.0, target="vo")
        f0 = p["off"] + int(ln["t"] * FPS) + 1; f1 = min(p["off"] + p["n"], f0 + int((voinfo[ln["id"]]["dur"] + 0.35) * FPS))
        tl["subs"].append(dict(img=f"sub_{ln['id']}.png", f0=f0, f1=max(f1, f0 + 30)))
    for s in p["sfx"]:
        fn = D + f"/sfx/{s['name']}.wav"
        if not os.path.exists(fn): missing.add(s["name"]); continue
        if fn not in cache: cache[fn] = rd(fn)
        place(cache[fn], t0 + s["t"], 0.55 * s.get("vol", 1.0), s.get("pan", 0.0), end=t1 + 0.6)
    for o in p.get("overlays", []):
        tl["overlays"].append(dict(img=o["img"], f0=p["off"] + int(o["t0"] * FPS) + 1, f1=p["off"] + int(o["t1"] * FPS)))
    for fsec in p.get("flash", []): tl["flash"].append(p["off"] + int(fsec * FPS) + 1)
print("missing sfx:", sorted(missing))
# music with ducking under dialogue
mw = wave.open(D + "/audio/music.wav"); m = np.frombuffer(mw.readframes(mw.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
m = m[:N] if len(m) >= N else np.vstack([m, np.zeros((N - len(m), 2))])
def _ma(x, k):   # fast moving average (same length), replaces O(N*k) np.convolve
    c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.zeros(k)])); return (c[k:k + len(x)] - c[:len(x)]) / k
env = np.abs(VO); k = int(0.25 * SR); env = _ma(env, k); duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
duck = _ma(duck, k)
mus = 0.42
L += m[:, 0] * mus * duck; R += m[:, 1] * mus * duck
# VO: light presence EQ (cut rumble), centred
VO = sosfilt(butter(2, 90 / (SR / 2), "high", output="sos"), VO) * 1.15
L += VO; R += VO
st = np.stack([L, R], 1)
def lufs(st):
    tmp = D + "/audio/_m.wav"; wr(tmp, st)
    r = subprocess.run(["ffmpeg", "-nostats", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    v = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); os.remove(tmp); return v
pk = np.abs(st).max(); st = st / pk * 0.5
for it in range(3):
    I = lufs(st); g = 10 ** ((-14.0 - I) / 20); st = st * g
    st = np.tanh(st * 1.3) / 1.3 * (0.95 / max(0.95, np.abs(np.tanh(st * 1.3) / 1.3).max()))   # soft limiter, peak <= -0.45 dBFS
    print("iter", it, "LUFS before", round(I, 2))
I = lufs(st); print("final LUFS", round(I, 2), "peak dB", round(20 * np.log10(np.abs(st).max()), 2))
wr(D + "/audio/soundtrack.wav", st)
json.dump(tl, open(D + "/audio/timeline.json", "w"), indent=0)
print("frames", total_f, "subs", len(tl["subs"]), "overlays", len(tl["overlays"]), "flash", tl["flash"])
