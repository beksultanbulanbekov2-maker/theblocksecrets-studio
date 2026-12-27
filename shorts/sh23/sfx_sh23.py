"""SH23 synthesized SFX (all generated here = original). writes sfx/<name>.wav (44.1 kHz mono 16-bit)"""
import os, wave, numpy as np
from sfxlib import *          # noise, filt, adsr, expd, sweep, tone, mix, at, echo, whoosh, impact, creak, step, wind, crackle, SR, OUT, rng

def voice(f0, d, f1=None, form=((300, 1.0), (900, 0.35), (2500, 0.08)), breath=0.15, vib=0.0):
    """wordless voiced hum/grunt: glottal saw pulse through formant band-passes (closed-mouth 'mm/nn' timbre)"""
    n = int(d * SR); t = np.arange(n) / SR; f1 = f1 or f0
    f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * 6 * t)); ph = np.cumsum(f) / SR
    src = 2 * (ph % 1) - 1
    y = sum(filt(src, "bp", (fc * 0.75, fc * 1.3)) * g for fc, g in form)
    y = y + filt(noise(d), "bp", (500, 3000)) * breath
    return np.asarray(y) * adsr(n, 0.02, d * 0.35, 1.5)

def grunt(f0, d, up=1.0, strain=0.0):
    y = voice(f0, d, f0 * up, breath=0.2)
    if strain: y = y * (1 + strain * np.sin(2 * np.pi * 23 * T(d)))   # tremble
    return np.tanh(y * 2.5)

def ratchet(d, rate, f=3200):
    n = int(d * SR); y = np.zeros(n); k = 0.0
    while k < d - 0.01:
        s = int(k * SR); m = min(n - s, 300); y[s:s + m] += filt(noise(m / SR), "bp", (f * 0.6, f * 1.6))[:m] * expd(m, 300)
        k += 1.0 / (rate(k) if callable(rate) else rate)
    return y

def chirp(f0, f1, d):
    n = int(d * SR); return sweep(f0, f1, d) * adsr(n, 0.005, d * 0.5)

def bird_tweets(d, seed=0):
    r = np.random.default_rng(seed); y = np.zeros(int(d * SR))
    for k in range(int(d * 3)):
        st = r.uniform(0, d - 0.4); base = r.uniform(2600, 4200)
        for j in range(r.integers(2, 5)):
            y += at(chirp(base, base * r.uniform(1.2, 1.6), 0.06), st + j * 0.08, d) * 0.5
    return y

def whistle(notes, beat=0.18):
    """pure whistle melody with vibrato and breath (Grandpa)"""
    d = sum(b for _, b in notes) * beat + 0.3; y = np.zeros(int(d * SR)); t0 = 0.0
    for m, b in notes:
        dd = b * beat; n = int(dd * SR)
        if m:
            f = 440 * 2 ** ((m - 69) / 12); tt = np.arange(n) / SR
            ph = np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt))) / SR
            v = np.sin(2 * np.pi * ph) * adsr(n, 0.02, 0.05) + filt(noise(dd), "bp", (f * 0.9, f * 1.1)) * 0.05
            y += at(v, t0, d)
        t0 += dd
    return y

def splash(d=0.6, big=1.0):
    n = int(d * SR); return (filt(noise(d), "bp", (400, 5000)) * expd(n, 7 / big) + sweep(900, 300, d) * expd(n, 18) * 0.3) * adsr(n, 0.003, 0.2)

def bonk():
    d = 0.9; n = int(d * SR)
    block = (tone(520, d, (1, 2.76, 5.4)) * expd(n, 16) + tone(780, d, (1, 2.3)) * expd(n, 22) * 0.6)
    thud = impact(0.4, 90, 1500) * 0.9
    return mix(block, thud)

