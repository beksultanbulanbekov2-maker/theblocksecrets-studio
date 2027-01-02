"""MS36 renderer: any shot range -> PNG frames named by GLOBAL frame (g00000.png).
usage (bpy 4.2+/5.x):
  python render.py -- --shots 001-008 [--mode preview|check|final] [--every 12] [--frames 0-359] [--out DIR]
                      [--w 640 --h 360 --spp 4] [--list]
  modes: preview 640x360 4spp (QC) | check 960x540 8spp | final 1920x1080 64spp + OpenImageDenoise (+GPU if present)
  --only a,b,c : only these global frames
  --every N : only global frames with (g % N == 0) plus each block's last frame (rule-10 QC sampling)
  --list    : print the block registry and which storyboard shots still have no block
Existing PNGs are skipped (resumable). Default out: ms36/frames/<mode>/"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
opt = {}; i = 0
while i < len(argv):
    a = argv[i]
    if a.startswith("--"):
        k = a[2:]
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"): opt[k] = argv[i + 1]; i += 2
        else: opt[k] = True; i += 1
    else: i += 1
C.load_acts()

if "list" in opt:
    have = {s for b in C.BLOCKS for s in b["shots"]}
    for b in C.BLOCKS:
        print("%-14s %-6s shots %s-%s  frames %d-%d" % (b["name"], b["kind"], b["shots"][0], b["shots"][-1],
              C.SHOT[b["shots"][0]]["start"], C.SHOT[b["shots"][-1]]["end"]))
    miss = [s["id"] for s in C.TIMELINE["shots"] if s["id"] not in have]
    print("shots without a block: %d / %d" % (len(miss), len(C.TIMELINE["shots"])), (miss[:12], "...") if miss else "")
    sys.exit(0)

import bpy
mode = opt.get("mode", "preview")
ids = C.expand(opt.get("shots", "H"))
g0, g1 = C.SHOT[ids[0]]["start"], C.SHOT[ids[-1]]["end"]
if "frames" in opt:
    a, b = opt["frames"].split("-"); g0, g1 = max(g0, int(a)), min(g1, int(b))
every = int(opt.get("every", 1))
out = os.path.abspath(opt.get("out", os.path.join(HERE, "frames", mode))); os.makedirs(out, exist_ok=True)
LOG = open(os.path.join(out, "render_log.txt"), "a")


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def ok(p): return os.path.exists(p) and os.path.getsize(p) > 1000


def use_gpu(sc):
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
            sc.cycles.device = "GPU"; return typ
    sc.cycles.device = "CPU"; return "CPU"


def write_black(path, w, h):
    im = bpy.data.images.new("blk", w, h, alpha=False); im.pixels.foreach_set([0.0, 0.0, 0.0, 1.0] * (w * h))
    im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


mw, mh = C.MODES[mode]["w"], C.MODES[mode]["h"]
W_ = int(opt.get("w", mw)); H_ = int(opt.get("h", mh)); SPP = int(opt["spp"]) if "spp" in opt else None
missing_cov = [s for s in ids if not any(s in b["shots"] for b in C.BLOCKS)]
if missing_cov: log("WARNING: no block registered for shots", missing_cov, "(skipped)")
log("=== render %s shots %s-%s global %d-%d every %d -> %s" % (mode, ids[0], ids[-1], g0, g1, every, out))
for reg in C.find_blocks(g0, g1):
    bs, be = C.SHOT[reg["shots"][0]]["start"], C.SHOT[reg["shots"][-1]]["end"]
    todo = [g for g in range(max(g0, bs), min(g1, be) + 1) if (g % every == 0 or g == min(g1, be))]
    if "only" in opt: todo = [g for g in range(bs, be + 1) if g in {int(x) for x in opt["only"].split(",")}]
    todo = [g for g in todo if not ok(os.path.join(out, "g%05d.png" % g))]
    if not todo: log(reg["name"], "already rendered"); continue
    if reg["kind"] == "black":
        for g in todo: write_black(os.path.join(out, "g%05d.png" % g), W_, H_)
        log(reg["name"], "black frames", len(todo)); continue
    t0 = time.time(); B = C.build_block(reg)
    m = C.setup_block_render(B, mode, W_, H_, SPP)
    sc = bpy.context.scene; dev = use_gpu(sc) if mode == "final" else "CPU"
    if mode == "final":
        sc.cycles.samples = SPP or 64; sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
    log("%s built in %.1fs (%d local frames) device %s; %d frames to render %s" % (reg["name"], time.time() - t0, B.n, dev, len(todo), B.notes))
    for g in todo:
        f = B.lf(g); p = os.path.join(out, "g%05d.png" % g); tmp = os.path.join(out, "_tmp_%05d.png" % g)
        t1 = time.time(); sc.frame_set(f); sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        if os.path.exists(tmp): os.replace(tmp, p)
        log("FRAME g%05d (local %d, shot %s) %.1fs" % (g, f, B.shot_at(f), time.time() - t1))
log("done")
