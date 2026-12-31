"""MS35 "We Went Looking for HEROBRINE" — full horror soundtrack (8:41.5, 12,516 frames @ 24 fps).

Everything is placed RELATIVE TO SHOT STARTS. Shot starts come from ms35/timeline.json when it exists
(see shots.py: accepts {"shots":[{"n"|"shot"|"id", "start_frame"|"f0"|"start", ...}]}), otherwise from the
storyboard generator (/home/user/mc_build/ms35_storyboard_gen.py). Re-render after a timeline change:

    audioenv/bin/python ms35_audio.py            # -> MS35_audio.wav, MS35_audio.ogg, cues.md, asset_register.json, credits.txt
    audioenv/bin/python qc_audio.py              # loudness per minute, clipping, ASR, spectrogram, per-scene RMS plot

Sources: original music composed here (GeneralUser GS v2.0.3 SoundFont via musiclab/composer.render_track),
CC0 SFX from musiclab/sfx (index.json), and sampled GS effect presets of the same SoundFont (rain, thunder, wind,
heartbeat, breath). No synthetic oscillator "beeps"; no real words (reactions = GS 'Breath Noise' sample).
"""
import re
import sys, os, json, math, random, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/user/musiclab"); sys.path.insert(0, HERE)
from mixer import Mix, SR, db, _read
import composer as C
import pedalboard as pb
import shots as SHOTS

OUT_WAV = os.path.join(HERE, "MS35_audio.wav")
OUT_OGG = os.path.join(HERE, "MS35_audio.ogg")
FPS = 24
SH, SEQS, TOTAL, SRC = SHOTS.load()
DUR = TOTAL / FPS
BY = {s["n"]: s for s in SH}
SEQ_SHOTS = {}
for s in SH: SEQ_SHOTS.setdefault(s["seq"], []).append(s["n"])
rng = random.Random(35)
np.random.seed(35)

# ------------------------------------------------------------------ timing helpers
def st(n): return BY[n]["f0"] / FPS
def en(n): return BY[n]["f1"] / FPS
def ln(n): return en(n) - st(n)
def at(n, off=0.0):
    """time inside shot n: off >= 0 from its start, off < 0 from its end (clamped into the shot)"""
    L = ln(n)
    if off < 0: return st(n) + max(0.0, L + off)
    return st(n) + min(off, max(0.0, L - 0.02))
def fr(n, x): return st(n) + x * ln(n)
def seq_span(k): ns = SEQ_SHOTS[k]; return st(ns[0]), en(ns[-1])
def shot_at(t):
    for s in SH:
        if s["f0"] / FPS <= t < s["f1"] / FPS: return s["n"]
    return SH[-1]["n"]
def fmt(t): return f"{int(t // 60)}:{t % 60:04.1f}"

# ------------------------------------------------------------------ mix + bookkeeping
m = Mix(DUR, fps=FPS, seed=35)
N = m.n
BED = np.zeros((N, 2), np.float32)        # drone bed (gets the dips / swells)
STING = np.zeros((N, 2), np.float32)      # jump-scare stingers (own trim)
# mix trims (dB) applied at mixdown; edit + run "ms35_audio.py --remix" to re-balance without recomposing
TRIM = dict(bed=2.0, music=2.0, sfx=-4.0, steps=0.0, amb=2.5, vox=0.0, sting=-11.0)
CACHE = os.path.join(HERE, "_stems")
CUES = []                                 # (t, shot, layer, text)
SF_USED = {}                              # (bank, prog) -> preset name
SILENCES = []                             # hard total-silence windows (t0, t1)
DIPS = []                                 # (t0, t1, depth_db, ramp_s) on bed + ambience
PRESET = {(0, 10): "Music Box", (0, 44): "Tremolo Strings", (0, 49): "Slow Strings", (0, 48): "Fast Strings",
          (0, 99): "Atmosphere", (0, 92): "Bowed Glass", (0, 52): "Concert Choir", (0, 53): "Voice Oohs",
          (0, 94): "Halo Pad", (0, 89): "Warm Pad", (0, 55): "Orchestra Hit", (0, 47): "Timpani", (0, 0): "Grand Piano",
          (0, 68): "Oboe", (0, 70): "Bassoon", (0, 58): "Tuba", (0, 60): "French Horn", (0, 61): "Brass Section",
          (0, 45): "Pizzicato Strings", (0, 8): "Celeste", (0, 11): "Vibraphone", (0, 14): "Tubular Bells",
          (0, 116): "Taiko Drum", (8, 116): "Concert Bass Drum", (0, 119): "Reverse Cymbal", (0, 121): "Breath Noise",
          (1, 122): "Rain", (2, 122): "Thunder", (3, 122): "Wind", (11, 122): "Howling Winds", (4, 126): "Heart Beat",
          (2, 125): "Car-Stop (rail screech)", (6, 125): "Train (rolling rumble)", (11, 127): "Interference (static)",
          (0, 91): "Space Voice", (0, 32): "Acoustic Bass"}

def cue(t, layer, text):
    CUES.append((float(t), shot_at(t), layer, text))

def place(bus, y, t, gain=0.0):
    if bus in ("bed", "sting"):
        buf = BED if bus == "bed" else STING
        s = int(round(t * SR))
        if s >= N: return
        if s < 0: y = y[-s:]; s = 0
        k = min(len(y), N - s); buf[s:s + k] += y[:k] * db(gain)
    else:
        m._place(bus, y, t, gain)

_SFC = {}
def sf(notes, prog, bank=0, length=None, bends=(), drums=False):
    """notes [(t, dur, key, vel)] -> stereo float32 dry render of one GeneralUser GS preset"""
    key = (tuple(notes), prog, bank, length, tuple(bends), drums)
    if key not in _SFC:
        tr = C.Track("x", prog, bank=bank, drums=drums)
        for n_ in notes: tr.note(*n_)
        tr.bends = list(bends)
        L = length or (max(t + d for t, d, k, v in notes) + 3.0)
        _SFC[key] = C.render_track(tr, L)
    SF_USED[(bank, prog)] = PRESET.get((bank, prog), f"bank {bank} prog {prog}")
    return _SFC[key].copy()

def fx(y, *plugins):
    return pb.Pedalboard(list(plugins))(np.ascontiguousarray(y.T), SR).T.astype(np.float32)

def env(y, pts):
    t = np.arange(len(y)) / SR
    g = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
    return (y * g[:, None]).astype(np.float32)

def norm(y, peak_db=-6.0):
    p = np.abs(y).max() + 1e-9
    return (y * (10 ** (peak_db / 20) / p)).astype(np.float32)

def rmsnorm(y, rms_db=-20.0):
    r = np.sqrt((y ** 2).mean()) + 1e-9
    return (y * (10 ** (rms_db / 20) / r)).astype(np.float32)

def fit(y, L):
    L = int(L)
    return y[:L] if len(y) >= L else np.pad(y, ((0, L - len(y)), (0, 0)))

def lfo(y, rate, depth, phase=0.0):
    t = np.arange(len(y)) / SR
    g = 1.0 - depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + phase))
    return (y * g[:, None]).astype(np.float32)

def varispeed(y, semis_start, semis_end, curve=1.0):
    """pitch glide by resampling (real samples, tape-style): pitch moves semis_start -> semis_end"""
    n = len(y)
    x = np.linspace(0, 1, n) ** curve
    rate = 2 ** ((semis_start + (semis_end - semis_start) * x) / 12)
    ph = np.cumsum(rate); ph = ph[ph < n - 1]
    out = np.stack([np.interp(ph, np.arange(n), y[:, c]) for c in range(2)], 1)
    return out.astype(np.float32)

def pan(y, p):
    a = (p + 1) * math.pi / 4
    mono = y.mean(1)
    return np.stack([0.5 * y[:, 0] + 0.5 * mono * math.cos(a) * 1.41, 0.5 * y[:, 1] + 0.5 * mono * math.sin(a) * 1.41], 1).astype(np.float32)

def fade(y, fi=0.01, fo=0.05):
    a, b = int(fi * SR), int(fo * SR)
    if a: y[:a] *= np.linspace(0, 1, a)[:, None]
    if b: y[-b:] *= np.linspace(1, 0, b)[:, None]
    return y

def sfx(name, t, gain=0.0, p=0.0, pitch=0.0, vary=True):
    sid = m.sfx(name, t=t, gain=gain, pan=p, pitch=pitch, vary=vary)
    return sid

def sfx_proc(sid, t, gain=0.0, p=0.0, pitch=0.0, chain=(), bus="sfx", stretch_env=None):
    """CC0 sound with custom processing (filters/reverb/varispeed)"""
    y, e = m._sound(sid)
    y = y.copy()
    if pitch: y = varispeed(y, pitch, pitch)
    if chain: y = fx(np.pad(y, ((0, int(2.5 * SR)), (0, 0))), *chain)
    if stretch_env: y = env(y, stretch_env)
    place(bus, pan(y, p), t, gain + e.get("gain_db", 0.0))
    return sid

def pick(cat):
    return m._pick(cat)

# ------------------------------------------------------------------ reverbs
REV_ROOM = lambda w=0.25: pb.Reverb(room_size=0.35, damping=0.6, wet_level=w, dry_level=1.0)
REV_FOREST = lambda w=0.3: pb.Reverb(room_size=0.75, damping=0.55, wet_level=w, dry_level=1.0, width=1.0)
REV_CAVE = lambda w=0.45: pb.Reverb(room_size=0.93, damping=0.35, wet_level=w, dry_level=1.0, width=1.0)
REV_HUGE = lambda w=0.6: pb.Reverb(room_size=0.97, damping=0.3, wet_level=w, dry_level=0.8, width=1.0)

# ================================================================== MUSIC MOTIFS
LANTERN_TUNE = [(0.00, 79), (0.55, 74), (1.10, 76), (1.65, 78), (2.20, 74), (2.95, 71)]   # the hook's sweet tune (G D E F# D B)

def musicbox(t, which="one", gain=-19.0, far=True, detune=-420, tempo=1.0, bus="music", p=0.0, layer="lantern"):
    """AMBER/LANTERN motif: detuned music box (danger that looks sweet)"""
    if which == "one": notes = [(0.0, 1.6, 79, 70)]
    elif which == "two": notes = [(0.0, 1.6, 79, 70), (0.85, 1.8, 74, 58)]
    elif which == "full": notes = [(a * tempo, 0.9 * tempo, k, 66 - 2 * i) for i, (a, k) in enumerate(LANTERN_TUNE)]
    elif which == "loop":
        notes = [(a * tempo, 0.9 * tempo, k, 64) for a, k in LANTERN_TUNE] + \
                [(a * tempo + 3.6 * tempo, 0.9 * tempo, k, 60) for a, k in LANTERN_TUNE]
    elif isinstance(which, (list, tuple)): notes = [(0.0, 1.4, k, 66) for k in which]
    else: notes = [(0.0, 1.6, int(which), 66)]
    bends = [(0.0, 8192 + detune)] + [(0.4 + 0.37 * i, 8192 + detune + int(160 * math.sin(i * 1.7))) for i in range(int(notes[-1][0] / 0.37) + 8)]
    y = sf(notes, 10, length=notes[-1][0] + 4.5, bends=bends)
    chain = [pb.HighpassFilter(300), pb.LowpassFilter(5200 if far else 7500), pb.Chorus(rate_hz=0.6, depth=0.18, mix=0.35),
             pb.Reverb(room_size=0.92 if far else 0.6, damping=0.4, wet_level=0.55 if far else 0.3, dry_level=0.45 if far else 0.8)]
    y = fx(norm(y, -6), *chain)
    place(bus, pan(y, p), t, gain)
    cue(t, layer, f"music box ({which if isinstance(which, str) else 'notes'}) — lantern motif")
    return len(y) / SR

def amber_hum(t0, t1, gain=-24.0, root=51, layer="lantern"):
    """AMBER/LANTERN motif bed: warm pad + bowed glass, 6 Hz shimmer (an 'electric' lantern hum)"""
    L = t1 - t0 + 1.5
    a = sf([(0, L, root, 80), (0, L, root + 7, 60)], 89, length=L + 1)
    b = sf([(0, L, root + 24, 55)], 92, length=L + 1)
    y = norm(a, -6) + 0.35 * norm(b, -6)
    y = fx(y, pb.LowpassFilter(2600), pb.Reverb(room_size=0.7, wet_level=0.3, dry_level=0.9))
    y = lfo(y, 6.0, 0.25)
    y = env(fit(y, L * SR), [(0, 0), (min(1.2, L / 3), 1), (L - 1.6, 1), (L, 0)])
    place("music", y, t0, gain)
    cue(t0, layer, f"amber hum {t1 - t0:.1f}s")

