# Generates /home/user/mc_build/STORYBOARD_MS35.md from the shot list below.
# MS35 "We Went Looking for HEROBRINE" (user theme 2026-12-30). Old carrot version: ms35_storyboard_gen_carrot_old.py
import sys
OUT="/home/user/mc_build/STORYBOARD_MS35.md"
SEQ={}   # seq id -> (title, environment, lighting, music)
SH=[]    # shots
def seq(i,title,env,light,music): SEQ[i]=(title,env,light,music); SH.append(("SEQ",i))
STRETCH=1.075  # pacing: emotional/establishing holds +7.5% (not added content); hook (A0) and <2.5 s shots unchanged
def s(dur,cam,pos,act,face,vfx="—",cap="—",sfx="—",trans="cut",purpose="",env=None,light=None,music=None):
    if dur>=2.5 and SEQ and list(SEQ)[-1]!='A0': dur=round(dur*STRETCH*4)/4
    SH.append(dict(dur=dur,cam=cam,pos=pos,act=act,face=face,vfx=vfx,cap=cap,sfx=sfx,trans=trans,purpose=purpose,env=env,light=light,music=music))

# Cast short names: PIP (1.5 u, blue hoodie, green cap), ROCKY (2.15 u, orange miner helmet + lamp, grey-blue jacket),
# KAI (goggles, yellow shirt, brown overalls, satchel), GRANDPA (straw hat, green sweater, beard-less, white brows),
# HB = Herobrine, OUR design (2.6 u, charcoal hooded cloak, violet trim, slate-grey skin, glowing white eyes) — see PLAN §5.

# ================================================================ A0 HOOK
seq("A0","COLD OPEN — flash-forward to the scariest moment (hook ≤5 s)",
    "SET E temple hall (dark): cracked stone-brick pillars, mural wall, one torch in Pip's hand",
    "CAVE/TEMPLE preset: near black, single warm point light on Pip's torch (orange, falloff ~4 m), faint cold bounce",
    "tense (pedal strings) → hard silence")
s(2.0,"MCU Pip 3/4 front, slow push-in, torch lights his face from below","Pip centre, dark doorway behind his left shoulder","Pip tiptoes forward, holding torch high, breath held (chest rise), looks left-right","nervous, eyes wide","torch flame flicker (emissive 255,80,10 str ≥3), dust motes in torchlight","—","torch crackle, slow heartbeat (low drum)","cut","Establish fear + Pip")
s(2.0,"same framing, rack focus to the doorway behind Pip","Pip foreground (soft), doorway 3 m behind","IN THE DARK behind Pip two WHITE GLOWING EYES open (2 px, bright) — Pip doesn't see","Pip unaware","eye glow (emissive white 12, tiny halo via light, no post bloom)","—","sub drone swell, music cuts out","cut","HOOK: the legend is behind him")
s(1.5,"ECU Rocky's face, fast zoom-punch, camera shake","Rocky at Pip's right, helmet lamp swings onto camera","Rocky sees the eyes: jaw drops, whole body jolts, helmet jumps up 0.1 u (squash/stretch)","TERROR (brows up, mouth huge O)","shake 0.4 s, lamp flare","—","stinger_surprise + sharp whoosh, then hard SILENCE","smash cut to black 6f","Jump-scare-lite; cut BEFORE anything is shown")
s(2.5,"black → title card","—","LuckiestGuy caption fades in on black, then out","—","—","EARLIER THAT NIGHT…","clock tick x3","fade from black 12f","Promise: we'll see how they got there")

# ================================================================ A1 THE LEGEND
seq("A1","THE LEGEND — Grandpa's campfire story",
    "SET A village edge at night: campfire ring (cobble + logs) at (0,0), 3 logs to sit on, Grandpa's plank house (warm windows) at (−6,4), dark forest line at y=+14, a far MOUNTAIN silhouette to the north (y=+80) with one tiny white light on top",
    "NIGHT preset: blue moon key (low), WARM campfire point light 800 W orange at (0,0,0.6), window glow; no post grade",
    "night (music-box, soft) → mystery (dorian) under the story → comedic stings for Rocky")