R2 = {
 "water_amb": lambda: filt(noise(6), "bp", (200, 900)) * (0.5 + 0.3 * np.sin(2 * np.pi * 0.5 * T(6))) * 0.25 + ratchet(6, 7, 1800) * 0.08,
 "birds_amb": lambda: bird_tweets(6, 3),
 "reel_tick": lambda: ratchet(0.35, 14),
 "reel_zip": lambda: mix(ratchet(1.0, lambda k: 70 - 40 * k, 2800), filt(noise(1.0), "bp", (2000, 6000)) * expd(int(SR), 3) * 0.4),
 "rod_creak": lambda: creak(0.9) * 1.2 + sweep(140, 110, 0.9) * expd(int(0.9 * SR), 3) * 0.2,
 "line_strain": lambda: (sweep(1900, 2300, 2.0, "saw") * 0.08 + filt(noise(2.0), "bp", (1500, 3500)) * 0.2) * adsr(int(2 * SR), 0.2, 0.5) * (1 + 0.4 * np.sin(2 * np.pi * 9 * T(2.0))),
 "gasp_pip": lambda: mix(filt(noise(0.35), "bp", (800, 3500)) * adsr(int(0.35 * SR), 0.02, 0.2) * 0.6, voice(330, 0.3, 480, breath=0.4) * 0.8),
 "slide_grass": lambda: filt(noise(0.9), "bp", (300, 2500)) * adsr(int(0.9 * SR), 0.03, 0.4) * (0.6 + 0.4 * (rng.random(int(0.9 * SR)) < 0.3)),
 "grunt_pip1": lambda: grunt(240, 0.35, 0.85, 0.3), "grunt_pip2": lambda: grunt(260, 0.45, 1.15, 0.5), "grunt_pip3": lambda: grunt(230, 0.7, 1.25, 0.6),
 "grunt_rocky1": lambda: grunt(120, 0.45, 0.85, 0.3), "grunt_rocky2": lambda: grunt(110, 0.55, 1.15, 0.5),
 "grunt_big_pip": lambda: grunt(220, 0.7, 1.6, 0.4), "grunt_big_rocky": lambda: grunt(105, 0.7, 1.6, 0.4),
 "sweat_drop": lambda: mix(chirp(1400, 2600, 0.05) * 0.5, at(chirp(1600, 3000, 0.05) * 0.4, 0.12, 0.3)),
 "crane_rise": lambda: whoosh(2.0, 200, 1500) * 0.6,
 "reveal_boop": lambda: mix(tone(196, 0.6, (1, 2, 3)) * expd(int(0.6 * SR), 5), at(tone(147, 0.8, (1, 2, 3)) * expd(int(0.8 * SR), 4), 0.22, 1.1)) * 0.7,
 "inhale": lambda: filt(noise(0.5), "bp", (600, 3000)) * adsr(int(0.5 * SR), 0.35, 0.1) * 0.5,
 "launch_whoosh": lambda: mix(whoosh(0.9, 300, 3500) * 1.2, ratchet(0.6, 60, 2600) * 0.4),
 "yell_both": lambda: mix(voice(300, 0.7, 420, breath=0.3, vib=0.04) * 0.6, voice(140, 0.7, 200, breath=0.3, vib=0.04) * 0.6),
 "bonk": bonk,
 "boing": lambda: tone(1, 0.7) * 0 + np.sin(2 * np.pi * np.cumsum(180 + 120 * np.sin(2 * np.pi * 9 * T(0.7)) * expd(int(0.7 * SR), 3)) / SR) * expd(int(0.7 * SR), 4) * 0.6,
 "thud_land": lambda: mix(impact(0.5, 70, 1500), at(impact(0.4, 85, 1500) * 0.8, 0.07, 0.6)),
 "stars_tweet": lambda: mix(*[at(chirp(3000 + 400 * (k % 3), 3800 + 400 * (k % 3), 0.07) * 0.4, k * 0.16, 1.8) for k in range(10)]),
 "dazed_wobble": lambda: tone(1, 1.6) * 0 + np.sin(2 * np.pi * np.cumsum(330 + 60 * np.sin(2 * np.pi * 3 * T(1.6))) / SR) * adsr(int(1.6 * SR), 0.1, 0.6) * 0.25,
 "double_take": lambda: mix(chirp(600, 1400, 0.12) * 0.6, at(tone(880, 0.4, (1, 2)) * expd(int(0.4 * SR), 10) * 0.4, 0.1, 0.6)),
 "knot_rustle": lambda: filt(noise(0.5), "bp", (2000, 6000)) * adsr(int(0.5 * SR), 0.05, 0.2) * 0.4 * (rng.random(int(0.5 * SR)) < 0.5),
 "cricket_beat": lambda: mix(*[at(tone(4300, 0.05) * adsr(int(0.05 * SR), 0.005, 0.03) * 0.25, k * 0.07 + (0.5 if k > 3 else 0), 1.2) for k in range(8)]),
 "deadpan_boop": lambda: mix(tone(110, 0.5, (1, 2, 3, 4)) * expd(int(0.5 * SR), 6), at(tone(98, 0.6, (1, 2, 3, 4)) * expd(int(0.6 * SR), 5), 0.25, 0.9)) * 0.5,
 "whistle_a": lambda: whistle([(79, 1), (83, 1), (86, 2), (83, 1), (79, 1), (81, 2), (0, 1), (79, 1), (83, 1), (88, 3)], 0.17),
 "whistle_b": lambda: whistle([(86, 1), (84, 1), (83, 1), (81, 1), (79, 4)], 0.17),
 "fish_splash": lambda: splash(0.6),
 "fish_flop": lambda: mix(filt(noise(0.12), "bp", (300, 2500)) * expd(int(0.12 * SR), 40), impact(0.15, 160, 2500) * 0.4),
 "fish_flip": lambda: whoosh(0.4, 600, 3000) * 0.5,
 "plop_bucket": lambda: mix(sweep(300, 900, 0.12) * expd(int(0.12 * SR), 20), splash(0.4, 0.6) * 0.6, at(tone(1200, 0.3, (1, 2.3)) * expd(int(0.3 * SR), 14) * 0.25, 0.02, 0.4)),
 "hat_tip": lambda: filt(noise(0.35), "bp", (600, 2500)) * adsr(int(0.35 * SR), 0.1, 0.2) * 0.4,
 "ding_wink": lambda: tone(1760, 0.8, (1, 2.01, 3)) * expd(int(0.8 * SR), 5) * 0.4,
 "whoosh": lambda: whoosh(0.8, 300, 2500),
}

if __name__ == "__main__":
    for name, fn in R2.items():
        x = np.asarray(fn(), float); x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
        x[:64] *= np.linspace(0, 1, 64); x[-256:] *= np.linspace(1, 0, 256)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(len(R2), "sfx written")
