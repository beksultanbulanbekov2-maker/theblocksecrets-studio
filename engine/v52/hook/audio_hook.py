"""MS35 hook test soundtrack (10.0 s): musiclab Mix + GeneralUser GS soundfont cues (drone, heartbeat, music-box note, stinger, wind).
usage: audioenv/bin/python audio_hook.py OUT.wav REGISTER.json"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, "/home/user/musiclab")
from mixer import Mix, SR
import composer as C
import pedalboard as pb

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, REG = sys.argv[1], sys.argv[2]
FPS = 24
F = lambda f: f / FPS
SILENCE = (F(157), F(169))           # strap slips: total silence
STING = F(170)
steps = json.load(open(os.path.join(HERE, "steps.json")))


def sf_render(notes, program, bank=0, length=None, drums=False, bends=()):
    """notes: (t, dur, key, vel) -> stereo float32 (soundfont instrument, dry)"""
    tr = C.Track("x", program, bank=bank, drums=drums)
    for n in notes: tr.note(*n)
    tr.bends = list(bends)
    L = length or (max(t + d for t, d, k, v in notes) + 3.0)
    return C.render_track(tr, L)


def fx(y, *plugins):
    return pb.Pedalboard(list(plugins))(y.T.copy(), SR).T.astype(np.float32)


def env(y, pts):
    """piecewise-linear gain envelope: pts = [(t, gain)]"""
    t = np.arange(len(y)) / SR; g = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
    return (y * g[:, None]).astype(np.float32)


def norm(y, peak_db=-6.0):
    p = np.abs(y).max() + 1e-9; return (y * (10 ** (peak_db / 20) / p)).astype(np.float32)


m = Mix(10.0, fps=FPS, seed=35)
reg_extra = []
# ---- 0-6.5 s: night forest bed (very low wind), footsteps on the muddy trail, breath, a twig snaps
m.amb("amb_wind", 0.0, 6.6, gain=-24, fade=0.8)
for f in steps:
    if f < 155: m.sfx("footstep_leaves" if f < 120 else "footstep_mud", frame=f, gain=-9 if f < 120 else -12, pan=-0.05)
m.sfx("block_break_wood_001", t=1.15, gain=-10, pan=0.35, pitch=3.0)          # twig snap off to the side
breath = sf_render([(0.0, 0.55, 64, 46), (1.15, 0.6, 62, 40)], 121, length=2.5)
breath = fx(norm(breath, -12), pb.LowpassFilter(2500), pb.Reverb(room_size=0.3, wet_level=0.12, dry_level=0.9))
m._place("sfx", breath, 0.45, -6); reg_extra.append("breath: GeneralUser GS 'Breath Noise' (prog 121)")
# ---- 2-3.5 s: one sweet music-box note far away in the fog, slightly detuned (twice)
mb = sf_render([(0.0, 1.6, 79, 70), (0.85, 1.8, 74, 58)], 10, length=4.5, bends=[(0.0, 8192 - 420)])
mb = fx(norm(mb, -6), pb.HighpassFilter(300), pb.LowpassFilter(5200), pb.Chorus(rate_hz=0.6, depth=0.18, mix=0.35),
        pb.Reverb(room_size=0.92, damping=0.4, wet_level=0.55, dry_level=0.45))
mb = env(mb, [(0, 1), (4.0, 1), (4.5, 0)])
m._place("music", mb, F(50), -19); reg_extra.append("music box: GeneralUser GS 'Music Box' (prog 10), detuned with pitch bend")
# ---- 3.5-6.5 s: low drone rising, flashlight clicks, heartbeat; everything stops dead at 6.54 s
L = SILENCE[0] - F(84)
drone = sf_render([(0.0, L, 36, 70), (0.0, L, 37, 55), (0.0, L, 43, 50)], 44, length=L)           # tremolo strings cluster
pad = sf_render([(0.0, L, 48, 60), (0.0, L, 49, 50)], 99, length=L)                                 # 'Atmosphere' pad
dr = norm(drone, -6) + 0.6 * norm(pad, -6)
dr = fx(dr, pb.LowpassFilter(1800), pb.Reverb(room_size=0.8, wet_level=0.35, dry_level=0.8))
dr = env(dr, [(0, 0.0), (0.4, 0.15), (L * 0.6, 0.45), (L - 0.02, 1.0), (L, 0.0)])
m._place("music", dr, F(84), -15); reg_extra.append("drone: GeneralUser GS 'Tremolo Strings' (44) + 'Atmosphere' (99)")
for f in (96, 99, 103):
    m.sfx("ui_click_001", frame=f, gain=-8, pan=0.15, vary=False)
hb_notes = []; t = 0.0; gap = 0.78
while t < SILENCE[0] - F(118) - 0.1:
    hb_notes.append((t, 0.5, 60, 118)); t += gap; gap = max(0.42, gap * 0.86)
heart = sf_render(hb_notes, 126, bank=4, length=SILENCE[0] - F(118))
heart = fx(norm(heart, -3), pb.LowpassFilter(900), pb.LowShelfFilter(cutoff_frequency_hz=90, gain_db=5))
heart = env(heart, [(0, 0.6), (len(heart) / SR - 0.02, 1.0), (len(heart) / SR, 0.0)])
m._place("sfx", heart, F(118), -13); reg_extra.append("heartbeat: GeneralUser GS 'Heart Beat' (126, bank 4)")
m.sfx("air_burst_001", frame=124, gain=-16, pitch=-7.0, vary=False)               # breathy rush as the eyes open
# ---- 7.08 s: stinger = orchestra hit + timpani + low brass/strings cluster + a deep CC0 impact
st = sf_render([(0.0, 1.8, 48, 127), (0.0, 1.8, 55, 120), (0.0, 1.8, 60, 120)], 55, length=4.0)
tp = sf_render([(0.0, 2.5, 36, 127), (0.06, 2.5, 31, 120)], 47, length=4.0)
lo = sf_render([(0.0, 2.6, 24, 110), (0.0, 2.6, 25, 100), (0.0, 2.6, 36, 100)], 44, length=4.0)
sting = norm(st, -3) + 0.9 * norm(tp, -3) + 0.55 * norm(lo, -6)
sting = fx(sting, pb.LowShelfFilter(cutoff_frequency_hz=120, gain_db=4), pb.Reverb(room_size=0.85, wet_level=0.35, dry_level=0.85))
sting = env(sting, [(0, 1), (0.7, 0.55), (1.8, 0.16), (2.9, 0.0)])
m._place("sfx", sting, STING, 4); reg_extra.append("stinger: GeneralUser GS 'Orchestra Hit' (55) + 'Timpani' (47) + low strings (44)")
m.sfx("impact_000", t=STING, gain=2, pitch=-9.0, vary=False)
# ---- 8 s: the camera lands in the mud; 8.5 s amber light dies; cold wind to the end
m.sfx("squish_002", frame=193, gain=-7, pitch=-2.0, vary=False)
m.sfx("fire_whoosh_006", frame=203, gain=-17, pitch=-4.0, vary=False)
wind = sf_render([(0.0, 2.2, 60, 90)], 122, bank=3, length=2.6)
wind = env(fx(norm(wind, -6), pb.LowpassFilter(3000), pb.Reverb(room_size=0.7, wet_level=0.3)), [(0, 0), (0.6, 1), (1.9, 0.9), (2.5, 0)])
m._place("amb", wind, 8.6, -16); reg_extra.append("cold wind: GeneralUser GS 'Wind' (122, bank 3)")
m.amb("amb_wind", 8.4, 10.0, gain=-20, fade=0.6)
# hard silence window (the whole mix is muted there, after the stems are placed)
m.duck(sfx_db=-2.0)
rep = None
# render with the silence gate applied to every bus
s0, s1 = int(SILENCE[0] * SR), int(SILENCE[1] * SR)
fade = int(0.012 * SR)
for k in m.bus:
    b = m.bus[k]; b[s0:s1] = 0.0
    b[s0 - fade:s0] *= np.linspace(1, 0, fade)[:, None]
    # nothing may ring into the stinger except the stinger itself (placed later than s1)
rep = m.render(OUT)
print("LOUDNESS", rep)
m.write_register(REG)
reg = json.load(open(REG)); reg["soundfont_cues"] = reg_extra
reg["note"] = ("Soundfont cues are our own arrangements rendered with the GeneralUser GS v2.0.3 SoundFont (S. Christian Collins; "
               "licence: free for commercial music, musiclab/licenses/GeneralUser-GS_LICENSE.txt). SFX = CC0 (musiclab/sfx/index.json).")
json.dump(reg, open(REG, "w"), indent=1, ensure_ascii=False)
print(m.credits())
