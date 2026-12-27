# Setup Blender

A standalone Blender 2.5D starter for Antigravity on Apple Silicon. Turn a small JSON storyboard into editable Blender scenes and a 16:9 video with local Kokoro speech. No other Git project is required.

**Start here.** Open this folder in a local Antigravity workspace and say “Read ANTIGRAVITY.md and run the Blender setup.” [Local agent instructions](ANTIGRAVITY.md) include a safe live preview and the handoff for existing V3.1 art.

## Story Lens for Antigravity

Open this branch in Antigravity. Choose one row for each screenplay.

| Mode | Original character | Example pilot |
| --- | --- | --- |
| comic | Pip | What if you heard every sound before it happened? |
| survival | Nori | The town where nobody can turn off the lights |

[Direction guide](.agents/skills/story-lens-blender/SKILL.md) · [Both 20-second scripts](.agents/workflows/story-lens.md) · [Shot review](SHOT_REVIEW.md)

Paste this into Antigravity for both tests.

> Read AGENTS.md and run .agents/workflows/story-lens.md with story-lens-blender. Prepare the comic pilot with Pip, then the survival pilot with Nori, one worker at a time. Include the selected header in each screenplay. Use the two original shot plans, Kokoro and sound effects. Save each pilot separately at 1280×720, 30 fps, 600 frames. Review the actual MP4 against SHOT_REVIEW.md. Preserve existing files. Verify private Drive delivery if authorized. Stop for approval before either full episode.

For a new story, run one header command from the repository root and put its output above your script.

```sh
python3 story_lens.py comic "What if echoes arrived early?"
python3 story_lens.py survival "The last light in town"
```

These commands print directions only. Antigravity still needs to build the shots. To create both editable starters locally in a fresh directory with Blender on PATH, run

```sh
blender -b -Y --python-exit-code 1 -P characters/story/build_cast.py -- Pip private/story
blender -b -Y --python-exit-code 1 -P characters/story/build_cast.py -- Nori private/story
blender -b -Y --python-exit-code 1 -P characters/story/verify_cast.py -- private/story
```

Keep existing masters and skip generation for any actor already present. The generator creates portrait studios with Listen and Signal actions and an Open mouth shape. Build widescreen scenes separately. Add locomotion, contact controls and dialogue animation for the shot before reviewing it. Keep generated files private.

## Cinematic aura workflow

For a new original cinematic story, read [AGENTS.md](AGENTS.md), the [Aura integration guide](AURA_INTEGRATION.md), the [production skill](.agents/skills/what-if-aura-blender/SKILL.md) and the [Antigravity workflow](.agents/workflows/what-if-aura.md). Use `aura` (1080p/60 FPS) with a newly approved original character and preserve its master asset for future stories. Preview at 720p/30 FPS for 20 seconds before approval. Run `python3 aura_pipeline.py validate` and `python3 -m unittest -v test_aura_pipeline`. This is an agent-driven workflow, not a new 60 FPS renderer; the legacy demo below is unchanged.

## Blocky fantasy stories

For an original fantasy story read [FANTASY_INTEGRATION.md](FANTASY_INTEGRATION.md), the [fantasy skill](.agents/skills/roblox-fantasy-story-blender/SKILL.md) and [workflow](.agents/workflows/roblox-fantasy.md). Select `fantasy` (1080p/30 FPS, optional native 60 FPS). The original R6-style hero generator and expression atlas generator are in `characters/fantasy/`. The editable master is provided separately; do not publish private character assets. Both profiles share preflight, privacy, Kokoro/FFmpeg requirements and the 20-second approval gate; their rigs and visual settings remain separate.

## First run on Mac

In Terminal, from the folder where you keep your projects, run once

```bash
git clone https://github.com/Vishnu063/Setup_blender.git
cd Setup_blender
bash setup.sh doctor
bash setup.sh test
```