def hero_choir(t, dur, gain=-16.0, shape="swell", layer="herobrine"):
    """WHITE/HEROBRINE motif: cold open-fifth choir cluster (no third), halo pad + bowed glass, bright air"""
    L = dur + 0.5
    ks = [64, 71, 78, 83]
    a = sf([(0, L, k, 96) for k in ks], 52, length=L + 3)
    b = sf([(0, L, k, 80) for k in ks[1:]], 53, length=L + 3)
    c = sf([(0, L, 76, 70), (0, L, 83, 60)], 94, length=L + 3)
    d = sf([(0, L, 95, 50), (0, L, 90, 50)], 92, length=L + 3)
    y = norm(a, -6) + 0.7 * norm(b, -6) + 0.5 * norm(c, -6) + 0.22 * norm(d, -6)
    if shape == "rise": y = varispeed(y, -5, 2, 0.8)
    if shape == "falter":
        y = varispeed(y, 0, -3, 1.6); y = lfo(y, 3.3, 0.55)
    y = fx(y, pb.HighpassFilter(220), pb.HighShelfFilter(cutoff_frequency_hz=6000, gain_db=3), REV_HUGE(0.55))
    if shape == "blast":
        pts = [(0, 0), (0.03, 1), (0.5, 0.45), (dur, 0.12), (dur + 2.0, 0)]
    elif shape in ("rise", "swell"):
        pts = [(0, 0), (dur * 0.85, 1), (dur, 0.85), (dur + 2.0, 0)]
    elif shape == "soft":
        pts = [(0, 0), (dur * 0.4, 0.7), (dur, 0.6), (dur + 2.5, 0)]
    else:
        pts = [(0, 0.2), (0.3, 1), (dur, 0.5), (dur + 1.5, 0)]
    y = env(fit(y, (dur + 2.6) * SR), pts)
    place("music", y, t, gain)
    cue(t, layer, f"Herobrine cold choir ({shape}, {dur:.1f}s)")

def lantern_man_choir(t, dur, gain=-16.0):
    L = dur + 0.5
    a = sf([(0, L, 40, 110), (0, L, 46, 100), (0, L, 47, 90)], 52, length=L + 3)
    b = sf([(0, L, 46, 100), (0, L, 40, 90)], 53, length=L + 3)
    y = fx(norm(a, -6) + 0.6 * norm(b, -6), pb.LowpassFilter(2200), REV_CAVE(0.5))
    y = env(fit(y, (dur + 2.5) * SR), [(0, 0), (0.6, 1), (dur, 1), (dur + 2.4, 0)])
    place("music", y, t, gain); cue(t, "lantern", f"Lantern Man low choir {dur:.1f}s")

def heartbeat(t0, t1, gap0=0.82, gap1=0.45, gain=-13.0, vel=118, layer="tension"):
    notes, t, gap = [], 0.0, gap0
    L = t1 - t0
    while t < L - 0.12:
        notes.append((t, 0.5, 60, vel)); t += gap
        gap = max(gap1, gap * (0.88 if gap1 < gap0 else 1.0))
    if not notes: return
    y = sf(notes, 126, bank=4, length=L + 0.6)
    y = fx(norm(y, -3), pb.LowpassFilter(900), pb.LowShelfFilter(cutoff_frequency_hz=90, gain_db=5))
    y = env(fit(y, (L + 0.4) * SR), [(0, 0.6), (L - 0.05, 1.0), (L + 0.35, 0.0)])
    place("sfx", y, t0, gain); cue(t0, layer, f"heartbeat {L:.1f}s ({len(notes)} beats)")

def riser(t_end, length=2.5, gain=-17.0, layer="tension"):
    """tension riser: tremolo-strings cluster gliding up + reverse cymbal landing on t_end"""
    a = sf([(0, length + 1, 40, 90), (0, length + 1, 41, 80), (0, length + 1, 47, 70), (0, length + 1, 52, 70)], 44, length=length + 1.5)
    a = varispeed(a, -2, 7, 1.7)
    a = fx(norm(a, -6), pb.HighpassFilter(120), REV_FOREST(0.25))
    a = env(fit(a, length * SR), [(0, 0), (length * 0.7, 0.55), (length - 0.02, 1.0), (length, 0)])
    rc = sf([(0, 3.0, 60, 115)], 119, length=3.5)
    pk = int(np.argmax(np.abs(rc).max(1)))
    rc = norm(rc[:pk + int(0.01 * SR)], -6); rc = fade(rc, 0.0, 0.01)
    y = np.zeros((int(length * SR), 2), np.float32); y[:] = a[:len(y)]
    k = min(len(rc), len(y)); y[-k:] += 0.8 * rc[-k:]
    place("music", y, t_end - length, gain); cue(t_end - length, layer, f"riser {length:.1f}s -> {fmt(t_end)}")

def stinger(t, size="big", flavor="plain", gain=0.0):
    """JUMP-SCARE stinger (orchestra hit + timpani + low string cluster + concert bass drum + CC0 impact); flavor
    cold = Herobrine choir blast + screeching high strings, amber = dissonant music-box cluster + warm growl"""
    scale = {"big": 1.0, "med": 0.72, "small": 0.45}[size]
    if size != "small" and not any(abs(t - b_) < 0.05 for a_, b_ in SILENCES):
        DIPS.append((t - 0.55, t - 0.03, -7.0, 0.3))          # suck-out before the hit
    DIPS.append((t + 0.02, t + 1.0, -4.0 if size != "small" else -2.5, 0.9))   # space for the hit
    L = 4.0
    parts = []
    if size != "small":
        parts.append(norm(sf([(0, 1.8, 48, 127), (0, 1.8, 55, 120), (0, 1.8, 60, 120), (0, 1.8, 61, 110)], 55, length=L), -3))
        parts.append(0.9 * norm(sf([(0, 2.5, 36, 127), (0.06, 2.5, 38, 120)], 47, length=L), -3))
        parts.append(0.55 * norm(sf([(0, 2.6, 36, 110), (0, 2.6, 37, 100), (0, 2.6, 48, 100)], 44, length=L), -6))
        parts.append(0.8 * norm(sf([(0, 2.0, 36, 127)], 116, bank=8, length=L), -3))
    else:
        parts.append(norm(sf([(0, 1.0, 84, 120), (0, 1.0, 85, 115), (0, 1.0, 91, 110)], 44, length=L), -4))
        parts.append(0.7 * norm(sf([(0, 1.5, 41, 120)], 47, length=L), -3))
    if flavor == "cold":
        ch = sf([(0, 1.4, 76, 125), (0, 1.4, 77, 120), (0, 1.4, 83, 120), (0, 1.4, 84, 110)], 52, length=L)
        sc = sf([(0, 1.6, 88, 125), (0, 1.6, 89, 120), (0, 1.6, 95, 110)], 44, length=L)
        parts.append(0.75 * norm(varispeed(ch, 0.6, -1.2), -4)); parts.append(0.45 * norm(sc, -6))
    elif flavor == "amber":
        mb = sf([(0, 2.0, 79, 120), (0, 2.0, 80, 115), (0, 2.0, 86, 110), (0.02, 2.0, 67, 110)], 10, length=L)
        gr = sf([(0, 2.4, 39, 110), (0, 2.4, 40, 100)], 89, length=L)
        parts.append(0.6 * norm(mb, -4)); parts.append(0.5 * norm(varispeed(gr, 0, -4), -6))
    if size != "small":                                   # sustained fff brass + tremolo cluster: loud body, low crest
        parts.append(0.7 * norm(sf([(0, 0.9, 46, 127), (0, 0.9, 52, 127), (0, 0.9, 53, 120), (0, 0.9, 58, 120)], 61, length=L), -6))
        parts.append(0.6 * norm(sf([(0, 1.0, 64, 127), (0, 1.0, 65, 120), (0, 1.0, 70, 120), (0, 1.0, 71, 110)], 44, length=L), -6))
    if size != "small":                                   # CC0 impacts inside the stinger (one loudness-normalised hit)
        im, _ = m._sound("impact_000"); parts.append(0.9 * norm(varispeed(im.copy(), -9, -9), -3))
    if size == "big":
        cr, _ = m._sound("crunch_impact_004"); parts.append(0.35 * norm(fx(varispeed(cr.copy(), -7, -7), pb.LowpassFilter(1800)), -3))
    y = sum(fit(p_, L * SR) for p_ in parts)
    y = fx(y, pb.HighpassFilter(40), pb.LowShelfFilter(cutoff_frequency_hz=120, gain_db=2), pb.Reverb(room_size=0.85, wet_level=0.35, dry_level=0.85))
    tail = 2.9 if size == "big" else (2.0 if size == "med" else 1.3)
    y = env(y, [(0, 1), (0.7 * tail / 2.9, 0.55), (1.8 * tail / 2.9, 0.16), (tail, 0.0), (L, 0)])
    # every stinger of a size hits with the same loudness (first 0.6 s RMS); `gain` only nudges it (+-2 dB)
    hit = y[: int(0.6 * SR)]
    cur = 20 * np.log10(np.sqrt((hit ** 2).mean()) + 1e-9)
    tgt = {"big": -7.0, "med": -9.5, "small": -13.5}[size] + max(-2.0, min(2.0, 0.25 * (gain - {"big": 2, "med": -6, "small": -8}[size])))
    y[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))[:, None]     # 4 ms onset ramp (no click after a silence)
    place("sting", y, t, tgt - cur)
    cue(t, "STINGER", f"{size.upper()} stinger ({flavor})")

def breath(t, who="rocky", kind="gasp", gain=-8.0, p=0.0):
    """non-word reaction from the GS 'Breath Noise' sample (no voice, no words)"""
    key = {"rocky": 52, "steve": 58, "kai": 66, "grandpa": 49, "wick": 47, "kids": 63}[who]
    if kind == "gasp":
        notes = [(0, 0.28, key + 4, 118)]
    elif kind == "inhale":
        notes = [(0, 0.55, key, 70)]
    elif kind == "exhale":
        notes = [(0, 0.7, key - 2, 60)]
    elif kind == "shiver":
        notes = [(0.0, 0.18, key, 60), (0.22, 0.18, key + 1, 55), (0.44, 0.35, key - 1, 50)]
    elif kind == "pant":
        notes = [(i * 0.42, 0.22, key + (i % 2), 80 - 3 * (i % 2)) for i in range(8)]
    elif kind == "sniff":
        notes = [(0, 0.16, key + 7, 70), (0.25, 0.2, key + 7, 75)]
    elif kind == "sleep":
        notes = [(i * 1.9, 1.2, key, 38) for i in range(4)]
    else:
        notes = [(0, 0.4, key, 80)]
    y = sf(notes, 121, length=notes[-1][0] + 1.5)
    y = fx(norm(y, -12), pb.HighpassFilter(180), pb.LowpassFilter(3200 if kind != "gasp" else 4500),
           pb.Reverb(room_size=0.3, wet_level=0.12, dry_level=0.9))
    place("vox", pan(y, p), t, gain); cue(t, "reaction", f"{who} {kind} (breath sample)")

def thunder(t, dist="far", gain=0.0):
    if dist == "far":
        y = sf([(0, 4.0, 40, 110)], 122, bank=2, length=6)
        y = fx(norm(y, -6), pb.LowpassFilter(420), REV_HUGE(0.5)); g = -26
    elif dist == "muffled":
        y = sf([(0, 4.0, 38, 110)], 122, bank=2, length=6)
        y = fx(norm(y, -6), pb.LowpassFilter(260), REV_CAVE(0.4)); g = -27
    elif dist == "near":
        y = sf([(0, 4.0, 48, 125), (0.08, 4.0, 43, 115)], 122, bank=2, length=6)
        y = fx(norm(y, -4), pb.LowpassFilter(5000), REV_HUGE(0.4)); g = -27
        sfx_proc(pick("crunch_impact"), t, gain=gain - 16, pitch=-6.0, chain=[pb.LowpassFilter(3000), REV_HUGE(0.4)], bus="amb")
    else:  # huge
        y = sf([(0, 5.0, 36, 127), (0.05, 5.0, 45, 125), (0.12, 5.0, 40, 120)], 122, bank=2, length=7)
        y = fx(norm(y, -3), pb.LowpassFilter(3500), REV_HUGE(0.55)); g = -25
        sfx_proc("crunch_impact_004", t, gain=gain - 14, pitch=-8.0, chain=[pb.LowpassFilter(1500), REV_CAVE(0.5)], bus="amb")
    place("amb", y, t, g + gain); cue(t, "weather", f"thunder ({dist})")