s(4.0,"WIDE establishing, slow crane-down from treetops to the fire","all 4 around the fire: Grandpa (0,−1.6) on log facing +y, Pip (−1.5,0.6), Rocky (1.7,0.8), Kai (0.2,1.8)","sparks float up; Pip toasts a marshmallow-like bread cube on a stick; Kai tinkers with a small box","cosy, smiling","fire sparks (sparse particles), fireflies near forest","—","fire_crackling loop, crickets, owl-free night amb","dissolve from black","Establish place, cast, cosy tone (contrast for later fear)")
s(3.5,"MS Grandpa 3/4, low","Grandpa on log","Grandpa lifts an OLD BOOK from his lap, blows dust off, opens it slowly; looks up at the kids over it","mysterious half-smile, one brow up","dust puff in firelight","—","book open (paper rustle), dust whoosh soft","cut","Introduce the storyteller + the book (key prop)")
s(3.0,"INSERT book cover, top-down","book in Grandpa's hands","cover shows pixel letters HEROBRINE and two white pixel eyes; Grandpa's finger taps the eyes","—","—","(in-world book title) HEROBRINE","tap","cut","Name the legend without words")
s(3.5,"3-SHOT reverse over Grandpa's shoulder (camera at (0.6,−3.2,1.4), 30 mm)","Pip, Kai, Rocky facing camera across the fire, staggered heights, no face hidden","Pip leans in eagerly; Kai pushes goggles up, interested; Rocky slowly hugs his own knees","Pip excited, Kai curious, Rocky uneasy","—","—","—","cut","Three reactions = three personalities")
s(4.0,"INSERT book page, slow push-in","illustrated page: tall dark figure with glowing eyes in a forest, tiny people running away","Grandpa's hand turns the page: second illustration — the figure on top of a MOUNTAIN","—","page illustration = flat 2D pixel art texture; faint warm firelight on paper","—","page turn","cut","Show the legend visually: he lives on the mountain")
s(3.0,"MS Grandpa, he points past camera","Grandpa raises arm, points north","Grandpa points dramatically into the dark, holds the pose","serious, eyes narrowed","—","—","music: low string swell","cut","Lead our eyes to the mountain")
s(3.5,"WIDE from behind the kids toward the north, long lens 85 mm","silhouettes of the kids' heads foreground, mountain far away","on the mountain top a tiny WHITE LIGHT blinks twice, then goes out","—","emissive dot on mountain, 2 blinks","—","single soft chime (bell, reverb)","cut","Re-hook: the legend might be real")
s(2.5,"CU Rocky","Rocky","Rocky jumps, helmet lamp clicks ON by itself from his flinch; he grabs the brim with both hands","scared, mouth wobbly","lamp beam cone (emissive, 30% alpha)","—","ui_click, comic boing small","cut","Comedy: big Rocky is scared of the dark; plant his lamp (it flickers later)")
s(3.5,"MS Kai sneaks a torch under his chin","Kai leans behind Rocky","Kai holds Pip's spare torch under his chin (spooky up-light), taps Rocky's shoulder; Rocky turns — sees the glowing face — jumps off the log and lands behind it, only helmet visible","Kai spooky grin; Rocky TERROR","torch up-light on Kai","—","stinger_surprise (small), boing, thud","cut","Comedy: establishes Rocky's fear before the trip")
s(3.0,"2-SHOT Pip + Kai laughing, Rocky peeks up","Rocky's eyes over the log","Pip and Kai laugh; Rocky rises slowly, pouting, brushes off his jacket","laughing / grumpy","—","—","musical laugh","cut","Release, friendship tone")
s(3.0,"CU Pip","Pip","Pip stands up on the log, fist raised, grin","determined, sparkling eyes","—","WE'RE GOING!","stinger_success (light)","cut","Goal stated: find Herobrine")
s(3.0,"2-SHOT Kai + Rocky","Kai (0.2,1.8), Rocky (1.7,0.8)","Kai nods and raises his little box (antenna pops up); Rocky shakes his head NO very fast (head + helmet overlap)","Kai smug; Rocky horrified","—","—","spring boing (antenna), swish x3","cut","Team split: two in, one scared")
s(3.5,"MS Grandpa","Grandpa","Grandpa closes the book, looks at the mountain; the smile fades; he quietly rubs the brim of his straw hat","SAD, distant (brows tilted, mouth flat)","—","—","music: one sad oboe phrase (2 bars)","cut","PLANT: Grandpa has a secret connection (payoff: FRIENDS page 6:18, reunion 7:38)")
s(3.0,"MCU Grandpa yawning, 2 jump cuts","Grandpa","Grandpa yawns big, waves the kids off to bed, his eyes close; he dozes off sitting (head nods, upright — NOT lying)","sleepy → asleep","Zzz pixel icons","—","yawn = musical bassoon slide, soft snore woodwind","jump cut","Time + opportunity for the page")
s(3.0,"INSERT book on Grandpa's lap, wind gust","book","a wind gust flips pages; a TORN HALF-PAGE slips out and flutters toward Pip","—","leaf + paper drift (2 bones flutter)","—","wind gust (mild-wind), paper flutter","cut","Plant clue #1: the torn page")
s(3.5,"MS Pip catches the page","Pip at (−1.5,0.6)","Pip catches it, looks: a CHILD in a STRAW HAT holding the hand of… (the other half is torn off — only a dark sleeve and one white eye-dot at the tear)","curious → puzzled","—","—","paper rustle, mystery chime","cut","Clue #1 readable: kid in straw hat + half of a dark figure")
s(3.0,"CU Pip, then he looks at sleeping Grandpa's straw hat","Pip, Grandpa soft in background","Pip compares hat on page vs Grandpa's hat, shrugs, folds the page, puts it in his hoodie pocket","thinking, then cheerful","—","—","paper fold, pocket rustle","cut","Pip keeps the page → needed in the twist")
s(4.0,"WIDE, fire burns lower","Grandpa asleep on log; kids walk off toward Pip's house","Kai pats Pip's back; Rocky walks backwards watching the dark forest, bumps into a fence post, jumps","—","fire embers","—","footsteps grass, wood bump, boing","dissolve 12f","Close the scene with a laugh")

# ================================================================ A2 DEPARTURE
seq("A2","DEPARTURE — the plan, the gadget, Rocky can't stay alone",
    "SET A village path at night (later same night): lantern post at the forest gate (0,12), path into the trees",
    "NIGHT preset, warm lantern at gate",
    "build (light) → comedic → mystery")
s(3.0,"MS Pip packing, 3/4 high","Pip at his doorstep","Pip stuffs a torch, bread and a pickaxe into a backpack, jumps to close it","excited","—","—","item pickups x3, zipper-like cloth swish","cut","Preparation, pace up")
s(3.5,"CU Kai's gadget","Kai holding the box","Kai flips a switch: a needle dial and a small round lamp; he waves it at Pip's eyes — lamp blinks fast; grins","proud nerd smile","lamp blink emissive green","(label on box) EYE-DETECTOR 3000","ui_click, beep-free: blink = soft tick sound","cut","Gadget rule: blinks near glowing eyes (pays off 3x)")
s(4.0,"MS Pip passes sleeping Grandpa at the fire","Grandpa asleep sitting on the log (upright), Pip tiptoes past","Pip stops and lays a wool blanket over Grandpa's shoulders (rigid blanket mesh, no cloth sim), tucks the book under Grandpa's hand","tender","embers","—","fire low crackle, soft music-box","cut","Pip's kindness (sets him up as the one who will understand HB)")
s(3.0,"INSERT Grandpa smiles in his sleep","Grandpa","Grandpa smiles in his sleep, mumbling (mouth moves, no sound) — his hand touches his hat","peaceful","Zzz","—","soft snore woodwind","cut","Grandpa ↔ hat link repeated")
s(3.0,"2-SHOT Pip + Kai at gate, lantern","Pip (−0.6,12), Kai (0.6,12)","they high-five, turn and step into the dark path together","brave grins","—","—","high-five clap, footsteps","cut","Departure")
s(3.0,"MS Rocky at his window, inside warm room","Rocky behind window glass","Rocky waves them off happily, closes curtain — relieved","relieved","—","—","curtain swish","cut","Rocky stays home… for now")
s(3.5,"MS Rocky's room interior","Rocky in his room, one glowstone lamp","glowstone lamp flickers and goes OUT; total dark except his helmet lamp; something creaks","freeze → panic","lamp goes out (light keyed to 0)","—","creaky-door-hinge-spooky, wood creak","cut","Cause: alone in the dark is WORSE")
s(2.5,"WIDE exterior, house","Rocky's door","door bursts open, Rocky sprints out with helmet lamp swinging","panic run","speed lines subtle","WAIT FOR MEEE!","door slam, fast footsteps, whoosh","cut","Comedy re-hook + Rocky joins")
s(3.5,"MS at forest gate, Pip and Kai turn","Pip, Kai at (0,13.5); Rocky skids in from behind (0,10)→(0,12.6)","Rocky skid-stops between them, pretends to be calm, adjusts helmet, gives thumbs-up (shaking hand)","Pip & Kai amused; Rocky fake-brave","dust puff at skid","—","skid (gravel), thumbs-up = tiny ding","cut","Trio formed; Rocky's fear = running gag")
s(4.0,"WIDE low, trio walking into the forest path, camera static, they walk away from lens","trio in a line, Rocky clinging close behind Pip","trees close around them; the gate lantern behind them gets smaller","—","fireflies","THE DARK FOREST","crickets → quieter, wind in leaves","dissolve 12f","Chapter card; enter location 2")

