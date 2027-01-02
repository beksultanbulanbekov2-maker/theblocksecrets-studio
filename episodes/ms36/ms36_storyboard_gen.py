# Generates STORYBOARD_MS36.md (same format as MS35 -> parsed by ms35-style mktimeline.py)
FPS = 24
SEQ = [
 ("H", "HOOK — the river took Puff", "Riverbank at the waterfall edge, STORM", "Storm grey-blue daylight, rain streaks, spray mist; Ender's purple eye glow; NO horror grade", "HEAVY RAIN, wind, river in flood", "Mountain-King motif (low strings, urgent, 2 bars) → cut to silence"),
 ("A", "THE LONELY ENDERMAN AND HIS ONLY FRIEND", "Forest edge meadow: Ender's small dark-oak hut, oak trees, flowers, a puddle, river in the distance", "Warm sunny daylight, soft shadows, STYLE53 clean look (no filter)", "SUNNY, light breeze", "Warm piano theme 'Ender & Puff' (gentle, playful), stops dead for the water drop"),
 ("B", "CLOUDS — Puff runs to the river", "Meadow → riverbank with slippery stones", "Sun fades to overcast, then grey rain light", "CLOUDS roll in → RAIN begins", "Piano theme turns minor; rain ambience; tension strings when Puff slips"),
 ("C", "TRAINING — one drop, one bucket, the rain", "Hut yard: leaf, water bucket, oak tree, rain", "Bright day for DROP/BUCKET, grey drizzle for RAIN", "SUNNY → DRIZZLE (rain test)", "'In the Hall of the Mountain King' (Grieg, PD, own arrangement) — starts slow pizzicato, accelerates each level"),
 ("D", "THE FALL — he gives up, Puff does not", "Hut yard at dusk", "Golden-hour sunset, long shadows", "CALM after a splash", "Music stops on the splash; solo sad piano; warm theme returns when he stands"),
 ("E", "CLIMAX — into the river", "Flooded river + waterfall edge (same as hook, full)", "Storm daylight, rain, spray mist, lightning flashes", "STORM: heavy rain, wind, thunder", "Mountain King full orchestra, fastest tempo → 1 s silence on the hug → huge hit on the teleport"),
 ("F", "ENDING — a drop that doesn't hurt", "Riverbank after the storm, sunbeams, rainbow", "Warm clear light, rainbow, wet shine", "STORM ENDS → SUN + RAINBOW", "Warm piano theme (full, happy); comic pluck on the last splash"),
]
S = []  # (seq, dur, tag, camera, positions, action, faces, vfx, caption, sfx, transition, purpose)
def sh(*a): S.append(a)
# ---- H (8 s)
sh("H",2.0,"HOOK","WIDE storm, slow push-in over the flooded river toward the waterfall edge","PUFF (grey-white puppy, red collar) clings to a floating oak log near the waterfall lip; ENDER on the bank","the log bumps against rocks at the edge; Puff whimpers","Puff: scared","rain, spray mist, foam, fast-flowing water","—","rain, roaring waterfall, thunder roll","cut","Danger + stakes in 2 s")
sh("H",2.5,"","MCU low angle, Ender on the bank, handheld","Ender at the water's edge","he reaches one hand toward the water; a drop hits it → SIZZLE, purple smoke; he flinches but does not pull back","Ender: fear + determination (eyes narrow)","purple sizzle particles, steam","—","sizzle hiss, heartbeat","cut","Show the weakness + the choice")
sh("H",1.5,"","ECU Ender's glowing purple eyes, rain on his face, fast push","Ender","he looks at Puff; eyes flare","determined","eye glow flare","—","music hit","smash cut","Question: will he go in?")
sh("H",2.0,"REHOOK","BLACK card","—","—","—","—","3 DAYS EARLIER","silence → birdsong fades in","cut to black then fade in","Time jump")
# ---- A (27 s)
sh("A",3.0,"","ESTABLISHING WIDE crane-down, sunny meadow, river sparkling far behind","Ender's dark hut at the forest edge; Ender sits alone on a log","he pokes the grass with a stick, bored, alone","Ender: lonely","butterflies, drifting leaves","—","birds, breeze, warm piano starts","fade in","Place + loneliness")
sh("A",3.0,"","MEDIUM tracking, village path beside the meadow","two villager-style animals (sheep, chicken) near the path; Ender stands up and waves","they see him and run away; the chicken flaps off","Ender: hopeful → sad","—","—","chicken squawk, sheep baa, running feet","cut","Everyone is afraid of him")
sh("A",3.0,"","LOW ANGLE from the grass, bushes rustle","PUFF bursts out of the bushes with a stick in his mouth, runs up to Ender","Puff drops the stick at Ender's feet, tail wagging","Puff: happy; Ender: surprised","leaf burst","—","rustle, happy yip","cut","Introduce Puff — the only one who is not afraid")
sh("A",3.5,"","WIDE side, playful handheld","Ender and Puff in the meadow","Ender throws the stick FAR (long arms); Puff sprints; Ender TELEPORTS ahead and catches it himself first — Puff barks, then laughs","both happy, playful","purple teleport particles (in/out)","—","whoosh-pop teleport, barks","cut","Friendship + teleport ability")
sh("A",3.0,"CLUE","MCU Ender under an oak tree","Ender resting under a leafy branch","a single drop slides off a leaf and lands on his hand → SIZZLE; he panics and TELEPORTS away (3 blocks)","shock → pain","drop close-up, purple sizzle, teleport particles","—","drip, sizzle, teleport pop; music stops","cut","The rule: water hurts + makes him teleport")
sh("A",2.5,"","MEDIUM, Ender reappears behind a tree, peeking","Ender shaking his hand","he blows on his hand, annoyed at the leaf","embarrassed","small steam wisp","—","small whimper-hum","cut","Comedy beat, rule is clear")
sh("A",3.0,"","WIDE, a muddy puddle between them","Puff in a puddle, Ender at the edge","Puff jumps in and splashes happily and invites him; Ender steps back from the edge","Puff: joyful; Ender: wants to join, afraid","splash droplets","—","splashes, yip","cut","The gap between them = water")
sh("A",3.0,"","CU Ender's feet stopping at the wet edge, rack to his face","Ender","he lifts one foot over the water, pulls it back","sad, longing","—","—","soft sad piano note","cut","Emotion: he can't follow his friend")
sh("A",3.0,"","MEDIUM two-shot, sunset-warm sun","Puff shakes dry far from Ender and trots over, sits next to him","they sit together looking at the distant river","calm, warm","—","—","warm theme resolves","cut","Bond; plant the river")
# ---- B (20 s)
sh("B",2.5,"","WIDE sky time-lapse, clouds roll in over the meadow","Ender looks up","sunlight fades, first grey clouds","uneasy","cloud shadows sweep over the ground","—","wind rises, distant thunder","cut","Weather turns")
sh("B",2.5,"","MEDIUM tracking Puff","a blue butterfly flutters past; Puff chases it toward the river","Puff runs away barking happily","Puff: excited","butterfly","—","yip, running paws","cut","Cause: Puff goes to the river")
sh("B",3.0,"","WIDE follow from behind Ender","Ender runs after Puff across the meadow","first raindrops hit the grass around him; one hits his shoulder → sizzle → he TELEPORTS back to the hut porch","Ender: worried → pain","rain begins, sizzle, teleport","—","rain patter starts, sizzle, pop","cut","The rain stops him")
sh("B",2.5,"","OTS through the hut window, rain on the glass","Ender inside, hands on the window","he watches the riverbank far away","helpless","rain streaks on glass","—","rain on roof","cut","He can only watch")
sh("B",3.0,"SCARE","WIDE riverbank, low","Puff on wet stones at the river's edge","Puff slips on a mossy stone, front paws in the fast water, scrambles and barely climbs out","Puff: scared","splash, fast current","—","splash, yelp, tension strings","cut","Danger foreshadow")
sh("B",2.0,"","CU Ender's face through the window","Ender","his eyes widen, hands press the glass","fear","—","—","heartbeat","cut","Reaction")
sh("B",2.5,"","MEDIUM, Puff runs back soaking wet into the hut","Puff shakes water everywhere; Ender hides behind a chair from the droplets","small comic beat, then Ender looks at the stick Puff dropped","relief → thoughtful","water shake spray","—","shake sound, drip","cut","Relief + setup for the decision")
sh("B",2.0,"PAYOFF","CU Ender's fist clenching around the stick, push-in","Ender","he squeezes the stick and nods to himself","determined","—","—","one strong low note → Mountain King first pizzicato","cut","DECISION: he will learn to touch water")
# ---- C (55 s)
sh("C",2.0,"REHOOK","TITLE CARD over a sunny yard, whip-in","—","—","—","—","TRAINING","drum hit","whip","Chapter start")
sh("C",3.0,"","CU a big leaf with one dewdrop, rack focus to Ender behind it","Ender kneels in front of the leaf; Puff sits beside him","Ender slowly reaches out a finger","nervous","dewdrop sparkle","LEVEL 1: ONE DROP","Mountain King slow pizzicato","cut","Level 1 setup")
sh("C",2.5,"","ECU finger + drop","Ender's finger","he touches the drop → sizzle → pulls back, shakes his hand","pain","sizzle","—","sizzle, 'ow' hum","cut","Fail 1")
sh("C",3.0,"","MEDIUM two-shot","Ender, Puff","Puff nudges him; Ender tries again and HOLDS his finger on the drop, gritting his teeth… 3… 2… 1","strain → pride","steam wisp, small purple sparks","—","sizzle held, music climbs","cut","Success 1")
sh("C",2.0,"PAYOFF","LOW hero angle","Ender raises the finger; Puff spins with joy","small victory dance","proud","sparkle burst","LEVEL 1 ✔","drum + happy yip","cut","Reward")
sh("C",3.0,"","WIDE yard, full bucket of water on a fence post","Puff pushes the bucket along the fence top toward Ender's head (ready position); Ender stands below, eyes squeezed shut","Ender nods 'ok'","nervous","—","LEVEL 2: ONE BUCKET","music tempo up","cut","Level 2 setup")
sh("C",3.0,"","MEDIUM, bucket tips","Puff tips the bucket; splash on Ender → SIZZLE → he TELEPORTS to the top of the oak tree","panic","big splash, sizzle, teleport","—","splash, sizzle, pop","cut","Fail 2 (comedy)")
sh("C",3.0,"","WIDE tree, comic fall","Ender on the treetop wobbles, falls through the leaves, lands on his back in the grass","leaves flutter down, Puff covers his eyes with a paw","dizzy","leaf burst, dizzy stars (slow, flat to camera)","—","branch cracks, thud, bird tweets","cut","Comedy + Puff's reaction")
sh("C",3.5,"","MEDIUM, second try","Ender stands under the refilled bucket, fists clenched","splash → sizzle → he shakes violently but STAYS; counts 3 seconds","strain, teeth clenched → proud","splash, long sizzle, steam cloud","—","splash, sizzle held, music climbs","cut","Success 2")
sh("C",2.0,"PAYOFF","CU Puff barking + Ender's thumbs-up through the steam","both","—","proud","steam clears","LEVEL 2 ✔","drum","cut","Reward")
sh("C",2.5,"","WIDE, grey drizzle over the yard","Ender under a huge leaf umbrella, Puff next to him","rain pours around him; he peeks out","nervous","rain, drips off the leaf","LEVEL 3: THE RAIN","music faster, rain","cut","Level 3 setup")
sh("C",3.0,"","MCU","Ender","he slowly lowers the leaf umbrella; rain hits him; he winces","pain","rain on him, sizzle sparks all over","—","rain, continuous soft sizzle","cut","Attempt 3")
sh("C",3.5,"","LOW ANGLE, orbit around him","Ender stands in the rain, arms wide, eyes closed; Puff runs circles around him","he endures it for the first time","strain → calm","rain, rising purple sparks, steam","—","music at peak tempo","cut","Almost there")
sh("C",2.5,"","QUICK CUTS montage (3 cuts): Ender doing push-ups in the drizzle; Ender balancing on a wet log; Ender holding a water bottle proudly","Ender, Puff cheering","—","determined","rain, splash","—","music peak","fast cuts (whip)","Progress montage")
sh("C",3.0,"","WIDE, the big puddle from Act A","Ender walks to the edge of the puddle and puts ONE foot in","he holds it there; sizzle; he smiles","proud","splash, sizzle","—","music tops out, cymbal","cut","He can now go where Puff plays")
sh("C",2.0,"","MEDIUM","Puff jumps into the puddle to celebrate","—","joy","splash","—","splash, yip","cut","Setup for the fall")
# ---- D (12 s)
sh("D",3.0,"SCARE","MEDIUM, Puff's big jump splashes a WAVE onto Ender","Ender at the puddle edge","the wave hits his whole body → huge sizzle → he TELEPORTS away involuntarily","shock","big wave splash, smoke cloud, teleport","—","big splash; music cuts dead","cut","Setback")
sh("D",3.0,"","WIDE, golden sunset, Ender sits alone far away on a stone","Ender hugging his knees; steam still rising from him","he looks at his hands, gives up","sad, defeated","soft steam","—","solo sad piano","cut","Emotion low point")
sh("D",3.0,"","MEDIUM, Puff walks up slowly with the stick","Puff lays the stick at his feet, then rests his head on Ender's knee","Ender looks down at him","sad → touched","—","—","piano, warm chord","cut","Friendship gives strength")
sh("D",3.0,"PAYOFF","LOW ANGLE, push-in, sunset behind","Ender strokes Puff, picks up the stick and stands up tall","—","determined again","sun flare","—","warm theme + low drum","cut","He doesn't quit")
# ---- E (26 s)
sh("E",2.5,"REHOOK","WIDE storm over the meadow, lightning","next day, the storm hits","the river swells and overflows","—","heavy rain, lightning flash","—","thunder crack","cut","Callback to hook")
sh("E",2.5,"","MEDIUM riverbank, Puff chases the stick blown into the water","Puff jumps onto the floating log to grab the stick","the log breaks loose and drifts away with Puff on it","Puff: proud → terrified","fast current, foam","—","crack, splash, yelp","cut","Cause: Puff is swept away")
sh("E",2.5,"","WIDE top-down over the river","the log with Puff speeds toward the waterfall","—","—","spray mist, foam","—","roaring waterfall grows","cut","Stakes")
sh("E",2.5,"","MEDIUM tracking, Ender runs along the bank in the rain","Ender","rain sizzles on him but he keeps running (training pays off)","determined","rain, sizzle sparks trail behind him","—","Mountain King full orchestra","cut","His training works")
sh("E",2.0,"","MCU Ender at the water's edge (matches hook shot 2)","Ender","he looks at the river, takes a deep breath","fear → courage","—","—","heartbeat","cut","Hook pays off")
sh("E",3.0,"","WIDE, Ender wades into the river up to his waist","Ender pushes through the current","huge sizzle and purple smoke all around him; he keeps going","pain, determination","big sizzle, purple particles, splash","—","sizzle roar, music climbs","cut","Bravery")
sh("E",2.5,"","MEDIUM at the log near the waterfall lip","Ender reaches the log and grabs Puff","he hugs Puff tight against his chest","relief","spray","—","1 s silence","cut","He reaches him")
sh("E",2.5,"SCARE","WIDE side, the log tips over the waterfall edge","Ender + Puff go over the edge","they fall into the spray","fear","huge spray, mist","—","falling whoosh","cut","Climax danger")
sh("E",2.0,"PAYOFF","CU mid-air, water all around them → purple flash","Ender + Puff","the water makes him TELEPORT — both vanish in a purple flash","eyes shut","big purple teleport burst, slow motion","—","huge orchestral hit","cut","TWIST: his weakness saves them")
sh("E",4.0,"","WIDE riverbank, purple pop","Ender and Puff appear safely on the grassy bank and roll in the grass","Ender opens his eyes, checks Puff; Puff licks his face","shock → laughing relief","teleport particles, steam","—","pop, thud, happy bark, music resolves","cut","Safe")
# ---- F (12 s)
sh("F",3.0,"","WIDE crane-up, storm clears, sunbeams and a rainbow over the river","Ender and Puff sitting on the bank drying off","—","calm, happy","sunbeams, rainbow, wet shine","—","birds return, warm piano full","cut","Resolution")
sh("F",3.0,"","CU Ender's hand, a drop falls from a leaf onto it","Ender","small sizzle — he just smiles and lets it be","peaceful smile","tiny steam wisp","—","drip, tiny sizzle, piano note","cut","Character change shown")
sh("F",3.0,"","MEDIUM two-shot","Puff shakes water off right next to Ender","Ender teleports 1 block away out of reflex… then teleports back and laughs with Puff","surprise → laughing","spray, tiny teleport","—","shake, pop, pop, laughing yips, comic pluck","cut","Final gag")
sh("F",3.0,"","WIDE, pull-out, sunset, both walking home along the river","Ender and Puff walk side by side; Ender carries the stick","fade to end card","happy","rainbow","SUBSCRIBE","warm theme ends","fade out","Satisfying end")

