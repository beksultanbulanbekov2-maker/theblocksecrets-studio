"""ASR guard: are there INTELLIGIBLE WORDS in this audio?  (faster-whisper small, CPU int8, 2 threads)

Whisper is known to hallucinate stock phrases on music/noise ("Thanks for watching!", "Music", "you").
So the raw transcript is always printed, and a word only counts as REAL if
   word probability >= 0.6  and  segment avg_logprob > -0.9  and  segment no_speech_prob < 0.5
and the segment is not one of Whisper's known hallucination phrases. The verdict is shown separately from the raw text.
Usage: python -I asr_check.py file1.wav [file2 ...]  -> exit 1 if real words are found
"""
import sys, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

HALLU = {"thanks for watching", "thank you for watching", "thank you", "music", "you", "bye", "subtitles by the amara org community",
         "please subscribe", "thank you very much", "so", "oh"}
NONWORD = re.compile(r"(h?[ae]h?)+|hm+|m+|uh+|um+|oh+|ooh+|ah+|ugh|whoa|huh|eh|ha(ha)*")

def check(model, path):
    y, sr = sf.read(path, always_2d=True, dtype="float32")
    y = resample_poly(y.mean(1), 16000, sr).astype(np.float32)
    segs, _ = model.transcribe(y, language="en", vad_filter=False, beam_size=5,
                               condition_on_previous_text=False, word_timestamps=True)
    raw, real = [], []
    for s in segs:
        raw.append(f"[{s.start:.1f}-{s.end:.1f} lp={s.avg_logprob:.2f} nsp={s.no_speech_prob:.2f}] {s.text.strip()}")
        norm = re.sub(r"[^a-z ]", "", s.text.lower()).strip()
        if norm in HALLU: continue
        if s.avg_logprob <= -0.9 or s.no_speech_prob >= 0.5: continue
        for w in s.words or []:
            t = re.sub(r"[^a-z']", "", w.word.lower())
            if t and w.probability >= 0.6 and not NONWORD.fullmatch(t):
                real.append(f"{t}@{w.start:.1f}s(p={w.probability:.2f})")
    return raw, real

if __name__ == "__main__":
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
    bad = False
    for p in sys.argv[1:]:
        raw, real = check(m, p)
        bad |= bool(real)
        print(f"{'WORDS' if real else 'CLEAN'}  {p}")
        for r in raw: print("     raw:", r)
        if real: print("     real words:", real)
    sys.exit(1 if bad else 0)
