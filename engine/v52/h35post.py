"""H35 horror grade (allowed for MS35): blue-teal night grade with warm highlights kept, bloom/glow, vignette, light film grain.
usage: python3 h35post.py RAW.png OUT.png [strength=1] [lift]  -> also writes OUT_view.jpg (1280)"""
import sys, numpy as np
from PIL import Image, ImageFilter
raw, out = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
lift = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
im = Image.open(raw).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255.0
h, w, _ = a.shape
lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
# exposure lift for readability + gentle S-curve
a = np.clip(a * lift, 0, 1)
warm = np.clip((a[..., 0:1] - a[..., 2:3]) * 2.2, 0, 1)                      # firelight / torches stay warm
shadow = np.array([0.70, 0.92, 1.08]); high = np.array([1.02, 1.0, 0.96])
t = np.clip(lum * 1.6, 0, 1)
tint = shadow * (1 - t) + high * t
g = a * (tint * (1 - warm * 0.85) + 1.0 * warm * 0.85)
g = g * (1 - 0.35 * k) + (g * np.array([0.82, 0.98, 1.06])) * 0.35 * k      # teal push
g = np.clip(g, 0, 1); g = g ** 1.05
# bloom from bright parts
br = np.clip((g - 0.55) * 2.2, 0, 1)
bi = Image.fromarray((br * 255).astype(np.uint8))
b1 = np.asarray(bi.filter(ImageFilter.GaussianBlur(w / 160))).astype(np.float32) / 255
b2 = np.asarray(bi.filter(ImageFilter.GaussianBlur(w / 40))).astype(np.float32) / 255
g = 1 - (1 - g) * (1 - 0.45 * b1) * (1 - 0.35 * b2)
# vignette
yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
v = np.clip(1 - 0.55 * k * np.clip(d - 0.45, 0, 1) ** 1.6, 0, 1)[..., None]
g = g * v
# light film grain (luma-weighted)
rng = np.random.default_rng(7); n = rng.normal(0, 0.022 * k, (h, w, 1))
g = np.clip(g + n * (0.6 + 0.4 * (1 - g.mean(axis=2, keepdims=True))), 0, 1)
o = Image.fromarray((g * 255 + 0.5).astype(np.uint8)); o.save(out)
o.resize((1280, int(1280 * h / w)), Image.LANCZOS).save(out.rsplit(".", 1)[0] + "_view.jpg", quality=92)
print("graded", out)