def gust(t, length=2.4, gain=-16.0, key=60, howl=False):
    if howl:
        y = sf([(0, length, key, 100)], 122, bank=11, length=length + 1)
    else:
        y = sf([(0, length, key, 95)], 122, bank=3, length=length + 1)
    y = fx(norm(y, -6), pb.LowpassFilter(3000), pb.Reverb(room_size=0.7, wet_level=0.3))
    y = env(fit(y, (length + 0.5) * SR), [(0, 0), (length * 0.3, 1), (length * 0.8, 0.85), (length + 0.4, 0)])
    place("amb", y, t, gain); cue(t, "weather", f"wind gust{' (howl)' if howl else ''}")

def flutter(t, dur=1.5, density=1.0, gain=-16.0, p=0.0):
    """moth wings: CC0 dry-leaf rustles pitched up + 22-30 Hz wing amplitude flutter (real recordings, processed)"""
    L = int((dur + 0.3) * SR); out = np.zeros((L, 2), np.float32)
    nlayer = max(1, int(round(3 * density)))
    for i in range(nlayer):
        sid = pick("rustle"); y, e = m._sound(sid)
        y = varispeed(y.copy(), 7 + rng.uniform(-1, 3), 7 + rng.uniform(-1, 3))
        y = fit(np.tile(y, (int(L / max(1, len(y))) + 2, 1)), L)
        tt = np.arange(L) / SR
        wing = 0.55 + 0.45 * np.sin(2 * np.pi * rng.uniform(22, 30) * tt + rng.uniform(0, 6)) ** 2
        y = y * wing[:, None]
        y = pan(y, max(-1, min(1, p + rng.uniform(-0.5, 0.5))))
        out += y / nlayer
    out = fx(out, pb.HighpassFilter(700), pb.LowpassFilter(9000))
    out = env(out, [(0, 0), (0.15, 1), (dur, 1), (dur + 0.3, 0)])
    place("sfx", rmsnorm(out, -22), t, gain); cue(t, "foley", f"moth flutter {dur:.1f}s x{density}")

def drip(t, gain=-21.0, p=None):
    sid = pick("bubble") if rng.random() < 0.6 else pick("splash")
    y, e = m._sound(sid)
    y = varispeed(y[: int(0.25 * SR)].copy(), 9 + rng.uniform(-2, 3), 9 + rng.uniform(-2, 3))
    y = fade(y.copy(), 0.002, 0.06)
    place("amb", pan(y, rng.uniform(-0.8, 0.8) if p is None else p), t, gain + (-6 if "splash" in sid else 0))

def walk(n, surface, t0=0.0, t1=None, cadence=0.55, gain=-13.0, p=0.0, pitch=0.0, jitter=0.03):
    a = at(n, t0); b = at(n, t1) if t1 is not None else en(n) - 0.08
    t = a; i = 0
    while t < b:
        m.sfx(surface if surface.startswith("footstep") else f"footstep_{surface}", t=t + rng.uniform(-jitter, jitter),
              gain=gain + (-1.0 if i % 2 else 0.0), pan=p, pitch=pitch + (0.3 if i % 2 else -0.3))
        t += cadence; i += 1
    if i: cue(a, "foley", f"{i} footsteps {surface} ({cadence:.2f}s)")

def celesta(t, keys, gap=0.6, gain=-18.0, prog=8, layer="music"):
    notes = [(i * gap, 1.6, k, 74) for i, k in enumerate(keys)]
    y = sf(notes, prog, length=notes[-1][0] + 3.5)
    y = fx(norm(y, -6), pb.HighpassFilter(250), pb.Reverb(room_size=0.85, wet_level=0.45, dry_level=0.7))
    place("music", y, t, gain); cue(t, layer, f"{PRESET.get((0, prog), prog)} {keys}")

def low_boom(t, gain=-6.0):
    y = sf([(0, 2.0, 36, 127)], 116, bank=8, length=4)
    tm = sf([(0, 2.0, 38, 120)], 47, length=4)
    y = fx(norm(y, -3) + 0.6 * norm(tm, -3), pb.HighpassFilter(38), pb.LowpassFilter(900), REV_HUGE(0.35))
    place("sfx", y, t, gain); cue(t, "music", "low boom (bass drum + timpani)")

def string_rise(t0, dur, gain=-17.0, root=50):
    """slow strings swell, minor, rising (resolve / dread)"""
    a = sf([(0, dur + 1, root, 70), (0, dur + 1, root + 3, 64), (0, dur + 1, root + 7, 64), (dur * 0.5, dur * 0.5 + 1, root + 10, 70)], 49, length=dur + 3)
    a = varispeed(a, 0, 1, 1.5)
    a = fx(norm(a, -6), pb.HighpassFilter(120), pb.Reverb(room_size=0.8, wet_level=0.35, dry_level=0.85))
    a = env(fit(a, (dur + 1.5) * SR), [(0, 0), (dur * 0.9, 1), (dur + 1.4, 0)])
    place("music", a, t0, gain); cue(t0, "music", f"string rise {dur:.1f}s")

# ---------------------------------------------------------------- brothers' theme (A minor, eerie, unresolved)
BRO_MEL = [(0, 2, 76), (2, 1, 74), (3, 1, 72), (4, 1, 71), (5, 1, 72), (6, 1, 74), (7, 1, 68), (8, 4, 69)]   # beats
BRO_CH = [(45, [60, 64, 69]), (44, [59, 64, 68]), (41, [57, 60, 64, 71])]            # Am | E/G# | F(add#11)

def bro_theme(t0, t1, bars=3, form="full", gain=-14.0):
    """BROTHERS' THEME. form: full (oboe+piano+strings+cold choir), oboe (hint), piano (soft hint)"""
    bar = (t1 - t0) / bars; beat = bar / 4
    L = t1 - t0 + 4.0
    mel = [(b * beat, d * beat * 0.95, k, 84) for b, d, k in BRO_MEL if b < bars * 4]
    if bars < 3: mel = [(a, d, k, v) for a, d, k, v in mel if a < bars * bar - 0.01]
    parts = []
    if form in ("full", "oboe"):
        parts.append(norm(sf(mel, 68, length=L), -6))
    if form in ("full", "piano"):
        pm = [(a, d, k - (12 if form == "piano" else 0), 70) for a, d, k, v in mel]
        parts.append(0.8 * norm(sf(pm, 0, length=L), -6))
    acc, strn, bass = [], [], []
    for i in range(bars):
        b_, ch = BRO_CH[i % 3]
        bass.append((i * bar, bar * (1.0 if i < bars - 1 else 1.8), b_, 70))
        for j in range(8 if i < bars - 1 else 4):
            acc.append((i * bar + j * beat / 2, beat * 1.2, ch[j % len(ch)] - 12 * (j % 4 == 0), 52))
        for k in ch: strn.append((i * bar, bar * (1.02 if i < bars - 1 else 1.8), k, 58))
    parts.append(0.55 * norm(sf(acc, 0, length=L), -6))
    parts.append(0.6 * norm(sf(strn, 49, length=L), -6))
    parts.append(0.5 * norm(sf(bass, 49, length=L), -6))
    if form == "full":
        parts.append(0.3 * norm(sf([((bars - 1) * bar, bar * 1.8, 81, 70), ((bars - 1) * bar, bar * 1.8, 88, 60)], 52, length=L), -6))
        parts.append(0.4 * norm(sf([((bars - 1) * bar, bar * 1.5, 57, 80), ((bars - 1) * bar + beat, bar, 60, 80), ((bars - 1) * bar + 2 * beat, bar, 64, 85)], 60, length=L), -6))
    y = sum(fit(p_, L * SR) for p_ in parts)
    y = fx(y, pb.HighpassFilter(70), pb.Reverb(room_size=0.82, damping=0.5, wet_level=0.38, dry_level=0.8))
    y = env(y, [(0, 1), (t1 - t0, 1), (t1 - t0 + 3.5, 0)])
    place("music", y, t0, gain)
    cue(t0, "brothers", f"BROTHERS' THEME {form} {bars} bars ({bar:.2f}s/bar)")

def chase(t0, t1, gain=-13.0):
    """custom horror chase: 150 bpm spiccato E/F ostinato, low brass tritone stabs, taiko, timpani"""
    L = t1 - t0 + 2.5; beat = 0.4; bars = int(math.ceil((t1 - t0) / (4 * beat)))
    sp, br, tk, tp = [], [], [], []
    cell = [40, 40, 41, 40, 43, 40, 41, 46]
    for b in range(bars):
        t = b * 4 * beat
        for e in range(16): sp.append((t + e * beat / 4, beat * 0.2, cell[e % 8] + 12, 90 - 15 * (e % 4 != 0)))
        for a_, ks in ((0, [40, 46, 52]), (2.5, [41, 47, 53])): br += [(t + a_ * beat, beat * 0.9, k, 100) for k in ks]
        for a_ in (0, 1.5, 2, 3): tk.append((t + a_ * beat, 0.5, 40, 120 - 20 * (a_ % 1 != 0)))
        if b % 2 == 1: tp += [(t + 3 * beat + i * beat / 4, 0.2, 40, 90 + 8 * i) for i in range(4)]
    y = norm(sf(sp, 48, length=L), -6) + 0.7 * norm(sf(br, 61, length=L), -6) + 0.8 * norm(sf(tk, 116, length=L), -6) + \
        (0.5 * norm(sf(tp, 47, length=L), -6) if tp else 0)
    y = fx(y, pb.HighpassFilter(50), pb.Compressor(threshold_db=-16, ratio=2.5), REV_CAVE(0.3))
    y = env(fit(y, L * SR), [(0, 0), (0.25, 1), (t1 - t0 - 0.05, 1), (t1 - t0 + 0.08, 0), (L, 0)])
    place("music", y, t0, gain); cue(t0, "music", f"chase cue {t1 - t0:.1f}s (150 bpm)")

def dark_brass_march(t0, dur, gain=-19.0, muffled=False):
    """rivals' theme: minor bassoon/tuba staccato march — silly-sinister, never happy"""
    beat = 0.5; L = dur + 2
    mel = [62, 57, 62, 65, 64, 57, 61, 57]
    bn = [(i * beat, beat * 0.45, mel[i % 8] - 12, 92) for i in range(int(dur / beat))]
    tu = [(i * 2 * beat, beat * 0.5, (38 if (i % 2 == 0) else 33), 100) for i in range(int(dur / beat / 2))]
    y = norm(sf(bn, 70, length=L), -6) + 0.8 * norm(sf(tu, 58, length=L), -6)
    ch = [pb.LowpassFilter(900 if muffled else 6000), pb.Reverb(room_size=0.5, wet_level=0.25)]
    y = env(fx(fit(y, L * SR), *ch), [(0, 1), (dur * 0.6, 1), (dur, 0.3), (dur + 1.5, 0)])
    place("music", y, t0, gain); cue(t0, "music", f"rivals' dark brass march{' (muffled)' if muffled else ''}")

def tuba_bwomp(t, gain=-14.0):
    y = sf([(0, 0.35, 40, 100), (0.4, 1.1, 39, 100)], 58, length=2.5, bends=[(0.0, 8192), (0.6, 8192), (0.9, 6000), (1.2, 3000), (1.5, 1200)])
    y = fx(norm(y, -6), pb.Reverb(room_size=0.4, wet_level=0.2))
    place("music", y, t, gain); cue(t, "music", "dark tuba 'bwomp' (relief, minor)")

def pizz_sting(t, gain=-18.0):
    y = sf([(0, 0.3, 74, 90), (0.14, 0.3, 71, 85), (0.28, 0.6, 68, 90)], 45, length=2)
    place("music", fx(norm(y, -6), REV_ROOM(0.3)), t, gain); cue(t, "music", "tiny pizzicato sting (diminished)")