# ================================================================ B1 DARK FOREST
seq("B1","THE DARK FOREST — signs, false scares, the invisible helper",
    "SET B forest: tall dark oaks (wide spacing ≥3 u around path), path 3 u wide, bushes BEHIND path only, a block sign 'TURN BACK', a 2-wide ravine at y=+40 (depth 4), mossy cobble rocks",
    "FOREST NIGHT preset: moonlight through canopy (sparse sun 0.25 blue), Rocky helmet spot light (warm white, cone 35°), Pip's torch (orange point); optional thin world-volume mist (density low, test CPU cost)",
    "mystery (dorian) → sneaky → tense → comedic release")
s(3.5,"TRACKING side (camera −x, 35 mm), slow","trio walk (0,16)→(0,22) in single file: Pip front with torch, Kai, Rocky","Pip walks bravely, Kai checks detector, Rocky walks on tiptoe looking up at every branch","Pip curious, Kai focused, Rocky scared","fireflies, torch flicker","—","footsteps leaves, owl-free amb, branch creak","cut","Travel + character staging")
s(3.0,"POV Rocky, helmet beam sweeps across trees","beam on tree trunks","beam passes a trunk — a carved FACE in the bark? no: just a knot; beam swings back, it is only a knot","—","beam","—","tree-creaking","cut","False scare 1 (tension builder)")
s(2.5,"CU Rocky","Rocky","Rocky exhales, wipes forehead, then a leaf falls on his helmet; he jumps 0.3 u","relief → yelp","leaf drop","—","boing small, rustle","cut","Comedy beat")
s(3.0,"MS Kai's detector","Kai stops, detector lamp starts BLINKING","Kai raises a hand: STOP; all freeze; Kai points the box at a bush","alert","detector blink green","—","tick-tick accelerating","cut","Tension: the gadget detects eyes")
s(3.0,"WIDE the bush, slow push-in","bush at (2.5,25), trio left foreground","inside the bush two WHITE DOTS glow side by side…","—","2 emissive dots","—","heartbeat drum, music drops","cut","False scare 2 setup")
s(2.0,"CU trio faces, 3-in-a-row (low, 40 mm)","Pip, Kai, Rocky","all three lean back slowly, Rocky grabs Kai's shoulder","fear","—","—","sub drone","cut","Shared fear")
s(3.0,"MS bush","bush","the two dots float apart — they're two FIREFLIES; they fly out, circle Rocky's helmet","—","fireflies drift with soft paths","—","musical 'blip' x2, comedic flute","cut","Release: false alarm")
s(3.0,"3-SHOT","trio","Pip and Kai laugh; Kai shakes his detector, taps it; Rocky pretends he wasn't scared, swats a firefly","laughing; Rocky embarrassed","—","—","laugh = musical phrase (no voices)","cut","Comedy + plant: detector reacts to any glow (rule)")
s(3.5,"WIDE high, a FORK in the path","fork at (0,26): left path pitch black, right path has a faint torch far away","trio stop at the fork; Kai's detector shows nothing; Pip points at the distant torch on the right","thinking","distant torch flicker","—","owl-free night amb, wind","cut","Choice point (helper again guides them)")
s(3.0,"MS Rocky points left (dark) — then sees the dark, points right instead","trio at fork","Rocky confidently points left, looks at the black path, slowly swings his arm to point right; everyone nods","comic retreat","—","—","comedic 'bwomp' tuba","cut","Comedy + they take the guided path")
s(3.5,"WIDE, an animal-like RUSTLE, Rocky hides behind tiny Pip","trio on the right path","a bush rustles; Rocky crouches behind Pip (Rocky 2× bigger, totally visible); Pip raises his torch bravely; a small wind blows leaves out of the bush — nothing","Rocky hiding; Pip brave","leaf burst","—","rustle-dry-leaves, wind","cut","Visual gag: big hides behind small")
s(2.5,"CU Kai deadpan","Kai","Kai looks at Rocky hiding behind Pip, raises one eyebrow; Rocky stands up, whistles innocently (mouth 'O')","deadpan / innocent","—","—","short whistle (flute 3 notes)","cut","Character comedy")
s(3.5,"TRACKING front (camera walks backwards ahead of them, 28 mm)","trio walk (0,27)→(0,31)","walking deeper; trees get bigger; moon disappears behind clouds — light drops","nervous","moon light keyed down 50%","—","wind rises, tree creak","cut","Escalation of darkness")
s(3.5,"WIDE, the path ahead","block SIGN at (0,34) in the middle of the path, words 'TURN BACK' made of dark blocks","trio approach and stop in front of it","—","—","(in-world sign) TURN BACK","music: tense pedal hits","cut","Clue #2: a warning (payoff ravine)")
s(2.5,"CU Rocky reads it","Rocky","Rocky reads, nods firmly, turns 180° and marches back the way they came","decided, 'nope'","—","—","comedic sting, footsteps fast","cut","Comedy: Rocky obeys instantly")
s(3.0,"2-SHOT Pip grabs Rocky's jacket","Pip catches Rocky by the jacket back, Rocky keeps walking in place (feet slipping on leaves)","Pip pulls; Rocky's legs keep 'running' on the spot, then he gives up and droops","Pip determined; Rocky defeated pout","leaf scuff particles","—","scuff loop, boing","cut","Physical comedy, Pip leads")
s(3.0,"MS Kai examines the sign","Kai crouches at the sign base","Kai notices the blocks are FRESH (no moss) and there are BIG footprints (long, narrow) going around it","suspicious, curious","—","—","ding (soft clue sound)","cut","Clue #3: someone was here recently, someone tall")
s(3.5,"INSERT footprints, Pip's boot beside one","big narrow print vs Pip's small boot","the print is 2× longer than Pip's foot","—","decal prints on dirt","—","pop","cut","Scale clue: he is TALL")
s(3.0,"POV between trees, deep in the forest, long lens","far between trunks, 20 m away","for 1.2 s a TALL DARK SILHOUETTE stands between two trees with glowing eyes — then the moon goes dark and it's gone","—","eyes emissive; silhouette is a flat dark shape (unlit)","—","single low cello note","cut","Re-hook ~2:46: first real glimpse (only the audience)")
s(2.0,"CU Pip turns his head","Pip","Pip looks at that spot a beat too late — nothing; frowns","suspicious","—","—","—","cut","Dramatic irony")
s(4.0,"TRACKING side, faster, trio walks on, edge of the RAVINE ahead (unseen to them, viewers see it)","trio (0,36)→(0,39.2); ravine edge at y=40","Rocky walks backwards watching behind them (scared), heading straight toward the ravine edge","Rocky looking back","—","—","music: tense rising","cut","Suspense: Rocky will step into the gap")
s(2.5,"LOW CU Rocky's boot at the edge","boot on the edge block; ravine dark below","Rocky's boot steps OUT over the void","—","small pebbles fall (2 cubes)","—","stone crumble, music stab","cut","Peril")
s(2.0,"ECU same angle, motion-held","boot mid-air","a DARK HAND (slate grey, long fingers, violet sleeve edge) slides a stone block under the boot in 4 frames and pulls back out of frame — boot lands safely ON the new block","—","block pop-in with dust","—","stone place (thunk), soft whoosh","cut","CLUE #4: an invisible helper (audience sees, heroes don't)")
s(3.0,"MS Rocky turns, sees the ravine","Rocky standing on the single new block over the gap","Rocky looks down, realises, windmills arms, leaps back to the path (big jump, lands crouched)","shock → terror","dust puff","—","whoosh, land thud","cut","Comic peril")
s(3.0,"3-SHOT at the edge","Pip and Kai rush up beside Rocky","they look down into the ravine, then back toward the sign behind them — the sign was a WARNING","realisation, wide eyes","—","—","ding (realisation)","cut","Cause→effect: the sign protected them (first doubt about 'scary' Herobrine)")
s(4.0,"WIDE Kai builds a bridge","Kai places 3 blocks across the 2-wide ravine (block by block, from the edge)","trio cross carefully: Pip runs, Kai walks, Rocky crawls-walks bent low with arms out (NOT crawling on floor)","focused; Rocky terrified","block pop-ins","—","block_place x3, careful steps","cut","Problem solved by the heroes themselves")
s(3.0,"MS on the other side, cave mouth ahead","trio arrive at a hill face with a dark CAVE entrance (3 u high)","torches on both sides of the entrance light up BY THEMSELVES one after another (left then right)","shock","torch light-on (key from 0 to full in 3f) + flame grows","—","fire ignite whoosh x2","cut","Creepy → actually helpful (payoff in twist)")
s(3.5,"MS trio react","trio in front of the cave","Rocky points at the torches, mouths 'WHO?!'; Pip shrugs and smiles, walks in; Kai follows; Rocky looks back at dark forest, then runs in after them","Rocky panicked; Pip brave","—","THE DEEP CAVE","footsteps → stone, cave reverb starts","dissolve 12f","Chapter card; location 3")

