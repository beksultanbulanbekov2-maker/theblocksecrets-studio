# Generates /home/user/mc_build/STORYBOARD_MS35.md — MS35 v3 (real horror-film tone to the end; v2 = ms35_storyboard_gen_v2.py)
# MS35 v2 "We Went Looking for HEROBRINE" (darker, more events,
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

# ================================================================ A0  HOOK (user: scariest part of the video)
seq("A0","HORROR COLD OPEN — silence, slow reveal, jump scare (0:00–0:15)",
 "Statue room (SET F): long black stone hall, two rows of blocky stone statues of people, roof cracks, puddles on the floor",
 "GRADE near-black teal, heavy vignette + grain; ONLY light = Pip's lantern (white-cold) and lightning (2–4 f white key from roof cracks); god-ray shafts of rain through the cracks",
 "THUNDERSTORM above, heard muffled; single drops falling into puddles",
 "NO music. Sound design: sub-bass drone (rising very slowly), single water drips, distant muffled thunder, Pip's breathing, heartbeat entering at 0:06; at the scare: silence 12 frames → orchestral stinger + metallic screech-free 'whoosh-hit' → hard cut to total silence")
s(2.5,"BLACK frame, then ultra-slow fade in on a puddle (ECU, ground level)","puddle in the dark","a drop falls… the ripple reflects a cold lantern light approaching","—","ripple, faint light reflection","—","SILENCE → one drip (very loud, reverb), sub drone fades in","fade from black","Pull the viewer in with silence (retention: curiosity)","")
s(2.5,"LOW dolly backwards in front of Pip's boots → tilt up to his face","Pip walks toward camera between the statue rows","he tiptoes, lantern held high, breath visible as small puffs","terrified, eyes darting","breath puffs, dust in lantern beam","—","slow footsteps in water, his breathing, drone rising","cut","Who is he? where? — tension","SCARE")
s(2.0,"POV Pip's lantern sliding across statue faces, handheld","statues one after another","blank stone faces pass in the light… one statue is MISSING from its stand (empty pedestal)","—","lantern beam","—","heartbeat starts (slow), drip","cut","Plant: something left its place","")
s(2.0,"MCU Pip, slow push-in, statues soft behind","Pip centre","Pip stops, listens; behind him (out of focus) the dark between two statues is deeper than it should be","listening, frozen","—","—","ALL sound drops except heartbeat","cut","Slow build — the audience searches the frame","")
s(1.5,"same frame, LIGHTNING 3 frames","behind Pip","the flash shows a TALL dark figure standing right behind Pip among the statues; dark again","Pip unaware","lightning flash","—","thunder muffled + 12 frames of total silence","cut","First half-glimpse","SCARE")
s(1.0,"ECU Pip's eyes, then his head turns very slowly","Pip","he slowly turns around…","dread","—","—","silence, one breath","cut","Hold the beat (silence before the sting)","")
s(1.0,"CRASH ZOOM into the dark: TWO WHITE EYES open 1 m from the lens","the figure (only eyes visible)","eyes snap open, lantern light flickers out","—","eye glow, shake, lantern dies","—","STINGER (full orchestra hit + low boom)","smash cut","BIG JUMP SCARE (kid-safe: no face, no gore, only eyes)","SCARE")
s(1.0,"ECU Rocky in a doorway, helmet lamp pointing at camera","Rocky","full-body jolt, helmet jumps up (squash/stretch)","TERROR","lamp flare, shake","—","stinger tail cut dead","smash to black","Second reaction for emphasis","SCARE")
s(2.5,"BLACK → caption fades in, a drip, fades out","—","—","—","—","EARLIER THAT EVENING…","silence, single drip, a far wind","fade","Title cut: promise of the story","")
# ================================================================ A1
seq("A1","THE VILLAGE — a missing child, a legend, two rivals",
 "SET A village (STYLE53 blocks): notice board, Grandpa's porch + campfire, Tilda's house, forest edge to the north, far MOUNTAIN with a tiny light",
 "GRADE dusk already: last red strip of sun sinking behind the forest → cold blue; campfire warm key; low fog creeping from the forest edge; vignette + grain",
 "LAST LIGHT OF SUNSET, sky clear but darkening → black clouds roll in from the north, wind gusts, distant thunder",
 "Sound: wind through empty streets, a loose shutter knocking, crows-free silence, sad oboe → mystery drone → short comic brass for rivals → tense")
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
s(3.5,"TRACKING Rocky wading, water to his knees, others in a line behind","Rocky front with beam, Kai, Brick, Fuse last","they wade in silence; only the beam and dripping","dread","dark water, beam reflections","—","water sloshing, drone, far thunder","cut","Build","")
s(3.0,"MS Rocky looks back over his shoulder","the line behind him","Kai… Brick… and where Fuse was — only his butterfly NET floating, slowly turning","—","ripples","—","silence → low string swell","cut","SCARE: Fuse vanished","SCARE")
s(2.5,"CU Brick","Brick","Brick grabs the net, spins around, beam finds nothing","panic","—","—","heartbeat","cut","Panic","")
s(3.0,"MS lamp flickers — dark 1 second","group","Rocky's lamp stutters; in the dark we hear a splash; lamp back on: Brick is GONE, only his red bandana on the water","horror","lamp flicker, ripples","—","flicker clicks, splash, STINGER","cut","SCARE: Brick vanished (no struggle shown)","SCARE")
s(3.0,"2-SHOT Rocky + Kai back to back","the two left","they press back to back in the water, beam sweeping wildly","terror","—","WHERE ARE THEY?!","drone, whisper-like wind through tunnel","cut","Re-hook: rivals disappearing one by one","REHOOK")
s(3.0,"WIDE far end of the tunnel","the beam reaches a doorway","for a frame, a tall silhouette crosses the doorway carrying something big under each arm","—","—","—","heavy slow steps echo","cut","Audience clue: he carried them out of the deep water (payoff later)","CLUE")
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
s(2.5,"MS Kai hides behind a statue","Kai","Kai peeks out, holding the dead detector like a shield","fear","—","—","—","cut","Kai's reaction","")
s(3.0,"POV Rocky, HB in the beam","HB stops","HB's open hand holds the OTHER HALF of the torn page","—","beam","—","silence → celesta","cut","Turn: an offering","")
s(3.0,"CU HB eyes soften","HB","eyes dim, pupils appear, he blinks shyly, lowers his head","shy, gentle","eye emission 12→3","—","magic soft","cut","Emotion flip","")
s(3.0,"MS Mo runs to HB","Mo slips past Rocky and hugs HB's leg","HB kneels, gently pats Mo's hood","Mo happy; Rocky stunned","—","—","warm swell","cut","Proof: he saved Mo","PAYOFF")

