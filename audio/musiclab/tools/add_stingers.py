"""Render composer.py stingers into sfx/stinger_<kind>/ and register them in sfx/index.json (own original music)."""
import sys, os, json
sys.path.insert(0, "/home/user/musiclab")
import composer, soundfile as sf
ML = "/home/user/musiclab"; idx = json.load(open(ML + "/sfx/index.json"))
for k in [k for k in list(idx["sounds"]) if k.startswith("stinger_")]: del idx["sounds"][k]
for kind in ("fail", "success", "surprise", "magic", "bonk", "reveal"):
    for seed in range(2):
        y = composer.stinger(kind, seed)
        cat = f"stinger_{kind}"; sid = f"{cat}_{seed:03d}"; rel = f"{cat}/{sid}.flac"
        os.makedirs(f"{ML}/sfx/{cat}", exist_ok=True)
        sf.write(f"{ML}/sfx/{rel}", y, 44100, subtype="PCM_16")
        idx["sounds"][sid] = dict(file=rel, category=cat, tags=["stinger", "music", kind], duration=round(len(y) / 44100, 3),
                                  pack="The Block Secrets original stingers (composer.py)", author="The Block Secrets",
                                  licence="Original (own work); instruments: GeneralUser GS (free for commercial music)",
                                  source_url="local:musiclab/composer.py", licence_file="licenses/GeneralUser-GS_LICENSE.txt")
json.dump(idx, open(ML + "/sfx/index.json", "w"), indent=1)
print("ok")