# ================================================================ C1 THE CAVE
seq("C1","THE DEEP CAVE — the detector goes crazy, Rocky's lamp dies, Pip falls",
    "SET C cave: tunnel 3–4 u wide, ≥3.5 u high (rule: no narrow tunnels), stone + andesite-like smooth grey blocks (flat colour, no noise), small ore-like colour blocks (OUR colours: teal + pink crystals, no Mojang ores), mural scratches on walls, a cracked floor patch at (0,62)",
    "CAVE preset: no sky light; torches on walls every 6 u (orange points), Rocky's helmet spot, crystals emissive dim teal; dark between torches",
    "mystery → tense → comedic → tense hit")
s(3.5,"WIDE tunnel, static, torches receding","trio enter from back (0,48)→(0,52)","they walk under the first wall torch; long shadows","awe + nerves","crystal glints","—","cave amb (low wind), drip (small water splash, sparse), footsteps stone","cut","Establish cave scale + light rhythm")
s(3.0,"MS crystals, Pip touches one","Pip at teal crystal cluster","Pip taps a crystal; it chimes and glows brighter for a second","delighted","crystal glow pulse","—","chime (bell)","cut","Wonder beat (not only fear)")
s(3.0,"CU Kai's detector","Kai","detector blinks FAST, needle swings to the max, the box shakes in his hands","excited → nervous","fast blink","—","rapid ticks","cut","Escalation: he is close (true this time)")
s(3.5,"MS wall drawing","wall at (−1.8,55)","Pip's torch reveals a scratched drawing: tall figure + tiny figures holding torches, all smiling (children's style)","Pip puzzled","—","—","mystery chime","cut","Clue #5: someone drew friendly pictures (setup for murals)")
s(3.0,"MS Rocky's lamp flickers","Rocky","his helmet lamp flickers, he taps it, it steadies; taps again — dies completely","nervous → panic","lamp flicker (keyed)","—","electric-free: soft click x3","cut","Running gag escalates")
s(3.0,"DARK frame: only Pip's torch far left, Rocky in near darkness","Rocky (1,57) almost black, Pip's torch 3 u away","in the dark beside Rocky's head appear two GLOWING EYES…","—","2 emissive dots","—","drone, heartbeat","cut","Jump-scare-lite setup")
s(2.0,"CU Rocky shaking, whips his head","Rocky","Rocky screams (silent), smacks his helmet — lamp ON: the 'eyes' are Kai's GOGGLES reflecting Pip's torch, Kai's face 20 cm from his","scream → embarrassed","lamp flash on; goggle lens reflection highlights","—","stinger_surprise (short), then comedic 'wah-wah' trombone","cut","Comedic release (Kai's goggles)")
s(3.0,"2-SHOT Kai + Rocky","Kai pushes goggles up, giggles; Rocky puts hand on chest, then pretends to fix his helmet","—","Kai laughing; Rocky sulky","—","—","laugh musical","cut","Breather")
s(4.0,"WIDE crane-up, a big CRYSTAL CAVERN opens","trio step into a round chamber (12 u wide, 8 u high) full of teal + pink crystal clusters and glowing mushroom-like plants (OUR design: round caps, flat colours)","they walk in slowly, heads tilting up","awe, all three smile","crystal emissive glow, slow floating light motes","—","choir pad (magic mood), chimes","cut","Wonder: the adventure is beautiful, not only scary (pacing breath)")
s(3.5,"MS Rocky relaxes","Rocky among glowing plants","Rocky smiles for the first time, touches a glowing cap; it bounces (squash) and lights up his face","delighted","glow pulse","—","boing soft, chime","cut","Rocky can enjoy the dark when there is light (theme)")
s(3.5,"WIDE, a SHADOW passes across the crystals","high ledge at (4,58,5) above the chamber","a tall shadow glides across the crystal wall (the silhouette walking on the ledge above, out of their sight); crystals dim as it passes","—","shadow = dark card moving across emissive wall; eyes 2 dots briefly","—","low cello, crystals 'hum' down","cut","Audience re-hook: he is following them")
s(2.5,"CU Kai","Kai","Kai looks up at the ledge — empty; detector blinks once","suspicious","—","—","single tick","cut","Tension maintained")
s(3.5,"TRACKING behind trio, tunnel bends","trio walk around a bend (0,58)→(1,61)","Pip runs ahead, excited, toward a strange light glow at the far end","Pip eager; Kai and Rocky behind","far white glow at tunnel end (emissive)","—","footsteps, music: mystery motif","cut","Pip's curiosity drives him forward (cause for the fall)")
s(2.5,"LOW CU cracked floor","cracked block patch (cracks = dark lines decal)","Pip's boot lands on the cracked block; a crack spreads under it","—","crack decal grows (3 stages)","—","stone crack sfx","cut","Plant the danger 0.5 s before")
s(2.5,"MS Pip, 3/4 front","Pip on the crack","Pip freezes, looks down, looks up at camera","'uh-oh' face","—","—","silence 1 beat","cut","Comic timing before the drop")
s(2.0,"WIDE same tunnel","floor patch","floor breaks; Pip drops straight down out of frame (only 3 u, into the lower tunnel); his CAP pops off and lands on the edge","—","block break particles (stone chips)","—","rock break, whoosh down","cut","Separation (act break)")
s(3.0,"MS Kai and Rocky run to the hole","Kai (0,61.2), Rocky (0.8,61.4) at the edge","they kneel at the edge (deep crouch), look down into darkness","shock, fear","dust rising from hole","PIP?!","footsteps run, music hit","cut","Re-hook ~4:10: Pip is gone")
s(2.5,"CU Rocky picks up Pip's cap","Rocky","Rocky lifts the green cap, stares at it","worried, guilty","—","—","cloth rustle","cut","Emotional object; motivates Rocky")

