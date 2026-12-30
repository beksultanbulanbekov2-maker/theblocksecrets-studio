# Generates /home/user/mc_build/STORYBOARD_MS35.md — MS35 v2 "We Went Looking for HEROBRINE" (darker, more events,
# more characters, changing weather). v1: ms35_storyboard_gen_v1.py / STORYBOARD_MS35_v1.md. Carrot: *_carrot_old.*
OUT="/home/user/mc_build/STORYBOARD_MS35.md"
SEQ={}; SH=[]
def seq(i,title,env,light,weather,music):
    SEQ[i]=(title,env,light,weather,music); SH.append(("SEQ",i))
STRETCH=1.07  # pacing: holds >=3 s (+7%) for clarity of wordless staging; A0 hook untouched
def s(dur,cam,pos,act,face,vfx="—",cap="—",sfx="—",trans="cut",purpose="",beat=""):
    # beat: SCARE / RELIEF / REHOOK / CLUE / PAYOFF tags (used for the rhythm map)
    if dur>=3.0 and list(SEQ)[-1]!='A0': dur=round(dur*STRETCH*4)/4
    SH.append(dict(dur=dur,cam=cam,pos=pos,act=act,face=face,vfx=vfx,cap=cap,sfx=sfx,trans=trans,purpose=purpose,beat=beat))

# CAST (details in PLAN §5): PIP, ROCKY, KAI, GRANDPA, HB (Herobrine, our design), WICK (lantern keeper),
# BRICK + FUSE (rival hunters), MO (lost kid, yellow raincoat), TILDA (Mo's mother).
# LOOK (user 2026-12-30, this video only): dark horror-film grade + fog + vignette + grain + god rays + lightning ALLOWED.

# ================================================================ A0
seq("A0","COLD OPEN — lightning reveals him (hook ≤5 s)",
 "Statue room (SET F): dark stone hall, rows of stone statues, cracks in the roof",
 "GRADE night teal-green, heavy vignette, grain; Pip's torch the only warm light; lightning = 2-frame white key from the roof cracks",
 "THUNDERSTORM outside (muffled thunder, rain streaks visible through roof cracks)",
 "tense pedal → silence")
s(2.0,"MCU Pip, slow push-in, torch from below","Pip centre, statues soft behind","Pip tiptoes, torch high, breath held","nervous","torch flicker, dust motes, rain streaks in the roof crack","—","rain muffled, torch crackle, slow heartbeat","cut","Establish fear + Pip","SCARE")
s(2.0,"same, LIGHTNING flash 2 frames","statues behind Pip","in the flash: one 'statue' behind Pip is TALLER than the rest — two white eyes open as darkness returns","Pip unaware","lightning flash, eye glow","—","thunder crack, music out","cut","HOOK: something stands among the statues","SCARE")
s(1.5,"ECU Rocky, crash zoom + shake","Rocky in a doorway, helmet lamp hits camera","Rocky sees it: full-body jolt, helmet jumps (squash/stretch)","TERROR","shake, lens flare from lamp","—","stinger hit → hard silence","smash to black","Jump-scare-lite, cut before anything is shown","SCARE")
s(2.5,"black → caption","—","caption fades in/out","—","—","EARLIER THAT EVENING…","rain stops; clock tick x3","fade","Promise of the story")

# ================================================================ A1
seq("A1","THE VILLAGE — a missing child, a legend, two rivals",
 "SET A village (STYLE53 blocks): notice board, Grandpa's porch + campfire, Tilda's house, forest edge to the north, far MOUNTAIN with a tiny light",
 "GRADE warm-to-cold: golden sunset → blue dusk; campfire warm key; light fog at forest edge",
 "CLEAR sunset → clouds roll in from the north, first wind gusts at the end",
 "sad (oboe) → mystery → comedic (rivals) → night")