def bassoon_note(t, key=46, gain=-18.0):
    y = sf([(0, 0.6, key, 90)], 70, length=2)
    place("music", fx(norm(y, -6), REV_ROOM(0.3)), t, gain); cue(t, "music", "low bassoon note")

def mystery_chime(t, gain=-17.0):
    a = sf([(0, 2.5, 52, 90), (0.03, 2.5, 59, 80)], 14, length=5)
    b = sf([(0.2, 2.5, 88, 60), (0.2, 2.5, 89, 55)], 92, length=5)
    y = fx(norm(a, -6) + 0.4 * norm(b, -6), pb.Reverb(room_size=0.9, wet_level=0.5, dry_level=0.7))
    place("music", y, t, gain); cue(t, "music", "mystery chime (tubular bell + bowed glass)")

def small_heroic(t, dur, gain=-17.0):
    """minor horn rise (courage, but still dark)"""
    y = sf([(0, dur * 0.4, 57, 80), (dur * 0.33, dur * 0.4, 60, 88), (dur * 0.66, dur * 0.6, 64, 96)], 60, length=dur + 3)
    s = sf([(0, dur + 0.5, 45, 70), (0, dur + 0.5, 52, 60)], 49, length=dur + 3)
    y = fx(norm(y, -6) + 0.5 * norm(s, -6), pb.Reverb(room_size=0.85, wet_level=0.4, dry_level=0.8))
    y = env(fit(y, (dur + 2.5) * SR), [(0, 1), (dur, 1), (dur + 2.4, 0)])
    place("music", y, t, gain); cue(t, "music", f"small minor horn rise {dur:.1f}s")

def warm_chord(t, dur=3.0, gain=-15.0):
    """'one warm chord' at the hood-down reveal: A minor add9 (strings + soft choir), still cold"""
    s = sf([(0, dur, k, 70) for k in (45, 57, 60, 64, 71)], 49, length=dur + 3)
    c = sf([(0, dur, k, 64) for k in (69, 71, 76)], 53, length=dur + 3)
    y = fx(norm(s, -6) + 0.5 * norm(c, -6), pb.Reverb(room_size=0.9, wet_level=0.45, dry_level=0.8))
    y = env(fit(y, (dur + 2.5) * SR), [(0, 0), (0.8, 1), (dur, 0.9), (dur + 2.4, 0)])
    place("music", y, t, gain); cue(t, "music", "warm (but cold) A-minor-add9 chord")

def static(t0, dur, gain=-26.0, burst_end=True):
    y = sf([(0, dur, 60, 100), (0.0, dur, 67, 80)], 127, bank=11, length=dur + 1)
    y = fx(norm(y, -6), pb.HighpassFilter(800), pb.LowpassFilter(6000))
    y = env(fit(y, dur * SR), [(0, 0), (0.05, 1), (dur - 0.05, 1 if burst_end else 0.6), (dur, 0)])
    place("sfx", y, t0, gain); cue(t0, "foley", f"camera static {dur:.1f}s")

def clicks(times, gain=-12.0, p=0.0):
    for t in times: m.sfx(rng.choice(["latch_000", "latch_003", "latch_004"]), t=t, gain=gain - 3, pan=p, pitch=3.0)
    cue(times[0], "foley", f"{len(times)} lamp/flashlight clicks")

def chase_steps(n, gain=-12.0, pitch=-6.0, cadence=0.5, p=0.25):
    walk(n, "footstep_stone", cadence=cadence, gain=gain, p=p, pitch=pitch)

# ================================================================== AMBIENCE BEDS
def looper(src, L, chunk=(3.0, 6.0), xf=0.4, pitch=0.0):
    """random-chunk looper over a CC0 recording -> length L samples (no audible 6.8 s loop)"""
    y = src if pitch == 0 else varispeed(src, pitch, pitch)
    out = np.zeros((L + int(10 * SR), 2), np.float32)
    w = 0; X = int(xf * SR)
    win_in = np.sin(np.linspace(0, np.pi / 2, X))[:, None] ** 2
    while w < L:
        c = int(rng.uniform(*chunk) * SR); c = min(c, len(y) - 2)
        s = rng.randint(0, max(0, len(y) - c - 1))
        seg = y[s:s + c].copy()
        seg[:X] *= win_in; seg[-X:] *= win_in[::-1]
        out[w:w + len(seg)] += seg
        w += len(seg) - X
    return out[:L]

def curve(points, L):
    """points [(t, dB)] -> per-sample linear gain (dB interpolated); <= -80 -> silent"""
    pts = sorted(points)
    tt = np.array([p[0] for p in pts]); gg = np.array([p[1] for p in pts], float)
    hop = 512; tn = np.arange(0, L + hop, hop) / SR
    g = np.interp(tn, tt, gg); g = np.where(g <= -80, -200, g)
    return np.repeat(10 ** (g / 20), hop)[:L].astype(np.float32)

W = {k: [] for k in ("wind", "rain", "rainm", "stream", "fire", "room", "rumble")}
def wp(layer, t, dbv): W[layer].append((t, dbv))
def wset(layer, t0, t1, dbv, ramp=1.0):
    wp(layer, t0, -90); wp(layer, t0 + ramp, dbv); wp(layer, t1 - ramp, dbv); wp(layer, t1, -90)

def build_ambience():
    L = N
    wind_src = np.concatenate([_read(os.path.join("/home/user/musiclab/sfx", m.idx["sounds"][k]["file"])) for k in ("amb_wind_000", "amb_wind_001")])
    for k in ("amb_wind_000", "amb_wind_001", "amb_rain_000", "amb_stream_003", "amb_fire_001", "amb_stream_001"): m._sound(k)
    wind = looper(wind_src, L, (6, 14), 1.5)
    howl = sf([(0, 40, 55, 70), (35, 40, 53, 70)], 122, bank=11, length=80)       # GS 'Howling Winds' loop, slow
    howl = fx(norm(howl, -6), pb.LowpassFilter(1400))
    wind = fx(rmsnorm(wind, -26), pb.HighpassFilter(60), pb.LowpassFilter(5000)) + 0.4 * rmsnorm(np.tile(howl, (int(L / len(howl)) + 2, 1))[:L], -26)
    rs = _read(os.path.join("/home/user/musiclab/sfx", m.idx["sounds"]["amb_rain_000"]["file"]))
    rain = looper(rs, L, (2.0, 4.5), 0.5) + looper(rs, L, (2.0, 4.5), 0.5, pitch=-0.7) + 0.7 * looper(rs, L, (2.5, 5), 0.5, pitch=0.6)
    gsr = sf([(0, 30, 60, 110), (0, 30, 55, 90)], 122, bank=1, length=32)
    rain = rmsnorm(rain, -24) + 0.5 * rmsnorm(np.tile(gsr, (int(L / len(gsr)) + 2, 1))[:L], -24)
    rainm = fx(rain, pb.LowpassFilter(650), pb.LowShelfFilter(cutoff_frequency_hz=150, gain_db=4))
    rain = fx(rain, pb.HighpassFilter(150))
    stream = looper(_read(os.path.join("/home/user/musiclab/sfx", m.idx["sounds"]["amb_stream_003"]["file"])), L, (8, 16), 1.0)
    stream = rmsnorm(stream, -24)
    fire = rmsnorm(looper(_read(os.path.join("/home/user/musiclab/sfx", m.idx["sounds"]["amb_fire_001"]["file"])), L, (5, 10), 0.8), -24)
    room = fx(rmsnorm(looper(_read(os.path.join("/home/user/musiclab/sfx", m.idx["sounds"]["amb_stream_001"]["file"])), L, (4, 7), 1.0), -24),
              pb.LowpassFilter(350), REV_CAVE(0.6))                              # mine room tone: far water, low
    rumble = fx(rain, pb.LowpassFilter(220), pb.LowShelfFilter(cutoff_frequency_hz=80, gain_db=6))  # storm through rock
    beds = dict(wind=wind, rain=rain, rainm=rainm, stream=stream, fire=fire, room=room, rumble=rumble)
    out = np.zeros((L, 2), np.float32)
    for k, y in beds.items():
        if not W[k]: continue
        out += fit(y, L) * curve(W[k] + [(0, W[k][0][1] if W[k][0][0] <= 0 else -90), (DUR + 1, -90)], L)[:, None]
    return out

# ================================================================== DRONE BED
DRONE = {  # seq: (root, colour)
    "H": (37, "fog"), "A1": (38, "grey"), "A2": (38, "forest"), "A3": (39, "amber"), "A4": (36, "fog"), "A5": (37, "storm"),
    "B1": (34, "mine"), "B2": (35, "amber"), "C": (36, "storm"), "D": (33, "cold"), "E": (33, "fog")}
DRONE_DB = {"H": -20, "A1": -24, "A2": -22, "A3": -23, "A4": -21, "A5": -21, "B1": -20, "B2": -20, "C": -20, "D": -24, "E": -22}

def build_drone():
    for k, (root, col) in DRONE.items():
        a, b = seq_span(k)
        if k == "H": a = st(3)                     # hook: silence first, the drone enters with the flashlight dying
        L = b - a + 4.0
        notes_s, notes_p, notes_g = [], [], []
        t = 0.0; i = 0
        while t < L:                                # re-articulated every ~9 s, chord leans root <-> minor 2nd
            d = rng.uniform(8, 11)
            up = (i % 3 == 2)
            notes_s += [(t, d + 3, root + (1 if up else 0), 72), (t + 0.5, d + 3, root + 12, 60), (t + 1.0, d + 3, root + 13 if up else root + 7, 52)]
            notes_p += [(t, d + 3, root + 24, 64), (t, d + 3, root + 31 if not up else root + 30, 50)]
            if col in ("cold", "fog", "storm", "mine"): notes_g += [(t + 2, d, root + 48, 40), (t + 2, d, root + 49 if up else root + 55, 36)]
            t += d; i += 1
        s = sf(notes_s, 49, length=L + 4)
        p = sf(notes_p, 99, length=L + 4) if col != "amber" else sf(notes_p, 89, length=L + 4)
        y = norm(s, -6) + 0.6 * norm(p, -6)
        if notes_g: y = y + 0.18 * norm(sf(notes_g, 92, length=L + 4), -6)
        if col in ("storm", "mine"):
            y = y + 0.45 * norm(sf([(0, L, root, 80)], 44, length=L + 4), -6)
        y = fx(y, pb.HighpassFilter(35), pb.LowpassFilter(1600 if col != "cold" else 2400), REV_FOREST(0.35))
        y = lfo(y, 0.07, 0.35, rng.uniform(0, 6))
        y = env(fit(y, L * SR), [(0, 0), (2.5 if k != "H" else 1.8, 1), (L - 3.5, 1), (L - 0.5, 0), (L, 0)])
        place("bed", y, a - (1.5 if k != "H" else 0.0), DRONE_DB[k])
        cue(a, "drone", f"drone bed {k} root {root} ({col})")