# ================================================================ C2 PIP ALONE / ROCKY'S CHOICE
seq("C2","PIP ALONE + ROCKY'S CHOICE (cross-cut)",
    "SET C2 lower tunnel (below the hole): 4 u wide, smooth stone, no torches; leads to a carved stone doorway with pillars (temple entrance). Upper tunnel = SET C",
    "LOWER: Pip's dying torch only, then helper torches (orange); UPPER: Kai's lantern-free, only Rocky's lamp",
    "tense → magic (soft celesta when the torch appears) → epic (small, Rocky's courage)")
s(3.0,"MS Pip in lower tunnel, landing","Pip lands at (0,62,−3) in a CROUCH (squash), stands up, dusts off","his torch sputters to a tiny flame","dizzy → scared","torch flame shrinks","—","land thud, torch sputter","cut","Pip alone, light dying")
s(3.0,"CU Pip, torch goes out","Pip","the flame dies; only a faint teal crystal glow on his face; he hugs himself","scared, small","torch light keyed to 0","—","fizz, silence, tiny heartbeat","cut","Lowest point for Pip")
s(3.0,"MS Pip from the side, dark","Pip centre, darkness right","from the right, a LONG DARK ARM (same slate hand, violet sleeve) gently places a lit torch on the floor beside Pip, then withdraws","Pip gasps, steps back","new torch light-on","—","torch ignite, soft celesta note","cut","CLUE #6: the helper again — gentle")
s(3.0,"POV Pip, down the tunnel","tunnel ahead","one after another, torches on the walls light up into the distance, making a PATH toward a carved doorway","—","torch chain light-on, 0.3 s apart","—","ignite x5 (pitch rising)","cut","Invitation (re-hook)")
s(3.0,"CU Pip","Pip","Pip picks up the torch; fear turns into curiosity; he takes a breath and walks forward","brave","—","—","music: magic motif","cut","Pip chooses to follow")
s(4.0,"WIDE side room off the tunnel (cutaway wall), Pip peeks in","small stone room (4×4, 3.5 u high): a stone table, TWO chairs — one tall, one tiny and dusty — a drawing on the wall of two figures","Pip steps in with his torch, looks around slowly","curious → touched","dust motes","—","echo footsteps, music-box (Grandpa theme, far)","cut","HB's home: he lives alone (setup)")
s(3.5,"INSERT the tiny chair","tiny dusty chair facing the tall one","Pip wipes the dust off the tiny chair seat with his sleeve — it's been empty for a long time; a cobweb-free clean ring where a cup stood","sad","dust puff","—","cloth wipe","cut","Loneliness made visible (someone used to sit here)")
s(3.0,"CU Pip","Pip","Pip looks back at the torch path, no longer scared; a small determined nod","empathy, resolve","—","—","—","cut","Emotional shift: Pip starts to understand")
s(3.0,"UPPER: MS Kai places blocks down the hole","Kai at the hole","Kai builds a block STAIRCASE down into the hole (3 blocks, snappy); the detector on his belt blinks, then its light dies (battery)","determined → dismay","block pop-ins; detector light dies","—","block_place x3, sad 'power down' tone (descending chime)","cut","Kai's tool fails → only Rocky's lamp remains")
s(3.5,"MS Rocky at the top of the stairs, looking down into black","Rocky (0.5,61), Kai one step lower looking up at him","Kai points at Rocky's helmet lamp — Rocky must lead; Rocky shakes, steps back","Kai pleading; Rocky terrified","lamp beam into dark","—","drone","cut","Rocky's choice")
s(3.0,"CU Rocky looks at Pip's cap","Rocky","Rocky looks at the cap in his hands… takes a breath… puts the small cap ON TOP of his helmet (tiny on him)","fear → resolve (brows lower, mouth firm)","—","—","music: small epic rise (strings + timpani soft)","cut","Courage arc turning point")
s(3.5,"LOW WIDE stairs, Rocky goes first","Rocky walks down the stairs into the dark, beam ahead; Kai follows","Rocky's knees shake but he keeps walking; Kai holds his jacket","brave but scared","beam","—","footsteps stone, heartbeat steady","cut","Character growth, cause for later climax")

# ================================================================ D1 THE TEMPLE
seq("D1","THE LOST TEMPLE — the murals tell another story",
    "SET D ancient temple hall: 10×14 u, ceiling 6 u, stone-brick pillars (cracked, flat colours), mossy edges (soft green, no noise), MURAL WALL with 4 pixel-art panels, an alcove with an old wooden chest, big doorway behind (doorway from A0 hook)",
    "TEMPLE preset: torches on pillars (lit by the helper), soft teal crystal fill, moon shaft from a roof crack (cool spot)",
    "mystery → magic (wonder) → tense")
s(4.0,"WIDE, crane-up as Pip enters","Pip enters (0,70)→(0,73) with torch","the hall opens up; pillars, the roof crack with a moonbeam","awe, mouth open","dust motes in moonbeam","THE LOST TEMPLE","reverb footsteps, choir pad soft","dissolve 12f","Chapter card; location 4, wonder")
s(3.5,"MS Pip at mural 1","mural panel 1 (pixel art): the tall figure alone on the mountain","Pip lifts the torch to look","curious","—","—","—","cut","Murals = silent storytelling")
s(3.5,"INSERT murals 2 & 3, slow pan","panel 2: villagers running from his glowing eyes; panel 3: the figure sitting alone, eyes dim, head down","torchlight pans across","—","—","—","sad oboe phrase","cut","His pain: everyone runs from his eyes")
s(4.0,"INSERT mural 4, push-in","panel 4: the figure holding hands with a CHILD in a STRAW HAT; both smiling","—","—","—","—","music-box motif (Grandpa's theme)","cut","The same picture as the torn page")
s(3.5,"CU Pip pulls out the torn page","Pip holds the page up next to mural 4","the page half matches the mural's child exactly","realisation","—","—","ding","cut","Clue #1 connects to murals")
s(3.0,"CU Pip","Pip","Pip looks from page to mural… whispers (no sound, mouth shape 'O') — he recognises the straw hat","eyes wide → small gasp","—","GRANDPA?!","stinger_reveal (soft)","cut","Mid-twist re-hook ~5:17")
s(3.5,"MS doorway, Rocky + Kai enter","Rocky first (cap on helmet), Kai behind","Rocky sees Pip, runs to him, lifts him in a big hug (Pip's feet off the ground), puts the cap back on Pip's head","relief, joy","—","—","footsteps run, cloth, warm music swell short","cut","Reunion, Rocky's bravery paid off")
s(3.5,"3-SHOT at the mural (camera (−2.5,72,1.5), 28 mm, staggered)","Pip (0,75.5) pointing at mural 4, Kai (1.2,75), Rocky (2.2,74.6) back-right","Pip shows the page; Kai compares; Rocky scratches his helmet, confused","Pip excited; Kai thinking; Rocky lost","—","—","—","cut","Team shares the clue")
s(2.5,"MS alcove chest","old chest in alcove","Kai notices something on the chest: a tiny old STRAW HAT (child-size) lies on it","surprised","dust","—","mystery chime","cut","Clue #7: the hat itself is here")

