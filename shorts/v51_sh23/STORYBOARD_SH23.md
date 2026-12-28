# STORYBOARD SH23 — "He Thought He Caught a GIANT Fish" (v5.1 cartoon, 1080x1920, 24 fps, ~26.5 s, 636 frames, 9 shots)

Idea (kept from PLAN_SH21_SH23.md, tightened so it reads with sound muted): Pip and Rocky fish from the same bank, hidden
from each other by a big stone boulder. Their hooks have snagged together under the water at ONE spot. Each thinks he
has hooked a monster fish. Tug of war → hooks burst out → they reel in, get dragged around the boulder → BONK heads →
they see the tangled hooks between their rods. Meanwhile Grandpa calmly lands a real fish. End question "WHO WON?".

World (blk2 toy blocks, warm sun from front-left, no filters): pond in front (y<0), grass bank, stone/cobble boulder 3 blocks wide, up to 3 high, Pip at (-2.9,1.6) and Rocky at (2.9,1.6) (boulder x∈[-1,2) y∈[1,4)) both facing the snag spot X=(0,-3.2) in the
water. Grandpa a few blocks left (-6.1,1.05) with a bucket. Oak trees + block hills behind, flowers/tufts out of actor paths, lily pads.
Props: rods = tapered curve that always passes through BOTH fists and bends toward the line under load; lines = thin
white curves rod tip → snag (sag when slack, straight when taut); tangle = two hooks + knot; fish; bucket; ripples/bubbles
at X while "something" pulls; splash cubes when hooks burst out; 4 yellow stars after bonk (orbit ≤4.5 rad/s).

| # | frames (s) | camera | positions / action | faces | VFX / text | SFX | music | transition | purpose |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1–60 (2.5) | MCU Pip 3/4 from over the water, slight push-in | Pip idle holding rod; f10 rod snaps down hard, line goes taut, Pip yanked forward one step, catches himself | smile → shock (take) | ripples at X; text "SOMETHING HUGE!" (top, f8–56) | water plop, reel zip, cloth, bloop | playful bed → hit on yank | cut on action | HOOK: Pip hooked something huge |
| 2 | 61–144 (3.5) | medium-wide Pip, low angle, slow push | Pip plants feet, heaves back (rod high), gets pulled forward a step, heaves again; whole body strain shake | focus/angry, worried flash | ripples + bubbles at X | footsteps, creak, swishes | tense build | cut | struggle, escalation |
| 3 | 145–228 (3.5) | medium Rocky 3/4 from the right | same struggle on the other side of the boulder: Rocky yanked forward, then heaves back hard | oh → angry focus | — | heavier steps, creak | tense | cut | the "other end" — viewer starts to suspect |
| 4 | 229–324 (4) | high wide reveal, crane up & back over the water | both visible beside the boulder, both lines run to the SAME spot X; tug of war: Pip pulls (Rocky dragged a step), Rocky pulls (Pip dragged); Grandpa calmly fishing far left | strain | bubbles at X | steps L/R panned | tense peak | cut | REVEAL: they are hooked to each other |
| 5 | 325–396 (3) | wide front, slight high | both crouch + giant yank: tangle bursts from the water (splash) and flies to the bank in front of the boulder; both stumble back, then reel furiously (left hand cranks) — dragged forward around the front corners | shock → grin "got it!" | splash cubes | splash, whoosh, reel | hit on splash | cut | escalation, physical comedy |
| 6 | 397–468 (3) | 2-shot front, eye level, 24 mm | both come round the boulder corners, turn and are dragged toward the tangle lying on the bank between them; they spot it (grin) and BOTH bend down to grab it at the same moment (f420–429) → heads BONK (f430) → both recoil and stagger back | grin → shock | 4 stars orbit each head (f431–512) | bonk + boing | stinger bonk hit | cut | payoff 1: BONK |
| 7 | 469–540 (3) | close 2-shot, cheated 3/4 | dazed; they look at each other, then down at the tangled hooks hanging between their rods; Pip lifts the tangle; both sheepish | worried → oh → sad/sheepish | stars fade | small ding | comedic | cut | realisation (reads muted) |
| 8 | 541–596 (2.3) | medium Grandpa 3/4 from his left-front, slow push | Grandpa (calm the whole time, a few blocks to the left) sees his bobber dip, flicks the rod: a real fish arcs out of the pond into his bucket (splash); smug nod | oh → focus → smirk | ripple at bobber, splash cubes | bubble, whoosh, splash, squish, jingle | comedic, hit on the fish landing | cut | twist: the real fisherman |
| 9 | 597–636 (1.7) | close 2-shot P&R, eye level | both have turned their heads left toward Grandpa: shock, then sheepish | shock → oh/worried | text "WHO WON?" (lower third over the water, f600–636) | bloop, swish | comedic end | end | comment question |

Rules applied: faces 3/4 to camera (profiles only during the 0.5 s bonk), characters large, no empty foreground (water +
lily pads / flowers), motion blur shutter 0.25, hands never cross the other character's face, head tilt ≤20°, IK feet,
no clipping into boulder/each other (footqc2 + boulder clearance check), text never over faces.

## Final revision notes (2026-12-28, after rule-10 QC)
- Shot 5 split: 325–356 wide burst (both yanked, tangle flies out of the water) + 357–396 medium Pip 3/4 frantically reeling the tangle in (26 mm).
- Shots 1–3 cameras moved to the open side (faces 3/4, boulder no longer fills half the frame).
- Shots 7 (469–540) and 9 (597–636) pulled back to 24 mm at y≈-4.4 so both characters are fully in frame (feet to hat).
- Boulder is 2 wide (x −1..0) + moss; Pip/Rocky walk paths y 0.38/0.32 (clear of the boulder front); bucket next to Grandpa's feet; fish arc 0.8 m.
- Grandpa sweater flat green (no pattern).
