"""blender -b -P render_shot.py -- SHOT OUTDIR W H SPP [plan|every=N]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets
from sets import *
ALL = []
for modname in ("shots_a", "shots_b", "shots_c"):
    try:
        mod = __import__(modname); ALL += getattr(mod, "SHOTS_" + modname[-1].upper())
    except ModuleNotFoundError: pass
argv = sys.argv[sys.argv.index("--") + 1:]
sid, out, W, H, spp = argv[0], argv[1], int(argv[2]), int(argv[3]), int(argv[4])
mode = argv[5] if len(argv) > 5 else ""
off = 0; found = False
for (i, sec, fn) in ALL:
    n = int(sec * FPS)
    if i == sid: found = True; break
    off += n
if not found: raise SystemExit("unknown shot id: %s" % sid)
reset(); import eng; eng.SHOT_N = n; fn(n)
if mode == "plan":
    json.dump(dict(id=sid, off=off, n=n, **sets.TL), open(os.path.join(out, sid + ".json"), "w")); print("PLAN", sid)
else:
    only = None
    if mode.startswith("every="):
        k = int(mode[6:]); only = list(range(1, n + 1, k))
    elif mode.startswith("frames="):
        only = [int(x) for x in mode[7:].split(",")]
    render_frames(out, off, W, H, spp, n, only=only)
