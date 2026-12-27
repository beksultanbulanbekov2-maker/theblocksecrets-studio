"""mixer.py — @TheBlockSecrets scene mixer (music + footsteps + action SFX + ambience + voices).

    from mixer import Mix
    m = Mix(duration=10.0, fps=24)
    m.music("happy", 0, 10, hits=[4.2], gain=0)          # original score from composer.py
    m.steps([10, 22, 34, 46], "grass", gain=-4, pan=-0.2)  # footsteps on given video frames
    m.sfx("bonk", frame=100, gain=0, pan=0.1)              # category name or exact sfx id
    m.sfx("whoosh", t=3.5)                                 # time in seconds instead of frame
    m.amb("birds", 0, 10, gain=-6)                         # looped ambience bed with fades
    m.vox("lines/pip_hmm.wav", t=2.0)                      # voice/reaction clip (music ducks under it)
    m.duck(sfx_db=-4, vox_db=-9)                           # optional: change auto ducking depth
    m.render("out.wav")                                    # -> -14 LUFS integrated, TP <= -1.5 dBTP after AAC
    print(m.credits()); m.write_register("asset_register.json")

Categories: see sfx/index.json  (python mixer.py --list)
"""
import os, sys, json, math, random, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
INDEX = os.path.join(HERE, "sfx", "index.json")
_CACHE = {}
ALIASES = {"bonk": "punch", "hit": "impact", "whip": "whoosh", "swish": "whoosh", "footstep_dirt": "footstep_grass",
           "footstep_sand": "footstep_grass", "footstep_planks": "footstep_wood", "footstep_cobble": "footstep_stone",
           "block_break_dirt": "dig", "block_place_dirt": "body_fall", "fishing_line": "fishing_reel", "reel": "fishing_reel",
           "chest": "chest_open", "eating": "eat", "crunch": "eat", "sparkle": "magic", "success": "jingle_win",
           "fail": "stinger_fail", "trombone": "stinger_fail", "laugh": "laugh_group", "creak": "wood_creak",
           "birds": "amb_birds", "wind": "amb_wind", "stream": "amb_stream", "river": "amb_stream", "fire": "amb_fire",
           "campfire": "amb_fire", "night": "amb_night", "crickets": "amb_night", "rain": "amb_rain", "waves": "amb_water",
           "slide_whistle": "slide_pop", "spring": "boing"}

def _load_index():
    with open(INDEX) as f:
        return json.load(f)

def _read(path):
    if path in _CACHE: return _CACHE[path]
    import soundfile as sf
    y, sr = sf.read(path, always_2d=True, dtype="float32")
    if sr != SR:
        from scipy.signal import resample_poly
        g = math.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g, axis=0).astype(np.float32)
    if y.shape[1] == 1: y = np.repeat(y, 2, 1)
    y = y[:, :2]
    _CACHE[path] = y
    return y

def _pan(y, p):
    a = (p + 1) * math.pi / 4
    l, r = math.cos(a) * 1.4142, math.sin(a) * 1.4142
    mono = y.mean(1)
    return np.stack([0.4 * y[:, 0] + 0.6 * mono * l, 0.4 * y[:, 1] + 0.6 * mono * r], 1)

def _pitch(y, semis):
    if abs(semis) < 1e-3: return y
    from scipy.signal import resample
    n = int(len(y) / (2 ** (semis / 12)))
    return resample(y, max(16, n), axis=0).astype(np.float32)

def db(x): return 10 ** (x / 20)

def true_peak_db(y):
    from scipy.signal import resample_poly
    return 20 * np.log10(np.abs(resample_poly(y, 4, 1, axis=0)).max() + 1e-12)