s(4.0,"WIDE crane-down over the village at sunset, dark forest behind","village street, notice board centre","wind moves the leaves; long shadows; one paper flaps on the notice board","—","sun shafts (god rays), drifting leaves","—","wind, distant birds, village amb","fade in","Establish the place before night","")
s(3.5,"INSERT notice board, push-in","poster: a drawing of a small kid in a yellow raincoat + pixel arrow to the forest","the poster flaps in the wind","—","—","(in-world) MISSING: MO","paper flap","cut","Stakes #1: a child is lost in the forest","REHOOK")
s(3.5,"MS Tilda at her doorstep","Tilda holds Mo's other yellow boot, looks at the forest","she hugs the boot, wipes an eye; Pip passes and notices","worried, sad","—","—","sad oboe","cut","Emotion: someone is waiting for Mo","")
s(3.5,"MS Pip, Kai, Rocky by the board","trio staggered; Rocky eating bread","Pip points at the poster then at the forest; Rocky stops chewing, shakes head","Pip determined; Rocky scared","—","—","—","cut","Goal forms: find Mo","")
s(4.0,"WIDE Grandpa's porch, campfire lit at dusk","Grandpa on his bench, kids gather","Grandpa waves them over, opens the OLD BOOK","mysterious","fire sparks","—","fire crackle, wind","dissolve","Legend scene","")
s(3.0,"INSERT book cover","book","pixel letters + two white pixel eyes","—","—","(in-world) HEROBRINE","page rustle","cut","Name the legend","")
s(4.0,"INSERT book pages, slow push","illustrations: tall dark figure among trees; villagers running; figure on the mountain","Grandpa's finger taps the forest, then the missing poster idea (he mimes 'took the child?')","—","flat pixel illustrations","—","page turn, low drone","cut","Village belief: Herobrine took Mo (false — payoff later)","")
s(3.0,"MS Grandpa points north","Grandpa","he points at the mountain, grave face","serious","—","—","string swell","cut","Lead eyes to the mountain","")
s(3.0,"WIDE long lens to the mountain","kids' silhouettes foreground","a white light blinks twice on the summit","—","emissive blink","—","soft chime","cut","Mystery light (payoff 7:3x)","REHOOK")
s(2.5,"MS a window shutter behind Rocky","Rocky by the house wall","a gust slams the shutter — BANG — Rocky leaps into Kai's arms (Kai staggers)","TERROR → embarrassment","—","—","wood slam, boing","cut","Scare + gag in 2.5 s","SCARE")
s(2.5,"2-SHOT","Kai holding big Rocky","Kai drops him; Pip laughs","laughing / grumpy","—","—","musical laugh","cut","Relief","RELIEF")
s(3.5,"WIDE street — the RIVALS arrive","BRICK (short, wide, red bandana, huge backpack) and FUSE (tall thin, purple vest, monocle, butterfly net) march in","Fuse slaps a poster on the board over Mo's poster: HEROBRINE — REWARD + a gold-block icon; Brick flexes","smug","—","(in-world) REWARD","stomp steps, paper slap, comedic brass","cut","New characters + rival goal (fame/reward)","REHOOK")
s(3.0,"MS Pip moves their poster","Pip at the board","Pip calmly moves the REWARD poster so MO is visible again; Fuse sniffs, rivals march off into the forest","Pip firm; Fuse offended","—","—","paper, footsteps","cut","Values contrast: kids want to save Mo, rivals want a prize","")
s(3.0,"CU Pip","Pip","Pip stands on the bench, fist up","determined","—","WE'RE GOING!","stinger success","cut","Goal stated","")
s(3.5,"MS Grandpa","Grandpa","Grandpa closes the book, touches his straw hat, looks at the mountain sadly","sad, distant","—","—","sad 2 bars","cut","Plant: Grandpa's secret","CLUE")
s(3.5,"INSERT book in the wind","book on the bench","a gust flips pages; a TORN HALF-PAGE flies to Pip; he catches it: a child in a STRAW HAT holding a dark sleeve (torn)","—","paper flutter","—","wind gust, paper","cut","Clue #1 torn page","CLUE")
s(3.0,"WIDE clouds roll over the mountain","sky","dark clouds slide over the moon; first thunder far away","—","cloud cards move fast, light dims 40%","—","distant thunder roll","dissolve","Weather turns: danger coming","")

# ================================================================ A2
seq("A2","DEPARTURE — Rocky can't stay alone; drizzle",
 "SET A village at night: Rocky's room interior; the forest gate with a lantern",
 "GRADE cold night blue; lantern warm; light fog at the gate",
 "DRIZZLE starts (thin streaks, small ripples in puddles)",
 "build → comedic → mystery")
s(3.0,"MS Pip packing, Kai tests EYE-DETECTOR 3000","Pip's porch","Pip packs torch/bread; Kai's box lamp blinks fast at a glowing lantern — he grins","excited","detector blink","(in-world) EYE-DETECTOR 3000","pickups, tick","cut","Gadget rule: blinks at glowing eyes","")
s(3.0,"MS Rocky's backpack","Rocky stuffs 20 torches into his bag; the bottom bursts — torches everywhere","Kai hands him back exactly ONE torch","proud → deflated","—","—","wood clatter, comedic sting","cut","Character gag (Rocky's fear of the dark)","")
s(3.0,"MS Rocky at his window","Rocky inside","waves goodbye, pulls the curtain, relieved","relieved","—","—","curtain","cut","Rocky stays… for now","")
s(3.5,"MS Rocky's room","Rocky, one lamp","the lamp dies; thunder; the wardrobe door creaks open by itself","freeze → panic","lamp keyed off, lightning through window","—","creaky door, thunder","cut","Scare beat","SCARE")
s(3.0,"WIDE Rocky's house","door bursts open","Rocky sprints out into the drizzle, the wardrobe swings shut behind him — it was the wind","panic","rain begins, speed lines","WAIT FOR MEEE!","door slam, fast steps","cut","Relief/gag + Rocky joins","RELIEF")
s(3.5,"MS forest gate","Pip, Kai; Rocky skids in","Rocky skid-stops, fake-calm thumbs-up with shaking hand","amused / fake-brave","drizzle, skid splash","—","skid splash","cut","Trio formed","")
s(4.0,"WIDE low, trio walk into the trees away from camera","trio single file","the gate lantern shrinks behind them, drizzle on the leaves","—","rain streaks, fog","THE DARK FOREST","rain on leaves, crickets stop","dissolve","Chapter card","")

# ================================================================ B1
seq("B1","THE DARK FOREST IN THE RAIN — rival traps, Mo's boot",
 "SET B forest: tall STYLE53 oaks, path 3 u, bushes behind path only, a leaf-covered pit trap, a hollow log",
 "GRADE dark teal; torch + helmet spot; rain backlit by Pip's torch; mist between trunks",
 "RAIN steady (streaks + puddle ripples) → eases → STOPS at the end of the sequence",
 "mystery → sneaky → comedic")
