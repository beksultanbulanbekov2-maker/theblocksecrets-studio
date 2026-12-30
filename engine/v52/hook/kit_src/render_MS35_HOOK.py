"""MS35 HOOK TEST - RTX kit renderer (run by RENDER_MS35_HOOK_TEST.bat):
    blender -b --factory-startup -P render_MS35_HOOK.py -- [W H SPP] [frames=a-b] [noassemble]
1) renders every missing frame to frames/f0001.png ... f0216.png (resumable: finished PNGs are skipped)
   GPU OptiX -> CUDA -> HIP -> oneAPI -> Metal -> CPU, 1920x1080, 64 samples adaptive + OpenImageDenoise, motion blur,
   cold horror grade in the compositor (part of every frame)
2) builds out/MS35_HOOK_TEST.mp4 (H.264 + AAC, 240 frames = 10.0 s) in Blender's sequencer:
   fade-in from black, frames 1-216, black 217-240 with the caption "NEXT MORNING...", soundtrack.
All paths are relative to this folder."""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
nums = [a for a in argv if a.isdigit()]
W, H, SPP = (int(nums[0]), int(nums[1]), int(nums[2])) if len(nums) >= 3 else (1920, 1080, 64)
FR = None
for a in argv:
    if a.startswith("frames="):
        FR = set()
        for part in a.split("=", 1)[1].split(","):
            if "-" in part:
                x, y = part.split("-"); FR.update(range(int(x), int(y) + 1))
            else:
                FR.add(int(part))
ASSEMBLE = "noassemble" not in argv
FRAMES = os.path.join(HERE, "frames"); OUT = os.path.join(HERE, "out")
os.makedirs(FRAMES, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FPS = 24; N_REND = 216; N_TOTAL = 240
CAP_IN, CAP_OUT = 222, 240
LOG = open(os.path.join(HERE, "render_log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def use_gpu(scene):
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return "CPU"
    for typ in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = typ
        except Exception:
            continue
        try:
            prefs.refresh_devices()
        except Exception:
            try: prefs.get_devices()
            except Exception: pass
        devs = [d for d in prefs.devices if d.type == typ]
        if devs:
            for d in prefs.devices:
                d.use = (d.type == typ)
            scene.cycles.device = "GPU"
            return typ + " (" + ", ".join(d.name for d in devs) + ")"
    scene.cycles.device = "CPU"
    return "CPU"


def frame_ok(p):
    return os.path.exists(p) and os.path.getsize(p) > 2000


def render_all():
    todo = [f for f in range(1, N_REND + 1) if (FR is None or f in FR) and not frame_ok(os.path.join(FRAMES, "f%04d.png" % f))]
    if not todo:
        log("all frames already rendered"); return
    import hook
    t0 = time.time(); hook.build_scene(); hook.setup(W, H, SPP)
    sc = bpy.context.scene
    dev = use_gpu(sc)
    sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    try: sc.cycles.denoising_use_gpu = True
    except Exception: pass
    log("scene built in %.1fs, device %s, %d frames to render" % (time.time() - t0, dev, len(todo)))
    done0 = time.time()
    for i, f in enumerate(todo):
        p = os.path.join(FRAMES, "f%04d.png" % f); tmp = os.path.join(FRAMES, "_tmp_%04d.png" % f)
        t1 = time.time(); sc.frame_set(f); sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        if os.path.exists(tmp):
            os.replace(tmp, p)
        log("FRAME %04d/%d  %.1fs" % (f, N_REND, time.time() - t1))
    log("render pass done, %d frames in %.1f min" % (len(todo), (time.time() - done0) / 60))


def assemble():
    names = ["f%04d.png" % g for g in range(1, N_REND + 1)]
    missing = [x for x in names if not frame_ok(os.path.join(FRAMES, x))]
    if missing:
        log("NOT assembling: %d frames missing (first %s). Run the bat again to finish them." % (len(missing), missing[0]))
        return False
    sc = bpy.data.scenes.new("MS35_HOOK_EDIT")
    sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N_TOTAL
    ed = sc.sequence_editor_create()
    strips = ed.strips if hasattr(ed, "strips") else ed.sequences
    def new_img(name, path, ch, start):
        try: return strips.new_image(name, path, channel=ch, frame_start=start, fit_method="FIT")
        except TypeError: return strips.new_image(name, path, channel=ch, frame_start=start)
    base = new_img("frames", os.path.join(FRAMES, names[0]), 1, 1)
    for x in names[1:]:
        base.elements.append(x)
    def color(name, ch, start, length):
        try: return strips.new_effect(name, "COLOR", channel=ch, frame_start=start, length=length)            # Blender 5.x
        except TypeError: return strips.new_effect(name, "COLOR", channel=ch, frame_start=start, frame_end=start + length)  # 4.x
    blk = color("black_end", 2, N_REND + 1, N_TOTAL - N_REND)
    blk.color = (0, 0, 0)
    fin = color("fade_in", 3, 1, 14)
    fin.color = (0, 0, 0); fin.blend_type = "ALPHA_OVER"
    for f, a in ((1, 1.0), (4, 1.0), (14, 0.0)):
        fin.blend_alpha = a; fin.keyframe_insert("blend_alpha", frame=f)
    cap = new_img("caption", os.path.join(HERE, "overlays", "caption_next_morning.png"), 4, CAP_IN)
    cap.frame_final_duration = CAP_OUT - CAP_IN + 1; cap.blend_type = "ALPHA_OVER"
    for f, a in ((CAP_IN, 0.0), (CAP_IN + 6, 1.0), (CAP_OUT, 1.0)):
        cap.blend_alpha = a; cap.keyframe_insert("blend_alpha", frame=f)
    strips.new_sound("audio", os.path.join(HERE, "MS35_HOOK_audio.ogg"), channel=5, frame_start=1)
    r = sc.render
    try: r.image_settings.media_type = "VIDEO"
    except Exception: pass
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.gopsize = 48
    try: r.ffmpeg.max_b_frames = 0; r.ffmpeg.use_max_b_frames = True
    except Exception: pass
    r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_mixrate = 48000; r.ffmpeg.audio_channels = "STEREO"
    sc.view_settings.view_transform = "Standard"
    try: sc.view_settings.look = "None"
    except Exception: pass
    r.use_sequencer = True; r.use_compositing = False
    r.filepath = os.path.join(OUT, "MS35_HOOK_TEST.mp4")
    log("assembling", r.filepath)
    bpy.ops.render.render(animation=True, scene=sc.name)
    log("DONE ->", os.path.join(OUT, "MS35_HOOK_TEST.mp4"))
    return True


if __name__ == "__main__":
    log("=== MS35 hook kit start", time.strftime("%Y-%m-%d %H:%M:%S"), "blender", bpy.app.version_string, "res", W, H, "spp", SPP)
    render_all()
    if ASSEMBLE and FR is None:
        assemble()
