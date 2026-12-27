"""SH22 synthesized comedy SFX (all procedural = original). -> sfx/<name>.wav"""
import os, sys, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
from sfxlib import SR, OUT, rng

def env_n(d, a=0.005, r=0.1): return adsr(int(d * SR), a, r)
def blip(f0, f1, d, k=12, w="sin"): return sweep(f0, f1, d, w) * expd(int(d * SR), k)
def bubble(d=0.08, f=600):
    t = T(d); fr = f * (1 + 2.5 * t / d); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * expd(len(t), 40)
def bubbles(d=1.2, n=14, lo=350, hi=1100):
    y = np.zeros(int(d * SR))
    for k in range(n):
        st = rng.uniform(0, d - 0.12); y += at(bubble(rng.uniform(0.05, 0.1), rng.uniform(lo, hi)) * rng.uniform(0.4, 1), st, d)
    return y
def splash_(d=1.6, big=1.0):
    n = int(d * SR); hit = filt(noise(d), "bp", (300, 6000)) * expd(n, 5) * 1.3
    body = filt(noise(d), "low", 900) * expd(n, 3) * 0.8
    spr = filt(noise(d), "high", 3000) * (rng.random(n) < 0.08) * expd(n, 2.5) * 1.5
    return (hit + body + spr + at(bubbles(1.0, 10), 0.25, d) * 0.5 + boom(d, 90, 40, 6) * 0.5 * big)
def whistle(f0, f1, d):
    t = T(d); f = f0 + (f1 - f0) * (t / d); vib = 1 + 0.012 * np.sin(2 * np.pi * 6 * t)
    return np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * adsr(len(t), 0.02, 0.08) * 0.8
def trombone(freqs, durs):
    out = []
    for f, d in zip(freqs, durs):
        t = T(d); vib = 1 + 0.02 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / d * 2 - 0.6, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR; x = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 9))
        out.append(filt(x, "low", 1800) * adsr(len(t), 0.03, 0.12))
    y = np.concatenate(out); return filt(y, "bp", (120, 2500))
def bell(f, d=1.4, k=3.5):
    n = int(d * SR); return sum(np.sin(2 * np.pi * f * h * T(d)) * expd(n, k * (1 + i * 0.7)) / (1 + i) for i, h in enumerate((1, 2.76, 5.4, 8.9)))
def birds(d=8.0):
    y = np.zeros(int(d * SR))
    for k in range(16):
        st = rng.uniform(0, d - 0.5); f = rng.uniform(2600, 4200)
        for j in range(rng.integers(2, 5)):
            y += at(sweep(f, f * rng.uniform(1.1, 1.35), 0.07) * expd(int(0.07 * SR), 25) * 0.35, st + j * 0.09, d)
    return y + filt(noise(d), "bp", (300, 1500)) * 0.05
def wood_tap(f=500, d=0.12): return (np.sin(2 * np.pi * f * T(d)) * expd(int(d * SR), 45) + filt(noise(d), "bp", (800, 3000)) * expd(int(d * SR), 70) * 0.5)

