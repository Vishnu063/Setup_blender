---
description: Route a screenplay to Pip comic or Nori survival and stop after the reviewed pilot.
---

1. Read .agents/skills/story-lens-blender/SKILL.md and SHOT_REVIEW.md. Run python3 aura_pipeline.py validate. Use the user's choice or match the premise. Prepend the output of one command to the screenplay, keeping any supplied script intact.
   - `python3 story_lens.py comic "What if every echo arrived early?"`
   - `python3 story_lens.py survival "The town where every light must stay on"`
2. Verify Blender, Kokoro, FFmpeg and actual MCP handshake separately. Use the matching saved character. If missing, generate in a fresh folder from the repo root with `blender -b -Y --python-exit-code 1 -P characters/story/build_cast.py -- Pip private/story` or replace Pip with Nori. This builds a portrait studio file, not an episode. Protect unsaved work. Never run the generator in the live editor.
3. Create a separate 16:9 scene. Append only the actor. Use a single worker on M1, EEVEE if available, version-appropriate engine ID, verify the look against the Cycles portrait and checkpoint each shot. Adjust action timing from 30 fps by seconds. Render the pilot at 30 fps. Use the selected final fps for native final key timing after approval.
4. Stage the supplied story or use the original test below. Generate speech first. Create the sets and missing poses. Mix speech, room tone and effects to 48 kHz stereo. Inspect the assembled MP4. Run `python3 aura_pipeline.py check-video aura preview private/pilot.mp4 20` for comic or substitute fantasy for survival. These names select delivery specs only. Investigate flagged intervals. Save verified fixes via the lesson command using the validation profile and prefix the defect with the Story Lens mode. Save privately, verify authorized Drive uploads and wait for approval.

### Comic pilot
- 0–4 s. Macro on a delivery bell ringing under Pip's still hand. Narrator says “You heard the bell four seconds before you touched it.” Cut on the ring.
- 4–9 s. Medium. Pip touches the bell. Silence. He tilts his cap. Bubble reads “HELLO?” Hold the reaction.
- 9–15 s. Wide under a crowded station clock. Glass shatters in the audio. The clock is intact. Pip spots a child below it.
- 15–20 s. Track Pip pulling the child clear. Cut wide as the clock face cracks. Narrator says “This time, you listened.” Keep both clear of falling glass.

### Survival pilot
- 0–5 s. Crane over a hillside of lamps. Narrator says “Every house had to keep one light burning.” A single lamp goes out.
- 5–10 s. Over Nori's shoulder. The dark house disappears from the wall map. A relay clicks. Hold the empty space.
- 10–15 s. Close on her eyes, then the fuse in her palm. Nori says “That's my brother's street.” Let the room fall quiet.
- 15–20 s. Match cut to a second fuse socket. She reaches for her own lamp. Its light flickers as a knock comes from inside the map. Cut on her reaction.

### V2 rehearsal
For the paired test stories follow pilots/README.md and run bash pilots/run.sh with a fresh private destination. Inspect Pip at 13–19 seconds and Nori at 3–9 and 12–19 seconds against the V2 continuity checks. Label scratch speech and software previews. Confirm final Kokoro timing and native EEVEE frames separately. Keep prior takes and stop for pilot approval.

### Normal-speed rehearsal (V3)
The 16-second paired rehearsal is the director's revision to V2, so keep the
30 FPS scene timing and cut unused holds. Read pilots/README.md for
pilots/run_v3.sh. Keep the source V2 and masters unchanged. Test native EEVEE
close-ups and the grip in Pip; review the panel, photo and fuse sequence
in Nori with sound off and then with actual speech. Verify Kokoro model and
voices locally and require actual Kokoro before marking final audio ready.
Keep approximate mouth-envelope cues labeled. Reject unintended clipping,
sliding, or jumps before expanding a pilot to an episode.

### V4 performance rehearsal
Use the V3 shot copies and the V4 instructions in pilots/README.md.
Generate and measure local Kokoro speech first, align with a tested native
acoustic aligner, and drive the character's visemes from that same stem.
Run pilots/run_v4.sh into a fresh directory using existing local model files.
If local audio dependencies are missing, explicitly mark the test as guide
only. Validate the planted supports, shoe separation and grip on Pip, step
turns and lamp reach on Nori, independent gaze/brow/blink movement, and mouth
shapes during direct speech. Render short contiguous EEVEE motion checks
before scaling to longer sequences. Record unresolved defects and approval
status. Never claim a guide preview or a selected native excerpt is the
completed native episode.

### V5 clarity pass
For the existing Pip/Nori V4 scene pair use pilots/run_v5_preview.sh as
documented in pilots/README.md. Reframe only problematic shots, keep the
art direction and cast unchanged, validate all 480 pose frames with
pilots/verify_v5.py, inspect native 1080p keyframes and a normal-speed clip.
Do not confuse the 1080p software geometry preview with final native EEVEE.
For new stories apply the shared SHOT_REVIEW.md clarity gate, not V5's
hardcoded pilot framing ranges. Require genuine local Kokoro alignment and
pilot approval before episode rendering.

## Reference-informed V6 preflight
Read REFERENCE_CINEMATIC.md and use the selected profile's original cast.
Validate the shot plan using `python3 shot_timing.py private/shot-plan.json`.
Address flagged holds, repeated state changes and speech overflow before
animating. Apply material changes on a separate shot copy, inspect native EEVEE
frames and motion, and verify genuine Kokoro audio before final approval.
