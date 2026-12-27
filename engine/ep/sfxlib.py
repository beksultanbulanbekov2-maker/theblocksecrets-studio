"""Procedural SFX library for DOOMSDAY EP1 (all sounds synthesized here = original, no third-party samples).
writes ep/sfx/<name>.wav  (44.1 kHz mono 16-bit)"""
import os, wave, numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

class A(np.ndarray):
    """array whose + pads the shorter operand (sounds of different length mix cleanly)"""
    def __add__(self, o):
        if isinstance(o, np.ndarray) and o.ndim == 1 and len(o) != len(self):
            n = max(len(self), len(o)); a = np.zeros(n); b = np.zeros(n); a[:len(self)] = self; b[:len(o)] = o; return (a + b).view(A)
        return np.ndarray.__add__(self, o)
    __radd__ = __add__
def W(fn):
    def g(*a, **k): return np.asarray(fn(*a, **k), dtype=float).view(A)
    return g
def T(d): return np.arange(int(d * SR)) / SR
@W
def noise(d): return rng.standard_normal(int(d * SR))
@W
def filt(x, kind, f):
    if kind == "bp": sos = butter(2, [f[0] / (SR / 2), f[1] / (SR / 2)], "band", output="sos")
    else: sos = butter(2, f / (SR / 2), kind, output="sos")
    return sosfilt(sos, x)
def adsr(n, a=0.01, r=0.3, shape=1.0):
    t = np.arange(n) / SR; d = n / SR
    return np.clip(t / max(a, 1e-4), 0, 1) * np.clip((d - t) / max(r, 1e-4), 0, 1) ** shape
def expd(n, k): return np.exp(-np.arange(n) / SR * k)
@W
def sweep(f0, f1, d, wave_="sin"):
    t = T(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if wave_ == "sin" else 2 * (ph / (2 * np.pi) % 1) - 1
@W
def tone(f, d, harm=(1,), detune=0.0):
    t = T(d); return sum(np.sin(2 * np.pi * f * h * t * (1 + detune * i)) / (i + 1) for i, h in enumerate(harm))
@W
def mix(*parts):
    n = max(len(p) for p in parts); y = np.zeros(n)
    for p in parts: y[:len(p)] += p
    return y
@W
def at(x, sec, total):
    y = np.zeros(int(total * SR)); s = int(sec * SR); e = min(len(y), s + len(x)); y[s:e] += x[:e - s]; return y
@W
def echo(x, delay=0.12, fb=0.35, n=4):
    y = np.concatenate([x, np.zeros(int(delay * SR * n))])
    for k in range(1, n + 1): d = int(delay * SR * k); y[d:d + len(x)] += x * fb ** k
    return y

# ---- building blocks
@W
def boom(d=2.5, f0=90, f1=32, k=1.6):
    n = int(d * SR); b = sweep(f0, f1, d) * expd(n, k); nb = filt(noise(d), "low", 300) * expd(n, k * 1.5) * 1.6
    return b + nb
@W
def impact(d=0.6, f=70, bright=2500):
    n = int(d * SR); return sweep(f * 2, f, d) * expd(n, 9) + filt(noise(d), "low", bright) * expd(n, 14) * 0.9
@W
def whoosh(d=1.0, f0=300, f1=2500, peak=0.5):
    n = int(d * SR); t = T(d); env = np.exp(-((t - d * peak) / (d * 0.28)) ** 2)
    x = noise(d); out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = f0 + (f1 - f0) * np.sin(np.pi * min(1, i / n)); lo = max(80, fc * 0.6); hi = min(15000, fc * 1.6)
        out[i:i + seg] = filt(x[max(0, i - 4096):i + seg], "bp", (lo, hi))[-len(out[i:i + seg]):]
    return out * env * 1.6
@W
def crackle(d=2.0, dens=0.03, tone_=3000):
    x = noise(d) * (rng.random(int(d * SR)) < dens); return filt(x, "bp", (tone_ * 0.4, tone_ * 2)) * 3
@W
def rumble(d=3.0, rise=True, cut=120):
    n = int(d * SR); e = np.linspace(0, 1, n) ** 1.5 if rise else np.ones(n)
    return filt(noise(d), "low", cut) * e * 4 * adsr(n, 0.2, 0.5)
@W
def shimmer(d=2.0, base=1760):
    n = int(d * SR); y = np.zeros(n)
    for k, f in enumerate((base, base * 1.5, base * 2, base * 2.5, base * 3)):
        st = int(k * 0.06 * SR); y[st:] += np.sin(2 * np.pi * f * T(d)[:n - st]) * expd(n - st, 2.2) / (k + 1)
    return y * 0.8
@W
def fire(d=2.0, dens=0.02):
    n = int(d * SR); roar = filt(noise(d), "bp", (120, 1600)) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * T(d)) ** 2)
    return (roar * 1.4 + crackle(d, dens, 2500) * 0.6) * adsr(n, 0.08, 0.4)
