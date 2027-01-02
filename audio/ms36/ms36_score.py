"""MS36 score. Own arrangement of Grieg 'In the Hall of the Mountain King' (public domain, 1875) + original
'Ender & Puff' theme. Cue times follow STORYBOARD_MS36.md (seconds). Rendered with GeneralUser GS via composer.py."""
import sys, math, numpy as np
sys.path.insert(0, "/home/user/musiclab")
import composer as C
from composer import Track, render_track, master, write_wav, P, KICK, SNARE, CRASH, TRI, HHC
L = 148.5
TR = {}
def T(name, prog, vol=1.0, pan=0.0, rv=0.3, drums=False):
    if name not in TR: TR[name] = Track(name, prog, drums=drums, pan=pan, vol=vol, reverb=rv)
    return TR[name]

# ---------- tempo-ramped beat clock
class Clock:
    def __init__(s, t0, bpm0, bpm1=None, beats=None, dur=None):
        s.t0, s.b0, s.b1 = t0, bpm0, bpm1 or bpm0
        if beats is None and dur is None: beats = 1e6
        if beats is None:  # solve beats for dur
            d = s.b1 - s.b0
            beats = dur * s.b0 / 60 if abs(d) < 1e-6 else dur * d / (60 * math.log(s.b1 / s.b0))
        s.B = beats
    def bpm(s, b): return s.b0 + (s.b1 - s.b0) * min(b, s.B) / s.B
    def t(s, b):
        d = s.b1 - s.b0
        if abs(d) < 1e-6: return s.t0 + 60 * b / s.b0
        return s.t0 + 60 * s.B / d * math.log(s.bpm(b) / s.b0)
    def dur(s, b, l): return s.t(b + l) - s.t(b)

# ---------- Grieg theme (B minor), eighth-note cells, key offsets from B3=59
MK_A = [[(0,.5),(2,.5),(3,.5),(5,.5),(7,.5),(3,.5),(7,1)],
        [(6,.5),(2,.5),(6,1),(5,.5),(1,.5),(5,1)],
        [(0,.5),(2,.5),(3,.5),(5,.5),(7,.5),(3,.5),(7,.5),(12,.5)],
        [(10,.5),(7,.5),(3,.5),(7,.5),(10,2)]]
MK_BASS = [[0,7,0,7],[6,1,5,0],[0,7,0,7],[10,3,10,3]]   # quarter-note staccato roots (semitone offsets)
def mk_phrase(ck, bar0, tr_mel, base, vel, tr_bass=None, bbase=None, bvel=80, transpose=0, stop=None, oct_dbl=None):
    for i, bar in enumerate(MK_A):
        b = (bar0 + i) * 4; pos = 0
        for k, l in bar:
            if stop is not None and ck.t(b + pos) >= stop: return
            for tm, bs in ([(tr_mel, base)] + ([(oct_dbl, base + 12)] if oct_dbl else [])):
                tm.note(ck.t(b + pos), ck.dur(b + pos, l) * .82, bs + k + transpose, vel)
            pos += l
        if tr_bass:
            for j, k in enumerate(MK_BASS[i]):
                if stop is not None and ck.t(b + j) >= stop: return
                tr_bass.note(ck.t(b + j), ck.dur(b + j, 1) * .35, bbase + k + transpose, bvel)

# ---------- original warm theme (G major), (key, beats)
WT = [[(71,1),(74,.5),(71,.5),(69,1),(67,1)], [(64,1.5),(67,.5),(69,2)], [(71,1),(74,.5),(76,.5),(74,1),(71,1)], [(69,3)],
      [(72,1),(76,.5),(72,.5),(71,1),(67,1)], [(69,1),(71,.5),(69,.5),(67,1),(64,1)], [(62,1),(67,1),(69,1),(71,1)], [(67,4)]]
WCH = [(43,[55,59,62]),(40,[52,55,59]),(48,[55,60,64]),(50,[54,57,62]),(48,[52,55,60]),(45,[52,57,60]),(50,[54,57,60]),(43,[55,59,62])]
def warm(t0, bpm, bars, mel, vel=70, minor=False, pad=True, stop=None, arp=True, startbar=0):
    ck = Clock(t0, bpm)
    pn = T("piano", P["piano"], vol=.9, rv=.35); st = T("wpad", P["strings"], vol=.45, rv=.5)
    for i in range(bars):
        bi = (startbar + i) % 8; b = i * 4
        if stop and ck.t(b) >= stop: break
        root, ch = WCH[bi]
        if minor: root, ch = [(40,[52,55,59]),(36,[52,55,60]),(45,[52,57,60]),(47,[51,54,59])][bi % 4]
        if arp:
            for j, k in enumerate([root, ch[0], ch[1], ch[2], ch[1], ch[0], ch[1], ch[2]]):
                if stop and ck.t(b + j * .5) >= stop: break
                pn.note(ck.t(b + j * .5), ck.dur(b + j * .5, 1.2), k + (12 if j else 0), vel - 18)
        if pad:
            for k in ch: st.note(ck.t(b), ck.dur(b, 3.9), k, vel - 25)
        if mel:
            pos = 0
            for k, l in WT[bi]:
                if stop and ck.t(b + pos) >= stop: break
                kk = k - (3 if minor and k % 12 in (11, 4) else 0)
                mel.note(ck.t(b + pos), ck.dur(b + pos, l) * .95, kk, vel)
                pos += l
    return ck

