"""SH21 overlays (LuckiestGuy, upper third) -> kitov/*.png"""
from ovlib import text
Y = (255, 215, 70); W = (255, 255, 255)
text("hook", [("WHO LEFT", W), ("THIS?", Y)], 120, y=250, glow=(0, 0, 0, 160))
text("day1", "DAY 1", 100, Y, y=280)
text("day2", "DAY 2", 100, Y, y=280)
text("day3", "DAY 3", 100, Y, y=280)
text("night", "NIGHT...", 100, (170, 200, 255), y=280)
text("thatnight", [("THAT NIGHT...", (170, 200, 255))], 100, y=280)
text("whoisit", [("WHO IS IT?!", Y)], 110, y=280, glow=(0, 0, 0, 160))
text("nextmorning", "NEXT MORNING", 96, Y, y=280)
text("tag", [("TAG YOUR", W), ("BIG BRO", (255, 90, 110))], 130, y=230, glow=(0, 0, 0, 170))
