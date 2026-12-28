# MONETIZATION RISK REPORT — SH21 "He Found a Sign at His Door Every Morning" (v5.1 rebuild, 2026-12-28)
Status: **PASS WITH WARNINGS — final video NOT VERIFIED** (the final 1080p MP4 will come from the RTX kit; it has not been rendered or inspected here).

| check | result | notes |
|---|---|---|
| ORIGINALITY | PASS | own story (secret kind signs from the shy big neighbour, stake-out, reveal, sign returned), own characters Pip & Rocky, own engine/rig/textures; format idea (wholesome "secret sign" shorts) taken only as a format, no copied shots/text |
| REUSED CONTENT | PASS | no third-party footage, clips, images or game files |
| INAUTHENTIC / MASS-PRODUCED | PASS (watch) | distinct plot, staging, night/day lighting and ending vs. SH22/SH23 and earlier shorts; a prior SH21 with the same concept was built on 2026-12-26 in the old style but was never published — publish only this one |
| COPYRIGHT – music | PASS | original score (musiclab composer) played with GeneralUser GS SoundFont (free for commercial music); credited |
| COPYRIGHT – SFX | PASS | all CC0 (OpenGameArt), register in ASSET_REGISTER_SH21.md; credited (not required) |
| COPYRIGHT – font | PASS | LuckiestGuy, SIL OFL 1.1 |
| Mojang / trademark | LOW RISK | "Minecraft-inspired" block style, no Mojang characters/mobs/logos/textures; "minecraft" used only as a descriptive tag/hashtag |
| AI DISCLOSURE (altered/synthetic) | NOT REQUIRED | cartoon animation; no realistic people/voices; no TTS |
| ADVERTISER SUITABILITY | PASS | wholesome, no violence/language |
| Metadata | PASS | titles describe what happens (sign mystery → reveal); no clickbait promise |
| Made for kids | NEEDS REVIEW | recommended "No" (general audience); owner must confirm in Studio |
| OVERALL RISK | LOW (pending final-file QC) | |

## QC actually performed (server)
- Auto (all 828 frames, scene data): foot slide / ground penetration / character–character and character–prop overlap / voxel inside / pelvis drop / framing. Remaining flags are intentional contacts: Rocky's hands on the sign he carries (s05/s06), Rocky's hand resting on Pip's cap during the head pat (s09 f80–93), 1 slide flag s03, 1 pen flag (14 mm) s09 f19, take/crouch dips; characters entering/exiting frame (s01, s06 end, s09 start).
- Eye (rule-10): every 12th frame, 69 frames at 360x640 4spp, all viewed; s03/s05/s08 fixed and re-rendered and re-viewed. Extra checks: consecutive frames of the head pat (540x960), 5 full-res 1080x1920 32spp stills (f40, f300, f440, f540, f745) viewed.
- Audio: -14.0 LUFS, TP -2.5 dBFS (wav) / -2.37 after AAC; ASR (musiclab asr_check) CLEAN.
- Kit tested in bpy 5.2.4 (extracted copy): 2 frames low-res + full VSE assembly -> H.264/AAC 1080x1920 24 fps 828 frames 34.5 s, -14.0 LUFS.
- NOT done: full-resolution render of all frames, decoded final-MP4 QC (blackdetect/freeze/every-6th sheets), GPU/OptiX run. Server full render was stopped at 14/828 frames on the coordinator's instruction (≈4 min/frame on the shared CPU).

## Scorecard (1–10, from what was actually inspected; final file unseen)
originality 9 · script 8 · clarity 9 (reads without sound) · visual 8 · animation 8 · character consistency 9 · editing 8 · sound 8 (not listened to by ear, only measured) · continuity 9 · technical 8 (final not verified) · engagement 8 · monetization 9.
Below target 9: script/animation/editing/sound/visual — honest limits: walks are stride-limited and Pip runs in some shots; s05 night POV has Rocky's face fairly dark; no ear-listening possible here.
