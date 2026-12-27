"""Original synthesized score for DOOMSDAY EP1, one cue per scene, crossfaded. -> ep/audio/music.wav (stereo)"""
import os, re, wave, numpy as np
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); SR = 44100; FPS = 24
os.makedirs(D + "/audio", exist_ok=True); rng = np.random.default_rng(3)

def shots():
    import re as _re
    return [(i, float(x)) for i, x in _re.findall(r'\("(s\d\d[a-z]?)", *([\d.]+), *s', open(D + "/shots.py").read())]
def shot_times():
    t = 0.0; out = {}
    for i, s in shots():
        n = int(s * FPS) / FPS; out[i] = (t, t + n); t += n
    return out, t
def lp(x, f): return sosfilt(butter(2, f / (SR / 2), "low", output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
def saw(f, n): return 2 * ((np.arange(n) * f / SR) % 1) - 1
def note(m): return 440 * 2 ** ((m - 69) / 12)
MAJ, MIN = [0, 4, 7], [0, 3, 7]

def cue(dur, root=45, prog=((0, MIN), (8, MAJ), (3, MAJ), (10, MAJ)), bpm=90, pad=0.5, bass=0.5, arp=0.0, perc=0.0, bright=1800, choir=0.0, pulse=0.0, swell=False):
    n = int(dur * SR); L = np.zeros(n); R = np.zeros(n); beat = 60 / bpm; bar = beat * 4
    t = np.arange(n) / SR
    nb = int(np.ceil(dur / bar))
    for b in range(nb):
        s0 = int(b * bar * SR); s1 = min(n, int((b + 1) * bar * SR)); m = s1 - s0
        if m <= 0: break
        deg, q = prog[b % len(prog)]; env = np.clip(np.arange(m) / (0.25 * SR), 0, 1) * np.clip((m - np.arange(m)) / (0.2 * SR), 0, 1)
        if pad:
            for k, iv in enumerate(q + [12]):
                f = note(root + 12 + deg + iv)
                v = (saw(f, m) + saw(f * 1.004, m) + saw(f * 0.996, m)) / 3
                L[s0:s1] += v * env * pad * 0.10 * (1.1 if k % 2 else 0.9); R[s0:s1] += v * env * pad * 0.10 * (0.9 if k % 2 else 1.1)
        if choir:
            for iv in q:
                f = note(root + 24 + deg + iv); v = np.sin(2 * np.pi * f * np.arange(m) / SR) * (1 + 0.3 * np.sin(2 * np.pi * 5 * np.arange(m) / SR))
                L[s0:s1] += v * env * choir * 0.05; R[s0:s1] += v * env * choir * 0.05
        if bass:
            f = note(root + deg - 12)
            for bt in range(4):
                a = int(bt * beat * SR); e = min(m, a + int(beat * SR * 0.9))
                if a >= m: break
                k = np.arange(e - a); v = (saw(f, e - a) * 0.6 + np.sin(2 * np.pi * f * k / SR)) * np.exp(-k / SR * 2.5)
                L[s0 + a:s0 + e] += v * bass * 0.16; R[s0 + a:s0 + e] += v * bass * 0.16
        if arp:
            steps = 8; ln = beat / 2
            for st in range(steps):
                a = int(st * ln * SR); e = min(m, a + int(ln * SR))
                if a >= m: break
                iv = (q + [12, q[1] + 12])[st % 5]; f = note(root + 24 + deg + iv); k = np.arange(e - a)
                v = np.sin(2 * np.pi * f * k / SR) * np.exp(-k / SR * 9) + 0.3 * np.sin(4 * np.pi * f * k / SR) * np.exp(-k / SR * 14)
                pan = 0.5 + 0.4 * np.sin(st)
                L[s0 + a:s0 + e] += v * arp * 0.09 * (1 - pan) * 2; R[s0 + a:s0 + e] += v * arp * 0.09 * pan * 2
        if pulse:
            for st in range(16):
                a = int(st * beat / 4 * SR); e = min(m, a + int(beat / 4 * SR))
                if a >= m: break
                k = np.arange(e - a); v = saw(note(root + deg), e - a) * np.exp(-k / SR * 18)
                L[s0 + a:s0 + e] += v * pulse * 0.07; R[s0 + a:s0 + e] += v * pulse * 0.07
        if perc:
            for bt in range(8):
                a = int(bt * beat / 2 * SR)
                if a >= m: break
                if bt % 4 == 0 or (perc > 0.6 and bt == 5):        # kick
                    k = np.arange(min(m - a, int(0.4 * SR))); ph = 2 * np.pi * np.cumsum(45 + 90 * np.exp(-k / SR * 30)) / SR
                    v = np.sin(ph) * np.exp(-k / SR * 7) * perc * 0.5; L[s0 + a:s0 + a + len(k)] += v; R[s0 + a:s0 + a + len(k)] += v
                if bt % 4 == 2:                                    # snare / taiko hit
                    k = np.arange(min(m - a, int(0.3 * SR))); v = (rng.standard_normal(len(k)) * 0.6 + np.sin(2 * np.pi * 180 * k / SR)) * np.exp(-k / SR * 14) * perc * 0.3
                    L[s0 + a:s0 + a + len(k)] += v; R[s0 + a:s0 + a + len(k)] += v
                k = np.arange(min(m - a, int(0.05 * SR))); v = hp(rng.standard_normal(len(k)), 7000) * np.exp(-k / SR * 60) * perc * 0.12  # hat
                L[s0 + a:s0 + a + len(k)] += v * 0.8; R[s0 + a:s0 + a + len(k)] += v
    L = lp(L, bright); R = lp(R, bright)
    if swell: g = (np.arange(n) / n) ** 1.5 * 0.8 + 0.2; L *= g; R *= g
    return np.stack([L, R], 1)

C = {  # scene -> mood
 1: dict(root=38, prog=((0, MIN), (5, MIN), (3, MAJ), (10, MAJ)), bpm=70, pad=0.8, bass=0.3, choir=0.5, bright=1600, swell=True),
 2: dict(root=45, prog=((0, MIN), (1, MAJ), (0, MIN), (6, MAJ)), bpm=80, pad=0.6, bass=0.25, arp=0.25, bright=1200),
 3: dict(root=48, prog=((0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)), bpm=112, pad=0.35, bass=0.5, arp=0.6, perc=0.35, bright=4000),
 4: dict(root=48, prog=((0, MAJ), (5, MAJ), (9, MIN), (7, MAJ)), bpm=84, pad=0.6, bass=0.3, arp=0.4, choir=0.3, bright=3000),
 5: dict(root=40, prog=((0, MIN), (1, MAJ), (0, MIN), (-2, MAJ)), bpm=96, pad=0.6, bass=0.7, pulse=0.6, perc=0.5, bright=1800),
 6: dict(root=38, prog=((0, MIN), (1, MAJ)), bpm=70, pad=0.8, bass=0.4, choir=0.4, pulse=0.3, bright=1500, swell=True),
 7: dict(root=43, prog=((0, MAJ), (5, MAJ), (7, MAJ), (3, MAJ)), bpm=120, pad=0.5, bass=0.7, arp=0.4, perc=0.8, bright=3800),
 8: dict(root=40, prog=((0, MIN), (6, MAJ), (5, MIN), (1, MAJ)), bpm=90, pad=0.7, bass=0.8, pulse=0.7, perc=0.6, choir=0.3, bright=2000),
 9: dict(root=36, prog=((0, MIN), (8, MAJ), (3, MAJ), (10, MAJ)), bpm=76, pad=0.9, bass=0.7, choir=0.7, perc=0.7, bright=2200, swell=True),
 10: dict(root=40, prog=((0, MIN), (8, MAJ), (5, MIN), (7, MAJ)), bpm=104, pad=0.7, bass=0.8, pulse=0.6, perc=0.8, choir=0.4, bright=2600, swell=True),
 11: dict(root=45, prog=((0, MAJ), (7, MAJ), (9, MIN), (5, MAJ)), bpm=72, pad=0.8, bass=0.3, choir=0.7, arp=0.3, bright=3000),
 12: dict(root=43, prog=((0, MIN), (8, MAJ), (10, MAJ), (7, MAJ)), bpm=128, pad=0.6, bass=0.9, pulse=0.7, perc=0.9, bright=3500),
 13: dict(root=45, prog=((0, MAJ), (9, MIN), (5, MAJ), (7, MAJ)), bpm=66, pad=1.0, bass=0.5, choir=1.0, bright=2600, swell=True),
 14: dict(root=48, prog=((0, MAJ), (9, MIN), (5, MAJ), (7, MAJ)), bpm=72, pad=0.6, bass=0.3, arp=0.5, choir=0.4, bright=3200),
}
if __name__ == "__main__":
    # shots.py must define MUSIC = [(first_shot_id, last_shot_id, mood_dict_for_cue()), ...]; gaps = silence
    import importlib.util, sys as _s
    src = open(D + "/shots.py").read(); ns = {}
    exec(src[src.index("MUSIC = ["):].split("\n\n")[0], {"MAJ": MAJ, "MIN": MIN}, ns)
    st, total = shot_times(); n = int((total + 1) * SR); out = np.zeros((n, 2)); xf = 0.6
    for a_id, b_id, mood in ns["MUSIC"]:
        t0 = st[a_id][0]; t1 = st[b_id][1]
        a = max(0, t0 - xf / 2); d = t1 - a + xf / 2
        x = cue(d, **mood); m = len(x); fade = int(xf * SR)
        x[:fade] *= np.linspace(0, 1, fade)[:, None]; x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        s = int(a * SR); out[s:s + m] += x[:n - s]
        print("cue", a_id, b_id, round(t0, 2), round(t1, 2))
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    with wave.open(D + "/audio/music.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    print("total", round(total, 2))
