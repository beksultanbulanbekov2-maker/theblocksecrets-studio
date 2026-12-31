"""QC for MS35_audio.wav: loudness per minute, clipping/true peak (wav + AAC), silence windows, per-scene RMS plot,
spectrogram, ASR (musiclab/tools/asr_check.py). Writes qc_report.json, qc_rms.png, qc_spectrogram.png."""
import sys, os, json, subprocess, tempfile
import numpy as np, soundfile as sf, pyloudnorm as pyln
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/user/musiclab")
import shots as SHOTS
from mixer import true_peak_db
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

W = os.path.join(HERE, "MS35_audio.wav")
y, sr = sf.read(W, always_2d=True, dtype="float32")
SH, SEQS, TOTAL, SRC = SHOTS.load()
FPS = 24
meter = pyln.Meter(sr)
R = dict(file=W, duration_s=round(len(y) / sr, 3), expected_s=TOTAL / FPS, sr=sr, channels=y.shape[1])
R["integrated_lufs"] = round(meter.integrated_loudness(y), 2)
R["sample_peak_db"] = round(20 * np.log10(np.abs(y).max() + 1e-12), 2)
R["true_peak_wav_db"] = round(true_peak_db(y), 2)
R["clipped_samples(|x|>=0.999)"] = int((np.abs(y) >= 0.999).sum())
with tempfile.TemporaryDirectory() as d:
    a, b = os.path.join(d, "a.m4a"), os.path.join(d, "b.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W, "-c:a", "aac", "-b:a", "160k", a], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, b], check=True)
    z, _ = sf.read(b, always_2d=True)
    R["true_peak_after_aac160_db"] = round(true_peak_db(z), 2)
og = os.path.join(HERE, "MS35_audio.ogg")
if os.path.exists(og):
    o, osr = sf.read(og, always_2d=True, dtype="float32")
    R["ogg"] = dict(duration_s=round(len(o) / osr, 3), lufs=round(pyln.Meter(osr).integrated_loudness(o), 2), true_peak_db=round(true_peak_db(o), 2),
                    size_mb=round(os.path.getsize(og) / 1e6, 2))
# loudness per minute (integrated within each 60 s window) + short-term max
per_min = []
for k in range(int(np.ceil(len(y) / sr / 60))):
    seg = y[k * 60 * sr:(k + 1) * 60 * sr]
    L = meter.integrated_loudness(seg) if len(seg) > sr * 3 else float("nan")
    per_min.append(dict(minute=k, lufs=round(L, 1), peak_db=round(20 * np.log10(np.abs(seg).max() + 1e-12), 1)))
R["loudness_per_minute"] = per_min
# short-term (3 s) loudness range
st_l = []
hop = sr
for i in range(0, len(y) - 3 * sr, hop):
    st_l.append(meter.integrated_loudness(y[i:i + 3 * sr]) if np.abs(y[i:i + 3 * sr]).max() > 1e-4 else -70)
st_l = np.array(st_l)
R["short_term_3s"] = dict(max=round(float(st_l.max()), 1), p95=round(float(np.percentile(st_l, 95)), 1), p50=round(float(np.percentile(st_l, 50)), 1),
                          p10=round(float(np.percentile(st_l[st_l > -69], 10)), 1))
# sudden jumps (100 ms RMS rises > 18 dB not at a known stinger)
blk = int(0.1 * sr); n = len(y) // blk
rms = 20 * np.log10(np.sqrt((y[:n * blk].mean(1).reshape(n, blk) ** 2).mean(1)) + 1e-9)
# silences > 0.3 s (digital silence below -80 dB)
sil = rms < -80; runs = []; i = 0
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        if (j - i) * 0.1 >= 0.3: runs.append((round(i * 0.1, 1), round(j * 0.1, 1)))
        i = j
    else: i += 1
R["digital_silence_runs_s"] = runs
# per-scene RMS
scene = []
for s in SH:
    a, b = s["f0"] / FPS, s["f1"] / FPS
    seg = y[int(a * sr):int(b * sr)]
    r = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
    scene.append(dict(n=s["n"], seq=s["seq"], t=round(a, 2), rms_db=round(float(r), 1), beat=s["beat"]))
R["per_shot_rms"] = scene
# plots
fig, ax = plt.subplots(2, 1, figsize=(26, 10), sharex=True)
t = np.arange(n) * 0.1
ax[0].plot(t, rms, lw=0.4, color="#334")
ax[0].step([s["t"] for s in scene], [s["rms_db"] for s in scene], where="post", color="#c60", lw=1.2, label="per-shot RMS")
for s in SH:
    if s["beat"] == "SCARE": ax[0].axvline(s["f0"] / FPS, color="r", lw=0.6, alpha=0.6)
seq_start = {}
for s in SH: seq_start.setdefault(s["seq"], s["f0"] / FPS)
for k, v in seq_start.items():
    ax[0].axvline(v, color="b", lw=1.0, alpha=0.5); ax[0].text(v + 0.5, -8, k, color="b")
ax[0].set_ylim(-90, 0); ax[0].set_ylabel("dBFS (100 ms RMS)"); ax[0].legend(loc="lower right"); ax[0].set_title("MS35 audio — RMS (red = SCARE beats, blue = sequences)")
ax[0].grid(alpha=0.3)
from scipy.signal import spectrogram
mono = y.mean(1)[::2]
f, tt, S = spectrogram(mono, fs=sr // 2, nperseg=2048, noverlap=1024)
ax[1].pcolormesh(tt, f, 10 * np.log10(S + 1e-14), shading="auto", cmap="magma", vmin=-130, vmax=-40)
ax[1].set_yscale("symlog", linthresh=200); ax[1].set_ylim(30, 11000); ax[1].set_ylabel("Hz"); ax[1].set_xlabel("s")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "qc_rms_spectrogram.png"), dpi=70)
# zoomed per-minute strips for viewing
for k in range(int(np.ceil(len(y) / sr / 60))):
    fig, ax = plt.subplots(2, 1, figsize=(20, 7), sharex=True)
    a0, a1 = k * 60, min(len(y) / sr, (k + 1) * 60)
    sel = (t >= a0) & (t < a1)
    ax[0].plot(t[sel], rms[sel], lw=0.6, color="#334"); ax[0].set_ylim(-90, 0); ax[0].grid(alpha=0.3)
    for s in SH:
        x = s["f0"] / FPS
        if a0 <= x < a1:
            ax[0].axvline(x, color="r" if s["beat"] == "SCARE" else "#aaa", lw=0.8 if s["beat"] == "SCARE" else 0.4)
            ax[0].text(x + 0.1, -6, str(s["n"]), fontsize=7, color="r" if s["beat"] == "SCARE" else "#555")
    sel2 = (tt >= a0) & (tt < a1)
    ax[1].pcolormesh(tt[sel2], f, 10 * np.log10(S[:, sel2] + 1e-14), shading="auto", cmap="magma", vmin=-130, vmax=-40)
    ax[1].set_yscale("symlog", linthresh=200); ax[1].set_ylim(30, 11000)
    ax[0].set_title(f"minute {k}  ({a0:.0f}-{a1:.0f} s)")
    plt.tight_layout(); plt.savefig(os.path.join(HERE, f"qc_min{k}.png"), dpi=60); plt.close("all")
json.dump(R, open(os.path.join(HERE, "qc_report.json"), "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in R.items() if k not in ("per_shot_rms",)}, indent=1, default=float))
if "--asr" in sys.argv:
    r = subprocess.run([sys.executable, "-I", "/home/user/musiclab/tools/asr_check.py", W], capture_output=True, text=True)
    open(os.path.join(HERE, "qc_asr.txt"), "w").write(r.stdout + r.stderr)
    print(r.stdout[-4000:]); print("ASR exit", r.returncode)
