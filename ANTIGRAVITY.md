# Instructions for the local Antigravity agent

Work only in this standalone checkout. Leave existing projects and other repositories untouched. Use this as the production brief when I say "run the Blender setup".

## Choose the production workflow first

For original cinematic aura requests, read AGENTS.md, AURA_INTEGRATION.md, visual_profiles.json, .agents/skills/what-if-aura-blender/SKILL.md and .agents/workflows/what-if-aura.md. The selected profile governs character identity and render settings. Create a new original character, then preserve its approved master rig unchanged. Follow the 20-second pilot approval gate; do not run the legacy benchmark on these requests as a substitute. For blocky fantasy requests select fantasy and read FANTASY_INTEGRATION.md, .agents/skills/roblox-fantasy-story-blender/SKILL.md and .agents/workflows/roblox-fantasy.md instead. The existing steps below apply to the legacy 24 FPS demo only.

1. Run `bash setup.sh doctor` and `bash setup.sh test`. Check RAM and free storage. Reuse the existing Python audio environment. Ask before installing anything. Keep all credentials and artwork private. Do not change remote access, expose port 9876, install Rosetta or spend money.
2. Inspect the Blender MCP connection with get_addon_status and get_scene_info. Never claim a live connection from a port check. If disconnected, ask me to open Blender, press N over the 3D view and start the server from the MCP add-on panel. Continue independent preparation.
3. Check the V3.1 folder printed by doctor. If present, preview my original first with the helper below, using the actual path and scene name. Check missing textures. Preserve the original. Locate build_max_2d_v31.py and build_benchmark_v31.py in the existing project. Inspect their dependencies before running any code. Work on private copies. Reuse my illustration plates, character drawings, poses and effects where available. This checkout's demo artwork is a separate fallback. Do not silently replace my art. Report missing resources.
4. Build `bash setup.sh render stories/pier.json --build-only`. The first output line gives the run folder. For a local comparison use its 001/shot.blend with the helper. Inspect the helper before executing it through MCP in Blender's live Python context. Replace both example paths with absolute verified paths.

```python
import runpy
preview = runpy.run_path("/absolute/checkout/live_preview.py")
print(preview["show"]("/absolute/output/run/001/shot.blend"))
```

Use the optional second argument for a named scene. Append only once. Preserve unsaved edits. Check that the timeline advances twice and show me a viewport screenshot. Leave the window open. Use the MP4 for audio review.

5. Render the pier and park examples sequentially as documented. For the private V3.1 adaptation, fix crouch, keep steps planted, aim for 1.1–1.4 m/s, lead turns with eyes, add intermediate drawings, remove elbow and trouser seams, keep rain off the face and light the side facing the drop. Compare the 15-second result against the original at normal speed and frame by frame during turns. Measure visible shoe contact drift and joint extension. Check speech timing against actual WAVs. Label acoustic mouth motion accurately. Never describe it as Rhubarb. Do not claim a fix based only on a script parameter.
6. For a new story, write a fresh JSON shot list following the README. Compute duration before rendering. Use the existing vocabulary only. Extend the renderer and tests first if the story needs new actors, settings or actions. Never fill unsupported scenes with repeated stock footage. Keep story content separate from rendering code.
7. Use my already authorized Google Drive project directory for private previews and reports. If using mounted Drive, follow README. Otherwise use the existing authenticated gdrive CLI after checking its help, existing folder and filenames. Upload only requested deliverables in a new version folder, check remote sizes or checksums and provide private links. No public sharing. If unavailable, retain local outputs.
8. Report what actually ran, output paths, render speed, unresolved defects and which assets were used. Keep full 60-segment production and merges paused for my review.




For Story Lens, Pip or Nori follow .agents/workflows/story-lens.md. Use story_lens.py to insert the selected mode and actor into the script. Keep the original Aura and Fantasy production profiles separate.

## V6 reference-informed instructions
Use REFERENCE_CINEMATIC.md for both visual profiles and Story Lens.
For new scripts, create a private zero-based frame shot plan and run
`python3 shot_timing.py private/shot-plan.json` before production.
For the existing pair use the V6 native look pass documented in pilots/README.md.
Generate actual Kokoro speech, measure timings, and review picture/audio at
normal speed. Do not accelerate the output or put private reference footage
in Git. Stop for the reviewed pilot; native 1080p frames alone are not a
complete animation test.
