import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, "."); from post_pil import post
im = Image.open("thumb/f08990.png").convert("RGB"); im = post(im)
im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.12)
W, H = im.size
# red danger glow along the top + darker corners so the text pops
g = np.zeros((H, W, 4), np.uint8); y = np.linspace(1, 0, H)[:, None] ** 2.2
g[..., 0] = 255; g[..., 1] = 40; g[..., 3] = (y * 120).astype(np.uint8).repeat(W, 1)
im = Image.alpha_composite(im.convert("RGBA"), Image.fromarray(g, "RGBA"))
F = ImageFont.truetype("assets/LuckiestGuy.ttf", 230)
def txt(t, y, fill, size=230):
    f = ImageFont.truetype("assets/LuckiestGuy.ttf", size); d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), t, font=f); x = (W - (bb[2] - bb[0])) // 2
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).text((x + 10, y + 14), t, font=f, fill=(0, 0, 0, 200), stroke_width=16, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    ImageDraw.Draw(im).text((x, y), t, font=f, fill=fill, stroke_width=14, stroke_fill=(20, 0, 0))
txt("STOP THE", 40, (255, 255, 255), 200); txt("PLANET!", 230, (255, 210, 40), 260)
im = im.convert("RGB"); im.save("thumb/DOOMSDAY_EP1_thumb_1920x1080.png"); im.resize((1280, 720), Image.LANCZOS).save("thumb/DOOMSDAY_EP1_thumb_1280x720.png")
im.resize((960, 540)).save("thumb/_t.jpg")