@W
def ice(d=1.0):
    n = int(d * SR); y = np.zeros(n)
    for k in range(12):
        st = rng.integers(0, max(1, n - 4000)); f = rng.uniform(2500, 7000); m = min(n - st, 6000)
        y[st:st + m] += np.sin(2 * np.pi * f * np.arange(m) / SR) * expd(m, 40) * rng.uniform(0.3, 1)
    return y + filt(noise(d), "high", 4000) * expd(n, 6) * 0.4
@W
def wind(d=3.0, lo=250, hi=1400, gust=0.5):
    n = int(d * SR); x = noise(d); m = 0.55 + gust * np.sin(2 * np.pi * 0.4 * T(d) + 1) * np.sin(2 * np.pi * 0.13 * T(d))
    return filt(x, "bp", (lo, hi)) * m * adsr(n, 0.4, 0.6) * 1.2
@W
def zap(d=0.5, f0=2400, f1=300):
    n = int(d * SR); return (sweep(f0, f1, d, "saw") * 0.5 + crackle(d, 0.2, 4000) * 0.4) * expd(n, 7)
@W
def step(d=0.18, f=110):
    n = int(d * SR); return sweep(f * 1.8, f, d) * expd(n, 30) * 0.8 + filt(noise(d), "bp", (200, 1500)) * expd(n, 40) * 0.5
@W
def thwip(d=0.35):
    n = int(d * SR); return filt(noise(d), "bp", (1500, 6000)) * expd(n, 18) * 1.2 + sweep(1800, 600, d) * expd(n, 16) * 0.3
@W
def hum(d=4.0, f=60):
    return (tone(f, d, (1, 2, 3)) * 0.4 + filt(noise(d), "low", 200) * 0.3) * adsr(int(d * SR), 0.5, 0.5)
@W
def creak(d=1.2):
    n = int(d * SR); f = 180 + 60 * np.sin(2 * np.pi * 1.3 * T(d)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (2 * (ph / (2 * np.pi) % 1) - 1) * (rng.random(n) < 0.35) * adsr(n, 0.05, 0.3) * 0.5
@W
def heartbeat(d=2.0, bpm=70):
    y = np.zeros(int(d * SR)); per = 60 / bpm
    for k in np.arange(0, d - 0.3, per):
        for off, a in ((0, 1.0), (0.22, 0.7)): y += at(sweep(70, 40, 0.18) * expd(int(0.18 * SR), 18) * a, k + off, d)
    return y
@W
def sting(d=2.5, notes=(55, 58.27, 82.4), dark=True):
    n = int(d * SR); y = np.zeros(n)
    for f in notes:
        for h in (1, 2, 3, 4): y += np.sin(2 * np.pi * f * h * T(d)) / h * (1.0 if dark else 0.7)
    return (y * expd(n, 1.2) + boom(d, 70, 35, 2) * 0.6) * 0.5
@W
def chord_stab(freqs, d=2.0):
    n = int(d * SR); y = sum(sweep(f, f, d, "saw") for f in freqs); y = filt(y, "low", 2200)
    return y * expd(n, 1.5) * adsr(n, 0.01, 0.4) * 0.35
@W
def crowd(d=4.0):
    n = int(d * SR); y = np.zeros(n)
    for k in range(18):
        f = rng.uniform(180, 420); st = rng.uniform(0, d - 0.8); dd = rng.uniform(0.4, 1.0)
        v = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.1 * np.sin(2 * np.pi * 5 * T(dd)))) / SR) * adsr(int(dd * SR), 0.05, 0.3)
        y += at(filt(v + 0.3 * noise(dd), "bp", (250, 2500)) * 0.4, st, d)
    return y + filt(noise(d), "bp", (300, 1800)) * 0.25
