"""smoke test of the common.py Block API (NOT a real act: builds shots 009-010 ad hoc, renders 4 frames).
python tests/smoke_api.py -- OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common as C
import bpy

def build(B):
    I = B.set(os.environ.get("SMOKE_SET", "dark_forest"))     # sets35 location (placeholder if missing)
    print("SETINFO marks", list((I or {}).get("marks", {}))[:8] if isinstance(I, dict) else None)
    st, sp = B.cast("steve", (0.0, 0.0), 0)
    hb, hp = B.cast("herobrine", (2.5, 6.0), 200)
    br, bp = B.cast("brick", (-1.6, 0.6), 20)                 # mkskin_ms35 kind (placeholder if missing)
    wk, wp = B.cast("wick", (1.4, -0.8), -30)
    a0, a1 = B.range("009"); b0, b1 = B.range("010")
    sp.walk(5, a1 - 5, (0.0, 2.0)); sp.expr(a0, "worried"); sp.look(a0 + 10, hp, 1.0)
    bp.expr(a0, "scared")
    B.bake()
    B.cam.dolly("009", (3.0, -5.0, 1.6), (2.0, -3.5, 1.4), (0.0, 1.0, 1.2), (0.0, 1.5, 1.3), 28, 32)
    B.cam.handheld("009", 0.01, 0.4)
    B.cam.follow("010", sp, (1.4, -2.2, 1.5), lens=30, lag=0.3)
    B.cam.shake("010", 1.0, amp=0.04, dur=0.6)
    B.weather("009", rain=0.7, fog=0.03, lightning=[0.8], wind=0.4)
    B.weather("010", rain=0.2, fog=0.06)
    B.grade("storm")

reg = dict(shots=["009", "010"], build=build, kind="scene", name="smoke", act="A1", setup=None)
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(out, exist_ok=True)
B = C.build_block(reg); C.setup_block_render(B, "preview")
s9 = C.SHOT["009"]; fl = B.f("009", 0.8)
for f in (2, fl + 1, B.range("010")[0] + 2, B.range("010")[0] + 26):
    bpy.context.scene.frame_set(f); bpy.context.scene.render.filepath = os.path.join(out, "s%04d.png" % f)
    bpy.ops.render.render(write_still=True); print("WROTE", f, B.shot_at(f))
