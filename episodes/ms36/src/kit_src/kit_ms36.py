"""MS36 HOOK TEST kit driver (run by RENDER_MS36_HOOK.bat / QUICK_TEST.bat through Blender 4.2+ / 5.x):
    blender -b --factory-startup --python-exit-code 3 -P engine/kit_ms36.py -- render     -> renders the missing frames of ONE block, then exits
    blender -b ... -- assemble    -> out/MS36_HOOK_TEST.mp4 (+ out/MS36_HOOK_TEST_backup.mkv) with sound + captions
    blender -b ... -- quicktest I -> test/qt_*.png (test frame I of 3, final settings)
    blender -b ... -- status      -> prints how many frames are done
Every result is also written to render_status.txt (one word: MORE / DONE / ASSEMBLED / QUICKTEST_OK / ERROR ...), which the bat reads.
Frames: frames/g00000.png ... g00239.png (global frame numbers = the first 10 s of MS36). A frame counts as done only if it is
a complete PNG (signature + IEND) with the right size, so a frame cut off by a crash or a restart is rendered again.
Scene code: engine/ms36 (acts/sets/vfx/cast) + engine/v52 (engine). All paths are relative to the kit folder.
Sound: MS36_hook_audio.ogg (final hook mix) if present, else MS36_music_hook.ogg (music only).
Test-only environment overrides (the bat never sets them):
    MS36_KIT_RES=WxHxSPP   e.g. 320x180x2       MS36_KIT_FRAMES=a-b,c,...  restrict the global frames
    MS36_KIT_DEVICE=CPU    force CPU (the bat sets this itself only after repeated GPU crashes)"""
import sys, os, time, struct

ENG = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(ENG)
MS36 = os.path.join(ENG, "ms36")
sys.path.insert(0, MS36)
os.environ.setdefault("MS36_OCCQC", "0")          # build-time QC warnings only (no effect on the picture) -> skip on the laptop
import bpy

