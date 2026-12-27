# V6 reference-informed cinematic quality

Use this as a shared production contract for Aura, Fantasy and Story Lens.
The director's uploaded 155.467-second reference, 720×1280 portrait at
30 FPS, was inspected at sampled times (4, 8, 48, 50, 52, 104, 106, 108,
130–133 s). It has no audio stream. These are observations of selected
frames, not continuous-motion measurements or claims about the original
software. Do not store the footage, screenshots, soundtrack, character
likenesses or recognizable scene designs in Git or use them as assets.

## Observations and production changes

- 4–8 s: bold, readable block shapes, contrasting dark-blue architectural
  space, warm bright practicals and a clear hand/face power reveal. Preserve
  our cast; make acting and story-critical objects clear first.
- 48–52 s: alternating close-up, physical two-shot and expression/action
  insert. Stage a readable change in every cut (look, react, reach, result).
- 104–108 s: layered armor surfaces, visible paint/stone-like tonal variation,
  colored highlights, sharp silhouettes. Use original modular forms,
  selective material variation and subtle relief; not a copy of the armor,
  iconography, faces or costume.
- 130–133 s: warm illuminated architecture, clear character reaction,
  table/prop inserts and readable hands. Use an original set and purposeful
  perspective camera when building new stories; do not stretch vertical
  shots to fit our 16:9 frame.

## Visual profiles

Fantasy/Nori: richer material separation, stylized fabric, worn wood,
stone/plaster and metal; broad warm key, cool ambient/rim, practical lights
motivated by the environment. Flat face/decal regions remain clean. Keep
textures controlled and consistent in scale. Wide establishing, medium
action, close emotion, insert of a meaningful prop, then consequence.
Aura/Pip: preserve the approved stepped graphic shading and silhouettes;
use restrained detail on selected background/prop surfaces, not noisy skin
or eye shading. Use depth and color contrast, never a blanket saturate/filter.
Do not mix the two rigs or facial systems.

For these existing V5 shots, use the actual V6 native material pass:

    blender -b private/v5-take01/Nori-V5.blend -Y --python-exit-code 1 -P pilots/v6_reference_look.py -- private/v6-take01
    blender -b private/v5-take01/Pip-V5.blend -Y --python-exit-code 1 -P pilots/v6_reference_look.py -- private/v6-take01

The reusable pilots/v6_surface.py module uses procedural variation and
subtle bump on selected existing Principled surfaces, with a shared material
cache and object-level overrides. Excludes linked/complex/cel-only material
graphs. It does not automatically redesign arbitrary scenes. Keep face
materials and packed decals unaffected. New environments require explicitly
chosen surface categories and camera staging. Do not alter master files.

## Editing and sound targets (not reference measurements)

- Plan 600 seconds as 60 narrative beats if requested, but allow several
  cuts per beat. Use 1–3 s as a starting editorial range, not a hard rule.
  Keep necessary longer dialogue, anticipation, contact/aftermath and
  reaction shots. Avoid idle holds and slow zooms that add no information.
- Use native 30 FPS for the reference-informed pilot, widescreen 16:9.
  Default final for Fantasy/Nori is 1920×1080 at 30 FPS; keep Aura's chosen
  final profile (30 or 60 only when explicitly configured/validated).
  Frame rate is not action speed. Do not globally accelerate an old MP4.
- Prioritize natural moving poses, eyelines, grip and planted support;
  action, anticipation, impact, recovery. Cut on resolved information,
  not on a rigid timer. Motion must play at normal speed.
- Generate actual Kokoro stems before picture lock. Conversational narration
  around 145–175 WPM is a starting target only. Match character voices and
  align phonemes to the exact stem; never substitute guide Flite as final.
  Give reactions room; if a line does not fit, rewrite/reblock it.
- Original Foley and sound effects should hit action frames; maintain
  ambience across cuts; keep speech intelligible and no clipping. Use
  original/authorized audio only. Final stereo 48 kHz; target -14 LUFS-I
  and true peak <= -1 dBTP; measure actual mix, do not normalize isolated
  stems to this target. The uploaded reference is silent, so sound
  similarity cannot be assessed without an audible user-supplied file.

## Automated plan check

Use python3 shot_timing.py private/shot-plan.json. The shot-plan JSON has
fps, total_frames, shots (zero-based start_frame, exclusive end_frame,
subject, action, change, camera, expression, lighting, sound, transition,
optional hold_reason and insert), and optional speech entries (speaker,
text, start_frame, end_frame, measured_seconds, engine). Narration may
continue across cuts. Reject gaps, overlaps, speech overflow and missing
action fields. Treat pacing warnings as review prompts, not a demand to
shorten meaningful shots. For a new 20-second pilot at 30 FPS use 600
frames; for a 10-minute episode at 30 FPS use 18000 frames.

## Acceptance gate

Native EEVEE 1080p keyframes plus at least one contiguous native motion
shot and real normal-speed audio playback before final approval. Check
silhouettes, material detail, intentional contrast, skin/eye readability,
cut continuity, physical contacts, captions and actual speech. No software
preview may stand in for native EEVEE. Stop after approved-length pilot;
preserve earlier versions. Use one worker and checkpoints on M1 8 GB.
Do not start the full production until the director approves the pilot.