s(3.5,"TRACKING side, rain","trio walk, Pip front with torch, Rocky holding a big leaf over his helmet","rain drips, Rocky flinches at every drop","Pip brave; Rocky miserable","rain streaks, torch hiss on drops","—","rain, footsteps squelch","cut","Travel + comedy","")
s(3.0,"POV between trunks","a hunched shape with a big hump behind a tree","the shape doesn't move; the camera creeps closer","—","fog","—","heartbeat, drone","cut","Scare setup","SCARE")
s(2.5,"MS Pip lifts the torch","the shape","it's BRICK's huge backpack hanging on a branch, a gold-block-icon patch on it","relief","—","—","comedic 'bwomp'","cut","Relief + rivals are ahead","RELIEF")
s(3.0,"LOW CU Rocky's foot on leaves","leaf-covered patch","Rocky steps — the leaves collapse — he drops waist-deep into the rivals' pit trap","shock","leaf burst","—","crunch, thud, boing","cut","Physical comedy (no injury)","")
s(3.0,"MS Rocky stuck waist-deep","Pip and Kai pull his arms","they tug; Rocky pops out like a cork, all three tumble back onto their feet","strain → laugh","mud splash","—","pop, splash","cut","Teamwork gag","RELIEF")
s(3.0,"INSERT a sign beside the pit","sign","crooked letters: a pixel drawing of Herobrine's eyes + a net","—","—","(in-world) TRAP FOR HEROBRINE","ding","cut","Rivals are dangerous fools","")
s(3.5,"MS Kai's detector","Kai","detector blinks slowly toward a hollow log; Kai motions STOP","alert","blink","—","tick tick","cut","Tension","")
s(3.0,"CU hollow log, push-in","log opening","something yellow inside… a hand reaches in (Pip)","—","—","—","drone","cut","Mystery","")
s(3.5,"INSERT Pip pulls out a small YELLOW BOOT","Pip","the boot matches Tilda's; tiny footprints lead deeper into the forest — and BIG narrow prints walk beside them","shock → worry","prints decals","—","mystery chime","cut","Clue #2: Mo was here, and someone tall walked with Mo","CLUE")
s(3.0,"3-SHOT","trio around the boot","Rocky points at the big prints, mimes 'monster took him!'; Pip puts the boot in his backpack","Rocky panic; Pip resolute","rain thins","—","rain easing","cut","Stakes up; misread (big prints = protector)","REHOOK")
s(3.5,"WIDE, rain stops","trio under the trees","last drops fall; dripping leaves; total silence","uneasy","drips, mist rising from ground","—","drips only, silence","dissolve","Weather change → fog","")

# ================================================================ B2
seq("B2","FOG — the lantern keeper",
 "SET B2 foggy clearing: dead tree, stone ring, WICK's tiny moss-roofed hut with a lantern pole",
 "GRADE grey-green; thick volumetric FOG (world volume) — silhouettes only beyond 6 u; Wick's lantern warm",
 "FOG rolls in (dense), no rain",
 "tense → mystery → warm (short)")
s(3.5,"WIDE fog rolls toward camera","trio in the clearing","fog swallows the trees; they huddle back to back","fear","fog bank moving (animated density)","—","low wind, drone","cut","Atmosphere","")
s(3.5,"POV into the fog","—","a LANTERN light swings toward them in the fog, getting closer; a tall-ish hunched shape","—","lantern glow halo in fog","—","creak… creak… (lantern), slow steps","cut","Scare build","SCARE")
s(2.0,"CU trio","trio","they grab each other","terror","—","—","stinger","cut","Peak","SCARE")
s(3.5,"MS the shape steps out","OLD WICK: hunched, long grey coat, moss-green scarf, eye patch, lantern on a crooked staff","Wick raises the lantern to their faces, squints with his one eye","grumpy-scary → curious","—","—","lantern creak","cut","Relief: an old man — new character","RELIEF")
s(3.5,"2-SHOT Wick + Pip","Wick, Pip","Wick points at the mountain, crosses his arms in a big X, then draws a 'TURN BACK' finger-line in the air","stern","—","—","—","cut","Warning (pantomime)","")
s(3.0,"MS Pip shows the yellow boot","Pip holds up the boot","Wick's face softens; he looks at the mountain, then at the boot","stern → soft","—","—","sad note","cut","Cause: the boot changes Wick's mind","")
s(3.5,"MS Wick gives a lantern","Wick hands Pip a small lantern, taps it (it glows a cold white for a beat), points to a hidden path","Wick winks with his one eye as if he knows something","sly smile","lantern white glint","—","chime","cut","Clue #3: Wick knows the truth (payoff end)","CLUE")
s(3.0,"WIDE Wick fades into the fog","Wick walks back, lantern disappears","the fog swallows him; Rocky turns — Wick is gone already","eerie","fog","—","lantern creak fading","cut","Mysterious ally","")
s(3.5,"WIDE fog thins, moon appears","trio on the hidden path","the fog lifts, a full moon lights the hills","relief, awe","moonlight god rays through trees","—","night music-box","dissolve","Weather: clear moon","")

# ================================================================ B3
seq("B3","CLEAR MOON — the fake Herobrine",
 "SET B3 moonlit hill with big rocks and dead trees; a cliff edge view to a gorge far ahead",
 "GRADE cold blue moon key, deep shadows, light haze",
 "CLEAR full moon, wind",
 "sneaky → stinger → comedic → tense sting")
s(3.5,"TRACKING low, trio climb the moonlit hill","trio","the lantern sways; Kai's detector suddenly goes CRAZY","alert","blink fast","—","fast ticks","cut","Setup","")
s(3.0,"WIDE silhouette on a rock against the moon","a TALL dark figure with two glowing eyes, arms out","it raises its arms slowly","—","glowing eyes, moon rim","—","choir chord, drum","cut","Scare: is it him?","SCARE")
s(2.0,"CU Rocky","Rocky","Rocky faints standing — knees buckle, Kai props him up","terror","—","—","stinger","cut","Gag inside the scare","")
s(3.0,"MS the figure wobbles","figure","it sways… sways… and splits in two: BRICK on FUSE's shoulders under a dark blanket, two GLOWING MUSHROOMS held as eyes","—","—","—","wobble creak, thud","cut","Relief: it's the rivals' prank","RELIEF")
s(3.0,"2-SHOT rivals laughing","Brick, Fuse tangled in the blanket","they roll with laughter, point at Rocky","mocking","—","—","musical laugh (rivals theme)","cut","Comedy","")
s(3.0,"MS Pip yanks the blanket","Pip","Pip pulls the blanket away, hands on hips; Fuse snatches Kai's detector and both run off giggling","Pip angry; Kai shocked","—","—","swish, footsteps","cut","Conflict: the detector is stolen (payoff in the mine)","")
s(3.0,"WIDE rocks, rivals running away (audience only)","rivals far left; behind the rock on the right…","a REAL tall shadow with dim eyes steps back behind the rock as clouds cover the moon","—","eyes dim","—","low cello","cut","Re-hook: the real one is watching","REHOOK")
s(3.0,"WIDE horizon — storm wall","huge black clouds over the gorge ahead","a lightning tree crawls inside the clouds","fear","lightning inside clouds","—","long thunder roll","cut","Weather turns: storm","")
s(3.5,"WIDE they run for shelter under a rock overhang, rain starts hammering","trio dives under the ledge","lightning reveals two OTHER faces already hiding there in the dark","—","lightning, rain wall","—","thunder, rain hits","cut","Scare","SCARE")
s(2.5,"MS everyone screams at each other","trio + Brick and Fuse face to face","all five scream, then recognise each other; rivals grab their stuff and dash out toward the bridge","shock → annoyed","—","—","stinger, comedic run","cut","Relief + rivals get ahead onto the bridge (cause for C1)","RELIEF")

