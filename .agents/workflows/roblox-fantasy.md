---
description: Create original blocky 3D fantasy stories with an approved modular R6-style rig, stepped face decals, Kokoro and a reviewed 20-second pilot.
---

1. Read AGENTS.md, FANTASY_INTEGRATION.md, visual_profiles.json and the fantasy SKILL.md. Run python3 aura_pipeline.py validate and doctor fantasy; separately verify the actual Blender MCP handshake.
2. Choose fantasy (not aura); use a new original cast and preserve the approved master. Append its rig and parts collections; confirm driver links and packed images before animation. If missing, ask for the master or use the generator to build a new asset for approval.
3. Preserve the script; plan exact durations, shots, character poses, expressions, camera movements, lighting, flame effects, flashbacks and narration. Generate Kokoro WAVs per line and verify duration. Time stepped mouth decals to actual audio; distinguish approximate cadence from phoneme alignment.
4. Build original sets, props and effects needed by this script. Verify the rig, silhouettes, textures, body motion, foot contact, decal swaps, lighting and framing; do not copy reference-game characters or assets. Render and review a 20-second 720p/30 FPS pilot; stop until explicitly approved.
5. After approval render at 1080p/30 FPS (or requested native 60 FPS), one shot/worker at a time on M1, resume verified frames and mux with FFmpeg. Verify actual video and sound, record lessons privately, save versions and upload to the authorized private Drive destination if available. Do not claim a cloud upload without remote verification.

## Shot review before production

Read [the shared review checklist](../../SHOT_REVIEW.md) and relevant private lessons before blocking. Follow it on the actual encoded pilot and each batch. Record timestamps, unresolved issues and retest evidence. Stop after the 20-second pilot for approval.

## Reference-informed V6 preflight
Read REFERENCE_CINEMATIC.md and use the selected profile's original cast.
Validate the shot plan using `python3 shot_timing.py private/shot-plan.json`.
Address flagged holds, repeated state changes and speech overflow before
animating. Apply material changes on a separate shot copy, inspect native EEVEE
frames and motion, and verify genuine Kokoro audio before final approval.