If you downloaded a ZIP, extract it and open Terminal in that folder instead. Use Python 3.10+ and Blender with Cycles support. The launcher looks for Blender on PATH or in /Applications. Override with the BLENDER environment variable if needed. Install missing FFmpeg tools with `brew install ffmpeg`. Blender MCP is optional for command-line renders.

## Choose a first test

**Silent test without downloads** — renders 240 frames in two shots, at 640×360.

```bash
bash setup.sh render stories/park.json --silent-test --height 360
```

**With audio** — the launcher checks .venv and the existing WhatIf_SuperSpeed/.venv_audio under Antigravity scratch. Override with PYTHON pointing at a Python executable. The model search checks private/ then the old scratch project. Keep trusted kokoro-v1.0.onnx and voices-v1.0.bin there. If needed, use the [Kokoro ONNX release page](https://github.com/thewh1teagle/kokoro-onnx/releases) and install the Python package with `bash setup.sh install-audio` (requires uv). No automatic downloads during rendering by this project. A missing voice or dependency stops a narrated run.

```bash
bash setup.sh preview
bash setup.sh render stories/pier.json
bash setup.sh render stories/park.json
bash setup.sh render stories/pier.json --height 1080
```

Preview opens the first editable scene separately. Use Material Preview, View → Cameras → Active Camera and Space to play. The MP4 carries sound. To use the current window through MCP, follow ANTIGRAVITY.md. If MCP is missing, run `uvx mcp-for-blender setup`, select Antigravity and restart both applications. Keep the add-on on localhost.

## Make another story

Copy [pier.json](stories/pier.json) or [park.json](stories/park.json). Each array entry becomes one shot. Example

```json
[
  {"location":"park","seconds":10,"action":"walk","move":4,
   "hoodie":"ffb320","speech":[[5,"am_fenrir","Where did the rain go?"]]}
]
```

- location accepts park or pier. Set seconds to 1–60 whole seconds. Set action to walk, run or idle. Use move for movement duration in seconds, zero for idle. Start with short moves under six seconds so the actor stays inside the illustrated set.
- Speech entries specify the start second, Kokoro voice and line. Use an empty array for no dialogue. Overlapping lines or speech exceeding the shot fail. Max uses am_fenrir by default. Set character_voice to change which speaker animates the mouth. Other voices are off-screen. The mouth opens with sound energy. This is approximate.
- The camera follows movement and pushes closer after the stop. The optional hold sets seconds after the stop before reaching for the drop. The examples demonstrate a limited set of gestures. Check the generated action against each story.
- Render with `bash setup.sh render stories/my_story.json`. Default 720p at 24 fps. 60 shots of 10 seconds each give 14,400 frames. Review short shots before a long render. Allow room for PNGs.

## Outputs and recovery

Read the Output line in Terminal. Each output/run folder contains numbered shots, editable shot.blend, speech.wav, job.json, metrics.json, frames and shot.mp4. The assembled film.mp4 or silent-test.mp4 and ffprobe report.json are at the run root. Run the same command to reuse finished shots and skip existing frames. If interrupted during a PNG write, move the incomplete frame aside before resuming. To force a rebuild, rename the run directory. The cache tracks story, script and model file contents but not local Blender updates or hand edits.

Append `--drive "/absolute/path/to/existing/mounted/Google Drive/folder"` to mirror the final MP4 and report into Setup_blender/run. Matching local SHA-256 checks confirm the copy. Verify cloud sync separately. No credentials in Git. Never publish private material in this public repository.

## Scope and validation

The demo builds original flat meshes with animated transforms, two-link leg motion and perspective parallax. It uses CPU Cycles emission for headless portability. It does not bundle the private V3.1 drawings, a Grease Pencil rig, phoneme recognition, music or sound effects. Live MCP and remote Drive verification are local agent steps. Natural-language interpretation is handled by Antigravity.

Tested in Linux Blender 4.3.2 with FFmpeg using silent mode. The two-shot park test rendered end to end. The 15-second pier file was built and selected 720p frames rendered. Test interactive playback, Apple Silicon, Kokoro and Drive on your own machine before production.