# ================================================================ C1
seq("C1","THUNDERSTORM — the collapsing bridge",
 "SET C gorge 12 u wide, 15 u deep, plank-and-rope bridge (wood blocks on rope lines, rigid), cliff walls, mine entrance on the far side",
 "GRADE storm: near-black, lightning flashes (2–4 frames) light everything blue-white; heavy rain streaks; lantern + helmet",
 "THUNDERSTORM: heavy rain, wind, lightning every 4–8 s",
 "chase → epic tense → relief")
s(3.5,"WIDE gorge in heavy rain, crane-down","bridge, trio at the near end; rivals already halfway across","the bridge sways in the wind","fear","heavy rain, wind on ropes","—","storm, thunder","cut","Location + danger","")
s(3.0,"LIGHTNING insert: far cliff","cliff wall","in the flash, a TALL SHADOW stands on the far cliff top — next flash: gone","—","2 flashes","—","thunder x2","cut","Shadow in lightning (scare)","SCARE")
s(3.0,"MS rivals mid-bridge","Fuse and Brick","a plank snaps under Brick; they cling to the rope rail; Fuse drops the detector — it lands on a plank","panic","plank break chips","—","wood crack, rope creak","cut","Rivals in danger","")
s(3.5,"TRACKING trio running onto the bridge","Pip, Kai, Rocky","Pip runs out, grabs Fuse's hand; Rocky grabs Brick's backpack strap","brave","rain, sway","—","running planks, thunder","cut","Heroes help rivals (values)","")
s(3.0,"WIDE planks falling one by one from the near end","bridge","planks drop behind them like dominoes toward the group","horror","plank chain fall","GO GO GO!","crack chain","cut","Peril escalates","REHOOK")
s(3.0,"TRACKING front, everyone runs","5 characters single file","they sprint across; Kai scoops up the detector on the run","panic","planks falling behind","—","chase music","cut","Chase","")
s(2.5,"LOW CU Rocky's boot — the last plank breaks","Rocky last","his boot steps into empty air…","—","—","—","music stab","cut","Peril","")
s(2.0,"ECU same","boot","a DARK HAND (slate, violet sleeve) slides a stone block under his boot from below the edge and vanishes","—","block pop-in","—","stone thunk","cut","Clue #4 helper (audience only)","CLUE")
s(3.0,"WIDE far side","all 5 tumble onto the far ledge on their feet","the whole bridge falls into the gorge behind them","shock","bridge collapse, rain","—","huge crash, thunder","cut","No way back","")
s(3.0,"3-SHOT + rivals panting","group on the ledge","Rocky looks down at the single stone block in the air at the edge — confused","confused","lightning","—","rain","cut","Mystery block","")
s(3.0,"MS Fuse and Brick","rivals","Fuse awkwardly offers his hand to Pip; Pip shakes it; Brick hugs Rocky in relief, too tight","sheepish → grateful","—","—","musical laugh","cut","Rivals start to change","RELIEF")
s(3.0,"WIDE the mine entrance","old mine mouth with rotten beams; sign 'DANGER'","lightning shows the sign; they run in to escape the rain","—","lightning","THE OLD MINE","thunder, then cave reverb","dissolve","Chapter card","")

# ================================================================ C2
seq("C2","THE OLD MINE — signs that move, the flood, Pip disappears",
 "SET D abandoned mine: rails, broken minecart, wooden supports, tunnels ≥3.5 u high/≥3 u wide, side chamber, cracked floor patch, a lower tunnel 3 u below",
 "GRADE warm torch pools vs cold teal darkness; water reflections; dust",
 "STORM OUTSIDE (thunder muffled); RAIN WATER pours in from cracks → floor flooding rises",
 "sneaky → tense → chase → tense hit")
