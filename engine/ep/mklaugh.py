import wave, os, numpy as np
from piper import PiperVoice, SynthesisConfig
VD = "/tmp/claude-0/s/085304137031/scratchpad/voices/"; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx") + "/"
v = PiperVoice.load(VD + "en_US-norman-medium.onnx")
for name, text, ls in (("villain_laugh", "Ha ha ha ha ha!", 1.15), ("villain_laugh_low", "Heh heh heh heh.", 1.3), ("villain_gasp", "Ahh!", 1.0)):
    p = OUT + name + "_raw.wav"
    with wave.open(p, "wb") as w: v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=ls, noise_scale=0.8, noise_w_scale=0.9))
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    idx = np.arange(0, len(x) - 1, 0.82); x = np.interp(idx, np.arange(len(x)), x)
    y = x.copy(); d = int(0.09 * sr); y[d:] += 0.35 * x[:-d]; d2 = int(0.23 * sr); y[d2:] += 0.2 * x[:-d2]; x = np.tanh(y * 1.8) / 1.3
    x = np.concatenate([x, np.zeros(int(0.4 * sr))]); x = x / (np.abs(x).max() + 1e-6) * 0.9
    idx = np.arange(0, len(x) - 1, sr / 44100); x = np.interp(idx, np.arange(len(x)), x)
    with wave.open(OUT + name + ".wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(44100); o.writeframes((x * 32767).astype(np.int16).tobytes())
    os.remove(p); print(name, round(len(x) / 44100, 2))
