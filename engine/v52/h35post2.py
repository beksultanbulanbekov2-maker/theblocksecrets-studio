"""H35 v2 horror grade: crushed blacks (keep subjects), desaturated cold teal/blue, cold contrast, fire = only warm colour,
bloom on lights, strong vignette, grain.  usage: python3 h35post2.py RAW OUT [exposure=1.0]"""
import sys, numpy as np
from PIL import Image, ImageFilter
raw, out = sys.argv[1], sys.argv[2]; ex = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
a = np.asarray(Image.open(raw).convert("RGB")).astype(np.float32) / 255.0 * ex; h, w, _ = a.shape
lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])[..., None]
warm = np.clip((a[..., 0:1] - a[..., 2:3]) * 2.5 - 0.05, 0, 1) * np.clip(lum * 3, 0, 1)   # firelight mask
gray = np.repeat(lum, 3, axis=2)
cold = gray * 0.55 + a * 0.45                                             # desaturate
cold = cold * np.array([0.80, 0.95, 1.10])                                # teal/blue
g = cold * (1 - warm) + a * np.array([1.05, 0.95, 0.85]) * warm             # fire keeps colour
# cold contrast + crushed blacks (toe), protect highlights
g = np.clip(g, 0, 1); g = np.clip((g - 0.025) / 0.975, 0, 1); g = g ** 1.18
g = g * (1 + 0.25 * np.clip(g - 0.35, 0, 1))
br = np.clip((g - 0.5) * 2.0, 0, 1); bi = Image.fromarray((br * 255).astype(np.uint8))
b1 = np.asarray(bi.filter(ImageFilter.GaussianBlur(w / 180))).astype(np.float32) / 255
b2 = np.asarray(bi.filter(ImageFilter.GaussianBlur(w / 45))).astype(np.float32) / 255
g = 1 - (1 - np.clip(g, 0, 1)) * (1 - 0.45 * b1) * (1 - 0.3 * b2)
yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
g = g * np.clip(1 - 0.85 * np.clip(d - 0.35, 0, 1.2) ** 1.5, 0.08, 1)[..., None]
rng = np.random.default_rng(11); n = rng.normal(0, 0.03, (h, w, 1))
g = np.clip(g + n * (0.5 + 0.5 * (1 - g.mean(axis=2, keepdims=True))), 0, 1)
o = Image.fromarray((g * 255 + 0.5).astype(np.uint8)); o.save(out)
o.resize((1280, int(1280 * h / w)), Image.LANCZOS).save(out.rsplit(".", 1)[0] + "_view.jpg", quality=92)
print("graded", out)
