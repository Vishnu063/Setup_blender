# Aura/Leo production integration

The original user-supplied skill is preserved verbatim at [.agents/skills/what-if-aura-blender/SKILL.md](.agents/skills/what-if-aura-blender/SKILL.md). The local agent entry point is [AGENTS.md](AGENTS.md); explicitly load the [workflow](.agents/workflows/what-if-aura.md) so discovery does not depend on the Antigravity version. If slash workflows are available, invoke /what-if-aura; otherwise ask Antigravity to read the workflow path directly.

## Start a project

Open this checkout in Antigravity and say:

> Read AGENTS.md and run .agents/workflows/what-if-aura.md using profile leo (or aura). Use my attached script and character, preserve the originals, and render the first 20 seconds for approval. Do not render the full episode yet.

`python3 aura_pipeline.py validate` checks the skill, workflow and profiles. `python3 aura_pipeline.py doctor leo` or `python3 aura_pipeline.py doctor aura` reports local prerequisites; it is NOT an MCP handshake. `bash setup.sh doctor` remains the legacy preflight. Use MCP get_addon_status and get_scene_info for live connectivity. Preserve unsaved Blender work and append a scene or asset; do not replace the open file.

## Profile selection

| profile | character | final target | preview |
|---|---|---|---|
| aura | Original charcoal-headed cast, distinct from reference-video characters; original aura effects and environments | 1080p, native 60 FPS | 720p, 30 FPS |
| leo | User's approved Leo 3D master: swept brown hair, peach face, red zip hoodie, white lightning T-shirt, dark cargo pants, red sneakers, headphones, backpack | 1080p, 30 FPS | 720p, 30 FPS |
| legacy | Existing park/pier demo through setup.sh, unchanged | Existing 24 FPS renderer | Existing demo settings |

Leo's identity overrides the generic character-modeling directions in the original skill. Apply cinematic lighting, camera grammar and story-appropriate effects without replacing his face, geometry, hairstyle, clothes, rig or material identities. Do not silently apply an outline or cel shader to the master. If a special rendering look is requested, test it on a separate copy and seek approval. The master is an external private file, **not included in Git**. Place the delivered Leo-Rigged.blend at private/characters/Leo-Rigged.blend (or give a verified path with --master). Append LEO • Character and LEO • Rig and their dependencies; keep the studio collection optional. Check actual rig names and actions before assuming availability.

`python3 aura_pipeline.py fingerprint private/characters/Leo-Rigged.blend` prints a SHA-256; retain it in the private episode record. `python3 aura_pipeline.py verify-master private/characters/Leo-Rigged.blend SHA256` checks that the master is unchanged. Use versioned working copies.

Inspect LEO_RIG properties: leg_ik.L/R, arm_ik.L/R (leg IK default; arm FK default). Reuse the named Leo | Idle, Walk cycle, Run cycle, Jump, Glide, Land and nine Face actions from the delivered asset. Actions are not automatically blended or retargeted; check root motion and foot planting. For dialogue use viseme_AA, viseme_EE, viseme_OH, viseme_OO, viseme_FV, viseme_MBP, viseme_REST. Key one principal mouth shape at a time, blend carefully, check Mouth shapes, Teeth and Tongue drivers. Scale timings in seconds when moving between 30 and 60 FPS; do not simply change scene FPS and speed up action playback.

## Audio and picture

Use existing Kokoro ONNX models and authorized speaker voices; isolate dependencies. Synthesize per line before keyframing and measure the real WAV duration. Align timed phonemes if a verified native solution exists; otherwise label the approximation and inspect it. Do not install Rosetta, use paid services, or fetch a reference soundtrack. Original or authorized local SFX/ambience only. Mix narration, dialogue and SFX with headroom, target approximately -14 LUFS for the final YouTube mix and avoid clipping.

Use FFmpeg to assemble consistent H.264/AAC clips and output 48 kHz stereo. For the final file run `python3 aura_pipeline.py check-video aura final /path/to/film.mp4 600` (or leo; replace 600 with the actual duration). For the pilot run `python3 aura_pipeline.py check-video leo preview /path/to/pilot.mp4 20`. It verifies frame count, resolution, rate, duration and audio; it does not evaluate creative quality or prove a render was native. Inspect actual rendered frames and playback, audio timing and visible motion.

## M1 8GB and recovery

Render EEVEE on local Blender with version-supported settings (detect the engine identifier, Shader to RGB and Grease Pencil APIs). Start at 12 preview / 32 final samples; test actual performance and adjust on a working copy. Use linked crowd instances, capped particles, bone-driven coat tails, limited texture resolution, and avoid costly live simulation/volumes. Use solid view during rig editing and do not keep multiple Blender workers running. Check disk and memory pressure before each batch, stop if the system swaps heavily, and render numbered shot/frame sequences, then encode. Resume only when scene, profile, asset versions and render settings match the manifest and existing frames decode correctly. Never infer completion from a file name or skip a corrupt frame. The 60 FPS target means 36,000 frames for 10 minutes; do not promise a render time on M1 without benchmarking.

## Persistent learning and private delivery

Read `private/aura-learning.jsonl` before each new production. Append only verified lessons (observed defect, correction, evidence and result), not credentials or private dialogue:
`python3 aura_pipeline.py lesson aura "Foot sliding" "Adjusted stride and root velocity" "shot_004 before/after review" "Contact holds visually"`.
A ledger is project-local memory, not model training. Never automatically promote a lesson into a shared skill; ask for review if rules change. Store source scenes, models, output and the ledger under private/ or output/ (ignored). Do not publish story assets, voice weights, Drive details or large videos.

Use existing authorized Google Drive CLI or mounted Drive location. Confirm the intended folder, upload into a new episode/version folder, verify remote size/checksum where supported and private visibility before reporting a link. The old studio.py --drive path is a local mirror, not proof of Drive cloud sync. If auth or connectivity fails, save locally and report the blocker.

## Scope

This branch installs the verbatim skill and workflow, profile definitions and reusable validation/ledger helpers. It does **not** transform the legacy demo into an aura renderer, install the Blender add-on, download models, produce new character assets, or claim live MCP/Apple Silicon/Kokoro/Drive testing. Antigravity must build new editable shots through MCP, use the available local assets, and verify the pilot. Changes to the engine need their own tested development work.