s(3.5,"WIDE tunnel, 5 characters enter","group with lantern + helmet","dripping, rails disappearing into the dark","nervous","drips, dust","—","cave reverb, drips, muffled thunder","cut","Location","")
s(3.0,"MS a creaking sound — a MINECART rolls out of the dark by itself","rails","the empty cart rolls slowly toward them, squeaking","—","—","—","rail squeal, drone","cut","Scare","SCARE")
s(2.5,"MS everyone jumps aside","group","the cart bumps Rocky's backside, stops; inside: Brick's lost lunchbox","relief, Brick delighted","—","—","clunk, boing","cut","Relief gag","RELIEF")
s(3.5,"MS wall sign","a fresh wooden sign","new letters: 'DON'T BE AFRAID'","puzzled","—","(in-world) DON'T BE AFRAID","creak","cut","Talking-sign mystery #1","CLUE")
s(3.0,"MS next junction, push-in","second fresh sign","'MO IS SAFE' with an arrow down a tunnel","Pip gasps","—","(in-world) MO IS SAFE","ding","cut","Mystery #2 — who writes these?","REHOOK")
s(3.0,"3-SHOT","Pip, Kai, Rocky","Kai checks the detector — it blinks toward the arrow; Rocky shakes his head (trap!)","hope vs fear","—","—","ticks","cut","Choice","")
s(3.5,"WIDE water bursts through a crack","tunnel wall","rainwater sprays from a crack; the floor starts flooding (water plane rises 0 → 0.4 u)","alarm","water jet, rising plane, ripples","THE WATER IS RISING!","water gush","cut","Flood begins","")
s(3.0,"TRACKING everyone runs splashing","group","run toward the arrow; Fuse slips but Brick catches him (rival teamwork)","panic","splashes","—","chase music, splashes","cut","Chase","")
s(3.0,"WIDE a rock falls between the group","rock block drops from the ceiling","Pip, Kai and Rocky on one side, rivals on the other; rivals wave 'go!'","shock","dust, splash","—","rock crash","cut","Split","")
s(3.0,"MS Pip runs ahead with the lantern","Pip on the cracked floor patch","the floor cracks under his feet","uh-oh","crack decal grows","—","crack","cut","Plant","")
s(2.0,"WIDE floor gives way","Pip","Pip drops through with a splash of water; his green CAP stays on the edge","—","stone chips, water pours down","—","crash, whoosh","cut","Midpoint cliffhanger","SCARE")
s(3.0,"MS Rocky + Kai at the hole","Rocky kneels, picks up the cap","only darkness and pouring water below","horror","—","PIP?!","music hit","cut","Re-hook: Pip is missing","REHOOK")

# ================================================================ D1
seq("D1","PIP ALONE — the statue room, Mo found",
 "Lower tunnel → STATUE ROOM (SET F): long hall with ~12 stone statues of people (carved simply, blocky), cracked roof with rain falling in one corner; small side alcove with a campfire",
 "GRADE very dark; Pip's lantern; lightning through roof cracks throws moving statue shadows; alcove fire warm",
 "STORM above: rain falls through one roof crack, thunder close",
 "tense → mystery → warm (Mo) → tense")
s(3.0,"MS Pip lands in a crouch in shallow water","Pip","stands, shakes water off; his lantern still glows white","dizzy → scared","drips","—","splash, land","cut","Pip alone","")
s(3.0,"POV lantern on the tunnel","tunnel","wall torches light one by one ahead, leading him on","—","torch ignite chain","—","ignite x4","cut","Helper guides","CLUE")
s(4.0,"WIDE STATUE ROOM, crane-up","rows of stone people facing Pip","Pip walks in slowly between them","fear, awe","rain column in a crack, dust","—","rain, echo steps, drone","cut","Creepy location","")
s(3.0,"LIGHTNING: statue shadows move on the wall","statues","the flash makes the shadows jump; one statue's head seems turned toward Pip — next flash it faces forward","—","2 flashes","—","thunder close","cut","Scare (ambiguous)","SCARE")
s(3.0,"CU Pip whirls around","Pip","nothing moves; he holds the lantern up with shaking hands","scared","—","—","heartbeat","cut","Tension","")
s(3.0,"MS footsteps approach — Pip hides behind a statue","Pip squeezes behind a statue, lantern under his hoodie","slow TAP… TAP… echoes closer","holding breath","—","—","tap echoes, heartbeat","cut","Scare build","SCARE")
s(3.0,"INSERT the source","a roof crack","the 'footsteps' are big drops falling into a metal bucket left under the crack","—","drops","—","drip-plink","cut","Relief","RELIEF")
s(3.5,"MS a statue of a CHILD in a STRAW HAT","statue","Pip lifts the torn page: the statue is the child from the page","realisation","—","—","music-box (Grandpa theme)","cut","Clue #1 connects","CLUE")
s(3.0,"CU Pip","Pip","he looks from page to statue to the sky (home)","gasp","—","GRANDPA?!","stinger reveal soft","cut","Mid-twist re-hook","REHOOK")
s(3.0,"MS a tiny sniffle from the alcove","alcove glow","Pip hears a sniffle; walks toward the warm light","curious","fire glow","—","sniffle (musical, soft), fire","cut","Lead","")
s(4.0,"MS alcove: MO by a small fire","Mo (small, yellow raincoat, one boot) sits wrapped in a big dark CLOAK, eating bread","Mo looks up, scared, then sees Pip's friendly face","scared → hopeful","fire sparks","—","fire crackle, warm music swell","cut","Found Mo — alive, safe, fed","PAYOFF")
s(3.5,"2-SHOT","Pip kneels, gives Mo the yellow boot","Mo puts it on, hugs Pip","joy","—","—","warm swell","cut","Emotion","")
s(3.0,"CU Pip touches the cloak","Pip","the cloak is huge, dark, with violet trim — Pip frowns: whose?","curious","—","—","mystery chime","cut","Clue #5: someone gave Mo his cloak","CLUE")
s(3.0,"MS Mo points behind Pip","Mo","Mo smiles and points past Pip's shoulder…","happy","—","—","music drops","cut","Cut before the reveal (cross-cut)","REHOOK")

# ================================================================ D2
seq("D2","ROCKY'S CHOICE — into the flooded dark",
 "Upper mine (SET D) flooding, Kai's block staircase down the hole; rivals reunite",
 "GRADE dark; helmet lamp the main light; water reflections",
 "STORM; water still rising",
 "tense → small epic")
