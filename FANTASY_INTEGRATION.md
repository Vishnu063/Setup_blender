# Blocky fantasy production

The supplied fantasy skill is kept verbatim. Treat its reference descriptions as art direction, not a request to copy a specific game, video, character or level. Use original characters, sets, scenes and audio. Keep the aura profile and existing 24 FPS demo intact.

Open this repo in Antigravity and say: "Read AGENTS.md and run .agents/workflows/roblox-fantasy.md for my script; use fantasy and render a 20-second pilot before full production." Run python3 aura_pipeline.py validate; python3 aura_pipeline.py doctor fantasy. A successful port check is not an MCP handshake.

## Character and reuse

Place the delivered editable Fantasy-Hero.blend at private/characters/fantasy/Fantasy-Hero.blend. Append the FANTASY HERO | Parts and FANTASY HERO | Rig collections plus their dependencies; Studio | removable is optional. The original is protected by a SHA-256 fingerprint. The source generator creates the original turquoise/orange hero inspired by the user's concept. It is a rigid six-part body (torso, head, left/right arms and legs) plus root, with modular bone-parented accessories. No Roblox assets are imported. The face uses eight packed PNG decals, controlled by FANTASY_R6_RIG custom property face_state. Set integer 0 neutral, 1 speak A, 2 speak O, 3 shock, 4 grit, 5 sad, 6 angry, 7 happy. Animate this property with Constant interpolation. There is no 3D mouth, IK, automatic phoneme alignment or root-foot lock. Retiming, grounded locomotion and extreme-pose collision review remain necessary.

Actions: R6 | Idle, Walk, Run, Jump, Cheer, Kneel, Glide, Land, 10s Demo. Example motion cycles and poses are not final cinematic choreography. Use NLA and root keys to coordinate shots. Do not reuse the aura face system on this rig.

Optional rebuild (run from repo root, Python Pillow needed for new decal generation; don't install without approval):
```sh
python3 characters/fantasy/make_faces.py
blender -b --python characters/fantasy/build_fantasy.py -- --build-only
blender -b private/characters/fantasy/Fantasy-Hero.blend --python characters/fantasy/verify_fantasy.py
```
The builder writes to private/characters/fantasy (override with FANTASY_OUTPUT). Pack all textures. Do not overwrite an approved master; set FANTASY_OUTPUT to a fresh version folder for rebuild.

## Pipeline
The fantasy profile defaults to 1080p/30 FPS, with 60 FPS optional; use native 60 FPS scene timing rather than interpolation. Preview is 720p/30 FPS. Check final video with python3 aura_pipeline.py check-video fantasy final /path/film.mp4 600 (append --fps 60 for a native 60 FPS final). The 10-second studio rig test is a silent 640x360/30 FPS motion-only test, not a production pilot. Headless EEVEE may be unavailable; report any actual renderer fallback. Use EEVEE on Apple Silicon after local compatibility and performance checks; do not claim native EEVEE verification from Cycles preview.

Reuse audio, Drive, local learning and recovery rules from AURA_INTEGRATION.md. Account for larger 60 FPS workloads. Do not install software or publish private assets without permission. Golden/violet fire and castle/temple/tower sets are blueprints for agent-built story scenes; they are not bundled, prevalidated assets. This update adds the workflow, validators and original character generator, not a full autonomous story renderer. Build and review each missing asset before production.
