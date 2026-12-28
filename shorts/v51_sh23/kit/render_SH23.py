"""SH23 RTX kit: render all frames on the GPU (resumable), then assemble out/SH23.mp4 (H.264 + AAC) in Blender's VSE.
run:  blender -b --factory-startup -P render_SH23.py [-- SPP]      (all paths are relative to this kit folder)"""
import sys, os, time, json
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, "engine"))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SPP = int(argv[0]) if argv else 48
ONLY = argv[1] if len(argv) > 1 else None          # e.g. "frames=1,300" (test) ; default all
W, H = (int(argv[2]), int(argv[3])) if len(argv) > 3 else (1080, 1920)
import bpy
import sh23
from core import S, setup_render
FR = os.path.join(K, "frames"); OUT = os.path.join(K, "out"); os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def gpu():
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return "CPU"
    for dev in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = dev; prefs.refresh_devices()
            devs = [d for d in prefs.devices if d.type == dev]
            if devs:
                for d in prefs.devices: d.use = (d.type == dev)
                return dev
        except Exception:
            continue
    return "CPU"

frames = sh23.frame_list(ONLY or "all")
todo = [f for f in frames if not (os.path.exists(os.path.join(FR, "f%04d.png" % f)) and os.path.getsize(os.path.join(FR, "f%04d.png" % f)) > 1000)]
print("SH23: %d frames, %d still to render" % (len(frames), len(todo)), flush=True)
if todo:
    sh23.build_scene()
    setup_render(W, H, SPP, 1, sh23.N, motion_blur=0.25)
    s = S()
    try: s.render.motion_blur_position = "START"
    except Exception: pass
    dev = gpu()
    s.cycles.device = "GPU" if dev != "CPU" else "CPU"
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02; s.cycles.adaptive_min_samples = 16
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    try: s.cycles.denoising_use_gpu = True
    except Exception: pass
    print("device:", dev, "spp:", SPP, flush=True)
    t0 = time.time()
    for i, f in enumerate(todo):
        p = os.path.join(FR, "f%04d.png" % f); tmp = p[:-4] + "_tmp.png"
        s.frame_set(f); s.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        os.replace(tmp, p)
        el = time.time() - t0
        print("frame %d  (%d/%d)  %.1fs/frame  ETA %.0f min" % (f, i + 1, len(todo), el / (i + 1), el / (i + 1) * (len(todo) - i - 1) / 60), flush=True)
if ONLY and not os.environ.get("SH23_ASSEMBLE"):
    print("test mode: no assembly"); sys.exit(0)

# ---------------- assemble in the VSE (no external ffmpeg needed)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; N = sh23.N; sc.frame_start = 1; sc.frame_end = N
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 100
sed = sc.sequence_editor_create(); SQ = sed.strips if hasattr(sed, "strips") else sed.sequences
files = sorted(f for f in os.listdir(FR) if f.startswith("f") and f.endswith(".png") and "_tmp" not in f)
have = set(files); miss = [f for f in range(1, N + 1) if "f%04d.png" % f not in have]
if miss: print("WARNING missing frames (filled with the previous frame):", miss[:20], "total", len(miss))
seq, last = [], files[0]
for f in range(1, N + 1):
    if "f%04d.png" % f in have: last = "f%04d.png" % f
    seq.append(last)
st = SQ.new_image("frames", os.path.join(FR, seq[0]), 1, 1)
for f in seq[1:]: st.elements.append(f)
st.frame_final_duration = N
try:
    st.transform.scale_x = 1080 / st.elements[0].orig_width; st.transform.scale_y = 1920 / st.elements[0].orig_height
except Exception: pass
for i, o in enumerate(json.load(open(os.path.join(K, "overlays", "overlays.json")))):
    ov = SQ.new_image(o["img"], os.path.join(K, "overlays", o["img"]), 3 + i % 2, o["f0"])
    ov.frame_final_duration = o["f1"] - o["f0"]; ov.blend_type = "ALPHA_OVER"
    for ff, v in ((o["f0"], 0.0), (o["f0"] + 4, 1.0), (o["f1"] - 4, 1.0), (o["f1"], 0.0)):
        ov.blend_alpha = v; ov.keyframe_insert("blend_alpha", frame=ff)
SQ.new_sound("audio", os.path.join(K, "SH23_audio.ogg"), 6, 1)
r = sc.render
try: r.image_settings.media_type = "VIDEO"
except Exception: pass
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"
r.ffmpeg.gopsize = 48; r.ffmpeg.max_b_frames = 0
r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_channels = "STEREO"; r.ffmpeg.audio_mixrate = 44100
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
r.filepath = os.path.join(OUT, "SH23.mp4")
bpy.ops.render.render(animation=True)
print("VIDEO DONE:", r.filepath)
