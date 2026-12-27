"""composer.py v3 — @TheBlockSecrets original procedural cartoon score.

Every piece is composed by code (chords, melody, bass, drums, ornaments) from a seed,
then rendered through REAL SAMPLED INSTRUMENTS of the GeneralUser GS SoundFont
(licence: free for commercial music, see licenses/GeneralUser-GS_LICENSE.txt) with
tinysoundfont, mixed as stems and mastered with pedalboard (EQ, bus compression,
reverb, limiter).

API
    from composer import compose, stinger, MOODS
    y = compose("happy", seconds=20, seed=1, hits=[5.0, 12.5], tempo=None, key=None)
    # y: float32 (N,2) 44.1 kHz stereo, peak <= -1 dBFS, ~ -16 LUFS (bed level)
    s = stinger("fail")   # short cue: fail | success | surprise | magic | bonk | reveal
    write_wav(path, y)

CLI
    python composer.py demos            -> demos/<mood>.wav (20 s each)
    python composer.py happy 30 out.wav [seed] [hit1,hit2]
"""
import os, sys, math, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = os.path.join(HERE, "soundfonts", "GeneralUser-GS.sf2")
SR = 44100
_SF_BYTES = None

# ---------------------------------------------------------------- music theory
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10],
          "dorian": [0, 2, 3, 5, 7, 9, 10], "lydian": [0, 2, 4, 6, 7, 9, 11],
          "mixolydian": [0, 2, 4, 5, 7, 9, 10], "harmonic": [0, 2, 3, 5, 7, 8, 11]}
