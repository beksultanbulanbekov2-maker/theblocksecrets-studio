import json, wave, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import VOICE, LINES
from piper import PiperVoice, SynthesisConfig
VD = "/tmp/claude-0/s/085304137031/scratchpad/voices/"; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo") + "/"
cache = {}; info = {}
for lid, who, text in LINES:
    m, spk, spd = VOICE[who]
    if m not in cache: cache[m] = PiperVoice.load(VD + m + ".onnx")
    cfg = SynthesisConfig(speaker_id=spk, length_scale=1.0 / spd, noise_scale=0.6, noise_w_scale=0.7)
    p = OUT + lid + "_raw.wav"
    with wave.open(p, "wb") as w: cache[m].synthesize_wav(text, w, syn_config=cfg)
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    # character processing (resample = pitch+speed change)
    ratio = {"grim": 0.86, "kid": 1.28, "old": 0.96}.get(who, 1.0)
    if ratio != 1.0:
        idx = np.arange(0, len(x) - 1, ratio); x = np.interp(idx, np.arange(len(x)), x)
    if who == "grim":   # dark echo + slight distortion
        y = x.copy(); d = int(0.09 * sr); y[d:] += 0.35 * x[:-d]; d2 = int(0.21 * sr); y[d2:] += 0.18 * x[:-d2]; x = np.tanh(y * 1.6) / 1.3
    if who == "old":
        y = x.copy(); d = int(0.12 * sr); y[d:] += 0.22 * x[:-d]; x = y
    x = np.concatenate([np.zeros(int(0.05 * sr)), x, np.zeros(int(0.15 * sr))])
    x = x / (np.max(np.abs(x)) + 1e-6) * 0.9
    sr2 = 44100; idx = np.arange(0, len(x) - 1, sr / sr2); x = np.interp(idx, np.arange(len(x)), x)
    with wave.open(OUT + lid + ".wav", "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr2); o.writeframes((x * 32767).astype(np.int16).tobytes())
    os.remove(p)
    hop = sr2 // 24; env = [float(np.sqrt(np.mean(x[i:i + hop] ** 2))) for i in range(0, len(x), hop)]
    mx = max(env) or 1; env = [round(min(1, v / mx * 1.2), 2) for v in env]
    info[lid] = dict(who=who, text=text, dur=round(len(x) / sr2, 2), env=env)
    print(lid, who, info[lid]["dur"])
json.dump(info, open(OUT + "lines.json", "w"))
