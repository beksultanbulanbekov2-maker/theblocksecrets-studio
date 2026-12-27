# SH21–SH23 — 3 Shorts plan (2026-12-26)

## Research (NexLev faceless outliers, Shorts, Minecraft animation, uploaded after 2026-06)
| Video | Views | Length | Format taken (format only) |
|---|---|---|---|
| mttxstories "The Good Night Sign... 😢❤️" | 13.9M (66× channel avg) | 71 s | Wordless emotional story told through **signs** left for someone; reveal of who/why; tearful payoff. Comments: "made a grown man cry", viewers debate details (engagement). |
| jenniecrafts "Silver IQ vs Diamond IQ Test" | 4.6M (140×) | 46 s | **IQ tiers** solving the same problem, escalating cleverness, top tier wins with a twist. |
| GREY MATTER "I Thought You Were Pulling Against Me 🪢" | 3.1M (1351×) | 60 s | **Tug-of-war misunderstanding** — wide shot reveals the truth. |
| mttxstories "The Laggy Player... but 😢😳" | 1.07M | 77 s | "X... but" emotional turn. |
| "Minecraft Childhood 💔😭" | 1.0M | — | nostalgia / emotion. |
Lessons: one simple idea, readable with sound OFF, emotion or a clean twist, strong last beat, title with emoji + curiosity.
No copying: no server/moderator/ban/mother plot, no IQ-test pit/ladder layout, no rope-over-cliff; own characters (Pip, Rocky, Grandpa, Bolt, Kai), no Mojang mobs, no "3 Times".

## Engine
New shorts engine `scratchpad/shb` = DOOMSDAY engine (knees/elbows rig, block textures, post FX, synthesized SFX, original music, Blender-only assembly) + `cast.py` (Pip/Rocky/Grandpa/Bolt/Kai with animated 3D brows/mouth/corners/lids, `expr()`), `mkcast.py` (face + plaid textures). Each short = own folder copy (sh21/, sh22/, sh23/), own `shots.py`.
Format: vertical 1080x1920, 24 fps, final render on RTX laptop (kit, OGG audio, one ZIP). Server: rule-10 QC (every 12th frame 360x640 4spp, every frame inspected by eye) + bpy 5.2 kit test.

## SH21 "The Sign at His Door" (~34 s, emotional, wordless, signs readable, soft music)
| # | dur | shot | action / purpose |
|---|---|---|---|
| 1 | 2.5 | close, push-in | HOOK: wooden sign at Pip's door "HAVE A GREAT DAY :)". Pip opens door, smiles, looks left/right — who? |
| 2 | 2.5 | MS | Day 2: sign "YOU CAN DO IT!" + bread on step. Pip picks bread, puzzled-happy. |
| 3 | 2.5 | MS low angle | Day 3: rain night->morning, sign "STAY DRY" + a little roof built over his door. Pip touched. |
| 4 | 3 | wide night | Pip decides: hides behind a bush at night (moon, crickets). |
| 5 | 3 | silhouette | big figure walks to the door carrying a sign, tiptoes. |
| 6 | 3 | close | reveal: ROCKY (the tough one) places "GOOD NIGHT, LITTLE BRO" and shyly smiles. |
| 7 | 2.5 | CU Pip | Pip behind the bush, eyes wet, smiling. |
| 8 | 4 | morning | Rocky opens HIS door: sign "GOOD MORNING, BIG BRO ❤". Rocky looks around, embarrassed. |
| 9 | 4 | MS | Pip pops out, waves; Rocky pretends to be cool, then they hug. |
| 10 | 3 | wide | two signs side by side; text "TAG YOUR BIG BRO". Loop back to sign 1. |

## SH22 "Low IQ vs High IQ vs Grandpa IQ" (~26 s, comedy)
Problem: a chest of diamonds on an island in a pond (3 blocks of water around).
| # | dur | content |
|---|---|---|
| 1 | 2 | HOOK: chest glowing on island, label "GET THE DIAMONDS". |
| 2 | 5 | "IQ 5" Bolt: runs, jumps — falls short, splash, swims back soaked, angry. |
| 3 | 7 | "IQ 160" Kai: places stepping blocks one by one (pop SFX), confident smirk, opens chest — EMPTY; sign inside "LOOK BEHIND YOU". |
| 4 | 6 | "IQ 9999" Grandpa: sitting on a bench behind them, fishing rod hooked into... he already reeled the diamonds; sips tea; tips hat. |
| 5 | 4 | reaction CU Bolt + Kai shocked, end card "WHICH IQ ARE YOU?" |

## SH23 "The Biggest Catch" (~25 s, comedy twist)
| # | dur | content |
|---|---|---|
| 1 | 2.5 | HOOK: Pip's rod bends hard, he is dragged forward, big eyes. Text "SOMETHING HUGE!" |
| 2 | 5 | Pip fights: leans back, feet slide, flexes, pulls hand over hand; music builds. |
| 3 | 4 | Crane up over the hill: Rocky on the other side of the hill pond, same struggle — their lines are one line, tangled. |
| 4 | 4 | both give the final YANK — both fly backwards / over, meet at the top, bonk heads. |
| 5 | 4 | dazed, they see each other, hooks in each other's shirts. pause. |
| 6 | 5 | tiny fish hops out of the pond into Grandpa's bucket; Grandpa walks away whistling. End text "WHO WON?" |

## Titles (3 variants each, recommended first) — finalized after QC
SH21: "He Found a Sign at His Door Every Morning… 😢❤️" / "Who Kept Leaving These Signs?" / "The Secret Good Night Sign"
SH22: "Low IQ vs High IQ vs GRANDPA IQ 🧠" / "Only Grandpa Got the Diamonds…" / "Which IQ Are You? 💎"
SH23: "He Thought He Caught a GIANT Fish… 🎣😳" / "The Biggest Catch Ever (not what you think)" / "Who Was Pulling the Other End?"
