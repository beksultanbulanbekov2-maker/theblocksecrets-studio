"""SH22 RTX kit: render all frames on the GPU (resumable), then assemble out/SH22.mp4 (H.264 + AAC) in Blender's VSE.
run: blender -b --factory-startup -P render_SH22.py [-- SPP W H [frames=A-B]]"""
import bpy, sys, os, time
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SPP = int(argv[0]) if len(argv) > 0 else 48
W = int(argv[1]) if len(argv) > 1 else 1080
H = int(argv[2]) if len(argv) > 2 else 1920
FR = os.path.join(K, "frames"); OUT = os.path.join(K, "out"); os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)
import sh22
from core import S, setup_render
N = sh22.N
frames = list(range(1, N + 1))
if len(argv) > 3 and argv[3].startswith("frames="):
    a, b = argv[3].split("=")[1].split("-"); frames = list(range(int(a), int(b) + 1))
todo = [f for f in frames if not (os.path.exists(os.path.join(FR, "f%04d.png" % f)) and os.path.getsize(os.path.join(FR, "f%04d.png" % f)) > 1000)]


def use_gpu():
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return "CPU"
    for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            pr.compute_device_type = t
            pr.get_devices()
            devs = [d for d in pr.devices if d.type == t]
            if devs:
                for d in pr.devices: d.use = (d.type == t)
                S().cycles.device = "GPU"
                return t + ": " + ", ".join(d.name for d in devs)
        except Exception:
            continue
    S().cycles.device = "CPU"
    return "CPU (no supported GPU found)"


if todo:
    print("SH22: building scene ...", flush=True)
    sh22.build_scene()
    setup_render(W, H, SPP, 1, N, motion_blur=0.25)
    s = S(); s.render.motion_blur_position = "START"
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02; s.cycles.adaptive_min_samples = 16
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    try: s.cycles.denoising_use_gpu = True
    except Exception: pass
    print("SH22 device:", use_gpu(), flush=True)
    t_all = time.time()
    for i, f in enumerate(todo):
        p = os.path.join(FR, "f%04d.png" % f)
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        t0 = time.time(); s.frame_set(f); s.render.filepath = p + ".tmp.png"
        bpy.ops.render.render(write_still=True)
        os.replace(p + ".tmp.png", p)      # a frame only counts when it is completely written
        el = time.time() - t_all
        print("SH22 frame %d  (%d/%d)  %.1fs   ETA %.0f min" % (f, i + 1, len(todo), time.time() - t0, el / (i + 1) * (len(todo) - i - 1) / 60), flush=True)

# ------------------------------------------------------------------ assemble (VSE)
missing = [f for f in range(1, N + 1) if not os.path.exists(os.path.join(FR, "f%04d.png" % f))]
if missing:
    if frames == list(range(1, N + 1)):
        print("SH22: missing frames", missing[:10], "- run again to finish them"); sys.exit(1)
    print("SH22: partial run done (%d frames still missing, no MP4 yet)" % len(missing)); sys.exit(0)
print("SH22: assembling MP4 ...", flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = N
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 100
ed = sc.sequence_editor_create(); SQ = ed.strips if hasattr(ed, "strips") else ed.sequences
st = SQ.new_image("frames", os.path.join(FR, "f0001.png"), 1, 1)
for f in range(2, N + 1): st.elements.append("f%04d.png" % f)
st.frame_final_duration = N
try:
    sx = 1080 / st.elements[0].orig_width; sy = 1920 / st.elements[0].orig_height
    if abs(sx - 1) > 1e-3: st.transform.scale_x = sx; st.transform.scale_y = sy
except Exception: pass
for (img, f0, f1) in sh22.TEXTS:
    o = SQ.new_image(img, os.path.join(K, "overlays", img + ".png"), 3, f0)
    o.frame_final_duration = f1 - f0 + 1; o.blend_type = "ALPHA_OVER"
    for f, v in ((f0, 0.0), (f0 + 3, 1.0), (f1 - 2, 1.0), (f1 + 1, 0.0 if f1 < N else 1.0)):
        o.blend_alpha = v; o.keyframe_insert("blend_alpha", frame=f)
SQ.new_sound("audio", os.path.join(K, "SH22_audio.ogg"), 5, 1)
r = sc.render
try: r.image_settings.media_type = "VIDEO"
except Exception: pass
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"
r.ffmpeg.gopsize = 48
r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_channels = "STEREO"; r.ffmpeg.audio_mixrate = 44100
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
tmp = os.path.join(OUT, "SH22_writing.mp4"); final = os.path.join(OUT, "SH22.mp4")
r.filepath = tmp
bpy.ops.render.render(animation=True)
cand = [os.path.join(OUT, x) for x in os.listdir(OUT) if x.startswith("SH22_writing")]
if cand:
    if os.path.exists(final): os.remove(final)
    os.replace(cand[0], final)
print("SH22 VIDEO DONE:", final, flush=True)
