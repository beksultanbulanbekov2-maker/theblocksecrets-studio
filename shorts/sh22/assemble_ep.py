"""Blender-only assembly (VSE): frames + post FX (glow, grade, vignette) + subtitles/titles + soundtrack -> MP4 H.264/AAC.
usage: blender -b --factory-startup -P assemble_ep.py -- FRAMES_DIR OUT.mp4 W H [last_frame]"""
import bpy, sys, os, json
argv = sys.argv[sys.argv.index("--") + 1:]
FR, OUT, W, H = argv[0], argv[1], int(argv[2]), int(argv[3])
K = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(K, "timeline.json")))
END = int(argv[4]) if len(argv) > 4 else TL["frames"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = END
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sed = sc.sequence_editor_create(); S = sed.strips if hasattr(sed, "strips") else sed.sequences

files = sorted(f for f in os.listdir(FR) if f.endswith(".png"))[:END]
missing = [i for i in range(1, END + 1) if "f%05d.png" % i not in set(files)]
if missing: print("WARNING: missing frames", missing[:20], "... total", len(missing))
st = S.new_image("frames", os.path.join(FR, files[0]), 1, 1)
for f in files[1:]: st.elements.append(f)
st.frame_final_duration = len(files)
try:
    st.transform.scale_x = W / st.elements[0].orig_width; st.transform.scale_y = H / st.elements[0].orig_height
except Exception: pass
# ---- post FX (MC GAME LOOK 2026-12-26: user wants NO filters -> grade/glow/vignette muted)
try:
    assert os.environ.get("MC_GRADE") == "1"
    cb = st.modifiers.new("grade", "COLOR_BALANCE"); cb.color_balance.lift = (0.97, 0.99, 1.04); cb.color_balance.gain = (1.09, 1.01, 0.88); cb.color_balance.gamma = (1.0, 1.0, 1.02)
    bc = st.modifiers.new("contrast", "BRIGHT_CONTRAST"); bc.contrast = 6.0
    hs = st.modifiers.new("sat", "HUE_CORRECT")
    try:
        c = hs.curve_mapping.curves[1]
        for p in c.points: p.location = (p.location[0], 0.6)
        hs.curve_mapping.update()
    except Exception as ex: print("hue curve", ex)
except Exception as ex: print("modifiers failed", ex)
try:
    gl = S.new_effect("bloom", "GLOW", 2, frame_start=1, length=len(files), input1=st)
except TypeError:
    gl = S.new_effect("bloom", "GLOW", 2, frame_start=1, frame_end=len(files) + 1, seq1=st)
gl.threshold = 0.72; gl.clamp = 1.0; gl.boost_factor = 0.55; gl.blur_radius = max(6, W / 90); gl.quality = 5
try: gl.use_only_boost = False
except Exception: pass
def ov(img, ch, f0, f1, fade=6):
    s = S.new_image(img, os.path.join(K, "overlays", img), ch, f0)
    s.frame_final_duration = max(1, f1 - f0); s.blend_type = "ALPHA_OVER"
    if fade:
        for f, v in ((f0, 0), (f0 + fade, 1), (f1 - fade, 1), (f1, 0)): s.blend_alpha = v; s.keyframe_insert("blend_alpha", frame=f)
    try: s.transform.scale_x = W / s.elements[0].orig_width; s.transform.scale_y = H / s.elements[0].orig_height
    except Exception:
        try: s.transform.scale_x = W / 1080; s.transform.scale_y = H / 1920
        except Exception: pass
    return s
vg = ov("vignette.png", 3, 1, END + 1, 0)
if os.environ.get("MC_GRADE") != "1": vg.mute = True; gl.mute = True
for i, sb in enumerate(TL["subs"]):
    if sb["f0"] <= END: ov(sb["img"], 4 + i % 2, sb["f0"], min(sb["f1"], END + 1), 4)
for o in TL["overlays"]:
    if o["f0"] > END: continue
    s_ = ov(o["img"], 6, o["f0"], min(o["f1"], END + 1), 2 if o.get("pop") else 8)
    if o.get("pop"):   # label slam: scale 1.6 -> 0.92 -> 1.0, offset keeps the text line in place (scale pivots at frame centre)
        try:
            bx, by = s_.transform.scale_x, s_.transform.scale_y; dy = H * (0.5 - float(o["pop"]) / 1920.0)
            for ff, k in ((o["f0"], 1.6), (o["f0"] + 3, 0.92), (o["f0"] + 5, 1.0)):
                s_.transform.scale_x = bx * k; s_.transform.scale_y = by * k; s_.transform.offset_y = -(k - 1.0) * dy
                s_.transform.keyframe_insert("scale_x", frame=ff); s_.transform.keyframe_insert("scale_y", frame=ff); s_.transform.keyframe_insert("offset_y", frame=ff)
        except Exception as ex: print("pop failed", ex)
for k, f in enumerate(TL["flash"]):
    if f > END: continue
    fl = S.new_effect(f"flash{k}", "COLOR", 7 + k % 2, frame_start=f, length=12) if True else None
    fl.color = (1, 1, 1); fl.blend_type = "ADD"
    for ff, v in ((f, 0.0), (f + 1, 0.85), (f + 12, 0.0)): fl.blend_alpha = v; fl.keyframe_insert("blend_alpha", frame=ff)
S.new_sound("soundtrack", os.path.join(K, "soundtrack.ogg"), 9, 1)
r = sc.render
try: r.image_settings.media_type = "VIDEO"
except Exception: pass
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.gopsize = 48
r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 256; r.ffmpeg.audio_channels = "STEREO"; r.ffmpeg.audio_mixrate = 44100
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
r.filepath = OUT
bpy.ops.render.render(animation=True)
print("VIDEO DONE:", OUT)
