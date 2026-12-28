"""SH21 RTX kit renderer (run by RENDER_SH21.bat):  blender -b -P render_SH21.py -- [W H SPP] [frames=a-b] [noassemble]
1) renders every missing frame to frames/f0001.png ... f0828.png (resumable: finished PNGs are skipped)
   GPU OptiX -> CUDA -> HIP -> oneAPI -> Metal -> CPU, 1080x1920, 48 spp, adaptive sampling, OpenImageDenoise
2) assembles out/SH21.mp4 (H.264 + AAC) in Blender's sequencer: frames + caption overlays + soundtrack
All paths are relative to this folder."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
nums = [a for a in argv if a.isdigit()]
W, H, SPP = (int(nums[0]), int(nums[1]), int(nums[2])) if len(nums) >= 3 else (1080, 1920, 48)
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
FPS = 24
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
    import sh21
    total = sum(n for _, n in sh21.SHOTS); done0 = time.time(); count = 0
    for nm, n in sh21.SHOTS:
        o = sh21.OFF[nm]
        todo = [f for f in range(1, n + 1) if (FR is None or (o + f) in FR) and not frame_ok(os.path.join(FRAMES, "f%04d.png" % (o + f)))]
        if not todo:
            continue
        sh21.build_shot(nm)
        sh21.setup_render(W, H, SPP, 1, n, motion_blur=sh21.MB)
        sc = bpy.context.scene
        dev = use_gpu(sc)
        sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
        sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
        try: sc.cycles.denoising_use_gpu = True
        except Exception: pass
        sc.render.threads_mode = "AUTO"
        log("shot", nm, "frames", len(todo), "device", dev)
        for f in todo:
            g = o + f; p = os.path.join(FRAMES, "f%04d.png" % g); tmp = os.path.join(FRAMES, "_tmp_%04d.png" % g)
            t0 = time.time(); sc.frame_set(f); sc.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            if os.path.exists(tmp):
                os.replace(tmp, p)
            count += 1
            log("FRAME %04d/%d  %.1fs" % (g, total, time.time() - t0))
    log("render pass done, %d new frames in %.1f min" % (count, (time.time() - done0) / 60))


def assemble():
    names = ["f%04d.png" % g for g in range(1, 829)]
    missing = [x for x in names if not frame_ok(os.path.join(FRAMES, x))]
    if missing:
        log("NOT assembling: %d frames missing (first %s). Run RENDER_SH21.bat again to finish them." % (len(missing), missing[0]))
        return False
    sc = bpy.data.scenes.new("SH21_EDIT")
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 100
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = 828
    ed = sc.sequence_editor_create()
    strips = ed.strips if hasattr(ed, "strips") else ed.sequences
    def new_img(name, path, ch, start):
        try: return strips.new_image(name, path, channel=ch, frame_start=start, fit_method="FIT")
        except TypeError: return strips.new_image(name, path, channel=ch, frame_start=start)
    base = new_img("frames", os.path.join(FRAMES, names[0]), 1, 1)
    for x in names[1:]:
        base.elements.append(x)
    ov = json.load(open(os.path.join(HERE, "overlays", "overlays.json")))
    for i, (start, length, fn) in enumerate(ov):
        s = new_img("ov%03d" % i, os.path.join(HERE, "overlays", fn), 2, start)
        s.frame_final_duration = length
        s.blend_type = "ALPHA_OVER"
    snd = strips.new_sound("audio", os.path.join(HERE, "SH21_audio.ogg"), channel=3, frame_start=1)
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
    r.filepath = os.path.join(OUT, "SH21.mp4")
    log("assembling", r.filepath)
    bpy.ops.render.render(animation=True, scene=sc.name)
    log("DONE ->", os.path.join(OUT, "SH21.mp4"))
    return True


if __name__ == "__main__":
    log("=== SH21 kit start", time.strftime("%Y-%m-%d %H:%M:%S"), "blender", bpy.app.version_string, "res", W, H, "spp", SPP)
    render_all()
    if ASSEMBLE and FR is None:
        assemble()