# chord = (scale degree 0-based, quality-extension list in scale steps)
def chord_pcs(key_pc, scale, deg, kind="triad"):
    sc = SCALES[scale]
    steps = [0, 2, 4] + ([6] if kind == "7" else []) + ([1] if kind == "add9" else [])
    if kind == "sus4":
        steps = [0, 3, 4]
    return [(key_pc + sc[(deg + s) % 7] + 12 * ((deg + s) // 7)) for s in steps]

ROMAN = {"I": 0, "II": 1, "III": 2, "IV": 3, "V": 4, "VI": 5, "VII": 6}
def parse_prog(prog):
    out = []
    for tok in prog.split():
        kind = "triad"
        for suf in ("7", "add9", "sus4"):
            if tok.endswith(suf):
                kind, tok = suf, tok[: -len(suf)]
        out.append((ROMAN[tok.upper()], kind))
    return out

# ---------------------------------------------------------------- GM programs
P = dict(piano=0, bright=1, epiano=4, celesta=8, glock=9, musicbox=10, vibes=11, marimba=12, xylo=13,
         accordion=21, nylon=24, steel=25, jazzgtr=26, acbass=32, fingerbass=33, pickbass=34,
         strings_trem=44, pizz=45, harp=46, timp=47, strings=48, slowstrings=49, choir=52, oohs=53,
         orchhit=55, trumpet=56, trombone=57, tuba=58, mutetpt=59, horn=60, brass=61,
         oboe=68, bassoon=70, clarinet=71, piccolo=72, flute=73, recorder=74, panflute=75,
         whistle=78, ocarina=79, pad_warm=89, pad_choir=91, pad_halo=94, banjo=105, fiddle=110, kalimba=108)
# drum notes
KICK, SNARE, STICK, CLAP, HHC, HHP, HHO, CRASH, RIDE, TAMB, SHAKER, WBH, WBL, CLAVE, TRI, TOMH, TOML, SPLASH, SNAP = \
    36, 38, 37, 39, 42, 44, 46, 49, 51, 54, 82, 76, 77, 75, 81, 48, 45, 55, 39

# ---------------------------------------------------------------- moods
# lead: melody instrument(s); comp: harmony style; bass: style; drums: pattern name
MOODS = {
 "happy":   dict(tempo=112, key="F", scale="major", prog="I V VI IV I IV V I", lead=["glock", "flute"], comp=("nylon", "strum"),
                 pad="strings", bass=("acbass", "root5"), drums="pop_light", swing=0.0, rhythm="bouncy", octave=5, kit=0),
 "playful": dict(tempo=126, key="C", scale="major", prog="I VI II V I IV V I", lead=["marimba", "clarinet"], comp=("pizz", "offbeat"),
                 pad=None, bass=("tuba", "oompah"), drums="woodblock", swing=0.12, rhythm="skippy", octave=5, kit=0),
 "sneaky":  dict(tempo=98, key="D", scale="minor", prog="I IV I V7 I VI II V7", lead=["clarinet", "bassoon"], comp=("pizz", "stab2"),
                 pad=None, bass=("pizz", "walk"), drums="sneak", swing=0.18, rhythm="tiptoe", octave=4, kit=40),
 "tense":   dict(tempo=92, key="E", scale="harmonic", prog="I I VI VI IV IV V V", lead=None, comp=("strings_trem", "ostinato"),
                 pad="slowstrings", bass=("strings", "pedal"), drums="pulse", swing=0.0, rhythm=None, octave=4, kit=48, brass="brass"),
 "sad":     dict(tempo=70, key="A", scale="minor", prog="I VI III VII I IV V I", lead=["oboe"], comp=("piano", "arp"),
                 pad="slowstrings", bass=("strings", "whole"), drums=None, swing=0.0, rhythm="lyric", octave=5, kit=0),
 "warm":    dict(tempo=84, key="G", scale="major", prog="I III7 IV I VI II7 Vsus4 V7", lead=["flute"], comp=("piano", "arp"),
                 pad="strings", bass=("acbass", "root5"), drums="brush_soft", swing=0.0, rhythm="lyric", octave=5, kit=40, gtr=("nylon", "pick")),
 "epic":    dict(tempo=100, key="D", scale="minor", prog="I VI III VII I VI IV V", lead=["horn", "trumpet"], comp=("strings", "ostinato"),
                 pad="choir", bass=("strings", "octave8"), drums="epic", swing=0.0, rhythm="heroic", octave=4, kit=48, brass="brass"),
 "night":   dict(tempo=66, key="Eb", scale="major", prog="I VI IV V I III IV V", lead=["musicbox"], comp=("harp", "arp"),
                 pad="pad_warm", bass=("acbass", "whole"), drums=None, swing=0.0, rhythm="lullaby", octave=6, kit=0),
 "build":   dict(tempo=118, key="Bb", scale="major", prog="I IV VI V I IV II V", lead=["xylo", "whistle"], comp=("steel", "strum"),
                 pad=None, bass=("fingerbass", "drive"), drums="montage", swing=0.0, rhythm="bouncy", octave=5, kit=0, keys=("piano", "offbeat")),
 "chase":   dict(tempo=150, key="C", scale="minor", prog="I VI VII I I VI IV V", lead=["xylo", "trumpet"], comp=("strings", "spicc"),
                 pad=None, bass=("pizz", "drive"), drums="chase", swing=0.0, rhythm="runny", octave=5, kit=0, brass="brass"),
 "victory": dict(tempo=120, key="C", scale="major", prog="I IV I V I IV V I", lead=["trumpet", "glock"], comp=("strings", "stab2"),
                 pad="strings", bass=("tuba", "root5"), drums="march", swing=0.0, rhythm="fanfare", octave=5, kit=48, brass="brass"),
 "comedic": dict(tempo=108, key="F", scale="mixolydian", prog="I IV I V I IV V I", lead=["bassoon", "tuba"], comp=("pizz", "offbeat"),
                 pad=None, bass=("tuba", "oompah"), drums="woodblock", swing=0.22, rhythm="clumsy", octave=4, kit=0, keys=("accordion", "offbeat")),
 "magic":   dict(tempo=80, key="D", scale="lydian", prog="I II I II IV V I II", lead=["celesta", "flute"], comp=("harp", "arp"),
                 pad="pad_choir", bass=("strings", "whole"), drums="sparkle", swing=0.0, rhythm="lullaby", octave=6, kit=0),
 "mystery": dict(tempo=76, key="F#", scale="dorian", prog="I IV I IV VII IV I V", lead=["vibes"], comp=("piano", "sparse"),
                 pad="pad_halo", bass=("fingerbass", "walkslow"), drums="brush_soft", swing=0.15, rhythm="tiptoe", octave=5, kit=40),
}
MOODS["emotional"] = MOODS["sad"]

RHYTHMS = {  # 2-bar (8 beat) melodic rhythm cells: list of (start_beat, length_beats)
 "bouncy": [[(0, .5), (.5, .5), (1, 1), (2, .5), (2.5, .5), (3, 1), (4, 1), (5, 1), (6, 2)],
            [(0, 1), (1, .5), (1.5, .5), (2, 1), (3, 1), (4, .5), (4.5, .5), (5, .5), (5.5, .5), (6, 1.5)]],
 "skippy": [[(0, .75), (.75, .25), (1, .75), (1.75, .25), (2, 1), (3, 1), (4, .75), (4.75, .25), (5, 1), (6, 2)],
            [(0, .5), (.5, .5), (1, .5), (1.5, .5), (2, 1), (4, .5), (4.5, .5), (5, .5), (5.5, .5), (6, 1)]],
 "tiptoe": [[(0, .5), (1, .5), (2, .5), (2.5, .5), (3, .5), (4, .5), (5, .5), (6, 1.5)],
            [(.5, .5), (1.5, .5), (2, .5), (3, 1), (4.5, .5), (5.5, .5), (6, .5), (7, .5)]],
 "lyric":  [[(0, 1.5), (1.5, .5), (2, 2), (4, 1), (5, 1), (6, 2)],
            [(0, 1), (1, 1), (2, 1.5), (3.5, .5), (4, 3), (7, 1)]],
 "heroic": [[(0, 1.5), (1.5, .5), (2, 1), (3, 1), (4, 3), (7, .5), (7.5, .5)],
            [(0, .75), (.75, .25), (1, 2), (3, 1), (4, 1.5), (5.5, .5), (6, 2)]],
 "lullaby":[[(0, 1), (1, 1), (2, 1), (3, 1), (4, 2), (6, 2)],
            [(0, 1.5), (1.5, .5), (2, 2), (4, 1), (5, 1), (6, 2)]],
 "runny":  [[(i * .5, .5) for i in range(8)] + [(4, 1), (5, 1), (6, 1), (7, 1)],
            [(0, .5), (.5, .5), (1, 1), (2, .5), (2.5, .5), (3, 1)] + [(4 + i * .5, .5) for i in range(8)]],
 "fanfare":[[(0, .33), (.33, .33), (.66, .34), (1, 1), (2, 1), (3, 1), (4, 1.5), (5.5, .5), (6, 2)],
            [(0, 1), (1, .5), (1.5, .5), (2, 2), (4, .33), (4.33, .33), (4.66, .34), (5, 1), (6, 2)]],
 "clumsy": [[(0, .5), (1, .5), (1.5, .5), (2, 1.5), (4, .5), (4.5, .5), (5, .5), (6, 1)],
            [(0, 1), (1.5, .5), (2, .5), (3, .5), (4, .25), (4.25, .25), (4.5, .5), (5, 1), (6.5, 1)]],
}

# ---------------------------------------------------------------- rendering
class Track:
    def __init__(self, name, program, bank=0, drums=False, pan=0.0, vol=1.0, reverb=0.25, chan=0):
        self.name, self.program, self.bank, self.drums = name, program, bank, drums
        self.pan, self.vol, self.reverb = pan, vol, reverb
        self.notes = []   # (t, dur, key, vel)
        self.bends = []   # (t, value 0..16383)
    def note(self, t, dur, key, vel):
        if t < 0: return
        key = int(max(0, min(127, key))); vel = int(max(1, min(127, vel)))
        self.notes.append((float(t), float(max(0.02, dur)), key, vel))

def _sf_bytes():
    global _SF_BYTES
    if _SF_BYTES is None:
        _SF_BYTES = open(SF2, "rb").read()
    return _SF_BYTES

def render_track(tr, length):
    import tinysoundfont as tsf
    syn = tsf.Synth(samplerate=SR, gain=-3)
    sfid = syn.sfload(_sf_bytes())
    syn.program_select(0, sfid, 128 if tr.drums else tr.bank, tr.program, is_drums=tr.drums)
    ev = []
    for t, d, k, v in tr.notes:
        ev.append((t, 1, k, v)); ev.append((t + d, 0, k, 0))
    for t, b in tr.bends:
        ev.append((t, 2, b, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    n_total = int(length * SR)
    out = np.zeros((n_total, 2), np.float32)
    pos = 0
    def gen(n):
        nonlocal pos
        if n <= 0: return
        buf = syn.generate(n)
        a = np.frombuffer(buf, dtype=np.float32).reshape(-1, 2)
        m = min(n, n_total - pos)
        if m > 0: out[pos:pos + m] = a[:m]
        pos += n
    for t, typ, k, v in ev:
        s = int(t * SR)
        if s >= n_total: break
        gen(s - pos)
        if typ == 1: syn.noteon(0, k, v)
        elif typ == 0: syn.noteoff(0, k)
        else: syn.pitchbend(0, k)
    gen(n_total - pos)
    return out

ROLE_DB = {"lead": -17.0, "comp": -23.0, "bass": -21.0, "pad": -27.0, "drums": -22.0, "keys": -28.0,
           "gtr": -27.0, "brass": -25.0, "hits": -20.0, "timp": -21.0, "cym": -24.0}
BRIGHT_DB = {9: -4.0, 13: -3.0, 8: -2.0, 10: -2.5, 78: -3.0, 72: -2.0}   # bright timbres read louder
def auto_level(tr, y):
    """level every stem to its mix role so quiet samples (glock) and hot samples (whistle) balance"""
    role = "lead" if tr.name.startswith("lead") else tr.name
    if role not in ROLE_DB: return y
    mono = y.mean(1); blk = 2048
    n = len(mono) // blk
    if n == 0: return y
    r = np.sqrt((mono[:n * blk].reshape(n, blk) ** 2).mean(1) + 1e-12)
    act = r[r > 10 ** (-60 / 20)]
    if len(act) == 0: return y
    cur = 20 * np.log10(np.sqrt((act ** 2).mean()))
    tgt = ROLE_DB[role] + (-3.0 if tr.name == "lead1" else 0.0)
    if not tr.drums and tr.program in BRIGHT_DB: tgt += BRIGHT_DB[tr.program]
    return y * 10 ** ((tgt - cur) / 20)

def pan_gain(p):
    a = (p + 1) * math.pi / 4
    return math.cos(a) * 1.41, math.sin(a) * 1.41

def master(stems, length, bed_lufs=-16.0):
    import pedalboard as pb
    dry = np.zeros((int(length * SR), 2), np.float32)
    send = np.zeros_like(dry)
    for tr, y in stems:
        y = auto_level(tr, y)
        mono = y.mean(1)
        l, r = pan_gain(tr.pan)
        # keep the instrument's own stereo image a bit, then pan
        role = "lead" if tr.name.startswith("lead") else tr.name
        g = 1.0 if role in ROLE_DB else tr.vol
        st = np.stack([0.5 * y[:, 0] + 0.5 * mono * l, 0.5 * y[:, 1] + 0.5 * mono * r], 1) * g
        dry += st
        send += st * tr.reverb
    rev = pb.Pedalboard([pb.HighpassFilter(250), pb.Reverb(room_size=0.62, damping=0.45, wet_level=1.0, dry_level=0.0, width=1.0),
                         pb.LowpassFilter(9000)])
    wet = rev(send.T.copy(), SR).T
    mix = dry + 0.55 * wet
    chain = pb.Pedalboard([pb.HighpassFilter(32), pb.LowShelfFilter(cutoff_frequency_hz=120, gain_db=1.0),
                           pb.PeakFilter(cutoff_frequency_hz=350, gain_db=-1.5, q=0.8),
                           pb.HighShelfFilter(cutoff_frequency_hz=9000, gain_db=1.5),
                           pb.Compressor(threshold_db=-20, ratio=2.0, attack_ms=25, release_ms=180),
                           pb.Limiter(threshold_db=-2.0, release_ms=120)])
    y = chain(mix.T.copy(), SR).T
    y = loud_norm(y, bed_lufs)
    pk = np.abs(y).max() + 1e-9
    if pk > 0.89: y *= 0.89 / pk
    return y.astype(np.float32)

def loud_norm(y, target):
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    try:
        L = meter.integrated_loudness(y)
    except Exception:
        return y
    if not np.isfinite(L): return y
    return y * 10 ** ((target - L) / 20)

# ---------------------------------------------------------------- composition
class Song:
    def __init__(self, mood, seconds, seed=0, hits=(), tempo=None, key=None):
        if mood not in MOODS: raise KeyError(f"unknown mood {mood}; have {sorted(MOODS)}")
        self.m = dict(MOODS[mood]); self.mood = mood
        self.rng = random.Random(f"{mood}-{seed}")
        self.tempo = tempo or self.m["tempo"]
        self.key_pc = NOTE[key or self.m["key"]]
        self.scale = self.m["scale"]
        self.beat = 60.0 / self.tempo
        self.bar = 4 * self.beat
        self.seconds = seconds
        self.hits = sorted(hits)
        self.prog = parse_prog(self.m["prog"])
        # tail: final chord rings ~ 2.5 s, music is composed to end at `seconds`
        self.nbars = max(2, int((seconds - 1.6) / self.bar) + 1)
        self.end_t = self.nbars * self.bar
        self.tracks = []

    def T(self, *a, **k):
        tr = Track(*a, **k); self.tracks.append(tr); return tr

    def hum(self, t, amt=0.008):
        return t + self.rng.uniform(-amt, amt)

    def swing_t(self, beat):
        sw = self.m["swing"]
        fr = beat % 1.0
        if sw and abs(fr - 0.5) < 1e-6:
            beat += sw * 0.5
        return beat * self.beat

    def chord_at(self, bar):
        deg, kind = self.prog[bar % len(self.prog)]
        if bar == self.nbars - 1:
            deg, kind = 0, "triad"       # always resolve home on the final bar
        return deg, kind

    def section(self, bar):
        """intensity 0..1 per bar: intro low, middle full, last bar cadence"""
        n = self.nbars
        if n <= 3: return 0.8
        if bar < 1: return 0.45
        if bar < 2: return 0.65
        if bar >= n - 1: return 0.7
        # B-section lift every 4 bars
        return 1.0 if (bar // 4) % 2 == 1 else 0.85

    def voiced(self, pcs, center):
        out = []
        for pc in pcs:
            k = pc % 12
            cands = [k + 12 * o for o in range(2, 9)]
            out.append(min(cands, key=lambda c: abs(c - center)))
        return sorted(set(out))

    # ---------------- parts
    def compose(self):
        m = self.m
        self.part_bass(); self.part_comp(); self.part_pad(); self.part_melody(); self.part_drums()
        if m.get("keys"): self.part_keys()
        if m.get("gtr"): self.part_gtr()
        if m.get("brass"): self.part_brass()
        self.part_hits()
        return self

    def part_bass(self):
        prog, style = self.m["bass"]
        vol = {"tuba": 0.9, "strings": 0.75, "pizz": 1.0}.get(prog, 1.0)
        tr = self.T("bass", P[prog], pan=0.0, vol=vol, reverb=0.08)
        sc = SCALES[self.scale]
        for bar in range(self.nbars):
            deg, kind = self.chord_at(bar)
            pcs = chord_pcs(self.key_pc, self.scale, deg, kind)
            root = 36 + (pcs[0] % 12); fifth = root + 7
            if root > 45: root -= 12; fifth -= 12
            t0 = bar * self.bar; I = self.section(bar)
            vel = int(78 + 18 * I)
            last = bar == self.nbars - 1
            if last:
                tr.note(t0, self.bar * 1.6, root, vel); continue
            if style == "root5":
                for b, k in ((0, root), (2, fifth), (3, root if self.rng.random() < .5 else fifth + 2)):
                    tr.note(self.hum(t0 + b * self.beat), self.beat * (1.7 if b == 0 else .9), k, vel)
            elif style == "oompah":
                for b in range(4):
                    k = root if b % 2 == 0 else fifth - 12 + 12 * (fifth - 12 < 33)
                    tr.note(self.hum(t0 + b * self.beat), self.beat * .55, k if b % 2 == 0 else (fifth if fifth < 50 else fifth - 12), vel - (b % 2) * 10)
            elif style in ("walk", "walkslow"):
                nxt = chord_pcs(self.key_pc, self.scale, self.chord_at(bar + 1)[0])[0] % 12
                tgt = 36 + nxt; tgt = tgt - 12 if tgt > 45 else tgt
                line = [root, root + 3 + (self.scale in ("major", "lydian", "mixolydian")), fifth, tgt + (1 if tgt < fifth else -1)]
                steps = range(4) if style == "walk" else (0, 2)
                for b in steps:
                    d = self.beat * (.6 if style == "walk" else 1.6)
                    tr.note(self.hum(t0 + self.swing_t(b)), d, line[b], vel - 6 * (b % 2))
            elif style == "drive":
                for e in range(8):
                    k = root if e not in (3, 7) else (fifth if e == 3 else root + 12)
                    tr.note(self.hum(t0 + e * self.beat / 2, .004), self.beat * .42, k, vel - (e % 2) * 12)
            elif style == "pedal":
                for e in range(8):
                    tr.note(t0 + e * self.beat / 2, self.beat * .45, self.voiced([self.key_pc], 40)[0], vel - (e % 2) * 15)
            elif style == "octave8":
                for e in range(8):
                    tr.note(t0 + e * self.beat / 2, self.beat * .45, root + (12 if e % 2 else 0), vel - (e % 2) * 10)
            else:  # whole
                tr.note(t0, self.bar * .98, root, vel - 10)
                if style == "whole" and prog != "strings": pass

    def part_comp(self):
        prog, style = self.m["comp"]
        vol = {"pizz": 0.85, "strings": 0.6, "strings_trem": 0.55, "harp": 0.8, "piano": 0.75, "nylon": 0.85, "steel": 0.7}.get(prog, .8)
        tr = self.T("comp", P[prog], pan=-0.3, vol=vol, reverb=0.3)
        center = 60 if prog not in ("harp",) else 62
        for bar in range(self.nbars):
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), center)
            t0 = bar * self.bar; I = self.section(bar)
            vel = int(58 + 30 * I)
            last = bar == self.nbars - 1
            if last:
                for k in v: tr.note(t0 + 0.01 * v.index(k), self.bar * 1.5, k, vel)
                continue
            if style == "strum":
                pat = [(0, 1, 1), (1, .5, 0), (1.5, .5, -1), (2.5, .5, -1), (3, 1, 1)]
                for b, d, direc in pat:
                    ks = v if direc > 0 else v[::-1]
                    for i, k in enumerate(ks + ([ks[0] + 12] if direc > 0 else [])):
                        tr.note(self.hum(t0 + self.swing_t(b)) + i * .012, d * self.beat * .95, k, vel - (0 if b % 1 == 0 else 12))
            elif style == "offbeat":
                for b in (0.5, 1.5, 2.5, 3.5):
                    for k in v: tr.note(self.hum(t0 + self.swing_t(b)), self.beat * .3, k, vel - 8)
            elif style == "stab2":
                for b in (0, 1.5) if bar % 2 == 0 else (0, 2.5):
                    for k in v: tr.note(self.hum(t0 + self.swing_t(b)), self.beat * .35, k, vel)
            elif style == "arp":
                arp = v + [v[0] + 12, v[1] + 12] + v[1:][::-1]
                for e in range(8):
                    tr.note(self.hum(t0 + e * self.beat / 2), self.beat * 1.6, arp[e % len(arp)], vel - (e % 2) * 8)
            elif style == "ostinato":
                cells = [v[0], v[1], v[2], v[1]]
                for e in range(8):
                    tr.note(t0 + e * self.beat / 2, self.beat * .45, cells[e % 4] + (12 if e == 4 else 0), vel - (e % 2) * 10)
            elif style == "spicc":
                cells = [v[0], v[0], v[1], v[0], v[2], v[0], v[1], v[0]]
                for e in range(16):
                    tr.note(t0 + e * self.beat / 4, self.beat * .2, cells[e % 8], vel - (e % 4 != 0) * 15)
            elif style == "pick":
                for e, idx in enumerate([0, 2, 1, 2, 0, 2, 1, 2]):
                    tr.note(self.hum(t0 + e * self.beat / 2), self.beat * .9, v[idx % len(v)] - 12 * (idx == 0), vel - 10)
            elif style == "sparse":
                tr.note(self.hum(t0), self.beat * 3, v[0] - 12, vel - 10)
                for i, k in enumerate(v): tr.note(t0 + self.beat * 1.5 + i * .03, self.beat * 2, k + 12, vel - 18)

    def part_keys(self):
        prog, style = self.m["keys"]
        tr = self.T("keys", P[prog], pan=0.35, vol=0.5, reverb=0.25)
        for bar in range(1, self.nbars - 1):
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), 67)
            t0 = bar * self.bar
            for b in (0.5, 1.5, 2.5, 3.5):
                for k in v: tr.note(self.hum(t0 + self.swing_t(b)), self.beat * .25, k, 62)

    def part_gtr(self):
        prog, style = self.m["gtr"]
        tr = self.T("gtr", P[prog], pan=0.4, vol=0.55, reverb=0.25)
        for bar in range(2, self.nbars - 1):
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), 55)
            t0 = bar * self.bar
            for e, idx in enumerate([0, 1, 2, 1, 0, 2, 1, 2]):
                tr.note(self.hum(t0 + e * self.beat / 2), self.beat * .8, v[idx % len(v)], 56)

    def part_pad(self):
        pad = self.m["pad"]
        if not pad: return
        tr = self.T("pad", P[pad], pan=0.15, vol=0.42 if pad not in ("choir",) else 0.5, reverb=0.45)
        for bar in range(self.nbars):
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), 64)
            vel = int(50 + 25 * self.section(bar))
            d = self.bar * (1.7 if bar == self.nbars - 1 else 1.0)
            for k in v: tr.note(bar * self.bar, d, k, vel)

    def part_brass(self):
        tr = self.T("brass", P[self.m["brass"]], pan=0.25, vol=0.55, reverb=0.35)
        for bar in range(self.nbars):
            if self.section(bar) < 0.95 and bar != self.nbars - 1: continue
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), 58)
            t0 = bar * self.bar
            for b, d in ((0, 1.5), (2.5, .5), (3, 1)) if bar != self.nbars - 1 else ((0, 6),):
                for k in v: tr.note(t0 + b * self.beat, d * self.beat * .9, k, 84)

    def melody_phrase(self, start_bar, cell, center, prev=None, answer=False):
        """returns list of (beat_offset_from_phrase, dur_beats, midi)"""
        sc = SCALES[self.scale]
        scale_notes = [self.key_pc + s + 12 * o for o in range(2, 9) for s in sc]
        out = []
        cur = prev or min(scale_notes, key=lambda n: abs(n - center))
        for i, (b, d) in enumerate(cell):
            bar = start_bar + int(b // 4)
            deg, kind = self.chord_at(bar)
            ct = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), cur)
            strong = (b % 2 == 0) or d >= 1.5
            last = i == len(cell) - 1
            if last:
                tgt_pcs = [chord_pcs(self.key_pc, self.scale, deg)[0 if answer else 1]]
                cands = [n for n in scale_notes if n % 12 == tgt_pcs[0] % 12]
                cur = min(cands, key=lambda n: abs(n - cur) + 0.3 * abs(n - center))
            elif strong:
                cands = [n for n in scale_notes if n % 12 in {p % 12 for p in ct}]
                cands = [n for n in cands if abs(n - cur) <= 7] or cands
                cur = self.rng.choice(sorted(cands, key=lambda n: abs(n - cur) + .25 * abs(n - center))[:3])
            else:
                idx = min(range(len(scale_notes)), key=lambda j: abs(scale_notes[j] - cur))
                drift = -1 if cur > center + 5 else (1 if cur < center - 5 else self.rng.choice([-1, 1]))
                step = drift * self.rng.choice([1, 1, 1, 2])
                cur = scale_notes[max(0, min(len(scale_notes) - 1, idx + step))]
            out.append((b, d, cur))
        return out

    def part_melody(self):
        leads = self.m["lead"]
        if not leads or not self.m["rhythm"]: return
        cells = RHYTHMS[self.m["rhythm"]]
        center = 12 * (self.m["octave"] + 1) + self.key_pc
        if center > 84: center -= 12
        trs = [self.T(f"lead{i}", P[n], pan=(0.2 if i == 0 else -0.15), vol=(0.95 if i == 0 else 0.75), reverb=0.32)
               for i, n in enumerate(leads)]
        # double the lead an octave up for glock/xylo/celesta on B sections
        motifA = self.melody_phrase(0, cells[0], center)
        motifB = self.melody_phrase(0, cells[1], center + 2)
        # A A' B A'' form, repeated
        first = 1 if self.nbars > 4 else 0
        bar = first
        k = 0
        while bar < self.nbars - 1:
            form = k % 4
            if form == 0: ph = motifA
            elif form == 1:
                ph = motifA[:-2] + self.melody_phrase(bar, [(b, d) for b, d, _ in motifA[-2:]], center, motifA[-3][2], answer=True)
            elif form == 2: ph = self.melody_phrase(bar, cells[1], center + 3, motifA[-1][2])
            else:
                ph = motifA[:-1] + self.melody_phrase(bar, [(motifA[-1][0], motifA[-1][1])], center, motifA[-2][2], answer=True)
            # transpose motif to fit the current chord (keeps motif identity, avoids clashes)
            ph = self.fit_to_chords(ph, bar)
            lead = trs[(k // 2) % len(trs)] if len(trs) > 1 else trs[0]
            I = self.section(bar)
            for b, d, n in ph:
                if bar + b / 4 >= self.nbars - 1: break
                t = self.hum(bar * self.bar + self.swing_t(b), 0.006)
                vel = int(80 + 22 * I + (8 if b % 4 == 0 else 0) + self.rng.uniform(-6, 6))
                lead.note(t, d * self.beat * .92, n, vel)
                if form == 2 and self.m["lead"][0] in ("glock", "xylo", "celesta", "marimba") and lead is trs[0] and len(trs) > 1:
                    trs[1].note(t, d * self.beat * .9, n - 12, vel - 20)
            bar += 2; k += 1
        # final note on tonic
        tonic = min([center - 12, center, center + 12], key=lambda n: abs(n - center)) - (center - self.key_pc) % 12 + 0
        tonic = self.voiced([self.key_pc], center)[0]
        trs[0].note((self.nbars - 1) * self.bar, self.bar * 1.2, tonic, 92)

    def fit_to_chords(self, ph, bar):
        sc = SCALES[self.scale]
        scale_pcs = {(self.key_pc + s) % 12 for s in sc}
        out = []
        for b, d, n in ph:
            deg, kind = self.chord_at(bar + int(b // 4))
            cpcs = {p % 12 for p in chord_pcs(self.key_pc, self.scale, deg, kind)}
            strong = (b % 2 == 0) or d >= 1.5
            if strong and n % 12 not in cpcs:
                for delta in (1, -1, 2, -2):
                    if (n + delta) % 12 in cpcs and (n + delta) % 12 in scale_pcs | cpcs:
                        n += delta; break
            out.append((b, d, n))
        return out

    def part_drums(self):
        style = self.m["drums"]
        if not style: return
        tr = self.T("drums", self.m.get("kit", 0), drums=True, pan=0.0, vol=0.8, reverb=0.12)
        B = self.beat
        for bar in range(self.nbars):
            t0 = bar * self.bar; I = self.section(bar)
            last = bar == self.nbars - 1
            fill = (bar % 4 == 3) and not last
            def h(b, k, v, d=.1):
                tr.note(self.hum(t0 + self.swing_t(b), .005), d, k, int(v * (0.75 + 0.25 * I)))
            if last:
                h(0, KICK, 100); h(0, CRASH, 95, 2.0); continue
            if bar == 0 and self.nbars > 4:
                # light intro
                if style in ("pop_light", "montage", "chase", "march", "epic"):
                    for b in range(4): h(b, HHC if style != "epic" else TOML, 55)
                    continue
            if style == "pop_light":
                for b in (0, 2): h(b, KICK, 92)
                for b in (1, 3): h(b, CLAP if I > .9 else STICK, 78)
                for e in range(8): h(e / 2, SHAKER, 30 + 10 * (e % 2 == 0))
                if I > .9 and bar % 2 == 0: h(3.5, TAMB, 60)
            elif style == "woodblock":
                for b in (0, 2): h(b, KICK, 80)
                for b in (0.5, 1.5, 2.5, 3.5): h(b, WBH if (b * 2) % 4 == 1 else WBL, 72)
                if bar % 2 == 1: h(3.75, CLAVE, 70)
            elif style == "sneak":
                for b in (1, 3): h(b, SNAP, 70)
                h(0, KICK, 60)
                for b in (0, 1, 2, 3): h(b + .5, HHP, 40)
            elif style == "pulse":
                for e in range(8): h(e / 2, KICK if e % 4 == 0 else HHC, 75 if e % 4 == 0 else 38)
                if bar % 2 == 1: h(3.5, TOML, 70); h(3.75, TOML, 80)
            elif style == "brush_soft":
                for b in (1, 3): h(b, SNARE, 45)
                h(0, KICK, 55)
                for e in range(8): h(e / 2, RIDE if I > .9 else HHP, 36)
            elif style == "epic":
                for b in (0, 1.5, 2, 3.5) if I > .9 else (0, 2): h(b, KICK, 100)
                h(1, SNARE, 85); h(3, SNARE, 90)
                if I > .9:
                    for b in (0, 1, 2, 3): h(b, TOML, 70)
                if bar % 4 == 0: h(0, CRASH, 80, 1.5)
            elif style == "montage":
                for b in (0, 1, 2, 3): h(b, KICK, 88)
                for b in (1, 3): h(b, CLAP, 82)
                for e in range(8): h(e / 2 + .5 * 0, HHC if e % 2 else HHC, 55 if e % 2 else 40)
                for b in (0.5, 1.5, 2.5, 3.5): h(b, HHO if I > .9 and b == 3.5 else HHC, 58)
            elif style == "chase":
                for b in (0, .75, 2, 2.5): h(b, KICK, 95)
                for b in (1, 3): h(b, SNARE, 95)
                for e in range(16): h(e / 4, HHC, 40 + 25 * (e % 2 == 0))
                if bar % 2 == 0: h(0, CRASH, 75, 1.0)
            elif style == "march":
                h(0, KICK, 95); h(2, KICK, 85)
                for b in (1, 3): h(b, SNARE, 85)
                for b in (3.5, 3.75): h(b, SNARE, 60)
                h(0, CRASH if bar % 4 == 0 else RIDE, 70, 1.0)
            elif style == "sparkle":
                h(0, TRI, 45, 1.0)
                if bar % 2 == 1: h(2, TRI, 40, 1.0)
            if fill and style not in ("sneak", "brush_soft", "sparkle"):
                for i, b in enumerate((3, 3.25, 3.5, 3.75)):
                    h(b, [TOMH, TOMH, TOML, TOML][i] if style not in ("woodblock",) else WBH, 70 + 6 * i)

    def part_hits(self):
        if not self.hits: return
        hit = self.T("hits", P["orchhit"], pan=0.0, vol=0.55, reverb=0.4)
        timp = self.T("timp", P["timp"], pan=-0.2, vol=0.9, reverb=0.35)
        cym = self.T("cym", 0, drums=True, pan=0.25, vol=0.7, reverb=0.3)
        for t in self.hits:
            if t >= self.seconds: continue
            bar = int(t // self.bar)
            deg, kind = self.chord_at(bar)
            v = self.voiced(chord_pcs(self.key_pc, self.scale, deg, kind), 64)
            for k in v: hit.note(t, 0.4, k, 105)
            timp.note(t, 1.2, 36 + (v[0] % 12) + (0 if v[0] % 12 < 8 else -12), 115)
            cym.note(t, 1.5, CRASH, 100)
            # pickup before the hit (snare drag) so the accent feels intentional
            for i, dt in enumerate((0.18, 0.12, 0.06)):
                cym.note(t - dt, 0.05, SNARE, 50 + 15 * i)

    def render(self, bed_lufs=-16.0):
        length = max(self.seconds, self.end_t) + 0.05
        stems = [(tr, render_track(tr, length)) for tr in self.tracks if tr.notes]
        y = master(stems, length, bed_lufs)
        n = int(self.seconds * SR)
        y = y[:n] if len(y) >= n else np.pad(y, ((0, n - len(y)), (0, 0)))
        # gentle fade-out on the last 0.6 s only if the cadence would be cut
        f = int(0.6 * SR)
        if self.end_t + 1.0 > self.seconds:
            y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
        fi = int(0.01 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
        return y

def compose(mood, seconds=20.0, seed=0, hits=(), tempo=None, key=None, bed_lufs=-16.0):
    return Song(mood, seconds, seed, hits, tempo, key).compose().render(bed_lufs)

# ---------------------------------------------------------------- stingers
def stinger(kind="success", seed=0):
    """short orchestral cartoon cues rendered from the soundfont"""
    s = Song("happy", 3.0, seed)
    s.tracks = []
    def T(n, prog, drums=False, pan=0, vol=1, rv=.3): return s.T(n, prog if not drums else 0, drums=drums, pan=pan, vol=vol, reverb=rv)
    if kind == "fail":   # sad trombone "wah wah wah waaah"
        tb = T("tb", P["trombone"], vol=1.1)
        for i, k in enumerate((58, 57, 56)):
            tb.note(i * .42, .38, k, 100)
        tb.note(1.26, 1.4, 55, 100)
        for j in range(24):   # wobble at the end
            tb.bends.append((1.5 + j * .05, 8192 + int(900 * math.sin(j * 1.4))))
        tb.bends.append((2.8, 8192))
        dur = 3.0
    elif kind == "success":
        a = T("tp", P["trumpet"]); g = T("gl", P["glock"], pan=.3, vol=.8); d = T("d", 0, True)
        for i, k in enumerate((60, 64, 67)):
            a.note(i * .11, .1, k, 95); g.note(i * .11, .3, k + 12, 90)
        for k in (60, 64, 67, 72): a.note(.33, 1.0, k, 105)
        g.note(.33, 1.2, 84, 95); d.note(.33, 1.5, CRASH, 90); d.note(.33, .2, KICK, 100)
        dur = 2.0
    elif kind == "surprise":
        h = T("h", P["orchhit"]); tm = T("t", P["timp"]); st = T("s", P["strings_trem"], vol=.7)
        for k in (60, 63, 66): h.note(0, .5, k, 115)
        tm.note(0, 1.2, 41, 120)
        for k in (72, 75, 78): st.note(0.05, 1.4, k, 80)
        dur = 2.0
    elif kind == "magic":
        c = T("c", P["celesta"]); hp = T("h", P["harp"], pan=-.3); d = T("d", 0, True)
        sc = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]
        for i, k in enumerate(sc): hp.note(i * .045, 1.5, k, 80 + i)
        for k in (74, 78, 81): c.note(.5, 1.5, k, 90)
        d.note(.5, 1.5, TRI, 70)
        dur = 2.5
    elif kind == "bonk":
        x = T("x", P["xylo"]); d = T("d", 0, True); tb = T("tb", P["tuba"])
        x.note(0, .3, 84, 110); x.note(.09, .3, 79, 100); d.note(0, .2, WBL, 110); tb.note(.05, .4, 41, 100)
        dur = 1.0
    elif kind == "reveal":
        b = T("b", P["brass"]); tm = T("t", P["timp"]); d = T("d", 0, True); st = T("s", P["strings"])
        for j in range(10): tm.note(j * .08, .1, 43, 70 + 4 * j)
        for k in (55, 60, 64, 67): b.note(.8, 1.4, k, 110); st.note(.8, 1.6, k + 12, 90)
        d.note(.8, 2, CRASH, 100)
        dur = 3.0
    else:
        raise KeyError(kind)
    s.seconds = dur; s.end_t = 0
    stems = [(tr, render_track(tr, dur)) for tr in s.tracks if tr.notes]
    y = master(stems, dur, -16.0)
    return y

def write_wav(path, y):
    import soundfile as sf
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sf.write(path, y, SR, subtype="PCM_24")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "demos":
        moods = [m for m in MOODS if m != "emotional"]
        if len(a) > 1: moods = a[1].split(",")
        for m in moods:
            hits = [7.0, 14.5] if m in ("comedic", "playful", "chase", "epic", "victory") else []
            write_wav(os.path.join(HERE, "demos", f"{m}.wav"), compose(m, 20.0, seed=1, hits=hits))
            print("demo", m, flush=True)
        for k in ("fail", "success", "surprise", "magic", "bonk", "reveal"):
            write_wav(os.path.join(HERE, "demos", f"stinger_{k}.wav"), stinger(k))
    else:
        mood, secs, out = a[0], float(a[1]), a[2]
        seed = int(a[3]) if len(a) > 3 else 0
        hits = [float(x) for x in a[4].split(",")] if len(a) > 4 else []
        write_wav(out, compose(mood, secs, seed, hits))
