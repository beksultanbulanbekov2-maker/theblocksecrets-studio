import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets35 as S
from core import reset
out = {}
for n, f in S.SETS.items():
    reset(); I = f()
    r = lambda p: [round(v, 2) for v in p]
    out[n] = dict(doc=(f.__doc__ or "").strip(), marks={k: r(v) for k, v in I["marks"].items()}, facing={k: round(v, 1) for k, v in I["facing"].items()},
                  paths={k: len(v) for k, v in I["paths"].items()}, cams={k: dict(loc=r(c["loc"]), look=r(c["look"]), lens=c["lens"], note=c["note"]) for k, c in I["cams"].items()},
                  props=sorted(I["props"].keys()), lights=sorted(k for k in I["lights"].keys() if not k.startswith("_")), weather=I["weather"].get("default"),
                  solids=len(I["solids"]), qc=I["qc"])
json.dump(out, open("sets35_index.json", "w"), indent=1)