# ================================================================ E2
seq("E2","THE TWIST — he was protecting everyone; Grandpa's friend",
 "STATUE ROOM, torches re-light warmly",
 "GRADE stays dark: torches re-light dim orange, lightning keeps flashing farther away",
 "STORM easing (thunder farther, rain through crack thins)",
 "magic → sad (short) → warm → comedic")
s(3.5,"CU Pip joins the page halves","Pip + HB's hand","halves fit: child in a straw hat + HB holding hands; pixel letters FRIENDS","awe","sparkles","(in-world) FRIENDS","magic chime","cut","TWIST 1","PAYOFF")
s(3.5,"WIDE HB shows the statues","HB walks among the statues, touches one","each statue is a person he once met who ran away — he carved them to have company","lonely","—","—","sad oboe","cut","The statues = loneliness (creepy → sad)","PAYOFF")
s(3.0,"CU HB holds a tiny straw hat","HB","from a shelf he takes a child-size straw hat, holds it to his chest","missing his friend","—","—","music-box","cut","He kept Grandpa's hat","")
s(5.0,"FLASHBACK 4 × 1.25 s (white card border, flash cuts)","new angles of: block under Rocky's boot; HB writing 'MO IS SAFE'; HB putting his cloak on crying Mo in the rain; HB lighting the tunnel torches","each now shows HB clearly helping","—","white flash 2 f","HE WAS HELPING US?!","whoosh-chime per beat","flash cuts","TWIST 2: payoff of clues #2–#5","PAYOFF")
s(3.0,"CU Rocky","Rocky","fear melts; he wipes an eye, smiles","moved","—","—","warm swell","cut","Rocky's arc resolves","")
s(3.5,"2-SHOT handshake","Rocky offers his hand","HB shakes it; Rocky winces at the grip, laughs","both laughing","—","—","musical laugh","cut","Friendship","RELIEF")
s(3.0,"MS the alcove behind the fire — the missing rivals","Brick and Fuse sit wrapped in dry blankets, asleep, safe, snoring softly","Kai shines the lamp: relief; Brick wakes, sees HB, faints standing-up gag… then Fuse quietly tears the REWARD poster","relief → shame","fire glow","—","soft snore, paper tear","cut","PAYOFF: the vanished rivals were rescued from deep water","PAYOFF")
s(3.0,"MS Kai's detector revives","Kai near HB's eyes","the dead detector blinks wildly; Kai shows everyone","proud","blink","—","ticks, ding","cut","Gadget payoff (comedy)","RELIEF")
s(3.0,"WIDE LIGHTNING strikes the mountain — the hall shakes","everyone","dust pours, a big roof slab cracks right above the kids","horror","shake, dust, lightning through cracks","—","huge thunder, rumble","cut","Last scare","SCARE")
s(3.5,"MS HB holds up the falling slab","HB raises both arms and holds the stone slab over the group; Rocky helps push","he sets it aside safely","strain → calm","dust, stone chips","—","stone grind, thud","cut","Protection shown LIVE (not only in flashback)","PAYOFF")
s(3.0,"MS water blocks the old exit — HB builds a stair upward","HB","HB places blocks quickly toward a crack of grey light","focused","block pop-ins","—","block place x4","cut","He leads them out","")
s(3.0,"MS Rocky's lamp dies","Rocky","lamp off; HB leans in — his eyes light the hall like a lamp; Rocky gives a thumbs-up","delighted","eye light","—","click, sparkle","cut","Running gag","")
s(4.0,"WIDE group walks out, HB carries Mo on his shoulder","all","up a stone stair toward cold moonlight","happy","moonlight shaft from the exit, fog","—","warm music","dissolve","Transition","")

