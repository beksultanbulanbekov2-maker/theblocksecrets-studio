"""MS35 assembler: PNG frames (global names) -> MP4 with fades, captions (LuckiestGuy text strips) and soundtrack.
usage (bpy): python assemble.py -- --shots 001-008 [--dir frames/preview] [--out out.mp4] [--audio FILE.wav|ogg]
Every frame of the range must exist (render it first). Audio (optional) is placed at global frame 0 -> trimmed to the range."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C
import bpy
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {argv[i][2:]: argv[i + 1] for i in range(0, len(argv) - 1, 2) if argv[i].startswith("--")}
C.load_acts()
ids = C.expand(opt.get("shots", "H"))
g0, g1 = C.SHOT[ids[0]]["start"], C.SHOT[ids[-1]]["end"]
d = os.path.abspath(opt.get("dir", os.path.join(HERE, "frames", "preview")))
out = os.path.abspath(opt.get("out", os.path.join(HERE, "out", "MS35_%s-%s.mp4" % (ids[0], ids[-1]))))
os.makedirs(os.path.dirname(out), exist_ok=True)
names = ["g%05d.png" % g for g in range(g0, g1 + 1)]
miss = [x for x in names if not os.path.exists(os.path.join(d, x))]
if miss: print("MISSING %d frames, first %s" % (len(miss), miss[0])); sys.exit(1)
im0 = bpy.data.images.load(os.path.join(d, names[0])); W, H = im0.size; bpy.data.images.remove(im0)
sc = bpy.data.scenes.new("MS35_EDIT"); n = g1 - g0 + 1
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.fps = C.FPS; sc.frame_start = 1; sc.frame_end = n
ed = sc.sequence_editor_create(); strips = ed.strips if hasattr(ed, "strips") else ed.sequences
try: base = strips.new_image("frames", os.path.join(d, names[0]), channel=1, frame_start=1, fit_method="FIT")
except TypeError: base = strips.new_image("frames", os.path.join(d, names[0]), channel=1, frame_start=1)
for x in names[1:]: base.elements.append(x)


def effect(name, typ, ch, start, length):
    try: return strips.new_effect(name, typ, channel=ch, frame_start=start, length=length)
    except TypeError: return strips.new_effect(name, typ, channel=ch, frame_start=start, frame_end=start + length)


ch = 2
for fd in C.FADES:                                        # fades from/to black
    s = C.SHOT[fd["shot"]]
    if not (g0 <= s["start"] <= g1): continue
    st = (s["start"] if fd["mode"] == "in" else s["end"] - fd["frames"] + 1) - g0 + 1
    e = effect("fade_" + fd["shot"], "COLOR", ch, st, fd["frames"] + (3 if fd["mode"] == "in" else 0)); ch += 1
    e.color = (0, 0, 0); e.blend_type = "ALPHA_OVER"
    ks = ((st, 1.0), (st + 3, 1.0), (st + 3 + fd["frames"], 0.0)) if fd["mode"] == "in" else ((st, 0.0), (st + fd["frames"] - 1, 1.0))
    for f, a in ks: e.blend_alpha = a; e.keyframe_insert("blend_alpha", frame=f)
font = os.path.join(HERE, "assets", "LuckiestGuy.ttf")
fnt = bpy.data.fonts.load(font) if os.path.exists(font) else None
for c in C.overlay_captions():                            # captions (non-diegetic only)
    if c["end"] < g0 or c["start"] > g1: continue
    a = max(c["start"], g0) - g0 + 1; b = min(c["end"], g1) - g0 + 1
    t = effect("cap_" + c["shot"], "TEXT", ch, a, b - a + 1); ch += 1
    t.text = c["text"]; t.font_size = int(H * 0.085); t.color = (0.93, 0.95, 1.0, 1.0)
    if fnt: t.font = fnt
    t.use_shadow = True
    try: t.shadow_color = (0, 0, 0, 1)
    except Exception: pass
    t.location = (0.5, 0.5 if c["pos"] == "center" else 0.14)
    try: t.alignment_x = "CENTER"; t.anchor_x = "CENTER"; t.anchor_y = "CENTER"
    except Exception: pass
    t.blend_type = "ALPHA_OVER"
    for f, al in ((a, 0.0), (a + 6, 1.0), (b, 1.0)): t.blend_alpha = al; t.keyframe_insert("blend_alpha", frame=f)
au = opt.get("audio")
if au and os.path.exists(au):
    snd = strips.new_sound("audio", au, channel=ch, frame_start=1 - g0)
r = sc.render
try: r.image_settings.media_type = "VIDEO"
except Exception: pass
r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.gopsize = 48
try: r.ffmpeg.max_b_frames = 0; r.ffmpeg.use_max_b_frames = True
except Exception: pass
r.ffmpeg.audio_codec = "AAC" if au else "NONE"; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_mixrate = 48000
sc.view_settings.view_transform = "Standard"
r.use_sequencer = True; r.use_compositing = False; r.filepath = out
bpy.ops.render.render(animation=True, scene=sc.name)
print("ASSEMBLED", out, n, "frames")
