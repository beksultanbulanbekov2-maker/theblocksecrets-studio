"""ACT H - HOOK (shots 001-008, global frames 0-359): Kai follows the amber light.
Shots 001-007 = the approved hook scene (v52/hook_v2/hook2.py, classic Herobrine + compass) in STORYBOARD timing
(HOOK_TIMING=sb: 60/48/48/48/24/36/36 frames). Shot 008 = black + caption "NEXT MORNING" (storyboard caption, added by assemble.py)."""
import os, sys
from common import block, black, fade, SCR

HOOK_DIR = os.path.join(SCR, "v52", "hook_v2")
_mod = {}


def _hook():
    if "m" not in _mod:
        os.environ["HOOK_TIMING"] = "sb"
        if HOOK_DIR not in sys.path: sys.path.insert(0, HOOK_DIR)
        import hook2
        assert hook2.TIMING == "sb", "hook2 was already imported with another timing"
        _mod["m"] = hook2
    return _mod["m"]


def _setup(w, h, spp):
    _hook().setup(w, h, spp)


@block("001-007", kind="hook", name="H_hook", setup=_setup)
def H_hook(B):
    hk = _hook()
    assert hk.N_REND == B.n, (hk.N_REND, B.n)
    info = hk.build_scene()
    B.notes.append("kai steps %s / herobrine steps %s" % (info["steps"], info["hb_steps"]))


black("008")
fade("001", "in", 14)