FRAMES = os.path.join(KIT, "frames"); OUT = os.path.join(KIT, "out"); TEST = os.path.join(KIT, "test")
STATUS = os.path.join(KIT, "render_status.txt")
for d in (FRAMES, OUT): os.makedirs(d, exist_ok=True)
LOG = open(os.path.join(KIT, "render_log.txt"), "a", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def title(txt):
    try:
        import ctypes; ctypes.windll.kernel32.SetConsoleTitleW(txt)     # Windows console title = live progress
    except Exception: pass


def status(word):
    with open(STATUS, "w") as f: f.write(word)
    log("STATUS", word)


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "render"
if os.path.exists(STATUS) and MODE != "status": os.remove(STATUS)

if bpy.app.version < (4, 2, 0):
    log("ERROR: Blender %s is too old. Install Blender 4.2 or newer (5.2 recommended) from blender.org." % bpy.app.version_string)
    status("ERROR_OLD_BLENDER"); sys.exit(0)

import common as C
C.load_acts()

W, H, SPP = 1920, 1080, 32                       # FINAL: 32 spp adaptive + OIDN (A/B-tested vs 64 spp: no visible difference, ~25-30% faster)
if os.environ.get("MS36_KIT_RES"):
    W, H, SPP = (int(x) for x in os.environ["MS36_KIT_RES"].lower().split("x"))
HOOK_G0, HOOK_G1 = 0, 239                         # the 10-second hook test: shots 001-004 + the first 2 s of shot 005
G_ALL = list(range(HOOK_G0, HOOK_G1 + 1))
N_TOTAL = len(G_ALL)                             # 240
RESTRICT = None
if os.environ.get("MS36_KIT_FRAMES"):
    RESTRICT = set()
    for part in os.environ["MS36_KIT_FRAMES"].split(","):
        part = part.strip()
        if not part: continue
        if "-" in part: a, b = part.split("-"); RESTRICT.update(range(int(a), int(b) + 1))
        else: RESTRICT.add(int(part))
TARGET = [g for g in G_ALL if RESTRICT is None or g in RESTRICT]


def fpath(g): return os.path.join(FRAMES, "g%05d.png" % g)


def png_ok(p, w=None, h=None):
    """complete PNG (signature + IHDR size + IEND at the end)"""
    try:
        n = os.path.getsize(p)
        if n < 100: return False
        with open(p, "rb") as f:
            head = f.read(24); f.seek(n - 12); tail = f.read(12)
        if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR" or tail[4:8] != b"IEND": return False
        pw, ph = struct.unpack(">II", head[16:24])
        return (w is None or pw == w) and (h is None or ph == h)
    except Exception:
        return False


def fmt_t(s):
    s = int(max(0, s)); d, s = divmod(s, 86400); h, s = divmod(s, 3600); m, s = divmod(s, 60)
    return ("%dd %02dh %02dm" % (d, h, m)) if d else ("%dh %02dm" % (h, m)) if h else ("%dm %02ds" % (m, s))


def use_gpu(sc):
    if os.environ.get("MS36_KIT_DEVICE", "").upper() == "CPU":
        sc.cycles.device = "CPU"; return "CPU (forced)"
    try: prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception: return "CPU"
    for typ in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try: prefs.compute_device_type = typ
        except Exception: continue
        try: prefs.refresh_devices()
        except Exception:
            try: prefs.get_devices()
            except Exception: pass
        devs = [d for d in prefs.devices if d.type == typ]
        if devs:
            for d in prefs.devices: d.use = (d.type == typ)
            sc.cycles.device = "GPU"; return typ + " (" + ", ".join(d.name for d in devs) + ")"
    sc.cycles.device = "CPU"; return "CPU (no GPU found)"


def final_settings(sc):
    sc.cycles.adaptive_threshold = 0.04       # A/B-tested on g09704 + g11472 at 1080p: visually identical to 0.02 after OIDN
    sc.cycles.volume_step_rate = 3.0          # fog volumes: 1.5 -> 3.0, same look, faster
    sc.cycles.samples = SPP; sc.cycles.use_denoising = True       # render.py final: 64 spp (adaptive) + OpenImageDenoise
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    try: sc.cycles.denoising_use_gpu = True
    except Exception: pass


def write_black(path, w, h):
    tmp = os.path.join(os.path.dirname(path), "_blk_" + os.path.basename(path))
    im = bpy.data.images.new("blk", w, h, alpha=False); im.pixels.foreach_set([0.0, 0.0, 0.0, 1.0] * (w * h))
    im.filepath_raw = tmp; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
    os.replace(tmp, path)


def render_frames(B, sc, todo, done0, t_start, nrend, label=None):
    """render local frames of a built block; returns frames rendered"""
    for g in todo:
        f = B.lf(g); p = fpath(g) if label is None else label(g); tmp = os.path.join(os.path.dirname(p), "_tmp_%05d.png" % g)
        t1 = time.time(); sc.frame_set(f); sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        if not os.path.exists(tmp): raise RuntimeError("Blender wrote no image for frame %d" % g)
        os.replace(tmp, p); nrend += 1
        if label is None:
            done = done0 + nrend; per = (time.time() - t_start) / nrend
            title("MS36 hook render  %d / %d frames  ETA %s  - keep this window open" % (done, len(TARGET), fmt_t(per * (len(TARGET) - done))))
            log("FRAME %5d / %d done | g%05d (shot %s) %.1fs | avg %.1fs/frame | ETA %s" % (
                done, len(TARGET), g, B.shot_at(f), time.time() - t1, per, fmt_t(per * (len(TARGET) - done))))
    return nrend


def mode_render():
    t_start = time.time()
    missing = [g for g in TARGET if not png_ok(fpath(g), W, H)]
    done0 = len(TARGET) - len(missing)
    log("=== MS36 hook render pass %s | Blender %s | %dx%d %d spp | %d / %d frames done, %d to go" % (
        time.strftime("%Y-%m-%d %H:%M:%S"), bpy.app.version_string, W, H, SPP, done0, len(TARGET), len(missing)))
    for x in os.listdir(FRAMES):                  # leftovers of a frame that was cut off by a crash / restart
        if x.startswith(("_tmp_", "_blk_")):
            try: os.remove(os.path.join(FRAMES, x))
            except Exception: pass
    if not missing: status("DONE"); return
    miss = set(missing)
    # black blocks (no scene): write them straight away
    for reg in C.BLOCKS:
        if reg["kind"] != "black": continue
        bs, be = C.SHOT[reg["shots"][0]]["start"], C.SHOT[reg["shots"][-1]]["end"]
        todo = [g for g in range(bs, be + 1) if g in miss]
        for g in todo: write_black(fpath(g), W, H); miss.discard(g)
        if todo: log(reg["name"], "black frames", len(todo)); done0 += len(todo)
    # first scene block that still has missing frames: build it (one block per Blender run -> memory stays bounded)
    for reg in C.BLOCKS:
        if reg["kind"] == "black": continue
        bs, be = C.SHOT[reg["shots"][0]]["start"], C.SHOT[reg["shots"][-1]]["end"]
        todo = [g for g in range(bs, be + 1) if g in miss]
        if not todo: continue
        t0 = time.time(); B = C.build_block(reg)
        C.setup_block_render(B, "final", W, H, SPP)
        sc = bpy.context.scene; dev = use_gpu(sc); final_settings(sc)
        log("block %s (shots %s-%s) built in %.1fs | device %s | %d frames to render" % (
            reg["name"], reg["shots"][0], reg["shots"][-1], time.time() - t0, dev, len(todo)))
        t_start = time.time()
        render_frames(B, sc, todo, done0, t_start, 0)
        for g in todo: miss.discard(g)
        break
    status("MORE" if miss else "DONE")


def mp4_ok(p):
    """top-level MP4 boxes add up to the file size and contain moov + mdat (a cut-off MP4 fails this)"""
    try:
        n = os.path.getsize(p); pos = 0; types = set()
        with open(p, "rb") as f:
            while pos < n:
                f.seek(pos); hd = f.read(16)
                if len(hd) < 8: return False
                sz, typ = struct.unpack(">I", hd[:4])[0], hd[4:8]
                if sz == 1: sz = struct.unpack(">Q", hd[8:16])[0]
                elif sz == 0: sz = n - pos
                if sz < 8: return False
                types.add(typ); pos += sz
        return pos == n and b"moov" in types and b"mdat" in types
    except Exception:
        return False


def mkv_ok(p):
    try:
        with open(p, "rb") as f: return f.read(4) == b"\x1a\x45\xdf\xa3" and os.path.getsize(p) > 100000
    except Exception:
        return False


def build_edit(dir_, g0, g1, audio):
    """the VSE edit, exactly as ms36/assemble.py builds it (fades, LuckiestGuy captions, soundtrack at global frame 0)"""
    names = ["g%05d.png" % g for g in range(g0, g1 + 1)]
    im0 = bpy.data.images.load(os.path.join(dir_, names[0])); Wf, Hf = im0.size; bpy.data.images.remove(im0)
    sc = bpy.data.scenes.new("MS36_EDIT"); n = g1 - g0 + 1
    sc.render.resolution_x = Wf; sc.render.resolution_y = Hf; sc.render.resolution_percentage = 100
    sc.render.fps = C.FPS; sc.render.fps_base = 1.0; sc.frame_start = 1; sc.frame_end = n
    ed = sc.sequence_editor_create(); strips = ed.strips if hasattr(ed, "strips") else ed.sequences
    try: base = strips.new_image("frames", os.path.join(dir_, names[0]), channel=1, frame_start=1, fit_method="FIT")
    except TypeError: base = strips.new_image("frames", os.path.join(dir_, names[0]), channel=1, frame_start=1)
    for x in names[1:]: base.elements.append(x)

    def effect(name, typ, ch, start, length):
        try: return strips.new_effect(name, typ, channel=ch, frame_start=start, length=length)
        except TypeError: return strips.new_effect(name, typ, channel=ch, frame_start=start, frame_end=start + length)

    ch = 2; nf = ncap = 0
    for fd in C.FADES:
        s = C.SHOT[fd["shot"]]
        if not (g0 <= s["start"] <= g1): continue
        st = (s["start"] if fd["mode"] == "in" else s["end"] - fd["frames"] + 1) - g0 + 1
        e = effect("fade_" + fd["shot"], "COLOR", ch, st, fd["frames"] + (3 if fd["mode"] == "in" else 0)); ch += 1
        e.color = (0, 0, 0); e.blend_type = "ALPHA_OVER"
        ks = ((st, 1.0), (st + 3, 1.0), (st + 3 + fd["frames"], 0.0)) if fd["mode"] == "in" else ((st, 0.0), (st + fd["frames"] - 1, 1.0))
        for f, a in ks: e.blend_alpha = a; e.keyframe_insert("blend_alpha", frame=f)
        nf += 1
    font = os.path.join(MS36, "assets", "LuckiestGuy.ttf")
    fnt = bpy.data.fonts.load(font) if os.path.exists(font) else None
    if fnt is None: log("WARNING: caption font missing, Blender's default font is used")
    for c in C.overlay_captions():
        if c["end"] < g0 or c["start"] > g1: continue
        a = max(c["start"], g0) - g0 + 1; b = min(c["end"], g1) - g0 + 1
        t = effect("cap_" + c["shot"], "TEXT", ch, a, b - a + 1); ch += 1
        t.text = c["text"]; t.font_size = int(Hf * 0.085); t.color = (0.93, 0.95, 1.0, 1.0)
        if fnt: t.font = fnt
        t.use_shadow = True
        try: t.shadow_color = (0, 0, 0, 1)
        except Exception: pass
        t.location = (0.5, 0.5 if c["pos"] == "center" else 0.14)
        try: t.alignment_x = "CENTER"; t.anchor_x = "CENTER"; t.anchor_y = "CENTER"
        except Exception: pass
        t.blend_type = "ALPHA_OVER"
        for f, al in ((a, 0.0), (a + 6, 1.0), (b, 1.0)): t.blend_alpha = al; t.keyframe_insert("blend_alpha", frame=f)
        ncap += 1
    if audio and os.path.exists(audio):
        strips.new_sound("audio", audio, channel=ch, frame_start=1 - g0)
    else: log("WARNING: soundtrack missing:", audio)
    log("edit: %d frames (%.2f s at %d fps), %d fades, %d captions, %dx%d" % (n, n / C.FPS, C.FPS, nf, ncap, Wf, Hf))
    return sc, n


def encode(sc, path_final, container):
    """render the edit to a temp name, then rename -> a half-written file never carries the final name"""
    r = sc.render
    try: r.image_settings.media_type = "VIDEO"
    except Exception: pass
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = container; r.ffmpeg.codec = "H264"
    r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.gopsize = 48
    try: r.ffmpeg.max_b_frames = 0; r.ffmpeg.use_max_b_frames = True
    except Exception: pass
    r.ffmpeg.audio_codec = "AAC"; r.ffmpeg.audio_bitrate = 192; r.ffmpeg.audio_mixrate = 48000
    try: r.ffmpeg.audio_channels = "STEREO"
    except Exception: pass
    sc.view_settings.view_transform = "Standard"
    try: sc.view_settings.look = "None"
    except Exception: pass
    r.use_sequencer = True; r.use_compositing = False
    try: r.use_file_extension = False
    except Exception: pass
    base, ext = os.path.splitext(path_final)
    tmp = base + "_INCOMPLETE" + ext
    before = set(os.listdir(OUT))
    for x in before:
        if "_INCOMPLETE" in x and x.endswith(ext):
            try: os.remove(os.path.join(OUT, x))
            except Exception: pass
    r.filepath = tmp
    log("encoding", container, "->", tmp, "(this takes a while; do not close the window)")
    t0 = time.time()
    bpy.ops.render.render(animation=True, scene=sc.name)
    cands = [os.path.join(OUT, x) for x in os.listdir(OUT) if "_INCOMPLETE" in x and x.endswith(ext)]
    if not cands: raise RuntimeError("Blender wrote no %s file" % container)
    got = max(cands, key=os.path.getmtime)
    if os.path.exists(path_final): os.remove(path_final)
    os.replace(got, path_final)
    log("encoded %s in %.1f min -> %s (%.1f MB)" % (container, (time.time() - t0) / 60, path_final, os.path.getsize(path_final) / 1e6))


def mode_assemble():
    g0, g1 = TARGET[0], TARGET[-1]
    if RESTRICT is not None: TARGET[:] = list(range(g0, g1 + 1))   # a test restriction assembles its whole span
    miss = [g for g in TARGET if not png_ok(fpath(g))]
    if miss:
        log("NOT assembling: %d frames are missing (first g%05d). Run RENDER_MS36_HOOK.bat again." % (len(miss), miss[0]))
        status("MORE"); return
    mp4 = os.path.join(OUT, "MS36_HOOK_TEST.mp4"); mkv = os.path.join(OUT, "MS36_HOOK_TEST_backup.mkv")
    audio = os.path.join(KIT, "MS36_hook_audio.ogg")
    if not os.path.exists(audio):
        audio = os.path.join(KIT, "MS36_music_hook.ogg"); log("MS36_hook_audio.ogg not found -> music only (MS36_music_hook.ogg)")
    else: log("sound: MS36_hook_audio.ogg")
    if not (os.path.exists(mp4) and mp4_ok(mp4)):
        sc, n = build_edit(FRAMES, g0, g1, audio)
        encode(sc, mp4, "MPEG4")
        if not mp4_ok(mp4):
            os.replace(mp4, os.path.join(OUT, "MS36_HOOK_TEST_BROKEN.mp4"))
            log("ERROR: the MP4 is not complete"); status("ERROR_MP4"); return
        bpy.data.scenes.remove(sc)
    else: log("out/MS36_HOOK_TEST.mp4 already exists and is complete")
    if not (os.path.exists(mkv) and mkv_ok(mkv)):
        try:
            sc, n = build_edit(FRAMES, g0, g1, audio)
            encode(sc, mkv, "MKV")
        except Exception as ex:
            log("WARNING: backup MKV failed (%s); the MP4 is fine" % ex)
    status("ASSEMBLED")


QT = [40, 90, 225]                               # 001 storm wide (Puff on the log), 002 sizzle MCU, 005 sunny meadow


def mode_quicktest():
    """quicktest I: renders QT[I] only. ONE block per Blender run (some act code keeps data between builds in one process)."""
    os.makedirs(TEST, exist_ok=True)
    i = int(argv[1]) if len(argv) > 1 else 0
    g = QT[i]; rep = os.path.join(TEST, "QUICK_TEST_RESULT.txt")
    if i == 0:
        with open(rep, "w", encoding="utf-8") as f:
            f.write("MS36 hook quick test  %s  Blender %s  %dx%d %d spp\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), bpy.app.version_string, W, H, SPP))
    reg = C.find_blocks(g, g)[0]
    t0 = time.time(); B = C.build_block(reg)
    C.setup_block_render(B, "final", W, H, SPP)
    sc = bpy.context.scene; dev = use_gpu(sc); final_settings(sc)
    tb = time.time() - t0; t1 = time.time()
    render_frames(B, sc, [g], 0, t1, 0, label=lambda x: os.path.join(TEST, "qt_g%05d.png" % x))
    ok = png_ok(os.path.join(TEST, "qt_g%05d.png" % g), W, H)
    line = "test %d/%d  frame g%05d (%s): device %s, scene built in %.0fs, rendered in %.1fs  %s" % (
        i + 1, len(QT), g, reg["name"], dev, tb, time.time() - t1, "OK" if ok else "FAILED")
    log("QUICK TEST", line)
    with open(rep, "a", encoding="utf-8") as f: f.write(line + "\n")
    status("QUICKTEST_OK" if ok else "QUICKTEST_FAILED")


def mode_status():
    done = sum(1 for g in TARGET if png_ok(fpath(g), W, H))
    log("MS36 hook: %d / %d frames done" % (done, len(TARGET)))


if __name__ == "__main__":
    {"render": mode_render, "assemble": mode_assemble, "quicktest": mode_quicktest, "status": mode_status}[MODE]()
