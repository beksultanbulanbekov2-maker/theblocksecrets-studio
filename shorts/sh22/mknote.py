"""in-scene paper note texture (pixel font) -> assets/note_lookbehind.png"""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
W = 64; im = Image.new("RGB", (W, W), (238, 226, 190)); dr = ImageDraw.Draw(im)
for y in range(0, W, 8):   # faint paper lines
    dr.line([(2, y + 7), (W - 3, y + 7)], fill=(222, 208, 168))
f = ImageFont.load_default()
def ctext(t, y, col):
    bb = dr.textbbox((0, 0), t, font=f); dr.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), t, font=f, fill=col)
ctext("LOOK", 6, (40, 30, 30)); ctext("BEHIND", 22, (40, 30, 30)); ctext("YOU!", 38, (190, 30, 30))
dr.rectangle([0, 0, W - 1, W - 1], outline=(170, 150, 110))
im = im.resize((512, 512), Image.NEAREST); im.save(D + "/assets/note_lookbehind.png"); print("ok")