# ================================================================ D2 THE ENCOUNTER (hook payoff + chase)
seq("D2","THE ENCOUNTER — the hook moment, the chase, Rocky stands up",
    "SET D temple hall + side corridor (4 u wide) to a DEAD END wall with a mural",
    "TEMPLE preset; torches go out one by one at the start (helper is shy?) → only Pip's torch + Rocky's lamp; HB eyes emissive white",
    "tense → (silence) → chase → tense pedal → silence")
s(3.0,"WIDE hall","trio by the mural","the pillar torches go out one by one from the far end toward them","fear rising","torches keyed off in sequence","—","fizz x6 approaching","cut","Escalation: darkness comes")
s(2.0,"MCU Pip (EXACT repeat of hook shot 1 framing)","Pip centre, doorway behind","Pip holds torch up, nervous (same as hook)","nervous","torch flicker","—","heartbeat","cut","Callback — the audience knows what's next")
s(2.0,"rack focus to doorway (= hook shot 2)","doorway behind Pip","two WHITE EYES open in the dark","—","eye glow","—","drone swell → silence","cut","Hook moment delivered")
s(1.5,"ECU Rocky (= hook shot 3)","Rocky","Rocky's terror take","TERROR","shake","—","stinger_surprise","cut","Hook matched")
s(3.0,"WIDE, HB steps into the moonbeam","HB (0,79) steps forward from the doorway, 3 u from the trio; trio (0,75)","Herobrine fully seen for the first time: 2.6 u, dark hooded cloak, eyes blazing; he slowly raises one long hand toward them","— (HB face in hood shadow, only eyes)","moonbeam on cloak edges; cloak tassels sway (bones)","—","low choir chord, single deep drum","cut","REVEAL of Herobrine — scary but not violent")
s(2.0,"CU trio","trio","all three scream (silent mouths) and run","panic","—","—","whoosh","whip-pan","Start chase")
s(3.5,"TRACKING chase, side corridor (camera ahead, backwards dolly, 24 mm)","trio run (0,74)→(6,74) down the corridor; HB far behind walking SLOWLY with hand still raised","Rocky runs with Pip under one arm and Kai by the hand; HB follows calmly","panic","speed lines subtle, torch trail","—","chase music, footsteps fast","cut","Chase energy (no violence: HB only walks)")
s(3.0,"WIDE corridor gap","a 2-block gap in the corridor floor (broken), trio approach running","Rocky leaps it with Pip under his arm and Kai's hand in his — all land safely, Rocky stumbles 2 steps and recovers (no fall)","panic → relief","dust","—","jump whoosh, land thud, stumble steps","cut","Action beat in the chase")
s(2.5,"MS HB reaches the gap","HB at the gap","HB calmly places one block in the gap and steps over it (no hurry)","eyes only","block pop-in","—","block place, slow step","cut","Even in the chase he builds, not destroys (hint)")
s(2.5,"MS HB walking (low angle)","HB in corridor","HB walks with long smooth strides; something small swings in his raised hand (we can't see what)","eyes only","—","—","heavy slow steps","cut","Plant: he's holding something (payoff)")
s(3.0,"WIDE dead end","trio hit the end wall at (9,74)","they spin around: no way out","horror","—","—","impact thud, music cuts","cut","Trapped")
s(3.5,"MS Rocky steps in front, wide 3/4","Rocky (8.2,74) in front, Pip and Kai behind him","Rocky puts Pip down, spreads both arms wide to shield his friends; knees shaking, helmet lamp pointed at the dark","fear + COURAGE (brows set, mouth tight)","lamp flicker","—","music: tense pedal, one heroic horn note","cut","CLIMAX of Rocky's arc: the scared one protects")
s(3.0,"POV Rocky, HB enters the beam","HB (4.5,74) walks into the lamp beam and STOPS","HB stops 2.5 u away; his raised hand opens — it holds the OTHER HALF of the torn page","—","beam on HB","—","silence, then soft celesta","cut","Turn: the scary gesture was an offering")
s(3.0,"CU HB, eyes soften","HB face in hood","HB's eyes dim from blazing white to soft pale glow; pixel pupils appear; he blinks shyly and lowers his head","shy, gentle (eyes curved)","eye emission 12→3 over 1 s","—","music: magic, warm","cut","Emotion flip: he's shy, not evil")
s(3.0,"2-SHOT Rocky + HB (side, 35 mm)","Rocky (8.2,74), HB (5.7,74) kneels on one knee to be smaller","HB kneels, holds out the half page with both hands; Rocky lowers his arms slowly","Rocky confused → calmer; HB hopeful","—","—","—","cut","Trust begins")

# ================================================================ E1 THE TWIST
seq("E1","THE TWIST — he was helping all along; Grandpa was his friend",
    "SET D side corridor / then temple hall; torches re-light warmly",
    "TEMPLE preset warmed: all pillar torches back ON, more orange, moonbeam",
    "magic → sad (short, tender) → warm → comedic")
