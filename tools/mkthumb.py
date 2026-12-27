import sys
from PIL import Image, ImageDraw, ImageFont
src, out, l1, l2, y = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
F = '/tmp/claude-0/s/085304137031/scratchpad/shb/assets/LuckiestGuy.ttf'
im = Image.open(src).convert('RGB').resize((1080, 1920)); d = ImageDraw.Draw(im)
for txt, yy, col, size in ((l1, y, (255, 255, 255), 150), (l2, y + 165, (255, 214, 40), 170)):
    f = ImageFont.truetype(F, size)
    while d.textlength(txt, font=f) > 1000: size -= 6; f = ImageFont.truetype(F, size)
    d.text((540, yy), txt, font=f, fill=col, anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
im.save(out, quality=93)
