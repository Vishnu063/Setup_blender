For a ten-minute What If screenplay, use [WHAT_IF_PROMPT.md](WHAT_IF_PROMPT.md). Run `python3 director.py private/<episode>/director.txt` in a new episode folder to generate story.txt and shots.md. Regeneration replaces both derived files. Keep edits in director.txt.

# Setup Blender
## Antigravity episode workflow

Open this checkout as a local Antigravity workspace. Paste **Read .agents/workflows/what-if.md and run the 15-second Signal pilot. Keep full production paused.** If the workspace offers /what-if, you can select it directly. [Read the workflow](.agents/workflows/what-if.md).

From the project root, try the included original demo.

```bash
bash setup.sh episode plan
bash setup.sh episode pilot
```

Pilot renders the first three shots with Kokoro at 720p. For silent diagnostics append the story path and --silent-test. For your own story use the four stages below. Render the full film only after checking the pilot.

```bash
bash setup.sh episode plan private/story.txt --seconds 600
bash setup.sh episode pilot private/story.txt
bash setup.sh episode audio private/story.txt --seconds 600
bash setup.sh episode final private/story.txt --seconds 600
```

[The Signal](stories/signal.txt) demonstrates optional direction. Extend a normal header with a camera and effect, for example **[pier fly 6 track burst]**. Camera choices are wide, close, track or auto. Effects are none, spark, pulse or burst. Both fields must be supplied together. Explicit wide, close and track shots carry horizontal position across matching sets until a set change or the next reset after 13 units. A new shot resets pose, weather and altitude. Use intentional cuts. The current effect is a small cyan light and animated particle ring. The shot vocabulary is limited, so create new artwork and poses for different events.


## Your own script and drawings

Open this branch in Antigravity. Keep scripts and artwork under the Git-ignored private/ folder. Copy [flying.txt](stories/flying.txt) to private/story.txt to try it. The example is 20 seconds. Replace it with your own script.

Use one blank line between shots. Each block defaults to ten seconds of narration in a park. Optional first line [location action seconds] selects park or pier, idle/walk/run/fly and 1–60 seconds. Use Narrator: or Max: or Actor: on separate lines. Max and Actor both use the visible character voice. Other lines are read literally, including stage directions. Keep nonspoken notes outside the script. This is a deterministic format. Ask Antigravity to format your unstructured script first.

```bash
bash setup.sh render private/story.txt --plan
bash setup.sh render private/story.txt --first 1 --height 720
bash setup.sh render private/story.txt --seconds 600 --height 1080 --audio-only
bash setup.sh render private/story.txt --seconds 600 --height 1080 --drive "/absolute/path/to/mounted/Drive/folder"
```

The last two examples expect 600 seconds, for example 60 ten-second blocks. The duration check rejects mismatches. No speech is silently truncated. Review the first shot before rendering the full movie. The audio pass writes one speech.wav per shot and dialogue.srt for the project. Timings follow each Kokoro clip, including a 160 ms lead or gap. Shorten or redistribute lines if speech overruns. Use identical options for the final render to reuse audio. Optional voice flags are --actor am_fenrir and --narrator am_michael. Existing JSON input keeps its own timings and voices.

**Optional drawings.** Add --art private/art to each command to use your transparent, tightly cropped PNG parts. Without this flag you get the built-in Max. Use any subset of these names.

| File | Preparation |
| --- | --- |
| head.png | Square head with eyes drawn in. The face is fixed. Leave the mouth blank if supplying mouth.png. |
| mouth.png | Wide mouth drawing, about 3:1. Opens with the actor's voice. |
| coat.png | Torso including hoodie details, about 4:5. |
| thigh.png, shin.png, sleeve.png | Vertical limb pieces about 1:3, shared by both sides. Match colors at the joints. |
| shoe.png, hand.png | Right-facing shoe about 2:1 and square hand. |
| background.png | 16:9 distant plate, behind the existing foreground. |

Each piece follows the existing articulated rig and is packed in the saved Blender file. This does not infer joints from a single full-body image. Mouth motion is amplitude based. Long sequences still need art direction and additional poses. Keep edited originals privately. The Drive flag copies the film, report and any subtitles to an existing mounted directory. Check remote sync before deleting anything locally.

A standalone Blender 2.5D starter for Antigravity on Apple Silicon. Turn a small JSON storyboard into editable Blender scenes and a 16:9 video with local Kokoro speech. No other Git project is required.

**Start here.** Open this folder in a local Antigravity workspace and say “Read ANTIGRAVITY.md and run the Blender setup.” [Local agent instructions](ANTIGRAVITY.md) include a safe live preview and the handoff for existing V3.1 art.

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

