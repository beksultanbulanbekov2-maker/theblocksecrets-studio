"""SH23 in-scene sprite textures (pixel style, RGBA): star (dizzy), music note (whistle). -> assets/"""
import os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + "/assets/"
STAR = ["......Y......", ".....YYY.....", ".....YYY.....", "....YYYYY....", "YYYYYYWYYYYYY", ".YYYYWWWYYYY.", "..YYYYWYYYY..",
        "...YYYYYYY...", "...YYYYYYY...", "..YYYY.YYYY..", "..YYY...YYY..", ".YYY.....YYY.", ".Y.........Y."]
NOTE = ["....KKKKK", "....KBBBK", "....KBKKK", "....KBK..", "....KBK..", "....KBK..", "..KKKBK..", ".KBBBBK..", "KBBBBBK..", "KBBBBK...", ".KKKK...."]
def make(rows, cols, name, scale=16):
    h, w = len(rows), len(rows[0]); im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in cols: im.putpixel((x, y), cols[ch])
    # dark outline
    out = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if im.getpixel((x, y))[3]:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1): out.putpixel((x + 1 + dx, y + 1 + dy), (70, 40, 0, 255) if name == "star" else (20, 20, 40, 255))
    out.alpha_composite(im, (1, 1))
    out.resize(((w + 2) * scale, (h + 2) * scale), Image.NEAREST).save(D + f"sh23_{name}.png")
make(STAR, {"Y": (255, 214, 40, 255), "W": (255, 255, 210, 255)}, "star")
make(NOTE, {"K": (20, 20, 40, 255), "B": (90, 200, 255, 255)}, "note")
print("ok")
