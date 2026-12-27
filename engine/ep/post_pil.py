"""preview of the assembly post FX: bloom, grade, saturation, vignette (PIL/numpy)"""
import sys, numpy as np
from PIL import Image, ImageFilter
def post(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    lum = a.max(axis=2, keepdims=True); hi = np.clip((lum - 0.72) / 0.28, 0, 1) * a
    hb = Image.fromarray((hi * 255).astype(np.uint8))
    b1 = np.asarray(hb.filter(ImageFilter.GaussianBlur(im.width * 0.012))).astype(np.float32) / 255
    b2 = np.asarray(hb.filter(ImageFilter.GaussianBlur(im.width * 0.04))).astype(np.float32) / 255
    a = a + 0.55 * b1 + 0.45 * b2
    a = a * np.array([1.04, 1.01, 0.96]) + np.array([-0.01, 0.0, 0.025]) * (1 - a)       # warm highlights, cool shadows
    g = a.mean(axis=2, keepdims=True); a = g + (a - g) * 1.15                                # saturation
    a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * 0.35 + a * 0.65                          # gentle S-curve
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = a * (1 - 0.38 * np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6)[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
if __name__ == "__main__":
    for p in sys.argv[1:]: post(Image.open(p)).save(p)
