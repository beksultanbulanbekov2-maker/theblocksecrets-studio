"""SH21 synthesized SFX (all generated here = original). writes sfx/<name>.wav"""
import os, wave, numpy as np
from sfxlib import *
rng2 = np.random.default_rng(21)
def chirp_bird(d=6.0, n=14):
    y = np.zeros(int(d * SR))
    for k in range(n):
        st = rng2.uniform(0, d - 0.6); f = rng2.uniform(2600, 4200); m = rng2.integers(2, 5)
        for j in range(m):
            dd = rng2.uniform(0.05, 0.11); s = sweep(f * rng2.uniform(0.9, 1.1), f * rng2.uniform(1.1, 1.4), dd) * adsr(int(dd * SR), 0.01, 0.04)
            y += at(s * rng2.uniform(0.2, 0.5), st + j * 0.13, d)
    return y + filt(noise(d), "bp", (300, 1200)) * 0.03
def crickets(d=6.0):
    t = T(d); y = np.zeros(len(t))
    for f, rate, ph in ((4200, 11, 0), (4700, 13, 1.3), (3900, 9, 2.1)):
        gate = (np.sin(2 * np.pi * rate * t + ph) > 0.4) * (np.sin(2 * np.pi * 0.7 * t + ph) > -0.3)
        y += np.sin(2 * np.pi * f * t) * gate * 0.3
    return filt(y, "bp", (3000, 6000)) + filt(noise(d), "low", 400) * 0.04
def rain(d=6.0):
    n = int(d * SR); y = filt(noise(d), "bp", (800, 7000)) * 0.35 + filt(noise(d), "low", 500) * 0.2
    drops = noise(d) * (rng2.random(n) < 0.004); return y + filt(drops, "bp", (1500, 5000)) * 1.5
def knock_wood(d=0.25, f=180): n = int(d * SR); return (sweep(f * 1.5, f, d) * expd(n, 35) + filt(noise(d), "bp", (400, 2500)) * expd(n, 45) * 0.6)
def soft_step(d=0.16): n = int(d * SR); return filt(noise(d), "bp", (150, 1200)) * expd(n, 38) * 0.8 + sweep(160, 90, d) * expd(n, 40) * 0.4
def chime(notes, d=1.2, k=3.0):
    y = np.zeros(int(d * SR))
    for i, f in enumerate(notes):
        m = int((d - i * 0.07) * SR); y[int(i * 0.07 * SR):int(i * 0.07 * SR) + m] += (np.sin(2 * np.pi * f * T(m / SR)) + 0.3 * np.sin(4 * np.pi * f * T(m / SR))) * expd(m, k)
    return y
X = {
 "door_open": lambda: mix(knock_wood(0.2, 220) * 0.6, at(creak(0.8) * 0.7, 0.05, 0.9)),
 "step_soft": lambda: soft_step(), "step_heavy": lambda: soft_step(0.22) * 1.2 + sweep(110, 60, 0.22) * expd(int(0.22 * SR), 25) * 0.5,
 "tiptoe": lambda: filt(noise(0.08), "bp", (900, 4000)) * expd(int(0.08 * SR), 60) * 0.6,
 "tiptoe_heavy": lambda: filt(noise(0.12), "bp", (300, 2500)) * expd(int(0.12 * SR), 45) * 0.8,
 "run_light": lambda: mix(*[at(soft_step(0.12), k * 0.13, 0.7) for k in range(5)]),
 "whoosh_soft": lambda: whoosh(0.45, 400, 2200) * 0.5, "birds_amb": lambda: chirp_bird(6.0), "crickets": lambda: crickets(6.0),
 "rain_loop": lambda: rain(4.0) * adsr(int(4 * SR), 0.2, 0.4),
 "shrug": lambda: filt(noise(0.35), "bp", (600, 3000)) * adsr(int(0.35 * SR), 0.08, 0.2) * 0.4 + sweep(500, 700, 0.3) * adsr(int(0.3 * SR), 0.05, 0.2) * 0.15,
 "boing_small": lambda: sweep(220, 520, 0.28) * (1 + 0.4 * np.sin(2 * np.pi * 28 * T(0.28))) * expd(int(0.28 * SR), 9) * 0.6,
 "sparkle": lambda: chime((1568, 1976, 2349, 3136), 1.3, 3.5) * 0.4,
 "blush_chime": lambda: chime((1047, 1319, 1568), 1.0, 4) * 0.4,
 "yawn_air": lambda: filt(noise(0.9), "bp", (300, 1100)) * adsr(int(0.9 * SR), 0.3, 0.4) * 0.35,
 "surprise_pop": lambda: sweep(400, 1300, 0.12) * expd(int(0.12 * SR), 18) * 0.6,
 "pop": lambda: sweep(300, 1100, 0.1) * expd(int(0.1 * SR), 25) * 0.8,
 "pickup": lambda: filt(noise(0.2), "bp", (800, 3500)) * adsr(int(0.2 * SR), 0.02, 0.12) * 0.5,
 "bite": lambda: mix(*[at(filt(noise(0.06), "bp", (1500, 6000)) * expd(int(0.06 * SR), 50), k * 0.045, 0.3) for k in range(5)]),
 "click": lambda: knock_wood(0.06, 900) * 0.5, "tick": lambda: knock_wood(0.08, 600) * 0.4,
 "drip": lambda: sweep(900, 1800, 0.08) * expd(int(0.08 * SR), 40) * 0.6,
 "tension_soft": lambda: (tone(110, 2.5, (1, 2)) * 0.3 + filt(noise(2.5), "low", 300) * 0.2) * adsr(int(2.5 * SR), 0.8, 0.8),
 "sign_plant": lambda: mix(knock_wood(0.3, 120) * 1.2, at(filt(noise(0.3), "low", 900) * expd(int(0.3 * SR), 14) * 0.8, 0.02, 0.4)),
 "sniff": lambda: filt(noise(0.25), "bp", (1500, 5000)) * adsr(int(0.25 * SR), 0.12, 0.08) * 0.35,
 "hug_cloth": lambda: filt(noise(0.7), "bp", (400, 2500)) * adsr(int(0.7 * SR), 0.15, 0.4) * 0.5,
}
if __name__ == "__main__":
    for name, fn in X.items():
        x = np.asarray(fn(), float); x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
        x[:64] *= np.linspace(0, 1, 64); x[-256:] *= np.linspace(1, 0, 256)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(len(X), "sfx written")