# ================================================================ F1
seq("F1","THE SUMMIT IN THE FOG — the light explained (still night)",
 "SET G mountain summit: lantern post, 2-block bench (tall + tiny); the village far below, only Grandpa's porch lantern visible through fog",
 "GRADE cold blue-grey, moon behind moving clouds, thick fog below the summit like a sea; lantern warm-white the only warm point",
 "STORM moves away: rain stops, wind, FOG SEA rises from the valley, moon in and out of clouds",
 "Sound: wind howl, distant rolling thunder, a lonely low music-box (Grandpa's theme, detuned), no bright music")
s(4.0,"WIDE crane-up out of the stair hole onto the summit","all 8 emerge, staggered","the fog sea below hides the whole world; moon slides out of a cloud","awe + unease","fog sea, moon rays","—","wind howl, far thunder","cut","Eerie beauty, not sunshine","")
s(3.5,"MS HB at his lantern","HB","he blinks the lantern twice — the same blink from the village","sad","lantern blink","—","the same chime, detuned","cut","PAYOFF: the light was him signalling","PAYOFF")
s(4.0,"POV long lens down into the fog","only one tiny light below: Grandpa's porch","silence… nothing… then the tiny light blinks twice back","—","emissive blink in fog","—","wind drops to silence → one soft chime","cut","Grandpa answers after 50 years","REHOOK")
s(3.0,"2-SHOT Mo on the tiny seat, HB on the tall","bench","HB looks at Mo where the child used to sit","moved","fog drift","—","detuned music-box","cut","He is not alone now","")

# ================================================================ G1
seq("G1","BACK THROUGH THE FOG — an eerie homecoming and a final sting",
 "SET A village at NIGHT in thick fog: Grandpa's porch with one lantern, Tilda's door, the forest edge; later Rocky's room; final: the statue room",
 "GRADE stays dark: night teal, fog, vignette, grain; warm only at Grandpa's lantern and Tilda's door",
 "THICK FOG, drizzle returns at the end, distant thunder; teaser: storm again over the mountain",
 "Sound: low drone never stops; crickets absent; creaks, a far owl-free wind, heartbeat at the stingers; warm theme only 2 bars at the reunion, then drone returns")
