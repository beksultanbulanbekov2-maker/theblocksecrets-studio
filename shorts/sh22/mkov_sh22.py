"""SH22 overlays (1080x1920 RGBA) -> kitov/"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ovlib
ovlib.text("hook", [("GET THE", (255, 255, 255)), ("DIAMONDS", (110, 240, 255))], size=150, y=250, glow=(60, 220, 255, 220), ow=11)
ovlib.text("iq5", [("IQ 5", (255, 70, 60))], size=230, y=230, glow=(255, 40, 30, 200), ow=14)
ovlib.text("iq160", [("IQ 160", (80, 160, 255))], size=220, y=230, glow=(40, 110, 255, 200), ow=14)
ovlib.text("iq9999", [("IQ 9999", (255, 205, 50))], size=210, y=230, glow=(255, 170, 30, 220), ow=14)
ovlib.text("end", [("WHICH IQ", (255, 255, 255)), ("ARE YOU?", (255, 215, 60))], size=150, y=270, glow=(0, 0, 0, 160), ow=11)
print(sorted(os.listdir(ovlib.O)))