s(3.5,"CU Pip steps out from behind Rocky","Pip moves to Rocky's side, then forward","Pip takes his half page from his pocket and walks to HB, holds it next to HB's half","brave, gentle","—","—","paper rustle","cut","Pip's curiosity leads to understanding")
s(4.0,"INSERT the two halves join, top-down","two page halves in Pip's hand + HB's long hand","the halves fit: the CHILD in a straw hat + HB, holding hands; pixel letters at the bottom: FRIENDS","—","soft glow outline on the joined page (magic sparkles, 6 particles)","(in-world) FRIENDS","magic chime, music-box Grandpa theme","cut","TWIST 1: Herobrine was Grandpa's childhood friend")
s(3.0,"CU HB","HB","HB unhooks the tiny STRAW HAT from his belt (from the chest), holds it to his chest; looks toward the mountain (off-screen) sadly","lonely, missing his friend","—","—","sad oboe 2 bars","cut","He kept the hat for 50 years: loneliness")
s(5.0,"FLASHBACK MONTAGE 4 × 1.25 s — new angles of earlier moments (no colour grade; a thin white card border in the overlay layer marks 'memory'), white flash between","re-use: (a) TURN BACK sign, (b) block under Rocky's boot, (c) cave torches lighting themselves, (d) torch placed beside Pip","each beat now shows HB's hand/silhouette clearly doing it","—","white flash 2f between","HE WAS HELPING US?!","whoosh-chime per beat","flash cuts","TWIST 2: every 'scary' sign was protection — payoff of clues #2, #4, #6")
s(3.0,"CU Rocky","Rocky","Rocky's fear melts: shoulders drop, he smiles, wipes his eye","moved, warm","—","—","warm swell","cut","Rocky's arc resolves")
s(3.5,"2-SHOT Rocky + HB","Rocky walks forward, offers his hand","HB looks at it, unsure, then shakes it (his hand is much longer); Rocky winces comically at the strong grip, then laughs","HB surprised → happy; Rocky laughs","—","—","handshake pat, musical laugh","cut","Friendship")
s(3.0,"MS Kai's detector","Kai holds the detector near HB's eyes","detector (battery dead) suddenly blinks to life FAST from HB's glow; Kai shows it to everyone, proud","proud nerd","detector blink","—","tick-tick, ding","cut","Gadget payoff #2 (comedy)")
s(3.5,"MS Rocky's lamp dies again","Rocky","Rocky's helmet lamp flickers off; darkness on his side","annoyed","lamp off","—","click-click, sad trombone note","cut","Running-gag setup for the button")
s(3.5,"MS HB leans in","HB bends down beside Rocky","HB's soft white eyes light up the corridor like a lamp; Rocky looks at him — HB tilts his head like 'better?'","Rocky delighted; HB shy smile","eye glow light (point light at eyes, white, 150 W)","—","magic sparkle","cut","Joke: his eyes are the best lamp")
s(3.0,"3-SHOT + HB, hall","Pip points at the page (Grandpa), then points up/back toward home; makes a 'come' gesture","HB hesitates, looks at the straw hat, then nods","Pip hopeful; HB nervous-hopeful","—","—","music: warm","cut","Goal for the last act: bring him home to Grandpa")
s(4.0,"WIDE, the group walks out, HB lighting the way","HB leads with his glowing eyes, Pip beside him, Kai, Rocky","they walk up a stone stair through the temple roof toward a pale dawn light","happy","dawn light from exit","—","footsteps, warm music","dissolve 12f","Transition to the mountain top")

# ================================================================ E2 MOUNTAIN TOP
seq("E2","THE MOUNTAIN TOP AT DAWN — the light from Act 1 explained",
    "SET F mountain summit (the mountain from A1, which the temple sits inside): flat stone top 8×8, one LANTERN on a post, a bench of two blocks (one tall, one tiny), view down to the village (Grandpa's house tiny, window lit), soft clouds below",
    "DAWN preset: pre-sunrise blue-pink sky, sun just rising (warm rim), lantern warm",
    "warm → sad (short) → warm hopeful")
s(4.0,"WIDE, they step out onto the summit, crane-up","group emerges from a stair hole onto the summit","the whole valley appears below them; clouds; sunrise begins","awe","clouds (simple flat cards), sun rim","—","wind (mild), birds far, choir pad","cut","New location reveal; beauty")
s(3.5,"MS HB at his lantern","HB beside the lantern post","HB lifts the lantern shutter twice — blink, blink — the same white blink we saw from the campfire","gentle, a little sad","lantern blink x2","—","the same soft chime as shot A1","cut","PAYOFF: the light on the mountain was HIM")
s(4.0,"POV HB, long lens down to the village","Grandpa's house far below, its window lit","the window light in Grandpa's house blinks back once (Grandpa awake?) — no: it stays still","—","window emissive","—","—","cut","Every night he signalled; nobody answered")
s(3.5,"2-SHOT Pip + HB on the bench (Pip on the tiny block, HB on the tall one)","Pip sits on the tiny block seat, HB on the tall one","HB looks at Pip sitting where the child used to sit, eyes soften; Pip pats HB's arm","HB moved; Pip warm","sunrise light","—","music-box theme","cut","He is not alone anymore (emotional)")
s(3.0,"3-SHOT Rocky + Kai behind","Rocky and Kai stand behind the bench","Rocky waves at the sunrise, Kai takes a mental 'snapshot' (frame with fingers)","happy","—","—","warm swell","cut","Shared moment; transition to going home")

# ================================================================ F1 HOME
seq("F1","HOME AT DAWN — the reunion, the new friend, the final gag",
    "SET A village at dawn: campfire ashes, Grandpa still on his log (woke up), the book beside him; flowers along the path; then SET A at night again for the final gag",
    "DAWN preset: warm low sun (255,190,130), long soft shadows; final gag at NIGHT preset with campfire",
    "warm → emotional swell → happy → comedic → stinger")
