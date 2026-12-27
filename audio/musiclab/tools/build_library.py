"""Build /home/user/musiclab/sfx/<category>/<id>.flac + sfx/index.json from extracted packs (dl/x/<slug>/).

Every output entry carries: file, category, tags, duration, pack, author, licence, source_url, licence_file.
Processing: resample 44.1k, trim silence, split multi-step footstep recordings at onsets,
level-normalise (short SFX by active RMS, ambiences by LUFS), 5 ms fades, FLAC 16-bit.
Run:  audioenv/bin/python -I tools/build_library.py
"""
import os, re, json, glob, math
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

ML = "/home/user/musiclab"; X = ML + "/dl/x"; OGA = ML + "/dl/oga"; OUT = ML + "/sfx"
SR = 44100
AUD = (".wav", ".ogg", ".flac", ".mp3")

# (slug, filename regex, category, tags, opts)
RULES = [
 ("fantozzis-footsteps-grasssand-stone", r"Sand[LR]\d\.flac$", "footstep_grass", ["grass", "sand", "dirt"], {}),
 ("fantozzis-footsteps-grasssand-stone", r"Stone[LR]\d\.flac$", "footstep_stone", ["stone", "cobble"], {}),
 ("different-steps-on-wood-stone-leaves-gravel-and-mud", r"wood0\d", "footstep_wood", ["wood", "planks"], {"split": True}),
 ("different-steps-on-wood-stone-leaves-gravel-and-mud", r"gravel", "footstep_gravel", ["gravel"], {"split": True}),
 ("different-steps-on-wood-stone-leaves-gravel-and-mud", r"stone01", "footstep_stone", ["stone"], {"split": True}),
 ("different-steps-on-wood-stone-leaves-gravel-and-mud", r"leaves", "footstep_leaves", ["leaves", "grass", "forest"], {"split": True}),
 ("different-steps-on-wood-stone-leaves-gravel-and-mud", r"mud", "footstep_mud", ["mud", "dirt"], {"split": True}),
 ("50-rpg-sound-effects", r"footstep0\d", "footstep_wood", ["wood", "indoor"], {}),
 ("4-dry-snow-steps", r"snow_step", "footstep_snow", ["snow"], {"split": True}),
 ("42-snow-and-gravel-footsteps", r"gravel_\d+\.flac$", "footstep_snow", ["snow", "gravel"], {"split": True, "max": 14}),
 ("42-snow-and-gravel-footsteps", r"gravel_and_ice", "footstep_gravel", ["gravel", "ice", "crunch"], {"split": True, "max": 14}),
 ("9-wet-snow-steps", r"", "footstep_snow", ["snow", "wet"], {"split": True}),
 ("steps-in-wood-floor", r"", "footstep_wood", ["wood", "floor"], {"split": True}),
 ("footsteps-leather-cloth-armor", r"step_cloth", "cloth", ["cloth", "rustle"], {}),
 ("50-rpg-sound-effects", r"cloth\d|clothBelt", "cloth", ["cloth", "rustle", "grab"], {}),
 ("jump-landing", r"Jump", "jump", ["jump", "land"], {}),
 ("jump-landing-sound", r"jumpland\.wav$", "land", ["land", "thud"], {}),
 ("12-wet-towel-hittingfallingpunching-floor-sounds", r"", "body_fall", ["thud", "fall", "land"], {}),
 ("37-hitspunches", r"hit\d+", "punch", ["punch", "hit", "impact", "bonk"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"bfh1_hit_", "impact", ["hit", "impact", "bonk"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"rock_hit", "block_place_stone", ["stone", "place", "hit"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"rock_breaking", "block_break_stone", ["stone", "break"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"rock_falling", "rock_fall", ["stone", "fall", "rubble"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"wood_breaking", "block_break_wood", ["wood", "break"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"wood_hit|wood_falling", "impact_wood", ["wood", "hit"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"glass_breaking", "glass_break", ["glass", "break"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"metal_hit", "metal_hit", ["metal", "clang"], {}),
 ("75-cc0-breaking-falling-hit-sfx", r"bfh1_falling_", "fall_debris", ["fall"], {}),
 ("35-wooden-crackshitsdestructions", r"impactwood", "wood_rattle", ["wood", "rattle", "tumble"], {"maxlen": 2.0}),
 ("35-wooden-crackshitsdestructions", r"crack\d", "block_break_wood", ["wood", "crack", "break"], {}),
 ("5-break-crunch-impacts", r"", "crunch_impact", ["crunch", "break", "dirt"], {}),
 ("40-cc0-water-splash-slime-sfx", r"splash_", "splash", ["water", "splash"], {}),
 ("40-cc0-water-splash-slime-sfx", r"slime_", "squish", ["slime", "squish", "wet"], {}),
 ("40-cc0-water-splash-slime-sfx", r"bubble_", "bubble", ["water", "bubble", "pop"], {}),
 ("40-cc0-water-splash-slime-sfx", r"loop_water", "amb_stream", ["water", "stream", "loop"], {"amb": True}),
 ("40-cc0-water-splash-slime-sfx", r"loop_rain", "amb_rain", ["rain", "loop"], {"amb": True}),
 ("6-short-water-splashes", r"", "splash", ["water", "splash", "small"], {}),
 ("swishes-sound-pack", r"^swish-\d+\.wav$", "swish", ["swish", "fast", "arm"], {}),
 ("air-whoosh", r"", "whoosh", ["whoosh", "air", "whip"], {"valley": True, "variants": True}),
 ("ambient-bird-sounds", r"\.ogg$", "amb_birds", ["birds", "day", "forest"], {"amb": True}),
 ("bird-chirping-sounds", r"\.wav$", "amb_birds", ["birds", "day"], {"amb": True}),
 ("park-ambiences", r"birds", "amb_birds", ["birds", "park", "day"], {"amb": True}),
 ("park-ambiences", r"river", "amb_stream", ["river", "water"], {"amb": True}),
 ("park-ambiences", r"wind", "amb_wind", ["wind"], {"amb": True}),
 ("mild-wind-background-noise", r"", "amb_wind", ["wind"], {"amb": True}),
 ("crickets-ambient-noise-loopable", r"", "amb_night", ["crickets", "night"], {"amb": True}),
 ("fire-crackling", r"", "amb_fire", ["fire", "campfire"], {"amb": True}),
 ("fireplace-sound-loop", r"", "amb_fire", ["fire", "fireplace", "indoor"], {"amb": True}),
 ("sea-and-river-wave-sounds", r"", "amb_water", ["water", "waves"], {"amb": True}),
 ("50-rpg-sound-effects", r"doorOpen", "door_open", ["door"], {}),
 ("50-rpg-sound-effects", r"doorClose", "door_close", ["door"], {}),
 ("50-rpg-sound-effects", r"creak\d", "wood_creak", ["creak", "wood"], {}),
 ("50-rpg-sound-effects", r"bookFlip|bookOpen|bookClose|bookPlace", "paper", ["book", "paper"], {}),
 ("50-rpg-sound-effects", r"handleCoins", "coins", ["coins", "pickup"], {}),
 ("50-rpg-sound-effects", r"metalLatch|metalClick", "latch", ["latch", "chest", "click"], {}),
 ("50-rpg-sound-effects", r"chop", "chop", ["chop", "wood", "axe"], {}),
 ("50-rpg-sound-effects", r"dropLeather|handleSmallLeather|beltHandle", "item_drop", ["drop", "item", "grab", "pickup"], {}),
 ("50-rpg-sound-effects", r"metalPot", "metal_hit", ["metal", "pot"], {}),
 ("interface-sounds", r"(drop|pluck)_\d", "pop", ["pop", "pluck", "pickup"], {}),
 ("interface-sounds", r"confirmation_", "ui_confirm", ["ui", "success"], {}),
 ("interface-sounds", r"(click|select|switch|toggle|tick)_\d", "ui_click", ["ui", "click"], {}),
 ("interface-sounds", r"glass_\d", "ding", ["glass", "ding", "sparkle"], {}),
 ("interface-sounds", r"(maximize|minimize)_\d", "ui_swish", ["ui", "swish"], {}),
 ("interface-sounds", r"error_\d", "ui_error", ["ui", "error", "fail"], {}),
 ("interface-sounds", r"bong_\d", "bong", ["bong"], {}),
 ("51-ui-sound-effects-buttons-switches-and-clicks", r"click\d|switch\d", "ui_click", ["ui", "click", "switch"], {}),
 ("85-short-music-jingles", r"jingles_(PIZZI|SAX|STEEL|HIT)\d+", "jingle", ["jingle", "music"], {"music": True}),
 # second batch
 ("100-cc0-metal-and-wood-sfx", r"wood_hit_|wood_hammer_", "block_place_wood", ["wood", "place", "knock"], {}),
 ("100-cc0-metal-and-wood-sfx", r"wood_breaking_|wood_cracking_", "block_break_wood", ["wood", "break", "crack"], {}),
 ("100-cc0-metal-and-wood-sfx", r"wood_falling_", "impact_wood", ["wood", "fall"], {}),
 ("100-cc0-metal-and-wood-sfx", r"wood_slam_|wood_close_", "door_close", ["wood", "slam", "door"], {}),
 ("100-cc0-metal-and-wood-sfx", r"wood_squeak_", "wood_creak", ["wood", "squeak", "creak"], {}),
 ("100-cc0-metal-and-wood-sfx", r"door_open_", "door_open", ["door"], {}),
 ("100-cc0-metal-and-wood-sfx", r"hammer_\d", "hammer", ["hammer", "build", "metal"], {}),
 ("100-cc0-metal-and-wood-sfx", r"metal_hit_", "metal_hit", ["metal", "clang"], {}),
 ("100-cc0-metal-and-wood-sfx", r"keys_", "keys", ["keys", "jingle"], {}),
 ("100-cc0-metal-and-wood-sfx", r"metal_spring_", "boing", ["spring", "boing"], {}),
 ("100-cc0-sfx", r"spring_\d", "boing", ["spring", "boing", "cartoon"], {}),
 ("100-cc0-sfx", r"wooded_box_open", "chest_open", ["chest", "box", "open"], {}),
 ("100-cc0-sfx", r"wooden_\d", "block_place_wood", ["wood", "knock"], {}),
 ("100-cc0-sfx", r"plop_\d", "pop", ["plop", "pop"], {}),
 ("100-cc0-sfx", r"splash_\d", "splash", ["water", "splash"], {}),
 ("100-cc0-sfx", r"hit_\d", "impact", ["hit"], {}),
 ("100-cc0-sfx", r"bell_\d", "ding", ["bell"], {}),
 ("100-cc0-sfx", r"door_close_", "door_close", ["door"], {}),
 ("100-cc0-sfx", r"door_open", "door_open", ["door"], {}),
 ("100-cc0-sfx", r"paper_\d", "paper", ["paper"], {}),
 ("100-cc0-sfx-2", r"footstep_wood", "footstep_wood", ["wood"], {"split": True}),
 ("100-cc0-sfx-2", r"footstep_wet", "footstep_wet", ["wet", "water", "mud"], {"split": True}),
 ("100-cc0-sfx-2", r"footstep_0", "footstep_stone", ["hard", "stone"], {"split": True}),
 ("100-cc0-sfx-2", r"_air_0[12]", "air_burst", ["air", "blast"], {}),
 ("100-cc0-sfx-2", r"_air_03", "swish", ["air", "swish"], {}),
 ("100-cc0-sfx-2", r"_hit_0", "impact", ["hit"], {}),
 ("100-cc0-sfx-2", r"loop_water", "amb_stream", ["water", "loop"], {"amb": True}),
 ("80-cc0-rpg-sfx", r"item_coins", "coins", ["coins", "pickup"], {}),
 ("80-cc0-rpg-sfx", r"item_gem", "pickup", ["gem", "pickup", "sparkle"], {}),
 ("80-cc0-rpg-sfx", r"item_misc", "item_drop", ["item", "pickup"], {}),
 ("80-cc0-rpg-sfx", r"item_stone|stones_", "block_place_stone", ["stone", "place"], {}),
 ("80-cc0-rpg-sfx", r"item_wood|wood_0", "block_place_wood", ["wood", "place"], {}),
 ("80-cc0-rpg-sfx", r"book_", "paper", ["book"], {}),
 ("80-cc0-rpg-sfx", r"spell_0", "magic", ["magic", "spell", "sparkle"], {}),
 ("80-cc0-rpg-sfx", r"spell_fire", "fire_whoosh", ["fire", "magic", "whoosh"], {}),
 ("80-cc0-rpg-sfx", r"lock_", "latch", ["lock", "latch", "chest"], {}),
 ("80-cc0-rpg-sfx", r"creature_slime", "squish", ["slime", "squish"], {}),
 ("door-open-door-close-set", r"DoorOpen.*\.(flac|wav)$", "door_open", ["door"], {}),
 ("door-open-door-close-set", r"DoorClose.*\.(flac|wav)$", "door_close", ["door"], {}),
 ("creaky-door-hinge-spooky", r"", "wood_creak", ["creak", "door", "hinge"], {}),
 ("open-chest-sfx", r"", "chest_open", ["chest", "open"], {}),
 ("7-eating-crunches", r"crunch", "eat", ["eat", "crunch", "bite"], {}),
 ("apple-bite", r"", "eat", ["eat", "bite", "apple"], {}),
 ("boing", r"", "boing", ["boing", "spring", "cartoon"], {}),
 ("boings", r"", "boing", ["boing", "spring", "cartoon"], {}),
 ("spring-sounds", r"spring", "boing", ["spring", "boing"], {}),
 ("tree-creaking", r"\.flac$", "wood_creak", ["creak", "tree"], {}),
 ("fisheefects", r"reel", "fishing_reel", ["fishing", "reel"], {}),
 ("fisheefects", r"^splash", "splash", ["water", "splash", "fishing"], {}),
 ("fisheefects", r"^bloop", "bubble", ["water", "bloop"], {}),
 ("digging-underground", r"", "dig", ["dig", "dirt"], {}),
 ("shovel-sound", r"", "dig", ["dig", "shovel", "dirt", "block_break_dirt"], {}),
 ("breaking-rock", r"", "block_break_stone", ["stone", "break", "rock"], {}),
 ("3-pop-sounds", r"^pop\d", "pop", ["pop"], {}),
 ("pop-sounds", r"", "pop", ["pop"], {}),
 ("bubbles-pop", r"", "pop", ["pop", "bubble"], {}),
 ("20-rustles-dry-leaves", r"rustle", "rustle", ["leaves", "bush", "rustle"], {}),
 ("stone-rock-or-wood-moved-sound", r"", "drag", ["drag", "stone", "slide"], {}),
 ("item-pickup-key", r"", "pickup", ["pickup", "item"], {}),
 ("gem-collect-sfx", r"gem-gather-stereo\.wav$", "pickup", ["pickup", "sparkle"], {}),
 ("bell-dingschimes", r"", "ding", ["ding", "bell", "chime"], {}),
 ("completion-sound", r"", "ui_confirm", ["success", "chime"], {}),
 ("cure-magic", r"Cure", "magic", ["magic", "heal", "sparkle"], {}),
 ("fantasy-magic-spell", r"", "magic", ["magic", "sparkle"], {}),
 ("win-jingle", r"Win(Bandoneon|Banjo|Brass|Fantasia|GrandPiano|JazzGuitar|Nylon|Pizzicato|SteelDrums|Strings|Vibraphone)\.(wav|flac|ogg)$", "jingle_win", ["jingle", "success", "win"], {"music": True}),
 ("positive-sound", r"", "jingle_win", ["success", "positive"], {}),
 ("68-workshop-sounds", r"hammering", "hammer", ["hammer", "build", "wood"], {"max": 6, "split": True}),
 ("68-workshop-sounds", r"(?i)rummag", "rummage", ["rummage", "search", "inventory"], {}),
 ("fire-crackling", r"\.wav$", "amb_fire", ["fire", "campfire"], {"amb": True}),
 ("mild-wind-background-noise", r"", "amb_wind", ["wind"], {"amb": True}),
 ("crickets-ambient-noise-loopable", r"", "amb_night", ["crickets", "night"], {"amb": True}),
 ("steps-in-wood-floor", r"", "footstep_wood", ["wood", "floor"], {"split": True}),
 ("9-wet-snow-steps", r"", "footstep_snow", ["snow", "wet"], {"split": True}),
 ("a-slide-pop-sound", r"", "slide_pop", ["slide", "pop", "cartoon"], {}),
 # vocal packs: added only after ASR check (tools/asr_check.py) — see README
 ("group-giggling", r"", "laugh_group", ["laugh", "giggle", "vocal"], {"vocal": True}),
 # little-grunts: REJECTED (ASR heard counting words) ; silly-sound-effects: only non-verbal bloop/blung kept
 ("silly-sound-effects", r"bloop|blung", "cartoon_bloop", ["cartoon", "bloop", "accent"], {}),
]

IMPACTY = {"impact", "punch", "body_fall", "block_place_stone", "block_place_wood", "impact_wood", "land", "jump",
           "crunch_impact", "metal_hit", "rock_fall", "pop", "bonk", "hammer"}

def valley_split(y):
    """cut a file holding several whooshes at the envelope minima"""
    from scipy.ndimage import uniform_filter1d
    from scipy.signal import argrelextrema
    a = uniform_filter1d(np.abs(y).max(1), int(0.05 * SR))
    hop = int(0.01 * SR); env = a[::hop]
    mins = [i for i in argrelextrema(env, np.less_equal, order=40)[0] if env[i] < env.max() * 0.35]
    cuts = [0] + [m * hop for m in mins] + [len(y)]
    return [y[a_:b_] for a_, b_ in zip(cuts[:-1], cuts[1:]) if b_ - a_ > 0.3 * SR]

def onset_split(y, maxn=12):
    """split a recording of several steps into single steps (energy onsets)"""
    mono = np.abs(y).max(1); hop = 256
    n = len(mono) // hop
    env = mono[: n * hop].reshape(n, hop).max(1)
    db = 20 * np.log10(env + 1e-9); thr = db.max() - 22
    on, segs, s = False, [], 0
    for i in range(n):
        if not on and db[i] > thr:
            on, s = True, i
        elif on and db[i] < thr - 12 and (i - s) * hop > 0.08 * SR:
            on = False; segs.append((s, i))
    if on: segs.append((s, n))
    out = []
    for s, e in segs:
        a = max(0, s * hop - int(0.01 * SR)); b = min(len(y), e * hop + int(0.12 * SR))
        if (b - a) > 0.06 * SR: out.append(y[a:b])
    return out[:maxn]

def load(p):
    y, sr = sf.read(p, always_2d=True, dtype="float32")
    if sr != SR:
        g = math.gcd(sr, SR); y = resample_poly(y, SR // g, sr // g, axis=0).astype(np.float32)
    if y.shape[1] > 2: y = y[:, :2]
    return y

def trim(y, thr_db=-50):
    a = np.abs(y).max(1); thr = a.max() * 10 ** (thr_db / 20)
    idx = np.where(a > thr)[0]
    if len(idx) == 0: return y[:0]
    s = max(0, idx[0] - int(0.004 * SR)); e = min(len(y), idx[-1] + int(0.03 * SR))
    return y[s:e]

def fades(y, ms=5):
    k = min(len(y) // 4, int(ms * 1e-3 * SR))
    if k > 1:
        y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y

def active_rms_db(y):
    m = y.mean(1); hop = 1024; n = max(1, len(m) // hop)
    r = np.sqrt((m[: n * hop].reshape(n, -1) ** 2).mean(1) + 1e-12)
    top = np.sort(r)[-max(1, n // 3):]
    return 20 * np.log10(np.sqrt((top ** 2).mean()) + 1e-12)

def main():
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    os.makedirs(OUT, exist_ok=True)
    index = {"sounds": {}, "packs": {}}
    used = set()
    for slug, rx, cat, tags, opt in RULES:
        mp = os.path.join(OGA, slug, "meta.json")
        if not os.path.exists(mp): continue
        meta = json.load(open(mp))
        _pg = open(os.path.join(OGA, slug, "page.html"), encoding="utf8", errors="replace").read()
        _t = re.search(r"<title>([^<]+)</title>", _pg)
        if _t: meta["title"] = __import__("html").unescape(_t.group(1)).split(" | ")[0].strip()
        if not meta.get("chosen_license"): continue
        lic = meta["chosen_license"]
        files = sorted(p for p in glob.glob(os.path.join(X, slug, "**", "*"), recursive=True)
                       if p.lower().endswith(AUD) and not os.path.basename(p).startswith("._"))
        # prefer lossless duplicates
        stems = {}
        for p in files:
            b = re.sub(r"\.(mp3|ogg|wav|flac)$", "", os.path.basename(p), flags=re.I).replace(".mp3", "")
            if b not in stems or p.lower().endswith((".flac", ".wav")): stems[b] = p
        for b, p in sorted(stems.items()):
            if rx and not re.search(rx, os.path.basename(p)): continue
            if p in used: continue
            used.add(p)
            try:
                y = load(p)
            except Exception as e:
                print("  read err", p, e); continue
            if opt.get("valley"):
                pieces = valley_split(y)
            else:
                pieces = onset_split(y, opt.get("max", 12)) if opt.get("split") and len(y) > 1.0 * SR else [y]
            if opt.get("variants"):
                extra = []
                for pc in pieces:
                    for semi in (-3, 3):
                        n = int(len(pc) / 2 ** (semi / 12))
                        extra.append(np.stack([np.interp(np.linspace(0, len(pc) - 1, n), np.arange(len(pc)), pc[:, c]) for c in range(pc.shape[1])], 1).astype(np.float32))
                pieces = pieces + extra
            for j, piece in enumerate(pieces):
                if opt.get("amb"):
                    piece = piece[: int(90 * SR)]
                    if len(piece) < 3 * SR: continue
                    L = meter.integrated_loudness(piece)
                    piece = piece * 10 ** ((-26 - L) / 20) if np.isfinite(L) else piece
                    fades(piece, 300)
                else:
                    piece = trim(piece)
                    if len(piece) < 0.03 * SR: continue
                    ml = opt.get("maxlen", 1.6 if cat in IMPACTY else 12.0)
                    if len(piece) > ml * SR and not opt.get("music"):
                        piece = piece[: int(ml * SR)].copy(); k = int(0.25 * SR); piece[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
                    tgt = -24 if cat.startswith("footstep") else -18
                    piece = piece * 10 ** ((tgt - active_rms_db(piece)) / 20)
                    fades(piece)
                pk = np.abs(piece).max()
                if pk > 0.89: piece *= 0.89 / pk
                n = sum(1 for k in index["sounds"] if index["sounds"][k]["category"] == cat)
                sid = f"{cat}_{n:03d}"
                rel = f"{cat}/{sid}.flac"
                os.makedirs(os.path.join(OUT, cat), exist_ok=True)
                sf.write(os.path.join(OUT, rel), piece, SR, subtype="PCM_16")
                env = np.abs(piece).max(1)
                from scipy.ndimage import uniform_filter1d
                lead = float(np.argmax(uniform_filter1d(env, int(0.02 * SR))) / SR) if cat in ("whoosh", "swish", "air_burst", "fire_whoosh", "ui_swish") else 0.004
                index["sounds"][sid] = dict(file=rel, lead_s=round(lead, 3), category=cat, tags=tags, duration=round(len(piece) / SR, 3),
                                            pack=meta["title"], author=meta["author"], licence=lic,
                                            source_url=meta["url"], original_file=os.path.basename(p) + (f"#step{j}" if len(pieces) > 1 else ""),
                                            licence_file=f"licenses/oga/{slug}.txt", attribution_note=meta.get("attribution", ""))
        index["packs"][slug] = dict(title=meta["title"], author=meta["author"], licence=lic, all_licences=meta["licenses"],
                                    url=meta["url"], attribution=meta.get("attribution", ""))
        os.makedirs(ML + "/licenses/oga", exist_ok=True)
        with open(ML + f"/licenses/oga/{slug}.txt", "w") as f:
            f.write(f"Pack: {meta['title']}\nURL: {meta['url']}\nAuthor (OpenGameArt submitter): {meta['author']}\n"
                    f"Licence(s) listed on the page: {', '.join(meta['licenses'])}\nLicence used: {lic}\n"
                    f"Attribution instructions on page: {meta.get('attribution') or '(none)'}\n"
                    f"Licence text: {'https://creativecommons.org/publicdomain/zero/1.0/legalcode' if lic == 'CC0' else 'https://creativecommons.org/licenses/by/' + lic.split()[-1] + '/legalcode'}\n"
                    f"Evidence: archived page HTML in dl/oga/{slug}/page.html (fetched {__import__('time').strftime('%Y-%m-%d')})\n")
    with open(OUT + "/index.json", "w") as f: json.dump(index, f, indent=1)
    cats = {}
    for k, v in index["sounds"].items(): cats[v["category"]] = cats.get(v["category"], 0) + 1
    for c in sorted(cats): print(f"{c:20s} {cats[c]}")
    print("total", len(index["sounds"]))

if __name__ == "__main__":
    main()
