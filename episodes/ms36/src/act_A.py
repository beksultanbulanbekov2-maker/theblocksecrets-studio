"""ACT A - THE LONELY ENDERMAN AND HIS ONLY FRIEND. (block A_005 now; later shots get their own blocks)
005 (f192-263) ESTABLISHING crane-down over the sunny meadow: Ender's dark hut at the forest edge, the river sparkling far
               behind; Ender sits alone on the log seat poking the grass with a stick (bored, lonely); butterflies.
               Fades in from the "3 DAYS EARLIER" black card.
"""
import math
from common import block, fade

A = {}


@block("005", name="A_005")
def A_005(B):
    from mathutils import Vector as V, Matrix
    from core import R, FPS
    import lib36 as L
    FX = B.fx
    I = B.set("meadow_hut", weather="sunny")
    n = B.n; a, b = B.range("005")
    sx, sy, sz = I["marks"]["log_seat"]; yw = I["facing"]["log_seat"]
    fw = V((math.sin(R(yw)), -math.cos(R(yw)), 0)); rt = V((math.cos(R(yw)), math.sin(R(yw)), 0))   # rt = his LEFT (+x at yaw 0)
    root = V((sx, sy, 0)) + fw * 0.22
    ender, pe = B.cast("ender", (root.x, root.y), yw)
    L.to_sit(pe); pe.sit(-10, -5, seat_top=sz)
    # stick: the poke target (hand tip) bobs down/up; the stick points from the fist to a spot on the grass
    poke0 = V((root.x, root.y, 0)) + fw * 0.95 - rt * 0.42
    ground_pt = lambda f: poke0 + fw * (0.12 * math.sin(f * 0.11)) - rt * (0.08 * math.sin(f * 0.07))
    def hand_t(f):
        ph = (f % 30) / 30.0
        dip = max(0.0, math.sin(ph * 2 * math.pi)) ** 2           # one lazy poke per 1.25 s
        return V((root.x, root.y, 0)) + fw * 0.7 - rt * 0.36 + V((0, 0, 0.64 - 0.16 * dip))
    pe.grab([(-10, 1.0), (n + 5, 1.0)], "R", hand_t)
    pe.pose_layer([(-10, 1), (n + 5, 1)], lambda f: {"armL.fwd": 34, "armL.abd": 8, "armL.elbow": 52, "armL.twist": -8})
    pe.slump(-10, n + 20, amt=0.8, ease=1)
    pe.look(1, lambda f: ground_pt(f), 0.8)
    pe.expr(0, "lonely"); pe.blink(a + 20); pe.blink(a + 58)
    pe.add(lambda f: {"head.roll": 4 * math.sin(f / FPS * 0.9), "chest.pitch": 1.2 * math.sin(f / FPS * 2 * math.pi / 3.6)})   # slow sigh breathing
    B.bake()
    st = I["props"]["stick"]
    def stick_M(f):
        h = L.bone_world(ender, "hand.R", f, t=0.75); g = ground_pt(f) + V((0, 0, 0.02))
        d = (g - h); ln = d.length; d.normalize()
        q = V((0, 1, 0)).rotation_difference(d)                       # stick mesh = box centred on its origin, along Y
        A.setdefault('stick_len', []).append(round(ln, 3))
        return Matrix.Translation(g - d * 0.37) @ q.to_matrix().to_4x4()
    L.key_follow(st, list(range(0, n + 2)), stick_M)
    # butterflies around him + one crossing near the crane path
    c = V((sx, sy, 0))
    FX.butterfly([c + V(p) for p in ((-3.5, -1.5, 1.4), (-1.5, -2.2, 1.9), (0.8, -1.2, 1.6), (2.2, 0.6, 2.1), (1.0, 2.5, 1.8), (-1.5, 1.5, 2.2))],
                 0, n + 2, color=(80, 150, 255), seed=31, name="bfly1")
    FX.butterfly([c + V(p) for p in ((5, -6, 2.2), (3, -3.5, 1.5), (4.5, -1, 2.4), (7, 1, 1.9))], 0, n + 2, color=(255, 190, 60), seed=32,
                 name="bfly2", size=0.14)
    # camera: crane down (z 15 -> 7) toward the meadow, settling on the hut + lonely Ender
    B.cam.move("005", (11.0, -22.0, 15.0), (9.5, -19.0, 6.6), (-5.0, 0.5, 0.5), (-4.5, 0.0, 1.8), 26, 28, ease="smooth")
    B.weather("005", preset="sunny", rain=0.0, wind=0.15)
    A.update(root=tuple(root))


fade("005", "in", 14)
