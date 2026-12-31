import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets35 as S
from core import reset
names = sys.argv[sys.argv.index("--") + 1:] or list(S.SETS)
for n in names:
    t = time.time(); reset(); I = S.SETS[n]()
    print("TIME", n, round(time.time() - t, 1), "s")