@W
def city_amb(d=8.0):
    n = int(d * SR); y = filt(noise(d), "low", 500) * 0.5
    for k in range(5):
        st = rng.uniform(0, d - 2); y += at(filt(noise(1.6), "bp", (400, 1200)) * adsr(int(1.6 * SR), 0.6, 0.8) * 0.4, st, d)   # passing cars
    for k in range(6):
        st = rng.uniform(0, d - 0.5); f = rng.uniform(2800, 4200); y += at(sweep(f, f * 1.15, 0.12) * expd(int(0.12 * SR), 12) * 0.12, st, d)  # birds
    return y * adsr(n, 0.5, 0.5)

R_ = {
 "space_drone": lambda: (tone(55, 8, (1, 1.5, 2)) * 0.4 + tone(55.3, 8) * 0.3 + filt(noise(8), "low", 150) * 0.3) * adsr(int(8 * SR), 1.5, 1.5),
 "shimmer": lambda: shimmer(2.5), "energy_zap": lambda: zap(0.7), "crackle_loop": lambda: crackle(6, 0.025, 3500) * adsr(6 * SR, 0.3, 0.5),
 "rumble_rise": lambda: rumble(5, True, 110), "boom_big": lambda: boom(3.5), "deep_boom": lambda: boom(4, 70, 25, 1.1),
 "lab_hum": lambda: hum(7, 60), "door_creak": lambda: creak(1.3), "step": lambda: step(), "heavy_step": lambda: step(0.35, 60) * 1.3,
 "mask_lift": lambda: whoosh(0.6, 400, 1500) * 0.6 + shimmer(0.6, 900) * 0.3, "mask_clamp": lambda: impact(0.5, 120, 5000),
 "energy_ignite": lambda: mix(sweep(80, 400, 1.2, "saw") * adsr(int(1.2 * SR), 0.6, 0.2) * 0.4, crackle(1.4, 0.05, 3000) * 0.5, at(impact(0.5, 90), 1.15, 1.7)),
 "tension_hit": lambda: sting(2.5), "grab": lambda: impact(0.3, 160, 6000) * 0.8, "grab_hand": lambda: impact(0.25, 200, 4000) * 0.5,
 "power_surge": lambda: mix(sweep(120, 900, 1.5, "saw") * adsr(int(1.5 * SR), 1.2, 0.3) * 0.35, shimmer(2.0, 1320) * 0.6),
 "city_amb": lambda: city_amb(8), "park_amb": lambda: city_amb(8) * 0.6, "whoosh": lambda: whoosh(0.8), "whoosh_long": lambda: whoosh(2.0, 200, 1800),
 "vine_thwip": lambda: thwip(), "vine_snap": lambda: impact(0.25, 300, 7000) * 0.8, "vine_multi": lambda: mix(*[at(thwip(), k * 0.12, 1.8) for k in range(10)]),
 "vine_wrap": lambda: mix(thwip(), at(filt(noise(0.8), "bp", (800, 3000)) * adsr(int(0.8 * SR), 0.05, 0.4) * 0.5, 0.2, 1.0)),
 "vine_wrap_big": lambda: mix(whoosh(2.0, 300, 2500), shimmer(2.5, 880) * 0.5, rumble(2.5, True, 150) * 0.5),
 "pop_slip": lambda: sweep(500, 1200, 0.15) * expd(int(0.15 * SR), 15) * 0.6, "land": lambda: impact(0.5, 80), "land_heavy": lambda: mix(impact(0.8, 55), boom(1.5, 80, 40, 3) * 0.6),
 "timelapse_whoosh": lambda: whoosh(1.5, 300, 4000), "wind_soft": lambda: wind(8, 200, 900, 0.3) * 0.6, "planet_hum": lambda: (tone(41, 7, (1, 2, 3.01)) * 0.5 + rumble(7, False, 90) * 0.4) * adsr(int(7 * SR), 1.5, 1.0),
 "quake_rumble": lambda: rumble(5, False, 90) * (1 + 0.5 * np.sin(2 * np.pi * 6 * T(5))), "glass_shatter": lambda: ice(1.2) * 1.2 + impact(0.4, 200, 9000) * 0.5,
 "crowd_panic": lambda: crowd(5), "run_steps": lambda: mix(*[at(step(0.15, 130), k * 0.17, 3.0) for k in range(17)]), "ground_crack": lambda: mix(impact(0.6, 60, 3000), crackle(1.5, 0.08, 1500)),
 "smoke_hiss": lambda: filt(noise(2.5), "high", 3000) * adsr(int(2.5 * SR), 0.1, 1.5) * 0.5, "villain_drone": lambda: (tone(36.7, 6, (1, 2, 3, 5)) * 0.5) * adsr(int(6 * SR), 1, 1),
 "rise_rumble": lambda: mix(rumble(3, True, 140), sweep(40, 120, 3) * 0.3 * adsr(3 * SR, 1, 0.3)), "villain_sting": lambda: sting(3, (49, 51.9, 73.4)),
 "heartbeat": lambda: heartbeat(3), "vine_snap_": lambda: impact(0.2, 400, 8000), "wall_impact": lambda: mix(impact(0.9, 50, 3500) * 1.2, crackle(1.0, 0.1, 1200) * 0.6),
 "rock_tear": lambda: mix(rumble(2.5, True, 200) * 0.8, crackle(2.5, 0.06, 1200), at(impact(0.8, 45), 1.6, 2.6)),
 "fire_streak": lambda: mix(whoosh(1.3, 300, 2000), fire(1.3) * 0.6), "fire_impact": lambda: mix(boom(2, 100, 40, 2.5) * 0.8, fire(1.5, 0.05) * 0.7),
 "ice_spread": lambda: mix(ice(1.5), filt(noise(1.5), "bp", (2000, 6000)) * adsr(int(1.5 * SR), 0.1, 0.6) * 0.4), "ice_slide": lambda: filt(noise(1.5), "bp", (1500, 5000)) * adsr(int(1.5 * SR), 0.1, 0.5) * 0.6,
 "ice_crack": lambda: ice(0.6) + impact(0.3, 250, 8000) * 0.4, "wind_gust": lambda: wind(2.5, 300, 2000, 0.7), "wind_loop": lambda: wind(6, 250, 1400, 0.5),
 "hero_sting": lambda: chord_stab((196, 246.9, 293.7, 392), 2.5), "fire_blast": lambda: mix(fire(2.5, 0.04) * 1.2, whoosh(1.0, 200, 1500) * 0.6),
 "shield_hit": lambda: mix(impact(0.5, 150, 6000), shimmer(1.0, 1200) * 0.5), "ice_spikes": lambda: mix(*[at(ice(0.4) + impact(0.3, 300, 8000) * 0.3, k * 0.04, 1.0) for k in range(8)]),
 "power_charge": lambda: sweep(60, 600, 2.2, "saw") * adsr(int(2.2 * SR), 2.0, 0.1) * 0.35 + crackle(2.2, 0.04, 3000) * 0.4,
 "shockwave": lambda: mix(boom(3, 120, 30, 1.4), whoosh(1.5, 200, 3000) * 0.8), "body_fall": lambda: impact(0.6, 70, 1800),
 "collision_roar": lambda: mix(rumble(8, False, 160) * 1.2, filt(noise(8), "bp", (150, 900)) * 0.4) * adsr(8 * SR, 0.8, 1.0),
 "ice_grow_huge": lambda: mix(rumble(3, True, 200) * 0.7, ice(3) * 0.8, crackle(3, 0.05, 2500) * 0.5), "fire_beam": lambda: fire(5, 0.03) * 1.3 + sweep(90, 110, 5, "saw") * 0.15 * adsr(5 * SR, 0.3, 0.5),
 "wind_huge": lambda: wind(5, 150, 2500, 0.8) * 1.3, "strain": lambda: (sweep(70, 95, 4, "saw") * 0.25 + rumble(4, True, 120) * 0.5) * adsr(4 * SR, 0.5, 0.8),
 "all_powers_loop": lambda: mix(fire(8, 0.03) * 0.6, wind(8, 200, 1800, 0.5) * 0.6, crackle(8, 0.02, 4000) * 0.4, rumble(8, False, 100) * 0.5),
 "planet_halt": lambda: mix(sweep(200, 60, 2.5, "saw") * expd(int(2.5 * SR), 1.2) * 0.3, boom(2.5, 60, 30, 1.5) * 0.6),
 "orb_crush": lambda: mix(impact(0.6, 120, 8000), zap(1.0, 3000, 200), boom(2, 90, 35, 2) * 0.6), "ice_shatter_big": lambda: mix(ice(2.0) * 1.3, impact(0.8, 80, 6000), crackle(2, 0.08, 3000) * 0.5),
 "fire_die": lambda: fire(1.5) * np.linspace(1, 0, int(1.5 * SR)) ** 2, "wind_blowaway": lambda: wind(2.0, 300, 2500, 0.9),
 "holy_rise": lambda: mix(chord_stab((261.6, 329.6, 392, 523.3), 4.0) * 0.6, shimmer(4.0, 1046) * 0.6, sweep(200, 800, 3, "sin") * 0.15 * adsr(3 * SR, 1.5, 1)),
 "cloth_rise": lambda: filt(noise(0.6), "bp", (500, 3000)) * adsr(int(0.6 * SR), 0.1, 0.4) * 0.4, "leaf_touch": lambda: mix(shimmer(3.0, 1318.5), at(boom(2.5, 90, 45, 1.8) * 0.4, 0.05, 3)),
 "launch": lambda: mix(boom(2, 90, 40, 2.5) * 0.7, whoosh(1.6, 300, 3500)), "orb_burst": lambda: mix(boom(5, 100, 22, 0.9) * 1.2, shimmer(4, 880) * 0.6, whoosh(2, 200, 5000) * 0.6),
 "leaf_flutter": lambda: mix(*[at(filt(noise(0.25), "bp", (800, 2500)) * adsr(int(0.25 * SR), 0.05, 0.15) * 0.3, k * 0.45, 5.0) for k in range(10)]),
 "ending_sting": lambda: chord_stab((196, 246.9, 293.7, 392, 493.9), 5.0) * 1.2 + shimmer(4, 1568) * 0.4,
 "music_theme_soft": lambda: chord_stab((261.6, 329.6, 392), 3.0) * 0.4,
}
R_["villain_laugh"] = R_["villain_laugh_low"] = R_["villain_gasp"] = None   # made from TTS (mklaugh.py)

if __name__ == "__main__":
    for name, fn in R_.items():
        if fn is None: continue
        x = fn(); x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
        x[:64] *= np.linspace(0, 1, 64); x[-256:] *= np.linspace(1, 0, 256)
        with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(len(os.listdir(OUT)), "sfx")
