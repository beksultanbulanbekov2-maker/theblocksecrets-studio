"""Parse /home/user/mc_build/STORYBOARD_MS36.md -> ms36/timeline.json (global frame of every shot, 24 fps).
Frames are 0-based global video frames, start/end INCLUSIVE (as in the storyboard "(f0-59)"). Re-run after the storyboard changes.
usage: python3 mktimeline.py [STORYBOARD.md]"""
import re, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SB = sys.argv[1] if len(sys.argv) > 1 else "/home/user/mc_build/STORYBOARD_MS36.md"
FPS = 24
txt = open(SB, encoding="utf-8").read().splitlines()
seqs, shots, cur, seq = [], [], None, None
rx_seq = re.compile(r"^## (\w+) · (.+)$")
rx_shot = re.compile(r"^\*\*(\d{3})\*\* · ([\d:.]+) · ([\d.]+)s \(f(\d+)\D+(\d+)\)(.*)$")
rx_f = re.compile(r"^- (\w[\w /]*): (.*)$")
for ln in txt:
    ln = ln.rstrip()
    m = rx_seq.match(ln)
    if m:
        seq = dict(id=m.group(1), title=m.group(2).strip(), env="", light="", weather="", music=""); seqs.append(seq); cur = None; continue
    if seq and ln.startswith("_") and ":_" in ln:
        k, v = ln.split(":_", 1); k = k.strip("_").lower().split("/")[0]
        if k.startswith("weather"): k = "weather"
        if k in seq: seq[k] = v.strip()
        continue
    m = rx_shot.match(ln)
    if m:
        tags = re.findall(r"\*\*([A-Z]+)\*\*", m.group(6))
        cur = dict(id=m.group(1), n=int(m.group(1)), seq=seq["id"], start=int(m.group(4)), end=int(m.group(5)),
                   dur=float(m.group(3)), tags=tags); cur["frames"] = cur["end"] - cur["start"] + 1
        shots.append(cur); continue
    m = rx_f.match(ln)
    if m and cur is not None:
        cur[m.group(1).strip().lower().replace(" ", "_")] = m.group(2).strip()
# sanity: contiguous, no gaps
for a, b in zip(shots, shots[1:]):
    assert b["start"] == a["end"] + 1, (a["id"], b["id"])
for s in shots:
    s["caption"] = "" if s.get("caption", "—") in ("—", "-", "") else s["caption"]
total = shots[-1]["end"] + 1
for q in seqs:
    ss = [s for s in shots if s["seq"] == q["id"]]
    q["shots"] = [ss[0]["id"], ss[-1]["id"]]; q["start"] = ss[0]["start"]; q["end"] = ss[-1]["end"]
out = dict(fps=FPS, total_frames=total, duration_s=total / FPS, source=SB, sequences=seqs, shots=shots)
json.dump(out, open(os.path.join(HERE, "timeline.json"), "w"), indent=1, ensure_ascii=False)
print("shots", len(shots), "frames", total, "(%.1f s)" % (total / FPS))
