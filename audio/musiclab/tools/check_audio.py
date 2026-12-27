"""Sanity checks for rendered audio: LUFS, true-peak (4x oversampled), RMS per second, silence, spectral centroid, spectrogram PNG."""
import sys, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly
def check(path, png=None):
    y, sr = sf.read(path, always_2d=True)
    L = pyln.Meter(sr).integrated_loudness(y)
    tp = 20*np.log10(np.abs(resample_poly(y, 4, 1, axis=0)).max()+1e-12)
    sec = [20*np.log10(np.sqrt((y[i*sr:(i+1)*sr]**2).mean())+1e-9) for i in range(int(len(y)/sr))]
    mono = y.mean(1); S = np.abs(np.fft.rfft(mono[:sr*10]*np.hanning(min(len(mono), sr*10))))
    f = np.fft.rfftfreq(min(len(mono), sr*10), 1/sr); cen = (S*f).sum()/S.sum()
    print(f"{path.split('/')[-1]:28s} dur={len(y)/sr:5.1f}s LUFS={L:6.1f} TP={tp:5.1f} centroid={cen:6.0f}Hz minRMS/s={min(sec):6.1f} maxRMS/s={max(sec):6.1f}")
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(10, 3)); plt.specgram(mono, NFFT=2048, Fs=sr, noverlap=1536, cmap="magma", vmin=-120)
        plt.ylim(0, 8000); plt.title(path.split('/')[-1]); plt.tight_layout(); plt.savefig(png, dpi=70); plt.close()
if __name__ == "__main__":
    for p in sys.argv[1:]:
        check(p, p.replace(".wav", ".png") if "--png" in sys.argv else None) if p != "--png" else None