def hit(t, big=1.0, chord=(47, 54, 59, 62)):
    h = T("hit", P["orchhit"], vol=.9 * big, rv=.4); tm = T("timp", P["timp"], vol=1.0, rv=.4); d = T("drm", 0, drums=True, vol=.9)
    for k in chord[1:]: h.note(t, .5, k + 12, int(100 * big + 15))
    tm.note(t, 1.2, chord[0] - 12 + 12, 120); d.note(t, 1.5, CRASH, int(80 + 30 * big)); d.note(t, .2, KICK, 110)
def timp_roll(t0, t1, k=47, v0=40, v1=115):
    tm = T("timp", P["timp"]); n = int((t1 - t0) / .07)
    for i in range(n): tm.note(t0 + i * .07, .08, k - 12 + 12, int(v0 + (v1 - v0) * i / max(1, n - 1)))
def heartbeat(t0, t1, bpm=72):
    d = T("drm", 0, drums=True); t = t0
    while t < t1: d.note(t, .1, KICK, 90); d.note(t + .22, .1, KICK, 70); t += 60 / bpm

# ============ H 0–6: urgent MK in low strings + timpani, hit at 4.5, dead stop at 6.0
ck = Clock(0.0, 152)
lo = T("lostr", P["strings"], vol=1.0, rv=.3); bs = T("bassn", P["pizz"], vol=.8)
mk_phrase(ck, 0, lo, 47, 96, bs, 35, 95, stop=4.45, oct_dbl=T("vla", P["strings_trem"], vol=.5))
timp_roll(3.2, 4.45, 47, 50, 110); hit(4.5, 1.0); T("trem", P["strings_trem"], vol=.6).note(4.55, 1.35, 71, 90)
# ============ A 8–20.5 warm theme, drop at 20.5 (dead stop); 26.5–29.5 soft sad note; 29.5–35 resolve
fl = T("flute", P["flute"], vol=.75, rv=.4)
warm(8.0, 84, 5, T("pmel", P["piano"], vol=.8), 74, stop=20.45)
T("sadn", P["piano"]).note(26.6, 2.6, 64, 55); T("sadn", P["piano"]).note(26.6, 2.6, 52, 45)
warm(29.5, 84, 2, fl, 68, startbar=6, stop=35.0)
# ============ B 35–45.5 minor theme; 45.5–50.5 tension; 50.5–53 light; 53 low note; 54 first pizz
warm(35.0, 78, 3, T("oboe", P["oboe"], vol=.7, rv=.4), 66, minor=True, stop=45.4)
tr = T("tens", P["strings_trem"], vol=.8)
for i, k in enumerate([64, 65, 66, 67, 68]): tr.note(45.5 + i, 1.05, k, 70 + 8 * i); tr.note(45.5 + i, 1.05, k - 12, 60 + 8 * i)
heartbeat(48.5, 50.5, 96)
T("pluck", P["pizz"]).note(51.0, .3, 67, 70); T("pluck", P["pizz"]).note(51.6, .3, 71, 70); T("pluck", P["pizz"]).note(52.2, .3, 74, 70)
T("lownote", P["strings"], vol=.9).note(53.0, 1.6, 35, 100); T("lownote", P["strings"]).note(53.0, 1.6, 47, 90)
T("hornA", P["horn"], vol=.7).note(53.0, 1.6, 59, 80)
# ============ C 55–98.5 Mountain King, accelerating 74→186 bpm, layers added per phrase
ck = Clock(55.0, 74, 186, dur=43.5)
pz = T("pizzC", P["pizz"], vol=.9, pan=-.2); bn = T("bassoon", P["bassoon"], vol=.85, pan=.2)
cl = T("clar", P["clarinet"], vol=.7); strC = T("strC", P["strings"], vol=.8); hn = T("hornC", P["horn"], vol=.75)
br = T("brassC", P["brass"], vol=.8); tp = T("tptC", P["trumpet"], vol=.6); dC = T("drm", 0, drums=True)
plan = [(0, bn, 47, 60, pz, 35, 0, None), (4, bn, 47, 68, pz, 35, 0, cl), (8, cl, 47, 74, pz, 35, 7, None),
        (12, strC, 47, 84, pz, 35, 0, hn), (16, strC, 59, 94, T("cbC", P["strings"], vol=.9), 35, 7, br),
        (20, br, 59, 110, T("cbC", P["strings"]), 35, 0, tp), (24, br, 59, 120, T("cbC", P["strings"]), 35, 7, tp)]
