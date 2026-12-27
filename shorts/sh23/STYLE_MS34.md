# OLD STYLE (MS15-MS34) — restored 2026-12-26
- Characters: cast(kind, loc, rotz) -> Minecraft scale (UNIT=0.46): Pip ~1.5, Rocky ~2.15, Grandpa ~1.8 blocks. 1 block = 1 unit.
- Faces: 8x8 chunky pixels, 2-px eyes (white + coloured iris), 3D thick brows, mouth = pixel sheet per expression:
  expr(ch, f, neutral|happy|laugh|smirk|sad|worried|angry|shock|focus|talk); blink(ch, [frames]) (auto_life adds blinks).
  ch.mouth / ch.lids no longer exist.
- World: real 1-unit voxel blocks, BLK textures at tile=1. Golden planks: BLK("planks_w","planks",tint=(1.45,1.12,0.7)).
  Interiors: plank walls + cobble base row + plank ceiling, glowstone lamp (EM + warm POINT light ~1400W), red/orange rug,
  glass windows; exteriors: grass, oak trees (tree()), flower hedges (flowers()), warm sun (255,196,130) ~5.5.
- Look: warm, bright, saturated cartoon; Standard + Medium High Contrast; bloom + vignette at assembly.
- NO DOOMSDAY/city/superhero props.