def tp_limit(y, ceiling_db=-2.0, look_ms=1.5, release_ms=60):
    """look-ahead true-peak limiter (4x oversampled detection)"""
    from scipy.signal import resample_poly
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = db(ceiling_db)
    for _ in range(3):
        up = np.abs(resample_poly(y, 4, 1, axis=0)).max(1)
        pk = up[: len(up) // 4 * 4].reshape(-1, 4).max(1)
        if len(pk) < len(y): pk = np.pad(pk, (0, len(y) - len(pk)), mode="edge")
        g = np.minimum(1.0, c / (pk + 1e-12))
        if g.min() >= 0.9999: break
        L = max(1, int(look_ms * 1e-3 * SR))
        g = minimum_filter1d(g, 2 * L + 1)
        # release smoothing at block rate (never above the required gain)
        B = 32; nb = (len(g) + B - 1) // B
        gb = np.pad(g, (0, nb * B - len(g)), constant_values=1.0).reshape(nb, B).min(1)
        a = math.exp(-B / (release_ms * 1e-3 * SR))
        ob = np.empty_like(gb); prev = 1.0
        for i in range(nb):
            v = gb[i]
            prev = v if v < prev else (a * prev + (1 - a) * v)
            ob[i] = prev
        out = uniform_filter1d(np.repeat(ob, B)[: len(g)], 2 * L + 1)
        y = y * out[:, None]
    return y

class Mix:
    def __init__(self, duration, fps=24, seed=0):
        self.dur = float(duration); self.fps = fps
        self.n = int(round(self.dur * SR))
        self.bus = {k: np.zeros((self.n, 2), np.float32) for k in ("music", "sfx", "steps", "amb", "vox")}
        self.rng = random.Random(seed)
        self.idx = _load_index()
        self.used = {}           # sfx id -> entry
        self.music_used = []
        self.rr = {}             # round robin per category
        self.duck_cfg = dict(sfx_db=-3.5, vox_db=-9.0, attack=0.03, release=0.35)

    # ------------------------------------------------ helpers
    def _t(self, frame=None, t=None):
        return float(t) if t is not None else float(frame) / self.fps

    def _place(self, bus, y, t, gain_db=0.0):
        s = int(round(t * SR))
        if s >= self.n: return
        if s < 0: y = y[-s:]; s = 0
        m = min(len(y), self.n - s)
        self.bus[bus][s:s + m] += y[:m] * db(gain_db)

    def _pick(self, name):
        """name = exact id or category (random round-robin variant, never the same twice in a row)"""
        ent = self.idx["sounds"]
        if name in ent: return name
        name = ALIASES.get(name, name)
        cands = [k for k, v in ent.items() if v["category"] == name]
        if not cands:
            cands = [k for k, v in ent.items() if name in v.get("tags", [])]
        if not cands:
            raise KeyError(f"no sfx '{name}'. categories: {sorted({v['category'] for v in ent.values()})}")
        last = self.rr.get(name)
        pool = [c for c in cands if c != last] or cands
        k = self.rng.choice(pool); self.rr[name] = k
        return k

    def _sound(self, sid):
        e = self.idx["sounds"][sid]
        self.used[sid] = e
        return _read(os.path.join(HERE, "sfx", e["file"])), e

    # ------------------------------------------------ public API
    def music(self, mood, start, end, hits=(), gain=0.0, seed=0, fade_in=0.4, fade_out=1.0, **kw):
        from composer import compose
        L = float(end) - float(start)
        y = compose(mood, L, seed=seed, hits=[h - start for h in hits if start <= h < end], **kw)
        fi, fo = int(fade_in * SR), int(fade_out * SR)
        if fi: y[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo and end < self.dur - 0.05: y[-fo:] *= np.linspace(1, 0, fo)[:, None]
        self._place("music", y, start, gain)
        self.music_used.append(dict(mood=mood, start=start, end=end, seed=seed))
        return self

    def music_file(self, path, start, gain=0.0, credit=None):
        self._place("music", _read(path), start, gain)
        self.music_used.append(dict(file=path, start=start, credit=credit))
        return self

    def sfx(self, name, frame=None, t=None, gain=0.0, pan=0.0, vary=True, pitch=0.0):
        sid = self._pick(name)
        y, e = self._sound(sid)
        g = gain + e.get("gain_db", 0.0)
        if vary:
            pitch += self.rng.uniform(-0.6, 0.6); g += self.rng.uniform(-1.2, 1.2)
        y = _pan(_pitch(y, pitch), pan)
        bus = "steps" if e["category"].startswith("footstep") else "sfx"
        self._place(bus, y, self._t(frame, t) - e.get("lead_s", 0.0), g)
        return sid

    def steps(self, frames, surface="grass", gain=-3.0, pan=0.0, times=None):
        cat = surface if surface.startswith("footstep") else f"footstep_{surface}"
        pts = times if times is not None else [f / self.fps for f in frames]
        for i, t in enumerate(pts):
            self.sfx(cat, t=t, gain=gain + (-1.0 if i % 2 else 0.0), pan=pan, pitch=(0.3 if i % 2 else -0.3))
        return self

    def amb(self, name, start, end, gain=0.0, fade=1.0):
        nm = ALIASES.get(name, name)
        ent = self.idx["sounds"]
        if nm not in ent:   # category: prefer long beds (>= 20 s) so loops don't sound repetitive
            longs = [k for k, v in ent.items() if v["category"] == nm and v["duration"] >= 20]
            sid = self.rng.choice(longs) if longs else self._pick(nm)
        else:
            sid = nm
        y, e = self._sound(sid)
        L = int((end - start) * SR)
        out = np.zeros((L, 2), np.float32)
        xf = int(min(1.0 * SR, len(y) // 4))
        fin = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; fout = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
        src = int(self.rng.uniform(0, max(1, len(y) - L - 1))) if len(y) > L else 0
        w = 0
        while w < L:
            chunk = y[src:].copy(); src = 0
            m = min(len(chunk), L - w)
            chunk = chunk[:m]
            if w > 0 and m > xf: chunk[:xf] *= fin            # crossfade in over previous tail
            if w + m < L and m > xf: chunk[-xf:] *= fout       # more to come: fade tail out
            out[w:w + m] += chunk
            w += m - (xf if w + m < L else 0)
        f = int(fade * SR)
        if f:
            out[:f] *= np.linspace(0, 1, min(f, L))[:, None] if f <= L else 1
            out[-f:] *= np.linspace(1, 0, min(f, L))[:, None] if f <= L else 1
        self._place("amb", out, start, gain + e.get("gain_db", 0.0))
        return sid

    def vox(self, path, t=None, frame=None, gain=0.0, pan=0.0, credit=None):
        y = _pan(_read(path), pan)
        self._place("vox", y, self._t(frame, t), gain)
        self.used["vox:" + os.path.basename(path)] = dict(file=path, category="voice", licence=credit or "own/see project")
        return self

    def duck(self, sfx_db=-3.5, vox_db=-9.0, attack=0.03, release=0.35):
        self.duck_cfg = dict(sfx_db=sfx_db, vox_db=vox_db, attack=attack, release=release)
        return self

    # ------------------------------------------------ render
    def _env(self, x, thr_db=-40):
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        a = np.abs(x).max(1)
        hop = 256
        n = len(a) // hop + 1
        a = np.pad(a, (0, n * hop - len(a)))
        r = a.reshape(n, hop).max(1)
        on = (20 * np.log10(r + 1e-9) > thr_db).astype(np.float32)
        c = self.duck_cfg
        on = maximum_filter1d(on, int(c["release"] * SR / hop) + 1, origin=-(int(c["release"] * SR / hop) // 2))
        on = uniform_filter1d(on, max(1, int(c["attack"] * SR / hop)))
        return np.repeat(on, hop)[: len(x)]

    def render(self, out_wav, lufs=-14.0, tp_after_aac=-1.5, verify_aac=True):
        import soundfile as sf, pyloudnorm as pyln, pedalboard as pb
        c = self.duck_cfg
        e_sfx = self._env(self.bus["sfx"], -30)
        e_vox = self._env(self.bus["vox"], -38)
        duck_db = np.minimum(e_sfx * c["sfx_db"], e_vox * c["vox_db"])
        music = self.bus["music"] * db(duck_db)[:, None]
        amb = self.bus["amb"] * db(e_vox * -4.0)[:, None]
        # light glue per bus
        sfxbus = pb.Pedalboard([pb.HighpassFilter(40)])((self.bus["sfx"] + self.bus["steps"]).T.copy(), SR).T
        voxbus = pb.Pedalboard([pb.HighpassFilter(80), pb.Compressor(threshold_db=-20, ratio=3, attack_ms=5, release_ms=120)])(self.bus["vox"].T.copy(), SR).T if np.abs(self.bus["vox"]).max() > 0 else self.bus["vox"]
        mix = music + sfxbus + amb + voxbus
        mix = pb.Pedalboard([pb.Compressor(threshold_db=-14, ratio=1.8, attack_ms=20, release_ms=200)])(mix.T.copy(), SR).T
        meter = pyln.Meter(SR)
        ceiling = tp_after_aac - 1.0
        report = {}
        for outer in range(5):
            y = mix
            for it in range(5):               # loudness and true-peak limiting converge together
                y = y * db(lufs - meter.integrated_loudness(y))
                y = tp_limit(y, ceiling)
                if abs(meter.integrated_loudness(y) - lufs) < 0.1: break
            y = y.astype(np.float32)
            report = dict(lufs=round(meter.integrated_loudness(y), 2), tp_wav=round(true_peak_db(y), 2), ceiling=round(ceiling, 2))
            if not verify_aac: break
            tpa = self._aac_tp(y); report["tp_aac"] = round(tpa, 2)
            if tpa <= tp_after_aac: break
            ceiling -= (tpa - tp_after_aac) + 0.2
        os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
        sf.write(out_wav, y, SR, subtype="PCM_24")
        report = {k: float(v) for k, v in report.items()}
        self.report = report
        return report

    def _aac_tp(self, y):
        import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            w, a, b = os.path.join(d, "a.wav"), os.path.join(d, "a.m4a"), os.path.join(d, "b.wav")
            sf.write(w, y, SR, subtype="FLOAT")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-c:a", "aac", "-b:a", "160k", a], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, b], check=True)
            z, _ = sf.read(b, always_2d=True)
        return true_peak_db(z)

    # ------------------------------------------------ licensing
    def credits(self):
        """text block for the video description (attribution where required + courtesy credits)"""
        lines = []
        if self.music_used and any("mood" in m for m in self.music_used):
            lines.append("Music: original score by The Block Secrets, performed with the GeneralUser GS SoundFont by S. Christian Collins (schristiancollins.com).")
        need, courtesy = {}, {}
        for sid, e in self.used.items():
            if e.get("category") == "voice": continue
            key = (e.get("pack"), e.get("author"), e.get("licence"), e.get("source_url"))
            (need if e.get("licence", "").upper().startswith(("CC-BY", "CC BY", "OGA-BY")) else courtesy)[key] = 1
        if need:
            lines.append("Sound effects (CC BY):")
            for pack, au, lic, url in sorted(need, key=str):
                lines.append(f"  \"{pack}\" by {au}, {lic} — {url}")
        if courtesy:
            authors = sorted({k[1] for k in courtesy})
            lines.append("Additional sound effects: CC0 / public domain — thanks to " + ", ".join(authors) + " (OpenGameArt.org).")
        return "\n".join(lines)

    def write_register(self, path):
        reg = dict(
            music=[dict(m, composer="The Block Secrets (original, generated by musiclab/composer.py)",
                        instruments="GeneralUser GS v2.0.3 SoundFont, S. Christian Collins — licence: free for commercial music",
                        licence_file="musiclab/licenses/GeneralUser-GS_LICENSE.txt") for m in self.music_used],
            sfx=[dict(id=k, **{kk: v.get(kk) for kk in ("file", "category", "pack", "author", "licence", "source_url", "licence_file")})
                 for k, v in sorted(self.used.items())],
            loudness=getattr(self, "report", None))
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w") as f: json.dump(reg, f, indent=1, ensure_ascii=False, default=float)
        return path

if __name__ == "__main__":
    if "--list" in sys.argv:
        idx = _load_index()
        cats = {}
        for k, v in idx["sounds"].items(): cats.setdefault(v["category"], []).append(k)
        for c in sorted(cats): print(f"{c:22s} {len(cats[c]):3d}  e.g. {cats[c][0]}")