names = {s[0]:s for s in SEQ}
def tc(t): return f"{int(t//60)}:{t%60:04.1f}"
out=[]; t=0; f=0; rows=[]
body=[]
for seq in [s[0] for s in SEQ]:
    shots=[x for x in S if x[0]==seq]; t0=t
    d=sum(x[1] for x in shots)
    rows.append((seq,names[seq][1],t0,t0+d,names[seq][4]))
    s=names[seq]
    body.append(f"\n## {seq} · {s[1]}\n_Env:_ {s[2]}  \n_Light/grade:_ {s[3]}  \n_WEATHER:_ {s[4]}  \n_Music:_ {s[5]}\n")
    for x in shots:
        n=len([y for y in S[:S.index(x)+1]])
        fr=round(x[1]*FPS); tag=f"  · **{x[2]}**  " if x[2] else ""
        body.append(f"**{n:03d}** · {tc(t)} · {x[1]}s (f{f}–{f+fr-1}){tag}")
        for k,v in zip(["Camera","Positions","Action","Faces","VFX","Caption","SFX","Transition","Purpose"],x[3:]):
            body.append(f"- {k}: {v}")
        body.append("")
        t+=x[1]; f+=fr
head=["# STORYBOARD — MS36 v1 \"The Enderman Who Was Afraid of Water\" (Ender + Puff)",
"Horizontal 1920x1080, 24 fps, WORDLESS (faces/poses + short LuckiestGuy captions). Approved script: deliver/MS36/MS36_SCRIPT_KG.md (user 2027-01-02).",
"Look: environment STYLE53 (approved MC-like 16x16 world, daytime, NO filter/grade except weather light); characters v5.3 MC-skin style. Ender = own-pixel Enderman (black, purple eyes, long thin limbs; user's choice, Mojang mob → NEEDS REVIEW). Puff = grey-white puppy with red collar (MS32 look), quadruped rig.",
"Rules: no horror look; kid-safe (nobody hurt; sizzle = comic-pain only, no wounds); every water contact → purple sizzle + steam; involuntary teleport = purple particle burst out/in (always the same language so the finale twist reads).",
"Music: own musiclab arrangement of Grieg 'In the Hall of the Mountain King' (public domain) for training/climax + original warm piano theme; CC0 SFX.",
f"Generated by /home/user/mc_build/ms36_storyboard_gen.py. **Shots: {len(S)} · total {tc(t)} ({f} frames).**","",
"| Seq | Time | Dur | Content | Weather |","|---|---|---|---|---|"]
for r in rows: head.append(f"| {r[0]} | {tc(r[2])}–{tc(r[3])} | {r[3]-r[2]:.1f} s | {r[1]} | {r[4]} |")
open("/home/user/mc_build/STORYBOARD_MS36.md","w").write("\n".join(head+body)+"\n")
print(len(S), tc(t), f)