# ================================================================== SCORE + SFX by shot
def score():
    # ---------------------------------------------------------- H  HOOK (0:00-0:15)
    wset("wind", 0.0, en(7), -38, 1.2)
    sfx_proc("block_break_wood_001", at(1, 1.15), gain=-17, p=0.35, pitch=3.0, chain=[REV_FOREST(0.35)])
    cue(at(1, 1.15), "foley", "twig snap")
    walk(1, "footstep_leaves", 0.25, None, 0.62, -15)
    breath(at(1, 0.45), "kai", "inhale", -12); breath(at(1, 1.6), "kai", "inhale", -14)
    musicbox(at(2, 0.1), "two", -19)
    amber_hum(at(2, 0.0), at(4, 0.6), -30)
    clicks([at(3, 0.35), at(3, 0.5), at(3, 0.85)], -9, 0.15)
    breath(at(3, 0.4), "kai", "gasp", -13)
    walk(4, "footstep_mud", 0.1, -0.3, 0.75, -17)
    heartbeat(st(4), en(5) - 0.5, 0.78, 0.42, -13)
    hero_choir(at(4, 0.55), 1.3, -24, "swell")                 # SCARE #4: eyes open in the fog
    stinger(at(4, 0.55), "small", "cold", -8)
    sfx("cloth", at(5, 0.12), -10)
    SILENCES.append((en(5) - 12 / FPS, en(5)))                 # 12 f total silence
    stinger(st(6), "big", "cold", 2)                           # SCARE #6
    sfx_proc("air_burst_001", st(6), gain=-14, pitch=-7.0)
    sfx_proc("squish_002", at(7, 0.1), gain=-12, pitch=-2.0); cue(at(7, 0.1), "foley", "camera lands in the mud")
    sfx_proc("fire_whoosh_006", at(7, 0.6), gain=-17, pitch=-4.0); cue(at(7, 0.6), "lantern", "amber light snuffs out")
    gust(at(8, 0.4), 2.2, -15)
    # ---------------------------------------------------------- A1 VILLAGE (grey drizzle)
    a, b = seq_span("A1")
    wp("wind", a, -90); wp("wind", a + 1.5, -30); wp("wind", b, -29)
    wp("rain", a - 0.5, -90); wp("rain", a + 1.5, -29); wp("rain", st(18) - 0.3, -29); wp("rain", st(18) + 0.3, -90)
    wp("rainm", st(18) - 0.3, -90); wp("rainm", st(18) + 0.3, -27); wp("rainm", en(19) - 0.3, -27); wp("rainm", en(19) + 0.3, -90)
    wp("rain", en(19) - 0.3, -90); wp("rain", en(19) + 0.3, -29); wp("rain", at(26), -29); wp("rain", b, -28); wp("rain", b + 1.5, -26)
    for k, o in ((0, 0.6), (1, 1.5), (2, 2.7)):
        sfx_proc(pick("impact_wood"), at(9, o), gain=-15, p=-0.45, pitch=-3, chain=[REV_FOREST(0.35)])
    cue(at(9, 0.6), "foley", "loose shutter knocks x3")
    tb = sf([(0, 4.0, 40, 100)], 14, length=6)
    place("music", fx(norm(tb, -6), pb.LowpassFilter(3000), REV_HUGE(0.5)), at(10, 0.4), -19); cue(at(10, 0.4), "music", "low bell toll (MISSING poster)")
    sfx("paper_001", at(10, 0.9), -14, 0.2); sfx("paper_002", at(10, 2.3), -15, 0.2)
    walk(11, "footstep_wet", 0.0, 0.5, 0.5, -14)
    for o in (0.6, 0.85, 1.1, 2.1, 2.35):
        sfx_proc(pick("impact_wood"), at(11, o), gain=-17, pitch=-1, chain=[REV_ROOM(0.2)])
    cue(at(11, 0.6), "foley", "Steve knocks on Kai's door")
    musicbox(at(12, 1.4), "one", -27, p=-0.2)                  # CLUE: drawings of the amber light (faint foreshadow)
    walk(13, "footstep_wet", 0.0, 1.9, 0.52, -14)
    sfx("squish", at(13, 2.0), -11)
    celesta(at(13, 2.3), [75, 76], 0.07, -21, prog=14)         # dark "ding" (tubular bell minor 2nd)
    walk(14, "footstep_mud", 0.0, 1.8, 0.4, -13, pitch=-3)
    walk(14, "footstep_mud", 2.2, None, 0.6, -14, pitch=-3)
    breath(at(14, 2.0), "rocky", "inhale", -12)
    for i, o in enumerate((0.2, 0.55, 0.9, 1.3, 1.65, 2.0)): sfx("hammer", at(15, o), -15, -0.35 if i % 2 else 0.35)
    for o, p_ in ((1.5, -0.5), (2.1, 0.4), (2.7, 0.0)): sfx(pick("door_close"), at(15, o), -11, p_)
    cue(at(15, 0.2), "foley", "hammering + doors slam")
    static(at(16, 0.1), ln(16) - 0.15, -27)
    smallscr = sf([(0, 1.0, 76, 110), (0, 1.0, 83, 100)], 52, length=2.5)
    place("sfx", fx(norm(smallscr, -6), pb.HighpassFilter(900), pb.LowpassFilter(3000)), at(16, 2.6), -22); cue(at(16, 2.6), "herobrine", "tiny choir through the camera speaker")
    low_boom(at(17, 1.7), -17)
    hero_choir(at(17, 1.7), 1.8, -28, "soft")
    sfx_proc("keys_000", at(17, 1.9), gain=-16, chain=[REV_ROOM(0.2)]); cue(at(17, 1.9), "foley", "compass clink")
    for i in range(int(ln(18) / 1.0) + 1): sfx_proc("latch_003", at(18, 0.2 + i * 1.0), gain=-22, p=0.3, pitch=5, chain=[pb.LowpassFilter(3500), REV_ROOM(0.2)])
    cue(at(18, 0.2), "foley", "clock tick (1 Hz)")
    bro_theme(at(18, 0.3), en(19) - 0.2, bars=2, form="oboe", gain=-23)     # hint 1 (oboe)
    sfx("paper_005", at(18, 2.6), -16)
    string_rise(st(19), ln(19), -24, 50)
    breath(at(19, 1.0), "steve", "shiver", -15)
    stinger(at(20, 0.25), "small", "plain", -6); breath(at(20, 0.2), "rocky", "gasp", -8)      # SCARE #20
    tuba_bwomp(at(21, 1.1), -16); sfx("cloth", at(21, 1.6), -12)
    sfx_proc("wood_creak_001", at(22, 0.4), gain=-16, chain=[REV_ROOM(0.2)])
    sfx("paper_001", at(22, 2.6), -13); sfx("paper_002", at(22, 3.0), -14)
    sfx("paper_003", at(23, 0.2), -12); low_boom(at(23, 1.0), -18); hero_choir(at(23, 0.8), 2.6, -25, "soft")
    sfx_proc("impact_wood_002", at(23, 2.3), gain=-15); cue(at(23, 2.3), "foley", "finger taps the white eyes")
    riser(st(24), 1.6, -21)
    sfx("door_close_007", at(24, 0.0), -10, -0.3); sfx("door_close_006", at(24, 0.05), -15, -0.3)
    gust(at(24, 0.0), 2.6, -12, 64, howl=True)
    sfx_proc("air_burst_001", at(24, 0.25), gain=-20, pitch=4.0); cue(at(24, 0.25), "foley", "candle blown out")
    stinger(at(24, 0.0), "med", "plain", -4)                   # SCARE #24
    breath(at(24, 0.1), "steve", "gasp", -10, -0.2); breath(at(24, 0.14), "rocky", "gasp", -9, 0.2); breath(at(24, 0.18), "grandpa", "gasp", -12)
    sfx("paper_000", at(25, 0.3), -8); sfx_proc("impact_wood_003", at(25, 0.32), gain=-10); sfx("cloth", at(25, 1.6), -13)
    walk(26, "footstep_mud", 0.0, None, 0.5, -14, pitch=-4)
    sfx("paper_006", at(26, 2.0), -9); sfx("squish_000", at(26, 2.02), -16)
    dark_brass_march(st(26), ln(26) + ln(27), -21)
    walk(27, "footstep_leaves", 0.0, 2.0, 0.5, -15, pitch=-3)
    sfx("rustle", at(27, 2.1), -13, 0.3)
    string_rise(st(28), ln(28), -20, 50)
    sfx("paper_004", at(28, 0.6), -15); sfx("item_drop_005", at(28, 1.8), -14)
    for o in (0.4, 1.4, 2.4): sfx("pop", at(29, o), -15)
    pizz_sting(at(29, 2.5), -19); sfx("item_drop_002", at(29, 2.7), -13); bassoon_note(at(29, 3.0), 45, -20)
    sfx("cloth", at(30, 0.3), -14); sfx("latch_000", at(30, 2.4), -10)
    celesta(at(30, 2.45), [95], 0.1, -27, prog=92)              # faint white shimmer = the safe light
    gust(at(31, 0.3), 3.0, -17); walk(31, "footstep_leaves", 0.5, None, 0.6, -18)
    sfx_proc("wood_creak_000", at(31, 2.8), gain=-19, chain=[REV_FOREST(0.3)])
    # ---------------------------------------------------------- A2 FOREST (rain begins, heavier)
    a, b = seq_span("A2")
    wp("wind", a, -27); wp("wind", b, -24)
    wp("rain", a, -26); wp("rain", st(44), -21); wp("rain", st(47), -18); wp("rain", b, -17)
    wp("stream", st(44) - 0.5, -90); wp("stream", st(44) + 0.5, -18); wp("stream", en(46) - 0.5, -24); wp("stream", en(46) + 1.0, -90)
    walk(32, "footstep_leaves", 0.0, None, 0.55, -13, -0.15); walk(32, "footstep_wet", 0.25, None, 0.6, -13, 0.15, pitch=-3)
    sfx_proc("amb_fire_000", at(32, 0.2), gain=-24, p=-0.2); cue(at(32, 0.2), "foley", "rain hisses on the torch")
    sfx_proc("wood_creak_003", at(33, 0.15), gain=-8, pitch=-3); sfx("rustle", at(33, 0.1), -11)
    stinger(at(33, 0.2), "small", "plain", -6); breath(at(33, 0.25), "rocky", "gasp", -8)   # SCARE #33
    heartbeat(at(33, 0.6), en(33) + 0.4, 0.6, 0.5, -16)
    mystery_chime(at(34, 0.6), -18)
    breath(at(35, 1.6), "rocky", "shiver", -13)
    heartbeat(st(36), en(36), 0.85, 0.75, -18)
    for o in (0.4, 1.5, 2.6): drip(at(37, o), -19)
    riser(st(38) + 0.45, 2.2, -21)
    DIPS.append((st(38) - 0.3, st(38) + 0.45, -10, 0.3))
    hero_choir(at(38, 0.45), 1.6, -24, "blast"); stinger(at(38, 0.45), "med", "cold", -7)       # SCARE #38
    sfx_proc("wood_creak_006", at(38, 1.6), gain=-14, p=0.4, chain=[REV_FOREST(0.4)]); cue(at(38, 1.6), "foley", "tree creak")
    sfx("cloth", at(39, 0.3), -12); breath(at(39, 0.3), "rocky", "inhale", -10)
    heartbeat(st(40), en(40), 0.7, 0.55, -16)
    sfx("rustle", at(40, 0.9), -13, 0.4); sfx("rustle", at(40, 2.0), -12, 0.3)
    celesta(at(41, 0.3), [81, 84, 88, 86, 81, 79], 0.42, -24)   # fireflies: eerie minor celesta
    breath(at(41, 1.5), "rocky", "exhale", -14)
    sfx("rustle", at(42, 1.3), -11); sfx("crunch_impact_001", at(42, 1.4), -14); sfx("body_fall", at(42, 1.6), -8)
    breath(at(42, 1.5), "rocky", "gasp", -9)
    sfx("squish_004", at(43, 1.15), -9); sfx("pop", at(43, 1.2), -16); sfx("splash_005", at(43, 1.3), -15)
    walk(44, "footstep_wood", 0.3, 1.7, 0.6, -15, pitch=-2)
    sfx_proc("wood_creak_006", at(44, 1.7), gain=-16, pitch=-2, chain=[REV_FOREST(0.3)]); sfx_proc("wood_creak_001", at(44, 2.9), gain=-17, pitch=-4)
    cue(at(44, 1.7), "foley", "log bridge creaks")
    DIPS.append((st(45) - 0.6, en(45), -9, 0.5))
    hero_choir(at(45, 0.3), 2.2, -23, "swell"); stinger(at(45, 0.3), "med", "cold", -9)       # SCARE #45
    sfx("body_fall", at(46, 0.5), -14); bassoon_note(at(46, 0.9), 43, -20); breath(at(46, 0.6), "rocky", "exhale", -11)
    heartbeat(st(47), en(47), 0.9, 0.7, -18)
    for o in (0.4, 1.6, 2.8):
        sfx_proc("impact_wood_004", at(47, o), gain=-15, pitch=-5, chain=[pb.LowpassFilter(1500), REV_HUGE(0.55)])
    cue(at(47, 0.4), "foley", "KNOCK… KNOCK… from the dark (distant)")
    stinger(at(47, 0.4), "med", "plain", -10)                   # SCARE #47 (low)
    for o in (0.5, 2.0): sfx_proc("impact_wood_004", at(48, o), gain=-16, pitch=-4, chain=[REV_FOREST(0.25)])
    amber_hum(at(48, 1.0), en(48) + 1.0, -32)
    # ---------------------------------------------------------- A3 WICK'S HUT (rain outside, first lightning)
    a, b = seq_span("A3")
    wp("rain", a, -18); wp("rain", st(50) + 0.2, -18); wp("rain", st(50) + 0.6, -90); wp("rain", st(61) - 0.3, -90); wp("rain", st(61) + 0.2, -16); wp("rain", b + 0.5, -18)
    wp("rainm", st(50), -90); wp("rainm", st(50) + 0.5, -21); wp("rainm", en(60) - 0.2, -21); wp("rainm", en(60) + 0.3, -90)
    wp("fire", st(50), -90); wp("fire", st(50) + 0.5, -25); wp("fire", en(60) - 0.2, -25); wp("fire", en(60) + 0.3, -90)
    wp("wind", a, -27); wp("wind", st(50) + 0.5, -40); wp("wind", en(60), -40); wp("wind", en(60) + 0.4, -25)
    sfx_proc("wood_creak_005", at(49, 0.3), gain=-19, chain=[pb.LowpassFilter(3200), REV_ROOM(0.2)]); cue(at(49, 0.3), "foley", "hut door creaks open")
    walk(50, "footstep_wood", 0.0, 1.5, 0.55, -16)
    sfx("metal_hit_006", at(50, 1.6), -20); sfx("item_drop_006", at(50, 2.4), -17)
    musicbox(at(50, 0.8), "full", -30, far=True, tempo=1.1)
    amber_hum(st(50), en(60), -31, 51)
    musicbox(at(51, 0.6), "one", -25, far=False); sfx_proc("fire_whoosh_004", at(51, 0.8), gain=-24, pitch=-6)
    flutter(at(52, 0.4), 2.0, 0.8, -19); sfx_proc("air_burst_001", at(52, 2.0), gain=-20, pitch=5.0)
    musicbox(at(53, 0.2), "full", -20, far=False)               # the hook tune, CLEAR
    sfx("drag_000", at(54, 1.1), -15); sfx("latch_001", at(54, 1.5), -14)
    stinger(at(55, 1.0), "small", "cold", -12); sfx_proc("wood_creak_004", at(55, 2.2), gain=-19, pitch=6.0)
    sfx("eat", at(56, 0.35), -17); musicbox(at(56, 0.3), "full", -21, far=False, tempo=1.25)
    thunder(at(57, 0.1), "near", 0); stinger(at(57, 0.12), "big", "amber", -2)               # SCARE #57
    DIPS.append((st(58), en(58), -12, 0.15)); breath(at(58, 0.08), "rocky", "gasp", -8)
    heartbeat(st(59), en(59), 0.7, 0.55, -16); sfx("cloth", at(59, 0.5), -12)
    musicbox(at(60, 0.6), "two", -23, far=False); sfx("keys_003", at(60, 1.0), -16)
    thunder(at(61, 1.0), "far", 0); amber_hum(at(61, 1.5), en(61) + 0.5, -32)
    # ---------------------------------------------------------- A4 FOG (rain stops -> dense fog -> moon)
    a, b = seq_span("A4")
    wp("rain", st(62), -18); wp("rain", st(62) + 2.5, -90)
    wp("wind", st(62), -26); wp("wind", st(62) + 2.0, -36); wp("wind", st(74), -36); wp("wind", st(74) + 1.0, -26); wp("wind", b, -26)
    for o in (0.6, 1.4, 2.2, 3.1): drip(at(62, o), -22)
    walk(63, "footstep_leaves", 0.0, None, 0.5, -19, pitch=-2)
    dark_brass_march(at(64, 0.5), 2.8, -24, muffled=True)
    walk(64, "footstep_leaves", 2.0, None, 0.32, -17)
    musicbox(at(65, 0.8), "two", -22); amber_hum(at(65, 0.5), en(66), -29)
    walk(66, "footstep_leaves", 0.0, None, 0.3, -12, -0.1); walk(66, "footstep_mud", 0.15, None, 0.34, -12, 0.1, pitch=-3)
    breath(at(66, 0.4), "rocky", "pant", -16)
    heartbeat(at(66, 0.6), en(67) - 10 / FPS, 0.6, 0.38, -13)
    hero_choir(at(67, 0.2), ln(67) - 0.6, -21, "rise")
    SILENCES.append((en(67) - 10 / FPS, en(67)))
    stinger(st(68), "big", "cold", 2); breath(at(68, 0.05), "steve", "gasp", -10)           # SCARE #68
    for o in (1.0, 2.8): drip(at(69, o), -18)
    DIPS.append((st(69), en(69), -14, 0.1))
    walk(71, "footstep_leaves", 0.3, None, 0.6, -16)
    sfx("latch_002", at(72, 0.3), -14); bro_theme(at(72, 0.6), en(73) - 0.3, bars=2, form="oboe", gain=-23)  # hint 2
    sfx("latch_000", at(73, 1.2), -11); walk(73, "footstep_leaves", 1.4, None, 0.6, -16)
    walk(74, "footstep_gravel", 0.4, None, 0.6, -17)
    heartbeat(at(74, 2.0), at(75, 0.5), 0.8, 0.5, -14); riser(at(75, 0.5), 1.8, -22)
    hero_choir(at(75, 0.5), 1.8, -22, "blast"); stinger(at(75, 0.5), "med", "cold", -6)       # SCARE #75
    sfx("cloth", at(75, 0.6), -12); breath(at(75, 0.55), "rocky", "gasp", -9)
    gust(at(76, 0.3), 2.6, -13)
    # ---------------------------------------------------------- A5 MINE ENTRANCE IN THE STORM (midpoint)
    a, b = seq_span("A5")
    wp("rain", st(77) - 0.2, -90); wp("rain", st(77) + 0.4, -13); wp("rain", st(79), -16); wp("rain", b, -18); wp("rain", b + 1.5, -90)
    wp("rainm", st(79), -90); wp("rainm", st(79) + 1, -22); wp("rainm", b, -24); wp("rainm", b + 2.0, -90)
    wp("wind", st(77), -24); wp("wind", st(77) + 0.5, -19); wp("wind", st(79), -24); wp("wind", b, -30); wp("wind", b + 1.5, -90)
    thunder(at(77, 0.1), "near", 0); walk(77, "footstep_mud", 0.3, None, 0.3, -12); walk(77, "footstep_wet", 0.45, None, 0.33, -12, pitch=-3)
    thunder(at(78, 0.3), "near", -2); hero_choir(at(78, 0.3), 2.0, -26, "soft")
    clicks([at(79, 0.3), at(79, 0.45), at(79, 0.8)], -10); sfx("cloth", at(79, 1.4), -9); sfx_proc("impact_wood_002", at(79, 1.42), gain=-16, pitch=4)
    musicbox(at(80, 0.6), "one", -21, far=False); sfx_proc("fire_whoosh_002", at(80, 0.8), gain=-23, pitch=-5); amber_hum(at(80, 0.4), en(82), -27)
    musicbox(at(81, 0.8), "one", -24, far=True)
    walk(82, "footstep_stone", 0.6, None, 0.75, -19, pitch=-1)
    thunder(at(83, 0.3), "near", -3); walk(83, "footstep_stone", 0.2, -0.5, 0.3, -12, pitch=-3)
    SILENCES.append((en(83) - 10 / FPS, en(83)))
    stinger(st(84), "big", "amber", 2); breath(at(84, 0.05), "rocky", "gasp", -8)           # SCARE #84
    clicks([at(84, 0.6), at(84, 0.8), at(84, 1.3)], -13)
    DIPS.append((st(85), en(85), -12, 0.1)); drip(at(85, 1.2), -17); sfx("keys_001", at(85, 2.0), -14)
    thunder(at(86, 0.5), "far", 2); small_heroic(at(86, 0.8), ln(86) - 0.9, -19); sfx("cloth", at(86, 2.8), -14)
    # ---------------------------------------------------------- B1 ROCKY ALONE IN THE MINE
    a, b = seq_span("B1")
    wp("rumble", a, -90); wp("rumble", a + 1.0, -30); wp("rumble", b, -32); wp("rumble", en(119), -36); wp("rumble", en(130), -34); wp("rumble", en(143), -42); wp("rumble", en(143) + 1.5, -90)
    wp("room", a, -90); wp("room", a + 1.0, -27); wp("room", en(143), -27); wp("room", en(143) + 1.5, -90)
    wp("stream", a, -90); wp("stream", a + 1.0, -27); wp("stream", st(92), -28); wp("stream", st(92) + 1.0, -90)
    wp("stream", st(101) - 1.0, -90); wp("stream", st(101), -24); wp("stream", en(101), -24); wp("stream", en(101) + 1.0, -90)
    walk(87, "footstep_stone", 0.2, None, 0.62, -14)
    sfx_proc("fire_whoosh_006", at(88, 0.3), gain=-22, pitch=3.0); drip(at(88, 0.9), -17); sfx("pickup", at(88, 1.5), -17)
    walk(89, "footstep_stone", 0.0, None, 0.62, -15)
    sfx_proc("wood_creak_002", at(90, 0.0), gain=-11, pitch=-5, chain=[REV_CAVE(0.4)])
    stinger(at(90, 0.15), "med", "plain", -5); breath(at(90, 0.2), "rocky", "gasp", -9)       # SCARE #90
    heartbeat(st(91), en(91), 0.6, 0.5, -14); walk(91, "footstep_stone", 0.3, None, 0.7, -17, pitch=1)
    for o in (0.4, 1.8): musicbox(at(92, o), "one", -25, p=-0.8)
    walk(92, "footstep_stone", 0.2, None, 0.8, -15, 0.85, pitch=-6)
    DIPS.append((st(93), at(93, 0.4), -8, 0.1))
    hero_choir(at(93, 0.4), 1.8, -22, "blast"); stinger(at(93, 0.4), "med", "cold", -6)       # SCARE #93
    chase(st(94), en(95), -15)
    walk(94, "footstep_stone", 0.0, None, 0.28, -11); breath(at(94, 0.2), "rocky", "pant", -15)
    walk(95, "footstep_stone", 0.0, None, 0.28, -11); chase_steps(95, -14, -6, 0.5, 0.3)
    clicks([at(95, 1.0), at(95, 1.15), at(95, 1.6)], -14)
    sfx("latch_000", at(96, 0.2), -10); DIPS.append((st(96), en(98), -10, 0.15))
    heartbeat(at(96, 0.2), en(98) - 0.1, 0.7, 0.55, -13); breath(at(96, 0.6), "rocky", "shiver", -15)
    for i, o in enumerate((0.25, 0.85, 1.45)):
        sfx_proc(pick("footstep_stone"), at(97, o), gain=-18 + 4 * i, pitch=-6, chain=[REV_CAVE(0.5)])
    cue(at(97, 0.25), "foley", "slow heavy steps in the dark (approach, then stop)")
    sfx("drag_000", at(98, 0.3), -14); sfx_proc("metal_hit_000", at(98, 1.0), gain=-16, pitch=3); sfx_proc("metal_hit_000", at(98, 1.25), gain=-17, pitch=3)
    cue(at(98, 1.0), "foley", "tap tap on the helmet lamp")
    sfx("latch_000", st(99), -9); stinger(at(99, 0.05), "big", "plain", 0); breath(at(99, 0.08), "rocky", "gasp", -8)  # SCARE #99
    mystery_chime(at(100, 0.5), -18); hero_choir(at(100, 0.6), 2.0, -29, "soft")
    sfx("splash_002", at(101, 0.4), -15); sfx_proc("metal_hit_000", at(101, 1.6), gain=-19, pitch=6)
    for i, o in enumerate((0.3, 1.0, 1.7, 2.4, 3.1)):
        musicbox(at(102, o), [74, 76, 78, 79, 83][i], -24 + i, far=True)
    sfx("latch_001", at(103, 0.8), -11); sfx("latch_000", at(103, 1.4), -10); sfx_proc("whoosh_003", at(103, 1.7), gain=-14, pitch=-3)
    celesta(at(103, 1.75), [95, 90], 0.05, -22, prog=92)
    for o in (0.3, 0.9, 1.5, 2.1): sfx_proc(pick("fire_whoosh"), at(104, o), gain=-19, pitch=4)
    cue(at(104, 0.3), "lantern", "wall lanterns fizz out under the white beam")
    sfx_proc("rock_fall_000", at(105, 0.3), gain=-15, chain=[REV_CAVE(0.4)]); sfx("fall_debris", at(105, 0.9), -11); sfx("rock_fall", at(105, 1.6), -12)
    sfx("body_fall", at(105, 2.4), -10); sfx_proc("metal_hit_007", at(105, 2.45), gain=-14, pitch=-4)
    stinger(at(106, 0.15), "med", "cold", -6)                    # SCARE #106
    chase(st(106), at(107, 0.2), -15)
    roll = sf([(0, ln(106) + 0.5, 60, 110)], 125, bank=6, length=ln(106) + 2)
    place("sfx", fx(norm(roll, -6), pb.LowpassFilter(900), REV_CAVE(0.3)), st(106), -16); cue(st(106), "foley", "minecart rolling rumble")
    for o in (1.0, 3.0):
        scr = sf([(0, 1.2, 72, 110)], 125, bank=2, length=2.5)
        place("sfx", fx(norm(scr, -6), pb.HighpassFilter(600), REV_CAVE(0.3)), at(106, o), -17)
    cue(at(106, 1.0), "foley", "rail screech x2")
    k = 0
    while at(106, 0.2 + k * 0.36) < en(106) - 0.1:
        m.sfx("metal_hit_003", t=at(106, 0.2 + k * 0.36), gain=-24, pan=0.1, pitch=-6); k += 1
    sfx("impact_wood_000", at(107, 0.2), -12); sfx_proc("metal_hit_006", at(107, 0.22), gain=-12, pitch=-3)
    DIPS.append((at(107, 0.3), en(107), -12, 0.2))
    musicbox(at(108, 0.3), "full", -19, far=True, tempo=1.15); walk(108, "footstep_stone", 0.4, None, 0.7, -17)
    amber_hum(at(108, 0.6), en(115) - 0.2, -27, 52)
    # ---------------------------------------------------------- B2 THE AMBER CAVERN
    for i in range(int((en(119) - st(87)) / 2.1)):
        t = st(87) + 0.7 + i * 2.1 + rng.uniform(-0.5, 0.8)
        if not any(s0 - 0.3 < t < s1 + 0.2 for s0, s1 in SILENCES): drip(t, -24)
    cue(st(87), "weather", "cave drips (random, through B1/B2)")
    musicbox(at(109, 0.3), "loop", -23, far=True, tempo=1.3)
    breath(at(110, 0.2), "kids", "sleep", -22); flutter(at(110, 0.8), 2.4, 0.6, -24)
    musicbox(at(111, 0.8), "one", -22, far=False); sfx("cloth", at(111, 1.4), -15); flutter(at(111, 1.6), 0.8, 0.4, -24)
    musicbox(at(112, 0.1), "full", -22, far=True, tempo=1.35); walk(112, "footstep_stone", 0.2, None, 0.9, -17, pitch=-2)
    DIPS.append((st(113), en(113), -8, 0.2)); breath(at(113, 0.3), "rocky", "gasp", -14)
    sfx("cloth", at(114, 0.6), -14); sfx("cloth", at(114, 1.0), -14); flutter(at(114, 1.5), 0.8, 0.4, -21); flutter(at(114, 2.8), 0.7, 0.4, -21)
    breath(at(115, 1.0), "wick", "sniff", -13); heartbeat(at(115, 1.4), en(115), 0.6, 0.45, -14)
    SILENCES.append((st(116), st(116) + 10 / FPS))
    stinger(st(116) + 10 / FPS, "big", "amber", 2)              # SCARE #116
    lantern_man_choir(st(117), ln(117) + ln(118), -21); flutter(at(117, 0.2), ln(117) + ln(118) - 0.4, 1.6, -15)
    amber_hum(st(117), en(119), -23, 39)
    riser(en(118), 2.6, -19)
    clicks([at(119, 0.4), at(119, 0.6), at(119, 1.0), at(119, 1.5)], -11); sfx("latch_003", at(119, 1.8), -12)
    musicbox(at(119, 1.6), "full", -22, far=True, tempo=1.6, detune=-900)
    # ---------------------------------------------------------- C  CLIMAX
    walk(120, "footstep_stone", 1.2, 1.3, 1.0, -16)
    SILENCES.append((st(121), st(121) + 10 / FPS))
    hero_choir(st(121) + 10 / FPS, 1.6, -18, "blast"); stinger(st(121) + 10 / FPS, "big", "cold", 2)   # SCARE #121
    tk = [(i * 0.9, 0.6, 40, 122) for i in range(int(ln(122) / 0.9) + 1)]
    place("music", fx(norm(sf(tk, 116, length=ln(122) + 3), -4), REV_CAVE(0.35)), st(122), -15); cue(st(122), "music", "deep taiko pulse")
    hero_choir(st(122), ln(122) + ln(123), -25, "rise")
    flutter(st(123), ln(123), 2.2, -14); sfx_proc("whoosh_005", at(123, 0.2), gain=-15)
    stinger(at(124, 0.2), "med", "amber", -5); flutter(st(124), ln(124), 2.4, -13)            # SCARE #124
    hero_choir(st(124), ln(124), -17, "falter")
    sfx("latch_001", at(125, 0.8), -10); sfx("latch_000", at(125, 1.2), -9); sfx_proc("whoosh_006", at(125, 1.3), gain=-13, pitch=-2)
    hero_choir(st(126), ln(126), -22, "swell")
    beams = sf([(0, ln(126) + 1, 88, 90), (0, ln(126) + 1, 95, 80)], 44, length=ln(126) + 3)
    place("music", env(fx(norm(beams, -6), REV_CAVE(0.4)), [(0, 0), (0.6, 1), (ln(126), 1), (ln(126) + 2, 0)]), st(126), -28); cue(st(126), "herobrine", "two white beams (high tremolo strings)")
    for o in (0.6, 1.4, 2.2): sfx_proc(pick("fire_whoosh"), at(126, o), gain=-17, pitch=6)
    flutter(st(126), 1.5, 1.6, -15)
    sfx_proc("glass_break_002", at(127, 1.0), gain=-14, pitch=-3, chain=[REV_CAVE(0.4)]); cue(at(127, 1.0), "foley", "lantern glass cracks")
    gr = sf([(0, 3.0, 40, 100)], 89, length=4); place("music", fx(norm(varispeed(gr, 0, -12, 0.7), -6), REV_CAVE(0.4)), at(127, 1.0), -20)
    thunder(at(128, 0.3), "huge", 0); sfx("fall_debris", at(128, 0.6), -10); sfx("rock_fall", at(128, 1.1), -12)
    flutter(at(128, 0.4), ln(128) - 0.6, 1.2, -16)
    celesta(at(129, 0.4), [69, 72, 76, 71, 69], 0.7, -20)
    breath(at(129, 1.2), "kids", "inhale", -18)
    stinger(at(130, 0.6), "small", "cold", -9); breath(at(130, 0.6), "rocky", "gasp", -10)
    # ---------------------------------------------------------- D  TWIST
    celesta(at(131, 0.5), [88], 0.1, -22); sfx("metal_hit_001", at(131, 2.0), -17); hero_choir(at(131, 0.3), ln(131), -27, "soft")
    k = 0
    while 0.6 + k * 0.13 < 1.7: m.sfx("latch_003", t=at(132, 0.6 + k * 0.13), gain=-23, pitch=9, vary=False); k += 1
    cue(at(132, 0.6), "foley", "compass needles tick-tick"); celesta(at(132, 1.8), [81], 0.1, -22)
    DIPS.append((st(133), at(133, 1.0), -10, 0.2)); sfx("cloth_004", at(133, 0.6), -13)
    warm_chord(at(133, 1.0), ln(133) - 0.6, -19)
    celesta(at(134, 0.6), [93, 88], 0.06, -20); celesta(at(134, 0.62), [100], 0.1, -26, prog=92)
    for i in range(6):
        t = st(135) + i * ln(135) / 6
        sfx_proc(pick("whoosh"), t, gain=-19, pitch=-2); celesta(t + 0.05, [[81, 79, 76, 74, 76, 69][i]], 0.1, -22)
    hero_choir(st(135), ln(135), -27, "soft")
    bro_theme(at(136, 0.1), en(136), bars=1, form="piano", gain=-18)
    stinger(at(137, 0.15), "med", "amber", -6); flutter(at(137, 0.1), 1.6, 1.8, -13)            # SCARE #137
    walk(138, "footstep_stone", 0.0, 1.2, 0.26, -16, pitch=3); sfx("cloth_005", at(138, 1.4), -13)
    bro_theme(at(138, 0.2), en(138), bars=1, form="piano", gain=-21)
    bro_theme(st(139), en(140) - 0.3, bars=3, form="full", gain=-21)                        # THE BROTHERS' THEME (reunion)
    sfx("cloth_006", at(139, 0.3), -14); sfx_proc("keys_002", at(139, 3.0), gain=-15, chain=[REV_ROOM(0.2)])
    sfx("cloth", at(140, 1.5), -14)
    sfx("paper_001", at(141, 0.9), -10, pitch=-3); sfx("rustle_001", at(141, 1.0), -14)
    walk(142, "footstep_stone", 0.0, 1.2, 0.3, -19, pitch=4); sfx("cloth_007", at(142, 1.5), -14)
    walk(143, "footstep_stone", 0.0, None, 0.5, -15, -0.1); walk(143, "footstep_stone", 0.2, None, 0.45, -17, 0.15, pitch=3)
    musicbox(at(143, -1.4), "one", -31, far=True, detune=-1200)
    # ---------------------------------------------------------- E  ENDING (fog, drizzle at the end)
    a, b = seq_span("E")
    wp("wind", a - 1.0, -90); wp("wind", a + 0.5, -28); wp("wind", st(152), -28); wp("wind", st(152) + 0.5, -40)
    wp("wind", en(153), -40); wp("wind", st(154) + 0.3, -27); wp("wind", en(154), -27); wp("wind", en(154) + 0.05, -90)
    wp("rainm", st(152) - 0.2, -90); wp("rainm", st(152) + 0.5, -31); wp("rainm", en(153) - 0.2, -31); wp("rainm", en(153), -90)
    wp("rain", st(154) - 0.1, -90); wp("rain", st(154) + 0.8, -27); wp("rain", en(154) - 0.4, -27); wp("rain", en(154), -90)
    bro_theme(at(144, 0.2), en(144) + 0.6, bars=2, form="oboe", gain=-23); celesta(at(144, -0.9), [88], 0.1, -23)
    walk(145, "footstep_grass", 0.0, None, 0.55, -16, -0.2); walk(145, "footstep_grass", 0.3, None, 0.5, -18, 0.2, pitch=3)
    stinger(at(146, 0.8), "small", "amber", -6); breath(at(146, 0.85), "kids", "gasp", -13)   # SCARE #146 (sharp string)
    amber_hum(st(146), at(147, 1.0), -27)
    sfx_proc("air_burst_001", at(147, 1.0), gain=-17, pitch=2); cue(at(147, 1.0), "foley", "Grandpa blows out the amber lantern")
    bro_theme(at(148, 0.2), en(149) - 0.8, bars=2, form="piano", gain=-19)
    sfx("cloth_004", at(148, 0.5), -14)
    sfx(pick("door_open"), at(149, 1.5), -15, -0.4); sfx(pick("door_open"), at(149, 2.5), -16, 0.4)
    static(at(150, 0.2), 1.6, -33, False); celesta(at(150, 2.0), [84], 0.1, -22)
    sfx("paper_007", at(151, 0.8), -15); sfx("latch_003", at(151, 1.5), -16)
    k = 0; t = 0.5; gap = 0.42
    while t < 2.1: m.sfx("latch_003", t=at(153, t), gain=-22, pitch=9, vary=False); t += gap; gap *= 0.8; k += 1
    cue(at(153, 0.5), "foley", f"compass needle ticks ({k}, accelerating)")
    clicks([at(153, 2.3), at(153, 2.42)], -18)
    thunder(at(154, 1.5), "far", 0)
    SILENCES.append((st(155), en(155)))                            # 2 s total silence
    flutter(at(156, 0.3), 0.6, 0.4, -24)
    sfx_proc("fire_whoosh_003", at(156, 1.0), gain=-15, pitch=-2, chain=[REV_CAVE(0.4)]); cue(at(156, 1.0), "lantern", "FINAL STING part 1: the lantern relights")
    musicbox(at(156, 1.0), "one", -17, far=False)
    stinger(at(156, 1.0), "small", "amber", gain=-10)            # SCARE #156: the relight itself hits
    amber_hum(at(156, 0.9), en(156) + 0.4, -22, 39)
    stinger(at(157, 0.25), "big", "amber", 2)                    # SCARE #157 -> silence
    SILENCES.append((min(DUR - 0.05, at(157, 0.25) + 2.2), DUR + 0.1))

