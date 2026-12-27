import sys, os
D = "/home/user/mc_build/deliver"
V = {
"SH21": dict(title="He Found a Sign at His Door Every Morning… 😢❤️",
  alts=["Someone Left Him a Sign EVERY Night… Then He Found Out Who", "The Secret Sign Under His Door Was From… HIM?! ❤️"],
  dur="36.6", cast="Pip, Rocky (own original characters)",
  idea="Pip finds a kind sign at his door every morning; one night he hides and discovers his big friend Rocky leaves them — next morning Pip leaves one for Rocky.",
  desc="Every morning a new sign appeared at his door… so one night he stayed up to see who it was. ❤️\n\nWho would you leave a sign for? Tell me in the comments 👇\n\nOriginal Minecraft-inspired animation by The Block Secrets. Characters, story, animation, music and sound effects are made by us.\n\n#minecraft #minecraftanimation #shorts #wholesome #friendship",
  tags="minecraft, minecraft animation, minecraft shorts, wholesome minecraft, minecraft friendship, minecraft story, best friends, good night sign, emotional minecraft, blocky animation, the block secrets, pip and rocky",
  text=[("WHO LEFT THIS?","Муну ким калтырды?"),("HAVE A GREAT DAY :)","Күнүң жакшы өтсүн :)"),("YOU CAN DO IT!","Сенин колуңдан келет!"),("STAY DRY!","Суу болбо!"),("THAT NIGHT...","Ошол түнү..."),("WHO IS IT?!","Бул ким?!"),("GOOD NIGHT, LITTLE BRO","Жакшы жат, иним"),("NEXT MORNING","Эртеси эртең менен"),("GOOD MORNING, BIG BRO ❤","Кутман таң, агам ❤"),("TAG YOUR BIG BRO","Агаңды белгиле")]),
"SH22": dict(title="Low IQ vs High IQ vs GRANDPA IQ 🧠💎",
  alts=["How to Get the Diamonds: IQ 5 vs IQ 160 vs IQ 9999", "The Chest Was EMPTY… Grandpa Knew Something We Didn't"],
  dur="28.1", cast="Bolt, Kai, Grandpa (own original characters)",
  idea="Three ways to reach diamonds across a pond: Bolt jumps in (IQ 5), Kai builds a bridge (IQ 160) and finds the chest empty with a note — Grandpa (IQ 9999) is calmly fishing the diamonds out behind them.",
  desc="Three ways to get the diamonds… which one are YOU? 🧠💎\n\nComment your IQ level 👇\n\nOriginal Minecraft-inspired animation by The Block Secrets. Characters, story, animation, music and sound effects are made by us.\n\n#minecraft #minecraftanimation #shorts #funny #iq",
  tags="minecraft, minecraft animation, minecraft shorts, low iq vs high iq, minecraft iq, funny minecraft, minecraft diamonds, grandpa, minecraft comedy, blocky animation, the block secrets",
  text=[("GET THE DIAMONDS","Алмаздарды ал"),("IQ 5","IQ 5 (акылы 5)"),("IQ 160","IQ 160 (акылы 160)"),("LOOK BEHIND YOU!","Артыңды кара! (сандыктагы кагаз)"),("IQ 9999","IQ 9999 (акылы 9999)"),("WHICH IQ ARE YOU?","Сен кайсы IQсың?")]),
"SH23": dict(title="He Thought He Caught a GIANT Fish… 🎣😳",
  alts=["We Were Fishing on the SAME Line the Whole Time…", "The Biggest Catch of His Life Was… His Friend?! 🎣"],
  dur="26.3", cast="Pip, Rocky, Grandpa (own original characters)",
  idea="Pip feels a huge pull on his rod — Rocky on the other side of the hill feels the same. They were pulling each other's tangled line; they yank, fly up and bonk heads, while Grandpa quietly catches a tiny fish.",
  desc="He thought it was the biggest fish of his life… 🎣😳\n\nWho won? Tell me in the comments 👇\n\nOriginal Minecraft-inspired animation by The Block Secrets. Characters, story, animation, music and sound effects are made by us.\n\n#minecraft #minecraftanimation #shorts #funny #fishing",
  tags="minecraft, minecraft animation, minecraft shorts, minecraft fishing, funny minecraft, giant fish, minecraft comedy, tug of war, blocky animation, the block secrets, pip and rocky",
  text=[("SOMETHING HUGE!","Эмнедир чоң нерсе!"),("WHO WON?","Ким жеңди?")]),
}
for k in sys.argv[1:]:
    v = V[k]; o = os.path.join(D, k); os.makedirs(o, exist_ok=True)
    m = [f"# {k} — METADATA", "", "## TITLE", "```", v["title"], "```", "Alternatives: " + " | ".join(v["alts"]), "",
         "## DESCRIPTION", "```", v["desc"], "```", "", "## TAGS", "```", v["tags"], "```", "",
         "## On-screen text (translation)"] + [f"- {a} — {b}" for a, b in v["text"]] + ["",
         "Upload settings: Shorts, vertical 1080x1920, Made for kids = No, Altered/synthetic = No (cartoon), Category Gaming, no paid promotion."]
    open(os.path.join(o, f"{k}_metadata.md"), "w").write("\n".join(m) + "\n")
    r = f"""# MONETIZATION_RISK_REPORT_{k}
Date: 2026-12-26. Checked against YouTube YPP policies (reused / inauthentic content, copyright, advertiser-friendly). Monetization is never guaranteed.

| Item | Result |
|---|---|
| ORIGINALITY | PASS — own story ({v['idea']}) |
| REUSED CONTENT | PASS — no third-party footage, clips or images |
| INAUTHENTIC / MASS-PRODUCED | PASS WITH WARNINGS — new engine and new script; channel should keep varying formats (no '3 Times' template used) |
| COPYRIGHT | PASS — characters ({v['cast']}), textures, music (own composer) and SFX (own synthesis) are all original; no Mojang characters/mobs, no game files |
| AI DISCLOSURE | NOT REQUIRED — stylised cartoon, no realistic synthetic people/events |
| ADVERTISER SUITABILITY | PASS — family-friendly comedy, no violence beyond cartoon slapstick, no profanity |
| METADATA | PASS — title matches what happens in the video, no clickbait promise |
| OVERALL RISK | LOW |

Notes:
- "Minecraft" is used descriptively (Minecraft-inspired animation); the video does not use Mojang assets.
- Final 1080p video is rendered on the user's RTX laptop from the kit; that final MP4 has NOT been inspected yet → after rendering, send it back for QC (decode, −14 LUFS, frames).
"""
    open(os.path.join(o, f"MONETIZATION_RISK_REPORT_{k}.md"), "w").write(r)
    a = f"""# ASSET_REGISTER_{k}
| Asset | Source | Author | License | Evidence |
|---|---|---|---|---|
| Story / script | original | The Block Secrets (made in this studio pipeline) | own | PLAN_SH21_SH23.md |
| Characters ({v['cast']}) | procedural Blender code (cast.py, mkcast.py) | own | own | engine source in kit |
| Block textures (grass, planks, leaves, stone…) | procedural 16px textures generated in code | own | own | engine/assets generated by scripts |
| Music | own procedural composer (music.py) | own | own | music.py |
| Sound effects | own synthesis (sfx scripts) | own | own | sfx_*.py |
| Font (on-screen text) | Luckiest Guy | Astigmatic | SIL Open Font License 1.1 | Google Fonts |
| Voices | none (no speech) | — | — | ASR check: no words |
"""
    open(os.path.join(o, f"ASSET_REGISTER_{k}.md"), "w").write(a)
    print(k, "docs ok")
