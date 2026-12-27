import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import t5
pip, rocky, pp, pr = t5.build_scene()
out = {}
for name, p in (("pip", pp), ("rocky", pr)):
    lands = []
    for sd in "LR":
        for st in p.feet[sd]["steps"]:
            if 1 <= st["land"] <= 120: lands.append(round(st["land"], 2))
    out[name] = sorted(lands)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "test", "steps.json"), "w"))
print(out)
