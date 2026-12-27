"""SH23 overlays (1080x1920 RGBA, LuckiestGuy) -> kitov/"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ovlib import text
text("hook", [("SOMETHING", (255, 255, 255)), ("HUGE!", (255, 214, 40))], size=150, y=250, ow=12, glow=(0, 0, 0, 160))
text("end", [("WHO WON?", (255, 214, 40))], size=170, y=270, ow=13, glow=(0, 0, 0, 170))
print("ok")