def drone_shape():
    """bed gain automation: swell 3 s into every SCARE, short dip after big stingers"""
    pts = [(0, 0.0), (DUR, 0.0)]
    for s in SH:
        if s["beat"] == "SCARE":
            t = st(s["n"])
            pts += [(t - 3.0, 0.0), (t - 0.2, 4.0), (t + 0.3, -4.0), (t + 2.5, 0.0)]
    return pts

# ================================================================== RENDER
def apply_reverb_zones():
    """room / forest / cave reverb sends on the foley + reaction buses by location"""
    zones = []
    for k in ("A2", "A4"): zones.append((*seq_span(k), REV_FOREST(0.22)))
    zones.append((st(50), en(60), REV_ROOM(0.18)))
    zones.append((st(79), en(143), REV_CAVE(0.32)))
    zones.append((st(156), DUR, REV_CAVE(0.4)))
    for a, b, rv in zones:
        s0, s1 = int(a * SR), min(N, int((b + 3.0) * SR))
        for bus in ("sfx", "steps", "vox"):
            seg = m.bus[bus][s0:s1].copy()
            seg[int((b - a) * SR):] = 0
            rv.wet_level, rv.dry_level = rv.wet_level, 0.0
            wet = fx(seg, rv)
            m.bus[bus][s0:s1] += wet[: s1 - s0]