- location accepts park or pier. Set seconds to 1–60 whole seconds. Set action to walk, run, fly or idle. Use move for movement duration in seconds, zero for idle. Start with short moves under six seconds so the actor stays inside the illustrated set.
- Speech entries specify the start second, Kokoro voice and line. Use an empty array for no dialogue. Overlapping lines or speech exceeding the shot fail. Max uses am_fenrir by default. Set character_voice to change which speaker animates the mouth. Other voices are off-screen. The mouth opens with sound energy. This is approximate.
- The camera follows movement and pushes closer after the stop. The optional hold sets seconds after the stop before reaching for the drop. The examples demonstrate a limited set of gestures. Check the generated action against each story.
- Render with `bash setup.sh render stories/my_story.json`. Default 720p at 24 fps. 60 shots of 10 seconds each give 14,400 frames. Review short shots before a long render. Allow room for PNGs.

## Outputs and recovery

Read the Output line in Terminal. Each output/run folder contains numbered shots, editable shot.blend, speech.wav, job.json, metrics.json, frames and shot.mp4. The assembled film.mp4 or silent-test.mp4 and ffprobe report.json are at the run root. Run the same command to reuse finished shots and skip existing frames. If interrupted during a PNG write, move the incomplete frame aside before resuming. To force a rebuild, rename the run directory. The cache tracks story, script and model file contents but not local Blender updates or hand edits.

Append `--drive "/absolute/path/to/existing/mounted/Google Drive/folder"` to mirror the final MP4 and report into Setup_blender/run. Matching local SHA-256 checks confirm the copy. Verify cloud sync separately. No credentials in Git. Never publish private material in this public repository.

## Scope and validation

The demo builds original flat meshes with animated transforms, two-link leg motion and perspective parallax. It uses CPU Cycles emission for headless portability. It does not bundle the private V3.1 drawings, a Grease Pencil rig, phoneme recognition, music or sound effects. Live MCP and remote Drive verification are local agent steps. Natural-language interpretation is handled by Antigravity.

Tested in Linux Blender 4.3.2 with FFmpeg using silent mode. The two-shot park test rendered end to end. The 15-second pier file was built and selected 720p frames rendered. Test interactive playback, Apple Silicon, Kokoro and Drive on your own machine before production.

### Comic arena preset

Run `bash setup.sh episode pilot stories/afterglow.txt --comic` for an original 11-second Max example. Add --silent-test when checking drawings without voice models. Keep --comic on subsequent audio and final commands for the same episode.

This optional look replaces both park and pier scenery with a single warm layered arena. It adds camera focus, ink borders on the default character and expanding cyan rings on effect shots. Use one short Max line in a close shot to draw a balloon. Keep it under three lines, at most 14 characters per line when wrapped. Speech timing drives visibility, or the whole shot in silent tests. Custom PNG art should include its own ink. This preset requires more sampling than the basic demo. It does not generate broadcast graphics, other locations or additional cast members.

The Afterglow pilot uses a sunset mesa backdrop, spectators, pennants and timber rails. Check the eye highlights, moving brows, hoodie seams and soles during the walk, the reaction under the speech balloon, then the small dip before takeoff. The cyan rings should expand without obscuring Max. Review at normal speed before approving a longer run. The built-in artwork is procedural. Supply illustrated parts for a custom character.

### Full HD comic review

Run `bash setup.sh episode pilot stories/afterglow.txt --comic --height 1080` with Kokoro configured. Use `--silent-test` for a motion check. The regular Cycles path uses 12 samples above 360p, f/2.4 and CRF 15 for comic scenes. It supports the normal audio and checkpoint pipeline.

For a clean, silent vector proof of the built-in Afterglow artwork, add `--build-only` to the silent command. For each resulting shot, run the following from the repository root with a fresh destination filename. Replace SHOT_FOLDER with the shot directory printed by the build, including its number.

```bash
blender -b SHOT_FOLDER/shot.blend --python-exit-code 1 -P vector_preview.py -- SHOT_FOLDER/hd.mp4
```

This optional path needs pycairo and Pillow importable by Blender and FFmpeg on PATH. Tested on Linux with Blender 4.3.2. It reads the keyed meshes and camera directly, rasterizes the flat artwork with antialiasing and applies separate background blur and light halos. It assumes the default comic camera orientation, solid fills, circular pulses and little-endian BGRA. Typography and focus differ from Cycles. Use the regular path for custom textures, general Blender files or narration. No system Python packages are required for the regular renderer beyond the existing audio setup.
