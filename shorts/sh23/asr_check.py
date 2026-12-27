"""ASR check: wordless audio must transcribe to no real words. usage: asr/bin/python asr_check.py file.wav|.mp4 [...]"""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("base.en", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(a, vad_filter=False, no_speech_threshold=0.6)
    print(f, "->", repr(" ".join(s.text.strip() for s in segs)), flush=True)