s(3.0,"MS Kai builds a block staircase down the hole","Kai","snappy block placement; the detector's light dies (battery)","determined → dismay","block pop-ins","—","block place x3, power-down chime","cut","Only Rocky's lamp remains","")
s(3.5,"MS Rocky at the top, black below","Rocky, Kai","Kai points at Rocky's lamp; Rocky steps back, trembling","pleading / terrified","beam into dark","—","drone, water","cut","The choice","")
s(3.0,"CU Rocky puts Pip's cap on top of his helmet","Rocky","breath… resolve","fear → resolve","—","—","small heroic rise","cut","Courage turn","")
s(3.0,"WIDE rivals splash in from the side tunnel","Brick + Fuse","they found a way around; Fuse points down the hole: 'we come too'","wet, sheepish, brave","splashes","—","splashing","cut","Rivals join the rescue","")
s(3.5,"TRACKING Rocky wading, water to his knees","Rocky front with beam, others behind","something brushes Rocky's leg under the black water — he freezes","terror","dark water, beam reflections","—","water swirl, drone","cut","Scare","SCARE")
s(2.5,"MS Rocky leaps onto a crate","Rocky","he jumps onto a floating crate, which sinks slowly; Fuse fishes out the culprit: his own lost butterfly net","panic → embarrassed","splash","—","splash, comedic bwomp","cut","Relief","RELIEF")
s(3.0,"MS Rocky carries Brick and Fuse across a deep spot","Rocky with a rival under each arm","they look at each other, impressed","grateful","splashes","—","heavy steps in water","cut","Rocky's strength turns heroic; rivals' respect","")
s(3.5,"LOW WIDE Rocky leads down the stairs into the dark","Rocky, Kai, Fuse, Brick in a line","Rocky's knees shake, he keeps going","brave but scared","beam, falling water","—","steps, heartbeat steady","cut","Character growth","")

# ================================================================ E1
seq("E1","THE ENCOUNTER — the hook moment, Rocky stands up",
 "STATUE ROOM (SET F) + alcove",
 "GRADE darkest: only Pip's lantern + Rocky's beam + HB's eyes; lightning flashes",
 "THUNDERSTORM at its peak (closest thunder, rain through the cracks)",
 "tense → silence → soft magic")
s(2.0,"MCU Pip (= hook shot 1)","Pip, statues behind","Pip turns, lantern high","nervous","—","—","heartbeat","cut","Callback","")
s(2.0,"LIGHTNING (= hook shot 2)","statues","the tall 'statue' behind Pip opens white eyes","—","flash, eye glow","—","thunder crack","cut","Hook delivered","SCARE")
s(1.5,"ECU Rocky (= hook shot 3)","Rocky arriving in the doorway","terror take","TERROR","shake","—","stinger","cut","Hook matched","SCARE")
s(3.5,"WIDE HB steps out of the statue row","HB (2.6 u; his long outer cape is on Mo, so we see his hood-cowl, slate tunic and long arms) faces Pip and Mo","he raises one long hand slowly","eyes blazing","lightning backlight, rain column","—","choir chord, deep drum","cut","Full reveal","SCARE")
s(3.0,"TRACKING Rocky charges across the hall","Rocky runs, Kai and rivals behind","Rocky slides between HB and the kids","heroic panic","splash, speed","—","run splash, horn note","cut","Action","")
s(3.5,"MS Rocky shields Pip and Mo, arms wide","Rocky in front, kids behind, rivals hide behind a statue","knees shaking, lamp pointed at HB","fear + COURAGE","lamp flicker","—","tense pedal","cut","Climax of Rocky's arc","")
s(2.5,"MS rivals behind the statue","Brick, Fuse","Fuse raises his net… then lowers it, ashamed","fear → shame","—","—","—","cut","Rivals' choice: they don't attack","")
s(3.0,"POV Rocky, HB in the beam","HB stops","HB's open hand holds the OTHER HALF of the torn page","—","beam","—","silence → celesta","cut","Turn: an offering","")
s(3.0,"CU HB eyes soften","HB","eyes dim, pupils appear, he blinks shyly, lowers his head","shy, gentle","eye emission 12→3","—","magic soft","cut","Emotion flip","")
s(3.0,"MS Mo runs to HB","Mo slips past Rocky and hugs HB's leg","HB kneels, gently pats Mo's hood","Mo happy; Rocky stunned","—","—","warm swell","cut","Proof: he saved Mo","PAYOFF")

# ================================================================ E2
seq("E2","THE TWIST — he was protecting everyone; Grandpa's friend",
 "STATUE ROOM, torches re-light warmly",
 "GRADE warms up (torches orange), lightning fades",
 "STORM easing (thunder farther, rain through crack thins)",
 "magic → sad (short) → warm → comedic")