S = {
 "slam": lambda: mix(boom(0.7, 110, 45, 7) * 1.2, impact(0.4, 140, 4000) * 0.8, at(whoosh(0.25, 800, 3000) * 0.4, 0, 0.7)),
 "meadow": lambda: birds(8.0) * adsr(int(8 * SR), 0.5, 0.8),
 "point": lambda: blip(700, 1400, 0.15, 14) * 0.6,
 "boing": lambda: (np.sin(2 * np.pi * np.cumsum(180 * (1 + 0.9 * np.sin(2 * np.pi * 9 * T(0.7)) * np.exp(-T(0.7) * 3)) + 220 * T(0.7)) / SR) * expd(int(0.7 * SR), 3.5)),
 "yell_up": lambda: whistle(500, 1500, 0.55),
 "faint": lambda: whistle(1400, 300, 0.8),
 "splash": lambda: splash_(1.6, 1.0),
 "splash_small": lambda: splash_(1.0, 0.4) * 0.8,
 "bubbles": lambda: bubbles(1.0, 16),
 "splutter": lambda: mix(bubbles(0.6, 12, 250, 700), filt(noise(0.5), "bp", (400, 2000)) * (rng.random(int(0.5 * SR)) < 0.15) * 0.8),
 "paddle": lambda: filt(noise(0.25), "bp", (400, 3000)) * adsr(int(0.25 * SR), 0.02, 0.18) * 0.8 + bubbles(0.25, 3) * 0.4,
 "climb": lambda: mix(splash_(0.8, 0.2) * 0.5, at(step(0.2, 90), 0.35, 0.8)),
 "drip": lambda: mix(*[at(bubble(0.06, rng.uniform(900, 1500)) * 0.6, k * 0.33, 1.6) for k in range(5)]),
 "grumble": lambda: (sweep(95, 80, 0.7, "saw") * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * T(0.7)))) * adsr(int(0.7 * SR), 0.05, 0.2) * 0.4,
 "stomp": lambda: mix(impact(0.4, 70, 1500) * 1.2, step(0.25, 80)),
 "knuckle": lambda: mix(*[at(filt(noise(0.03), "bp", (1500, 6000)) * expd(int(0.03 * SR), 150) * 1.3, k * 0.045, 0.3) for k in range(4)]),
 "tap": lambda: wood_tap(900, 0.1) * 0.6 + bell(2093, 0.5, 8) * 0.25,
 "pop": lambda: mix(blip(320, 900, 0.14, 18) * 0.9, impact(0.2, 160, 3000) * 0.6),
 "whoosh_s": lambda: whoosh(0.25, 600, 3500) * 0.7,
 "steps_walk": lambda: mix(*[at(step(0.16, 120), k * 0.29, 3.2) for k in range(11)]) * 0.7,
 "ding_small": lambda: bell(1568, 0.8, 5) * 0.5,
 "creak": lambda: creak(0.6) * 1.2 + wood_tap(260, 0.15) * 0.4,
 "poof": lambda: filt(noise(0.6), "bp", (300, 2200)) * adsr(int(0.6 * SR), 0.01, 0.45) * 0.9,
 "glow_off": lambda: sweep(1200, 200, 0.35) * expd(int(0.35 * SR), 6) * 0.4,
 "wahwah": lambda: trombone((233.1, 220.0, 207.7, 196.0), (0.28, 0.28, 0.28, 0.75)),
 "paper": lambda: filt(noise(0.4), "bp", (1500, 7000)) * (0.5 + 0.5 * (rng.random(int(0.4 * SR)) < 0.3)) * adsr(int(0.4 * SR), 0.02, 0.2) * 0.6,
 "sting_q": lambda: mix(bell(659.3, 1.2, 3) * 0.4, at(bell(830.6, 1.0, 3) * 0.4, 0.18, 1.2)),
 "turn_creep": lambda: mix(*[at(wood_tap(180 + 30 * k, 0.12) * 0.5, k * 0.22, 1.2) for k in range(5)]),
 "gulp": lambda: blip(400, 150, 0.18, 10) * 0.8,
 "reel": lambda: mix(*[at(filt(noise(0.012), "high", 2500) * 1.4 + wood_tap(2200, 0.012) * 0.6, k * 0.045, 1.5) for k in range(32)]),
 "catch": lambda: mix(impact(0.2, 300, 6000) * 0.5, bell(2349, 0.9, 4) * 0.4),
 "cup": lambda: bell(2600, 0.4, 12) * 0.35 + wood_tap(1200, 0.06) * 0.3,
 "sip": lambda: filt(noise(0.55), "bp", (2000, 7000)) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * T(0.55))) * adsr(int(0.55 * SR), 0.05, 0.15) * 0.6,
 "ahh": lambda: mix(bell(1046.5, 1.0, 3) * 0.3, at(bell(1318.5, 1.0, 3) * 0.3, 0.1, 1.1)),
 "ding": lambda: mix(bell(2093, 1.6, 2.5) * 0.7, shimmer(1.4, 2637) * 0.3),
 "dun": lambda: mix(chord_stab((98, 116.5, 146.8), 0.9) * 1.2, boom(0.9, 80, 40, 4) * 0.6),
}
if __name__ == "__main__":
    for name, fn in S.items():
        x = np.asarray(fn(), float); x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
        x[:32] *= np.linspace(0, 1, 32); x[-256:] *= np.linspace(1, 0, 256)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(len(S), "sfx written")