for bar0, mel, base, vel, bass, bb, trn, dbl in plan:
    mk_phrase(ck, bar0, mel, base, vel, bass, bb, min(120, vel), transpose=trn, stop=98.45, oct_dbl=dbl)
b = 48
while ck.t(b) < 98.45:   # timpani + snare drive from bar 12
    dC.note(ck.t(b), .1, KICK, 70 + int(40 * b / ck.B)); T("timp", P["timp"]).note(ck.t(b), .2, 47, 60 + int(50 * b / ck.B))
    if b >= 64: dC.note(ck.t(b + .5), .1, SNARE, 60 + int(40 * b / ck.B))
    b += 1
for t in (65.5, 80.0): hit(t, .7, (50, 57, 62, 66))          # level payoffs (D major colour)
T("drm", 0, drums=True).note(93.5, 1.5, CRASH, 110)
# splash at 98.5 = dead stop (C.section cut below)
# ============ D 101.5–107.5 sad solo piano, 107.5 warm theme + low drum
warm(101.5, 66, 2, T("pmelD", P["piano"], vol=.75), 62, minor=True, pad=False)
warm(107.5, 80, 2, T("hornD", P["horn"], vol=.6), 70, startbar=0, stop=110.5)
for t in (107.5, 108.25, 109.0, 109.75): T("timp", P["timp"]).note(t, .4, 43, 85)
# ============ E 110.5 thunder; 111–120.5 MK full tutti 172 bpm; 120.5–122.5 heartbeat; 122.5–125.5 climb;
#              125.6–127 silence; 127–130.5 rise; 130.5 HIT; 132.5–136.5 warm resolve
ck = Clock(111.0, 172)
for bar0 in (0, 4):
    mk_phrase(ck, bar0, T("brE", P["brass"], vol=.85), 59, 120, T("cbE", P["strings"], vol=.9), 35, 118, transpose=7 * (bar0 // 4), stop=120.45,
              oct_dbl=T("strE", P["strings"], vol=.8))
b = 0
while ck.t(b) < 120.45:
    T("drm", 0, drums=True).note(ck.t(b), .1, KICK, 110); T("drm", 0, drums=True).note(ck.t(b + .5), .1, SNARE, 100)
    T("timp", P["timp"]).note(ck.t(b), .2, 47, 110); b += 1
heartbeat(120.5, 122.5, 84)
cr = T("climb", P["strings_trem"], vol=.9)
for i in range(12): cr.note(122.5 + i * .25, .3, 59 + i, 70 + 4 * i); cr.note(122.5 + i * .25, .3, 47 + i, 70 + 4 * i)
timp_roll(122.5, 125.5, 47, 50, 120)
for i in range(14): cr.note(127.0 + i * .25, .3, 66 + i, 60 + 4 * i)
timp_roll(127.6, 130.45, 47, 40, 125)
hit(130.5, 1.3); [T("brHit", P["brass"], vol=.9).note(130.5, 1.8, k, 120) for k in (47, 54, 59, 62, 66)]
warm(132.5, 76, 2, T("flE", P["flute"], vol=.7), 70, stop=136.5)
# ============ F 136.5–148.5 warm theme full, comic pluck at 143.0 (teleport gag)
warm(136.5, 84, 5, T("flF", P["flute"], vol=.8, rv=.45), 76, stop=148.0)
for i, k in enumerate((79, 74, 79, 86)): T("xyl", P["xylo"], vol=.7).note(143.0 + i * .12, .12, k, 100)
T("drm", 0, drums=True).note(146.0, 2.0, TRI, 70)

stems = [(t, render_track(t, L)) for t in TR.values() if t.notes]
y = master(stems, L, -16.0)
sr = C.SR
def cut(t, fade=.04):   # dead stop
    i = int(t * sr); f = int(fade * sr); j = min(len(y), i + f)
    y[i:j] *= np.linspace(1, 0, j - i)[:, None]
def silence(t0, t1):
    i0, i1 = int(t0 * sr), int(t1 * sr); y[i0:i1] = 0
cut(6.0); silence(6.04, 8.0)
cut(20.5); silence(20.54, 26.55)
cut(98.5); silence(98.54, 101.4)
cut(125.55); silence(125.6, 126.95)
fo = int(1.0 * sr); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = sys.argv[1] if len(sys.argv) > 1 else "/home/user/musiclab/ms36/MS36_music.wav"
write_wav(out, y); print("wrote", out, y.shape, "stems", len(stems))
