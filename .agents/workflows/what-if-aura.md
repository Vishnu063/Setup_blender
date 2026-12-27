---
description: Produce an original cinematic What If animation using the aura skill and a new original cast, with a reviewed 20-second pilot and M1-friendly production.
---

# What If cinematic production

1. Read AGENTS.md, ANTIGRAVITY.md, AURA_INTEGRATION.md, visual_profiles.json and .agents/skills/what-if-aura-blender/SKILL.md. Run `python3 aura_pipeline.py validate` and `bash setup.sh doctor`. Verify a real MCP handshake, not merely a port check.
2. Select the aura profile. Build a new original character from the user-approved visual reference or present a new character design for approval before rigging. Reuse the approved master Blender file for later projects; preserve the rig, facial controls, colors and accessories. If an approved file is missing, report the blocker; do not substitute another character. Read the local lessons ledger.
3. Create a private, versioned episode directory. Keep the supplied script unchanged. Build a timestamped shot plan; each 10-second story beat can contain several shorter cuts. A 10-minute film has 60 beats and 600 seconds. Validate frame boundaries before rendering.
4. Build reusable scenes and verify the actual rig, materials, shot framing and effect meshes. New aura assets must be original and distinct from reference-video characters. Use the aura profile and preserve the approved character design. The old setup.sh renderer is only a demo; it cannot produce the new profiles as-is.
5. Generate Kokoro WAVs per speaker before animation. Measure durations; align facial keys using timed speech. Label approximate acoustic lip sync honestly. If a required dependency, model, voice or action is absent, report it before production.
6. Render a 20-second pilot (720p/30 FPS recommended for M1). Inspect actual motion and audio, check every cut and keyframe, correct defects and rerender only affected shots. Record evidence and lessons. Save the editable pilot and MP4 privately. Stop for explicit approval of the current version.
7. After approval, render at 1080p/60 FPS unless the user specifies otherwise. One shot/worker at a time; resume verified frames. Never upscale or interpolate a lower frame rate and call it native 60 FPS. Use FFmpeg for mux and final assembly; validate via ffprobe and actual playback.
8. Verify the approved character master hash (if used), final video, source scene files and QC report. Upload to the already-authorized private Google Drive destination only after confirmation of destination; check remote file size/hash and private visibility. Retain local outputs if Drive is unavailable. Do not merge or publish private material.

## Shot review before production

Read [the shared review checklist](../../SHOT_REVIEW.md) and relevant private lessons before blocking. Follow it on the actual encoded pilot and each batch. Record timestamps, unresolved issues and retest evidence. Stop after the 20-second pilot for approval.

## Reference-informed V6 preflight
Read REFERENCE_CINEMATIC.md and use the selected profile's original cast.
Validate the shot plan using `python3 shot_timing.py private/shot-plan.json`.
Address flagged holds, repeated state changes and speech overflow before
animating. Apply material changes on a separate shot copy, inspect native EEVEE
frames and motion, and verify genuine Kokoro audio before final approval.
