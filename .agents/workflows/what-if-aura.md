---
description: Produce an original cinematic What If animation using the aura skill or the approved Leo rig, with a reviewed 20-second pilot and M1-friendly production.
---

# What If cinematic production

1. Read AGENTS.md, ANTIGRAVITY.md, AURA_INTEGRATION.md, visual_profiles.json and .agents/skills/what-if-aura-blender/SKILL.md. Run `python3 aura_pipeline.py validate` and `bash setup.sh doctor`. Verify a real MCP handshake, not merely a port check.
2. Select the profile explicitly. If Leo is requested, use the supplied master Blender file and its original rig, facial controls, colors and accessories. If the file cannot be found, stop that asset-dependent work and report the blocker; do not generate a substitute. Read the local lessons ledger.
3. Create a private, versioned episode directory. Keep the supplied script unchanged. Build a timestamped shot plan; each 10-second story beat can contain several shorter cuts. A 10-minute film has 60 beats and 600 seconds. Validate frame boundaries before rendering.
4. Build reusable scenes and verify the actual rig, materials, shot framing and effect meshes. New aura assets must be original and distinct from reference-video characters. Use the selected profile, never mix the Leo and aura character designs. The old setup.sh renderer is only a demo; it cannot produce the new profiles as-is.
5. Generate Kokoro WAVs per speaker before animation. Measure durations; align facial keys using timed speech. Label approximate acoustic lip sync honestly. If a required dependency, model, voice or action is absent, report it before production.
6. Render a 20-second pilot (720p/30 FPS recommended for M1). Inspect actual motion and audio, check every cut and keyframe, correct defects and rerender only affected shots. Record evidence and lessons. Save the editable pilot and MP4 privately. Stop for explicit approval of the current version.
7. After approval, render the chosen profile at 1080p/60 FPS for aura, or 1080p/30 FPS for Leo unless the user specifies otherwise. One shot/worker at a time; resume verified frames. Never upscale or interpolate a lower frame rate and call it native 60 FPS. Use FFmpeg for mux and final assembly; validate via ffprobe and actual playback.
8. Verify Leo master hash (if used), final video, source scene files and QC report. Upload to the already-authorized private Google Drive destination only after confirmation of destination; check remote file size/hash and private visibility. Retain local outputs if Drive is unavailable. Do not merge or publish private material.