s(3.5,"CU Pip joins the page halves","Pip + HB's hand","halves fit: child in a straw hat + HB holding hands; pixel letters FRIENDS","awe","sparkles","(in-world) FRIENDS","magic chime","cut","TWIST 1","PAYOFF")
s(3.5,"WIDE HB shows the statues","HB walks among the statues, touches one","each statue is a person he once met who ran away — he carved them to have company","lonely","—","—","sad oboe","cut","The statues = loneliness (creepy → sad)","PAYOFF")
s(3.0,"CU HB holds a tiny straw hat","HB","from a shelf he takes a child-size straw hat, holds it to his chest","missing his friend","—","—","music-box","cut","He kept Grandpa's hat","")
s(5.0,"FLASHBACK 4 × 1.25 s (white card border, flash cuts)","new angles of: block under Rocky's boot; HB writing 'MO IS SAFE'; HB putting his cloak on crying Mo in the rain; HB lighting the tunnel torches","each now shows HB clearly helping","—","white flash 2 f","HE WAS HELPING US?!","whoosh-chime per beat","flash cuts","TWIST 2: payoff of clues #2–#5","PAYOFF")
s(3.0,"CU Rocky","Rocky","fear melts; he wipes an eye, smiles","moved","—","—","warm swell","cut","Rocky's arc resolves","")
s(3.5,"2-SHOT handshake","Rocky offers his hand","HB shakes it; Rocky winces at the grip, laughs","both laughing","—","—","musical laugh","cut","Friendship","RELIEF")
s(3.0,"MS rivals","Fuse tears up the REWARD poster; Brick nods","they bow awkwardly to HB","ashamed → sincere","paper bits","—","paper tear","cut","Rivals' redemption","")
s(3.0,"MS Kai's detector revives","Kai near HB's eyes","the dead detector blinks wildly; Kai shows everyone","proud","blink","—","ticks, ding","cut","Gadget payoff (comedy)","RELIEF")
s(3.0,"WIDE LIGHTNING strikes the mountain — the hall shakes","everyone","dust pours, a big roof slab cracks right above the kids","horror","shake, dust, lightning through cracks","—","huge thunder, rumble","cut","Last scare","SCARE")
s(3.5,"MS HB holds up the falling slab","HB raises both arms and holds the stone slab over the group; Rocky helps push","he sets it aside safely","strain → calm","dust, stone chips","—","stone grind, thud","cut","Protection shown LIVE (not only in flashback)","PAYOFF")
s(3.0,"MS water blocks the old exit — HB builds a stair upward","HB","HB places blocks quickly toward a crack of grey light","focused","block pop-ins","—","block place x4","cut","He leads them out","")
s(3.0,"MS Rocky's lamp dies","Rocky","lamp off; HB leans in — his eyes light the hall like a lamp; Rocky gives a thumbs-up","delighted","eye light","—","click, sparkle","cut","Running gag","")
s(4.0,"WIDE group walks out, HB carries Mo on his shoulder","all","up a stair toward grey dawn light","happy","dawn light from exit","—","warm music","dissolve","Transition","")

# ================================================================ F1
seq("F1","THE SUMMIT AT DAWN — the light explained",
 "SET G mountain summit (STYLE53 stone): lantern post, a 2-block bench (tall + tiny), village far below",
 "GRADE storm clouds breaking: cold blue → pink → gold sunrise; god rays",
 "STORM ENDS: last drizzle stops, clouds part, moon sets, SUNRISE",
 "warm → sad (short) → hopeful")
s(4.0,"WIDE group steps onto the summit, crane-up","all 8 staggered","clouds tear open; the valley appears; sunrise begins","awe","god rays, wet stone sheen","—","wind, birds far, choir","cut","Beauty after the storm","")
s(3.0,"3-SHOT Kai and the rivals","Kai, Brick, Fuse at the edge","Fuse cleans his monocle, Brick wipes a tear; Kai frames the view with his fingers","awe","sunrise","—","warm pad","cut","Shared moment","")
s(3.5,"MS HB at his lantern","HB","he blinks the lantern twice — the same blink from the village","gentle, sad","lantern blink","—","the same chime","cut","PAYOFF: the light was him signalling","PAYOFF")
s(3.5,"POV long lens to the village","Grandpa's porch far below","nobody answers… then Grandpa's porch lantern blinks twice back","—","emissive blink","—","chime answered","cut","Grandpa answers (emotional turn)","REHOOK")
s(3.0,"2-SHOT Mo on the tiny seat, HB on the tall","bench","HB looks at Mo where the child used to sit; Pip pats his arm","moved","sunrise","—","music-box","cut","He's not alone now","")

# ================================================================ G1
seq("G1","HOME — Mo returns, the reunion, the final gag",
 "SET A village in the morning: puddles, wet roofs, Tilda's house, Grandpa's porch; later the night campfire",
 "GRADE clean warm morning (grade lightened, low grain); night campfire warm",
 "CLEAR after rain (puddles, drips, faint rainbow) → clear starry night → teaser: distant thunder",
 "warm → emotional → happy → comedic → stinger")
s(3.5,"WIDE village morning, crane-down","Tilda at the board, villagers' doors closed","Tilda looks at the forest path","worried","puddles, rainbow","—","birds, drips","dissolve","Stakes resolved soon","")
s(3.0,"MS forest path","Pip runs out carrying the lantern, Mo on Rocky's shoulders","Mo waves","joy","—","—","footsteps, happy hit","cut","Return","")
s(4.0,"MS Tilda and Mo","Tilda runs, Mo jumps down","big hug, Tilda lifts Mo","tears of joy","—","—","warm swell","cut","Emotional peak 1","PAYOFF")
s(3.0,"WIDE HB steps out from the trees","HB half-hides behind a tree","Tilda freezes, scared; Mo pulls her hand toward HB, gives back the cloak","fear → surprise","—","—","chime","cut","Village meets him (mild startle for Tilda)","SCARE")
s(3.0,"MS Tilda thanks HB","Tilda offers HB a loaf of bread from her basket; HB takes it carefully with two fingers","Mo giggles","shy, thankful","—","—","warm","cut","The village accepts him","")
s(3.5,"MS Grandpa on his porch","Grandpa","he drops his walking stick; hand to chest; eyes water","shock → emotion","—","—","stick clatter, Grandpa theme","cut","Emotional peak 2","")
s(4.0,"2-SHOT Grandpa + HB","they meet; HB kneels, offers the tiny hat","Grandpa puts the tiny hat on top of his own; both laugh","tears + laughs","—","—","musical laugh, warm","cut","Reunion","PAYOFF")
s(3.5,"WIDE group hug","Grandpa, HB, kids; rivals awkwardly join last","staggered so faces show","joy","—","—","warm swell","cut","Loneliness ends","")
s(3.0,"MS Wick at the forest edge","Wick leans on his staff, lantern","he smiles and winks — he knew all along — and walks back into the trees","knowing smile","—","—","lantern creak","cut","Payoff of Wick's wink","PAYOFF")
s(4.0,"MONTAGE 3 × 1.3 s (whips)","(a) rivals stack dark blocks, (b) Kai fits a window, (c) Mo hangs the lantern","building HB a house by Grandpa's","busy, happy","pop-ins","—","block place, build music","whip x2","He gets a home","")
s(3.0,"MS rivals set up a stall","sign HEROBRINE TOURS + gold icon","Wick walks by, takes the sign, turns it around: 'HELPERS WANTED'; rivals shrug and pick up hammers","Wick stern → rivals sheepish","—","(in-world) HELPERS WANTED","wood, comedic sting","cut","Rivals' final turn (comedy)","")
s(3.0,"MS too-low door","HB bonks his head on the door frame; Rocky removes a block; HB walks in","—","oops → happy","dizzy stars (≤4.5 rad/s)","—","bonk, boing, ding","cut","Comedy","RELIEF")
s(3.0,"WIDE sky time-lapse day → starry night","village","campfire lit at dusk","—","sky ramp","THAT NIGHT…","whoosh","dissolve","Bookend","")
s(4.0,"WIDE campfire (= opening composition)","HB on Grandpa's bench 'telling' the story with the book; Mo on his knee; everyone around","sparks, laughter","warm","sparks, stars","—","fire, night music-box","cut","The legend tells his own story","")
s(4.0,"FINAL GAG MS","Rocky's lamp now shines WHITE (HB fixed it); Rocky sneaks behind Brick and Fuse and switches it on","the rivals scream and jump; everyone laughs, HB loudest","laughing","white lamp glow","—","stinger small → laughs","cut","Comedy button: the scared one scares the pranksters","SCARE")
s(5.0,"END CARD WIDE push-out","all characters at the fire","everyone waves; HB waves shyly","happy","fireflies","WOULD YOU BE HIS FRIEND?","jingle soft, resolve","fade 12f","Comment prompt","")
s(4.0,"TEASER WIDE dark mountain, distant lightning","summit far away","in a far flash: TWO pairs of eyes — one tall, one SMALL — blink","—","lightning far, emissive dots","THE END…?","distant thunder","cut to black","Optional mini-cliffhanger","")