def build():
    print("timeline source:", SRC, "| frames", TOTAL, "| duration", fmt(DUR), "| shots", len(SH), flush=True)
    build_drone()
    score()
    amb = build_ambience()
    m.bus["amb"] += amb
    bedg = curve(drone_shape(), N)
    dipg = np.ones(N, np.float32)
    for a, b, d, r in DIPS:
        dipg *= curve([(0, 0), (a - r, 0), (a, d), (b, d), (b + r, 0), (DUR + 1, 0)], N)
    BED[:] *= (bedg * dipg)[:, None]
    m.bus["amb"] *= dipg[:, None]
    apply_reverb_zones()
    os.makedirs(CACHE, exist_ok=True)
    for k, v in list(m.bus.items()) + [("bed", BED), ("sting", STING)]:
        np.save(os.path.join(CACHE, k + ".npy"), v)
    json.dump(dict(silences=SILENCES, cues=CUES, used=m.used, music_used=m.music_used, sf_used=[[b_, p_, n_] for (b_, p_), n_ in SF_USED.items()],
                   src=SRC), open(os.path.join(CACHE, "meta.json"), "w"), default=float)

def hf_tame(y, split=4500.0, hi_ceiling=-20.0):
    """cap sharp high-frequency transients (clinks, latches, glass) that make the AAC encoder overshoot:
    complementary split (hi = HPF, lo = y - hi), limit only the hi band relative to the programme, recombine"""
    hi = fx(y, pb.HighpassFilter(split), pb.HighpassFilter(split))
    lo = y - hi
    pk = 20 * np.log10(np.abs(y).max() + 1e-9)
    hl = pb.Pedalboard([pb.Limiter(threshold_db=pk + hi_ceiling, release_ms=60), pb.Gain(pk + hi_ceiling)])(np.ascontiguousarray(hi.T), SR).T
    return (lo + hl).astype(np.float32)

