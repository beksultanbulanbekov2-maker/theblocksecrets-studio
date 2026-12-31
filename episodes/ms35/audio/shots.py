"""Load MS35 shot list: storyboard generator (text) + timeline.json (frames) if it exists."""
import os, json, re
GEN = "/home/user/mc_build/ms35_storyboard_gen.py"
TL = "/tmp/claude-0/s/085304137031/scratchpad/ms35/timeline.json"
FPS = 24

def storyboard():
    src = open(GEN).read()
    src = src.replace('open(OUT,"w").write(head+"\\n".join(lines))', 'pass')
    g = {"__name__": "sbgen"}
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, GEN, "exec"), g)
    shots = []; seq = None; t = 0.0
    for x in g["SH"]:
        if isinstance(x, tuple): seq = x[1]; continue
        d = dict(x); d["seq"] = seq; d["n"] = len(shots) + 1
        d["f0"] = round(t * FPS); t += x["dur"]; d["f1"] = round(t * FPS)
        shots.append(d)
    return shots, g["SEQ"]

def _tl_frames(tl):
    """accept several plausible timeline.json layouts -> {shot_number: (start_frame, end_frame|None)}"""
    out = {}
    items = tl.get("shots", tl) if isinstance(tl, dict) else tl
    if isinstance(items, dict):
        items = [dict(v, id=k) if isinstance(v, dict) else dict(id=k, start=v) for k, v in items.items()]
    for i, it in enumerate(items):
        if not isinstance(it, dict): continue
        sid = it.get("n", it.get("shot", it.get("id", it.get("num", i + 1))))
        m = re.search(r"(\d+)", str(sid)); n = int(m.group(1)) if m else i + 1
        f0 = it.get("start_frame", it.get("f0", it.get("start", it.get("frame_start"))))
        f1 = it.get("end_frame", it.get("f1", it.get("end", it.get("frame_end"))))
        if f0 is None: continue
        if "frames" in it: f1 = int(f0) + int(it["frames"])          # timeline.json "end" is inclusive -> use frames
        elif f1 is not None and it.get("end_inclusive", True) and "end" in it: f1 = int(f1) + 1
        if f1 is None and "dur" in it: f1 = f0 + round(it["dur"] * FPS)
        out[n] = (int(f0), None if f1 is None else int(f1))
    return out

def load():
    """-> shots (with f0/f1 = FINAL frames), total_frames, source"""
    shots, seqs = storyboard()
    src = "storyboard"
    total = shots[-1]["f1"]
    if os.path.exists(TL):
        try:
            tl = json.load(open(TL)); fr = _tl_frames(tl)
            if len(fr) >= len(shots) * 0.8:
                for s in shots:
                    s["sb_f0"], s["sb_f1"] = s["f0"], s["f1"]
                    if s["n"] in fr: s["f0"] = fr[s["n"]][0]
                for i, s in enumerate(shots):
                    e = fr.get(s["n"], (None, None))[1]
                    s["f1"] = e if e is not None else (shots[i + 1]["f0"] if i + 1 < len(shots) else s["f0"] + round(s["dur"] * FPS))
                total = (tl.get("total_frames") or tl.get("frames") or shots[-1]["f1"]) if isinstance(tl, dict) else shots[-1]["f1"]
                src = "timeline.json"
        except Exception as e:
            print("timeline.json unreadable, using storyboard:", e)
    return shots, seqs, int(total), src

if __name__ == "__main__":
    shots, seqs, total, src = load()
    print(src, total, len(shots))
    for s in shots:
        print(f"{s['n']:3d} {s['seq']:2s} {s['f0']/24:6.1f} {s['dur']:4.1f} {s['beat']:7s} | SFX: {s['sfx']} | ACT: {s['act'][:90]} | CAM: {s['cam'][:50]}")