s(4.0,"WIDE village at sunrise, crane-down","Grandpa at the campfire ashes (0,−1.6), looking at the forest path","Grandpa stands, worried, leaning on his walking stick, searching the path","worried","morning birds, mist-free","—","amb_birds, soft wind","dissolve","Grandpa waited all night (stakes)")
s(3.5,"MS forest path exit, low","path at (0,12)","Pip runs out of the forest first, waving; Kai and Rocky behind","joy","—","—","footsteps run, happy music hit","cut","Return")
s(2.5,"CU Grandpa","Grandpa","Grandpa smiles with relief — then his face changes, looking behind the kids","relief → surprise","—","—","music stops 1 beat","cut","Set up the reveal")
s(3.5,"WIDE, HB steps out of the forest","HB at the forest edge (0,13), slowly, half-hiding behind a tree","HB peeks out from behind the tree, holding the tiny straw hat","shy, nervous","sun rim on his cloak","—","single soft chime","cut","The legend comes to the village")
s(4.0,"MS Grandpa, slow push-in","Grandpa","Grandpa drops his walking stick; his hand goes to his chest; his eyes water","shock → deep emotion","—","—","stick clatter (wood), music: Grandpa's music-box theme swells","cut","Emotional peak 1")
s(4.0,"2-SHOT side, slow","Grandpa walks toward HB (−0,2)→(0,9); HB steps out (0,12)→(0,10)","they meet; HB kneels and offers the tiny straw hat with both hands","Grandpa tearful smile; HB hopeful","—","—","footsteps grass, music swells","cut","Reunion")
s(4.0,"CU hands + hat","Grandpa takes the tiny hat","Grandpa puts the tiny child's hat ON TOP of his own big straw hat; HB laughs (shoulders bounce)","both laughing","—","—","musical laugh, warm","cut","Tender + funny")
s(4.0,"WIDE, Grandpa hugs HB","Grandpa hugs HB around the neck while HB kneels; kids run in and join (group hug, staggered so faces show)","Rocky hugs everyone, lifting slightly; Pip squeezed in the middle","joy","—","—","cloth, warm swell","cut","Emotional peak 2: loneliness ends")
s(3.5,"MS Kai's detector, comic insert","Kai, detector clipped on his belt","detector blinks like crazy pressed against HB in the hug; Kai switches it off with a grin","goofy","—","—","fast ticks → click","cut","Gadget payoff #3")
s(6.0,"BUILD MONTAGE 3 × 2 s (whip transitions)","by Grandpa's house: (a) Rocky stacks dark-stone blocks, (b) Kai fits a window, (c) Pip hangs HB's lantern by a new door","building a house for HB next to Grandpa's","busy, happy","block pop-ins","—","block_place x5, build music","whip x2","He gets a home in the village (resolution of loneliness)")
s(3.5,"MS the new door — too low","HB walks to the 2-block-high door","HB bonks his head on the top of the door frame; staggers back, rubs his hood","surprised 'oops'","dizzy stars (≤4.5 rad/s, not self-spinning)","—","wood bonk, boing","cut","Comedy: he is too tall")
s(3.0,"MS Rocky fixes it","Rocky removes the block above the door, HB walks in, peeks out of the window and waves","—","Rocky proud; HB happy","block pop-out","—","block break soft, ding","cut","Problem solved kindly")
s(3.5,"WIDE time-lapse, sun → night (sky ramp)","same village, campfire re-lit","day passes; the campfire is lit again at dusk; everyone gathers","—","sky/light ramp","THAT NIGHT…","time-lapse whoosh","dissolve via light ramp","Bookend: back to the campfire")
s(4.0,"WIDE campfire (= opening composition)","HB now sits on the log where Grandpa sat, Grandpa beside him, kids opposite","HB holds the book and 'tells' the story with big gestures; Grandpa nods along","warm, happy","sparks","—","fire crackle, night music-box","cut","Bookend: the legend now tells his own story")
s(3.0,"MS Rocky sitting RIGHT NEXT TO HB","Rocky leaning on HB's shoulder, totally relaxed","Rocky eats bread, unafraid of the dark now","content","—","—","bite crunch","cut","Rocky's arc complete")
s(4.0,"FINAL GAG — MS Pip, Rocky behind him","Rocky taps his helmet: the lamp now shines WHITE like HB's eyes (HB fixed it — a beat earlier HB taps the lamp)","Rocky sneaks behind Pip and switches it on in the dark — Pip jumps out of his boots, then everybody laughs, HB the loudest","Pip startled → laughing; Rocky laughing","lamp white glow","—","stinger_surprise small → big musical laugh","cut","Comedy button: the scared one becomes the scarer")
s(5.0,"END CARD: WIDE, slow push-out, all 5 at the campfire","HB centre-back, Grandpa left, Pip/Kai/Rocky front","everyone waves at the camera; HB waves shyly","happy","fireflies","WOULD YOU BE HIS FRIEND?","jingle_win soft, music resolve","fade to black 12f","Comment prompt + satisfying end")
s(4.0,"POST-CREDIT TEASER: WIDE dark mountain from the village, long lens","mountain top far away","on the mountain, two pairs of glowing eyes blink — one tall pair, one SMALL pair next to it","—","emissive dots","THE END…?","single low chime","cut to black","Purposeful mini-cliffhanger (optional; can be cut if no Ep2 is planned)")

# ---------------------------------------------------------------- write
def fmt(t): return f"{int(t//60)}:{t%60:04.1f}"
t=0.0; n=0; lines=[]; cur=None
for x in SH:
    if isinstance(x,tuple):
        cur=x[1]; title,env,light,music=SEQ[cur]
        lines.append(f"\n## {cur} · {title}\n_Env:_ {env}  \n_Light:_ {light}  \n_Music:_ {music}\n")
        continue
    n+=1; title,env,light,music=SEQ[cur]
    f0=round(t*24); f1=round((t+x['dur'])*24)-1
    lines.append(f"**{n:03d}** · {fmt(t)} · {x['dur']:.1f}s (f{f0}–{f1})  \n"
      f"- Camera: {x['cam']}\n- Positions: {x['pos']}\n- Action: {x['act']}\n- Faces: {x['face']}\n"
      f"- Env/Light: {x['env'] or ('as '+cur)} / {x['light'] or ('as '+cur)}\n"
      f"- VFX: {x['vfx']}\n- Caption: {x['cap']}\n- SFX: {x['sfx']}\n- Music: {x['music'] or ('as '+cur)}\n"
      f"- Transition: {x['trans']}\n- Purpose: {x['purpose']}\n")
    t+=x['dur']
TOTAL=t
# section timing summary
acc={}; tt=0; cur=None
for x in SH:
    if isinstance(x,tuple): cur=x[1]; acc.setdefault(cur,[tt,0]); continue
    acc[cur][1]+=x['dur']; tt+=x['dur']
summ="\n".join(f"| {k} | {fmt(a)}–{fmt(a+d)} | {d:.1f} s | {SEQ[k][0]} |" for k,(a,d) in acc.items())
head=f"""# STORYBOARD — MS35 "We Went Looking for HEROBRINE" (working title)
Horizontal 1920x1080, 24 fps, silent (no spoken words; faces/poses + few LuckiestGuy captions), v5.2 style (Minecraft block proportions + cartoon: flat saturated colours, big expressive pixel faces, squash & stretch, professional smooth motion, NO pattern/noise textures, NO post filters/grade — mood comes from lights only).
Generated by /home/user/mc_build/ms35_storyboard_gen.py (edit the shot list there and re-run). **Shots: {n} · total {fmt(TOTAL)} ({round(TOTAL*24)} frames).**
Cast: Pip (small, brave-curious), Rocky (tall miner, scared of the dark), Kai (goggles, EYE-DETECTOR 3000), Grandpa (straw hat, storyteller), HEROBRINE = our ORIGINAL design (see PLAN_MS35.md §5; NOT the Steve skin).
Captions: LuckiestGuy, top or bottom third, never over a face. "(in-world)" = text on a prop/sign, not an overlay. "—" = none.
Safety: no violence, no blood; Herobrine never attacks — he only walks, offers, helps. Jump scares are short and released by comedy within 2–3 s.

| Seq | Time | Dur | Content |
|---|---|---|---|
{summ}

Re-hook map (gap never > 55 s): 0:02 eyes behind Pip · 0:30 light on the mountain · 0:44 WE'RE GOING · 1:36 WAIT FOR MEEE · 2:00 eyes in the bush · 2:29 TURN BACK · 2:46 silhouette between trees · 2:58 block under Rocky's boot · 3:11 torches light themselves · 3:52 shadow over the crystals · 4:10 PIP?! · 4:22 torch placed beside Pip · 5:17 GRANDPA?! · 5:35 HOOK MOMENT → 5:39 reveal · 6:00 Rocky shields friends · 6:04 the offering · 6:18 FRIENDS twist · 6:25 HE WAS HELPING US?! · 7:00 the mountain light was him · 7:38 reunion · 8:15 final gag · 8:25 teaser.
(Exact times: see per-shot start stamps below; the map is approximate.)
"""
open(OUT,"w").write(head+"\n".join(lines))
print(n, fmt(TOTAL), round(TOTAL*24))
for k,(a,d) in acc.items(): print(k, fmt(a), round(d,1))
