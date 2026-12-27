#!/bin/bash
# usage: qc_video.sh VIDEO FRAMESDIR OUTDIR
V=$1; F=$2; O=$3; mkdir -p $O
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames,codec_name,pix_fmt -of default=nw=1 "$V"
ffprobe -v error -show_entries format=duration -of default=nw=1 "$V"
echo "--- blackdetect"; ffmpeg -v info -i "$V" -vf blackdetect=d=0.04:pix_th=0.10 -an -f null - 2>&1 | grep -c black_start
echo "--- freezedetect (>=0.5s)"; ffmpeg -v info -i "$V" -vf freezedetect=n=0.001:d=0.5 -an -f null - 2>&1 | grep freeze_ || echo none
python3 - "$F" "$O" <<'PY'
import sys, glob
from PIL import Image, ImageDraw
F, O = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(F + "/f*.png"))
sel = fs[::6]
w, h = 216, 384; cols = 7
rows = (len(sel) + cols - 1) // cols
S = Image.new("RGB", (cols * w, rows * (h + 18)), (20, 20, 20)); d = ImageDraw.Draw(S)
for i, p in enumerate(sel):
    im = Image.open(p).convert("RGB").resize((w, h)); x, y = (i % cols) * w, (i // cols) * (h + 18)
    S.paste(im, (x, y + 18)); d.text((x + 4, y + 2), p[-9:-4], fill=(255, 255, 0))
S.save(O + "/contact_every6.jpg", quality=88); print("contact sheet", len(sel), "frames")
PY