s(4.0,"WIDE village in fog, slow push","silhouettes walk out of the fog toward Grandpa's lantern: Pip, Rocky carrying Mo, Kai, rivals","they appear one by one like ghosts","exhausted, quiet","fog, drizzle","—","footsteps on wet stone, drone, a door creak somewhere","fade","Return, but the mood stays dark","")
s(3.5,"MS Tilda's door opens, warm light spills into the fog","Tilda","she sees Mo, runs, hugs and lifts Mo","tears of joy","warm door light in fog","—","2 bars of warm theme, then drone again","cut","Emotional payoff kept short","PAYOFF")
s(3.0,"MS Tilda looks past them — freezes","Tilda","her smile fades; she points into the fog behind the kids","fear","—","—","silence, heartbeat","cut","Set up a scare","")
s(3.0,"WIDE the forest edge in fog","a TALL silhouette with two white eyes stands where the fog meets the trees — it does not come closer","the eyes glow, unmoving","—","eye glow, fog","—","low string swell, sub boom","cut","Scare: he stays at the edge","SCARE")
s(3.5,"MS Grandpa steps off his porch with his lantern","Grandpa","he walks slowly into the fog toward the eyes, alone, holding the lantern up","calm, determined","lantern halo in fog","—","slow steps, drone, wind","cut","Tension: will he be safe?","")
s(4.0,"2-SHOT Grandpa + HB in the fog","HB kneels; holds out the tiny straw hat","Grandpa takes it; his hand trembles; he puts it on top of his own hat; HB's eyes soften to pale blue","tears, quiet smile","fog swirls around them","—","detuned music-box → one warm chord","cut","Reunion — tender but eerie","PAYOFF")
s(3.0,"MS HB steps back into the fog","HB","he raises one hand (goodbye / see you), the fog swallows him; only the eyes remain a second, then gone","—","fog","—","wind rises, eyes 'hum' out","cut","He doesn't come into the village — mystery stays","")
s(3.0,"MS Wick at the fence in the fog","Wick leans on his staff, lantern","he winks with his one eye and walks away into the fog","knowing","—","—","lantern creak","cut","Payoff: Wick knew","PAYOFF")
s(3.0,"MS rivals","Brick and Fuse take down their REWARD poster and pin MO back up, crossed out with FOUND","they nod at Pip","sheepish","—","(in-world) FOUND","paper, pin","cut","Rivals' arc closes","")
s(3.5,"WIDE the group splits up in the fog","each walks to their own door; Rocky looks back at the forest twice","doors close one by one","uneasy","fog","—","door closes x4, drone","cut","Night closes in again","")
s(3.5,"MS Rocky's room, one candle","Rocky sits on his bed (sitting, not lying), lamp helmet beside him","he finally smiles, blows out the candle","relieved","candle","—","candle puff, silence","cut","False calm","")
s(3.0,"MS Rocky's window in the dark","window, fog outside","…a soft tap on the glass. Rocky freezes","dread","—","—","TAP… TAP…, heartbeat","cut","Build","SCARE")
s(2.5,"CU the window","two pale-blue gentle eyes outside — HB sets Pip's forgotten lantern on the sill","Rocky exhales, waves; the eyes blink 'goodnight' and vanish","relief → small smile","eye glow","—","soft chime","cut","Relief (kid-safe), friendship sealed","RELIEF")
s(4.0,"WIDE village from the hill, fog, drizzle again","village lights go out one by one","the mountain behind: lightning in the clouds","—","lightning far","WOULD YOU BE HIS FRIEND?","thunder roll, drone","fade 12f","End card + comment prompt","")
s(2.0,"BLACK, silence","—","—","—","—","—","2 s of total silence","cut","Make the audience lean in","")
s(3.0,"FINAL STING: statue room, lightning","rows of statues","in a flash we see NEW statues have been carved: Pip, Rocky, Kai, Mo — smiling (he remembers his new friends)","—","lightning flash","—","thunder, music-box note","cut","Creepy-sweet image","SCARE")
s(3.0,"ECU the tiny Mo statue","statue","in the next flash its eyes are… two SMALL white glowing eyes that blink once","—","2 tiny eye glows","THE END…?","STINGER + cut to silence","cut to black","Unsettling final sting (no harm shown)","SCARE")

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
head=f"""# STORYBOARD — MS35 v3 "We Went Looking for HEROBRINE" (horror-film cut)
Horizontal 1920x1080, 24 fps, wordless (faces/poses + short LuckiestGuy captions + in-world signs).
Look: environment STYLE53 (approved Minecraft-like 16x16 world); characters = v5.3 Minecraft-skin style (A/B choice pending).
**This video only (user 2026-12-30): dark horror-film look ALLOWED** — teal-green night grade, fog, vignette, grain, god rays, lightning, particles; camera always moving (dolly/crane/push/pull), varied angles.
Kid-safe: no blood/gore/violence/death/injury shown; nobody is hurt; Herobrine never attacks; Mo is never shown in danger (only safe by a fire). Relief beats are short; the DARK MOOD LASTS TO THE END (night + fog finale, final sting).
**SOUND DESIGN (whole video):** a continuous low drone bed (never fully stops), weather layers (wind/rain/thunder/drips), creaks and distant knocks; music = musiclab moods tense/mystery/sad, detuned music-box for Grandpa's theme; bright themes only in 2-bar bursts. JUMP-SCARE RECIPE: (1) ambience drops to near silence 1–2 s, (2) slow build (heartbeat, rising string or drone), (3) 8–12 frames of total silence, (4) STINGER (orchestral hit + low boom) synced to the image, (5) cut to silence or a dry drip. No real screams/voices (wordless); faces sell the fear.
Generated by /home/user/mc_build/ms35_storyboard_gen.py (edit and re-run). Older: STORYBOARD_MS35_v2.md, _v1.md.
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