def master(y, target=-14.0, tp_aac_max=-2.0):
    """horror-friendly master: HPF, slow-release peak limiter (keeps stinger punch), loudness to -14 LUFS,
    true-peak safety, verified after AAC 160k"""
    import pyloudnorm as pyln
    from mixer import tp_limit, true_peak_db
    meter = pyln.Meter(SR)
    y = fx(y, pb.HighpassFilter(35))
    y = hf_tame(y)
    thr = -3.5
    for attempt in range(6):
        g = target - meter.integrated_loudness(y)
        for it in range(10):
            z = pb.Pedalboard([pb.Gain(g), pb.Limiter(threshold_db=thr, release_ms=180), pb.Gain(thr)])(np.ascontiguousarray(y.T), SR).T
            Lz = meter.integrated_loudness(z)
            if abs(Lz - target) < 0.05: break
            g += target - Lz
        z = z.astype(np.float32)
        tpa = m._aac_tp(z)
        print(f"  master: limiter thr {thr:.1f} gain {g:+.1f} dB -> {meter.integrated_loudness(z):.2f} LUFS, TP wav {true_peak_db(z):.2f}, TP aac {tpa:.2f}", flush=True)
        if tpa <= tp_aac_max and true_peak_db(z) <= tp_aac_max: break
        thr -= max(tpa, true_peak_db(z)) - tp_aac_max + 0.25
    return z.astype(np.float32)

def mixdown():
    import soundfile as sf_, pyloudnorm as pyln
    meta = json.load(open(os.path.join(CACHE, "meta.json")))
    sil = [tuple(x) for x in meta["silences"]]
    for k in m.bus: m.bus[k] = np.load(os.path.join(CACHE, k + ".npy")) * db(TRIM.get(k, 0.0))
    m.bus["music"] += np.load(os.path.join(CACHE, "bed.npy")) * db(TRIM["bed"])
    m.bus["sfx"] += np.load(os.path.join(CACHE, "sting.npy")) * db(TRIM["sting"])
    m.used = meta["used"]; m.music_used = meta["music_used"]
    # hard total-silence windows (everything, incl. reverb tails)
    fd = int(0.012 * SR)
    for a, b in sil:
        s0, s1 = int(a * SR), min(N, int(b * SR))
        for k in m.bus:
            bb = m.bus[k]; bb[s0:s1] = 0.0
            if s0 - fd > 0: bb[s0 - fd:s0] *= np.linspace(1, 0, fd)[:, None]
    # per-bus peak control: nothing but a stinger may poke above the stinger level (keeps the master limiter light)
    ref = 20 * np.log10(np.abs(m.bus["sfx"]).max() + 1e-9)      # (sfx now contains the stingers)
    sting_pk = 20 * np.log10(np.abs(np.load(os.path.join(CACHE, "sting.npy"))).max() * db(TRIM["sting"]) + 1e-9)
    for k, rel in (("amb", -5.0), ("music", -4.0), ("steps", -9.0), ("vox", -7.0)):
        c = sting_pk + rel
        m.bus[k] = pb.Pedalboard([pb.Limiter(threshold_db=c, release_ms=150), pb.Gain(c)])(np.ascontiguousarray(m.bus[k].T), SR).T.astype(np.float32)
    stem_sfx = np.load(os.path.join(CACHE, "sfx.npy")) * db(TRIM["sfx"])
    c = sting_pk - 5.0
    stem_sfx = pb.Pedalboard([pb.Limiter(threshold_db=c, release_ms=120), pb.Gain(c)])(np.ascontiguousarray(stem_sfx.T), SR).T.astype(np.float32)
    m.bus["sfx"] = stem_sfx + np.load(os.path.join(CACHE, "sting.npy")) * db(TRIM["sting"])
    for a, b in sil:
        for k in m.bus: m.bus[k][int(a * SR):min(N, int(b * SR))] = 0.0
    # pre-scale so the Mix bus compressor (-14 dBFS threshold) only touches the stingers / climaxes
    tot = sum(m.bus.values())
    L0 = pyln.Meter(SR).integrated_loudness(tot); del tot
    for k in m.bus: m.bus[k] *= db(-25.0 - L0)
    m.duck(sfx_db=-1.5, vox_db=-4.0, attack=0.03, release=0.4)
    rep = m.render(OUT_WAV, lufs=-24.0, verify_aac=False)      # summed + ducked mix at a low level (no limiting yet)
    y, _ = sf_.read(OUT_WAV, always_2d=True, dtype="float32")
    np.save(os.path.join(CACHE, "premaster.npy"), y)
    y = master(y)
    for a, b in sil:
        y[int(a * SR):min(len(y), int(b * SR))] = 0.0
    y[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]
    sf_.write(OUT_WAV, y, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT_WAV, "-c:a", "libvorbis", "-q:a", "9", OUT_OGG], check=True)
    regp = os.path.join(HERE, "asset_register.json")
    m.write_register(regp)
    reg = json.load(open(regp))
    reg["music"] = [dict(title="MS35 original horror score (drone beds, lantern motif, Herobrine choir motif, brothers' theme, chase, stingers)",
                         composer="The Block Secrets (original, composed in code: ms35_audio.py)",
                         instruments="GeneralUser GS v2.0.3 SoundFont, S. Christian Collins — licence: free for commercial music",
                         licence_file="/home/user/musiclab/licenses/GeneralUser-GS_LICENSE.txt")]
    reg["soundfont_presets_used"] = sorted(f"bank {b_} prog {p_}: {n_}" for b_, p_, n_ in meta["sf_used"])
    reg["soundfont_note"] = ("Ambience/effect presets (Rain, Thunder, Wind, Howling Winds, Heart Beat, Breath Noise, Car-Stop, Train, Interference) "
                             "are sampled sounds inside the same GeneralUser GS SoundFont (same licence). Reactions = 'Breath Noise' sample (no voice, no words).")
    reg["timeline_source"] = meta["src"]; reg["duration_s"] = DUR; reg["frames"] = TOTAL; reg["mix_trims_db"] = TRIM
    json.dump(reg, open(regp, "w"), indent=1, ensure_ascii=False, default=float)
    credits = m.credits().replace("Music: original score by The Block Secrets", "Music & sound design: original score by The Block Secrets")
    credits += "\nSome ambience/effect sounds: sampled presets of the GeneralUser GS SoundFont by S. Christian Collins."
    credits = re.sub(r"([A-Za-z0-9._-]+)@[A-Za-z0-9.-]+\.[a-z]+", r"\1", credits)   # no e-mail addresses in a public description
    open(os.path.join(HERE, "credits.txt"), "w").write(credits + "\n")
    print(credits)

def main():
    if "--remix" not in sys.argv:
        build(); write_cues()
    else:
        meta = json.load(open(os.path.join(CACHE, "meta.json")))
        assert meta["src"] == SRC, "timeline changed since the stems were built: run without --remix"
    mixdown()

def write_cues():
    scares = {s["n"] for s in SH if s["beat"] == "SCARE"}
    L = [f"# MS35 cue sheet — {len(CUES)} cues · {fmt(DUR)} ({TOTAL} f @ {FPS}) · timeline source: {SRC}",
         "Times are absolute (video). Re-generated by ms35_audio.py whenever the timeline changes.",
         "Layers: STINGER, tension (heartbeat/riser), lantern (AMBER motif: detuned music box + hum), herobrine (WHITE cold choir),"
         " brothers (theme), drone, weather, music, foley, reaction (non-word breath sample).", "",
         "## Total-silence windows", ""]
    for a, b in SILENCES: L.append(f"- {fmt(a)}–{fmt(min(b, DUR))} (f{round(a * FPS)}–{round(min(b, DUR) * FPS)}) shot {shot_at(a)}")
    L += ["", "## SCARE beats → stinger", "", "| shot | shot start | stinger time | type |", "|---|---|---|---|"]
    for t, n, layer, txt in sorted(CUES):
        if layer == "STINGER" and n in scares: L.append(f"| {n:03d} | {fmt(st(n))} | {fmt(t)} (f{round(t * FPS)}) | {txt} |")
    miss = [n for n in sorted(scares) if not any(c[2] == "STINGER" and c[1] == n for c in CUES)]
    L.append(f"\nSCARE beats without a stinger: {miss if miss else 'none'}")
    L += ["", "## All cues", "", "| time | frame | shot | seq | layer | cue |", "|---|---|---|---|---|---|"]
    for t, n, layer, txt in sorted(CUES, key=lambda c: c[0]):
        L.append(f"| {fmt(t)} | {round(t * FPS)} | {n:03d} | {BY[n]['seq']} | {layer} | {txt} |")
    open(os.path.join(HERE, "cues.md"), "w").write("\n".join(L) + "\n")

if __name__ == "__main__":
    main()