# ---------------------------------------------------------------- write
def fmt(t): return f"{int(t//60)}:{t%60:04.1f}"
t=0.0; n=0; lines=[]; cur=None; beats=[]
for x in SH:
    if isinstance(x,tuple):
        cur=x[1]; title,env,light,weather,music=SEQ[cur]
        lines.append(f"\n## {cur} · {title}\n_Env:_ {env}  \n_Light/grade:_ {light}  \n_WEATHER:_ {weather}  \n_Music:_ {music}\n")
        continue
    n+=1
    f0=round(t*24); f1=round((t+x['dur'])*24)-1
    if x['beat']: beats.append((t,x['beat'],n))
    lines.append(f"**{n:03d}** · {fmt(t)} · {x['dur']:.1f}s (f{f0}–{f1}){'  · **'+x['beat']+'**' if x['beat'] else ''}  \n"
      f"- Camera: {x['cam']}\n- Positions: {x['pos']}\n- Action: {x['act']}\n- Faces: {x['face']}\n"
      f"- VFX: {x['vfx']}\n- Caption: {x['cap']}\n- SFX: {x['sfx']}\n- Transition: {x['trans']}\n- Purpose: {x['purpose']}\n")
    t+=x['dur']
TOTAL=t
acc={}; tt=0; cur=None
for x in SH:
    if isinstance(x,tuple): cur=x[1]; acc.setdefault(cur,[tt,0]); continue
    acc[cur][1]+=x['dur']; tt+=x['dur']
summ="\n".join(f"| {k} | {fmt(a)}–{fmt(a+d)} | {d:.1f} s | {SEQ[k][0]} | {SEQ[k][3]} |" for k,(a,d) in acc.items())
def gaps(tag):
    ts=[b[0] for b in beats if b[1] in tag]; ts=[0]+ts+[TOTAL]
    return max(b-a for a,b in zip(ts,ts[1:]))
scares=[f"{fmt(a)}(#{k})" for a,b,k in beats if b=="SCARE"]
rehooks=[f"{fmt(a)}(#{k})" for a,b,k in beats if b in ("REHOOK","SCARE","PAYOFF")]
head=f"""# STORYBOARD — MS35 v2 "We Went Looking for HEROBRINE" (working title)
Horizontal 1920x1080, 24 fps, wordless (faces/poses + short LuckiestGuy captions + in-world signs).
Look: environment STYLE53 (approved Minecraft-like 16x16 world); characters = v5.3 Minecraft-skin style (A/B choice pending).
**This video only (user 2026-12-30): dark horror-film look ALLOWED** — teal-green night grade, fog, vignette, grain, god rays, lightning, particles; camera always moving (dolly/crane/push/pull), varied angles.
Kid-safe: no blood/gore/violence/death; nobody is hurt; Herobrine never attacks. Every scare is followed by relief within ~3 s.
Generated by /home/user/mc_build/ms35_storyboard_gen.py (edit and re-run). v1: STORYBOARD_MS35_v1.md.
**Shots: {n} · total {fmt(TOTAL)} ({round(TOTAL*24)} frames).**

| Seq | Time | Dur | Content | Weather |
|---|---|---|---|---|
{summ}

**Rhythm check (computed):** longest gap between SCARE beats = {gaps(('SCARE',)):.0f} s; longest gap between any re-hook (REHOOK/SCARE/PAYOFF) = {gaps(('REHOOK','SCARE','PAYOFF')):.0f} s.
SCARE beats: {', '.join(scares)}
Re-hook beats: {', '.join(rehooks)}
"""
open(OUT,"w").write(head+"\n".join(lines))
print(n, fmt(TOTAL), round(TOTAL*24), "scare-gap", round(gaps(('SCARE',))), "rehook-gap", round(gaps(('REHOOK','SCARE','PAYOFF'))))
for k,(a,d) in acc.items(): print(k, fmt(a), round(d,1))
sc=[b[0] for b in beats if b[1]=='SCARE']; print("scare gaps:", [round(b-a) for a,b in zip([0]+sc, sc+[TOTAL])])
