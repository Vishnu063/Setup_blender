# Story Lens V2 previews

Use Blender 4.3.2 on PATH, C++17, Python with NumPy and SciPy, FFmpeg with libass, libx264 and Flite for scratch speech, plus ffprobe. Run from the repository root with existing clean private/story/Pip.blend and Nori.blend from characters/story/build_cast.py.

    bash pilots/run.sh private/v2-take01

Use a new destination each time. For recorded or Kokoro speech add a second directory argument containing WAV files named Pip0.46, Pip6.12, Pip9.16, Pip11.3, Pip17.88, Nori0.23, Nori5.9, Nori10.45 and Nori13.72 with .wav extensions. Match the timings and lines in sound.py. Check syllables and captions manually after replacing voices.

The two 600-frame Blender scenes include packed guide mixes, camera markers and FK staging. Captions are composited into MP4 only. The quick CPU renderer handles orthographic rigid geometry and a mouth approximation. Feed only its own locally generated mesh stream. Native EEVEE materials, shadows and text can differ. Check native frames and contact poses before final rendering. No automatic phoneme alignment, IK guarantees, uploads or episode approvals. Test Blender 5.x locally before production.

## V3 normal-speed rehearsal (16 seconds)

The user found both 20-second V2 cuts too slow. A 16-second revision keeps
30 FPS and retimes the individual camera shots and animation channels. It
does not change playback FPS or uniformly accelerate the old MP4.
Pip's rescue uses a non-stretch two-bone IK target on the child's shoulder.
The revised spoken lines and captions have explicit time windows, and
character speech drives mouth openness from the measured waveform.
This is an approximation, not phoneme alignment. Existing master assets
and inactive animation actions remain unchanged.

On the Mac with the existing Kokoro ONNX environment and model files:

    bash pilots/run_v3.sh private/pilots-v2 private/v3-take01 --model /path/to/kokoro-v1.0.onnx --voices /path/to/voices-v1.0.bin

For a scratch rehearsal only, replace the model and voice flags with
`--guide`. The command refuses to overwrite an existing output directory.
Kokoro is explicitly required unless the guide flag is selected. Observe
the actual line durations; if a line exceeds its slot at a reasonable
delivery tempo, shorten the line or reblock the shot. Do not silently fall
back to Flite for a final episode.

The editable project uses EEVEE; the quick MP4 uses the software preview
renderer. Render native EEVEE validation shots separately (use command below
as a starting point) before final production. Compare framing, shading,
contact, and lip timing. Approve the pacing before expanding duration.

    blender -b private/v3-take01/Pip-V3.blend -Y -o /tmp/pip-native- -F PNG -f 345

The 16-second rehearsal is a specific revision requested for these two clips.
Keep the 20-second pilot for new episodes unless the director requests another duration.

## V4: motion, facial acting, aligned dialogue and native rendering

The two V4 shot copies retain the V3 designs, filming rhythm and 16-second
duration. Pip uses a world-space ankle schedule, deterministic two-bone IK
baking, separately oriented shoes, pelvis adjustment and a preserved rescue
constraint. The named live leg constraints remain disabled on the baked shot
copy to prevent the iterative solver from fighting the bake. Do not apply the
shot-specific ankle schedule to a different character blindly. Nori's rigid R6
turn is staged with step cues and a lamp-reach constraint; full world-locked
support still needs validation. Eye reactions, brows, blinks and mouth shapes
are independent of the head turns. Original masters and earlier versions stay
unchanged.

Guide speech tests in this Linux workspace used genuine Flite phoneme timing
from the exact synthesized line (not estimated from volume). The Flite
waveform match is checked against the actual stem. This does not establish
Kokoro timing. For production, use the existing local Kokoro model and voices.
The V4 pipeline supports either a working native Rhubarb binary or the
PocketSphinx 5.x Python package with its bundled US English acoustic model.
PocketSphinx uses two-pass transcript/phoneme forced alignment. It has not
been executed here because the package is unavailable; verify locally before
approving final dialogue. Rhubarb output must pass cue coverage validation.
Never install Rosetta or silently switch to guide speech.

From the project checkout, with the existing local Kokoro environment active:

    bash pilots/run_v4.sh private/v3-take01 private/v4-take01 --model /path/to/kokoro-v1.0.onnx --voices /path/to/voices-v1.0.bin

Use only a verified local aligner (PocketSphinx by default, or set RHUBARB_BIN
to a working executable). The script fails if the requested speech or aligner
is not available. For guide-only work explicitly pass --guide; the guide
phoneme timing route needs the matching Flite library. Use native EEVEE in
one worker. Set NATIVE_PERCENT=50 and NATIVE_SAMPLES=8 for a reduced-resolution
test or retain defaults for full 1080p/24-sample output. Keep the actual native
resolution in the report. The native runner uses numbered frames in a fresh
directory, preserving interrupted shots. Check available disk and memory.
A failed clip must be rendered again into a fresh folder, or resume only after
verifying the remaining frame range and matching settings.

For a native motion check without rendering the complete pilot:

    blender -b private/v4-take01/Pip-V4.blend -Y --python-exit-code 1 -P pilots/native_render.py -- private/pip-grip-check 315 344 50 8

Before approving, inspect the encoded clip at its native frame rate. Verify
feet and hand contacts numerically and visually, compare expressions to the
actual spoken line, inspect shadows and readable silhouettes, and retain the
exact source/voice/aligner in the report. The reduced CPU preview approximates
the viseme geometry and cannot prove final lighting or full phoneme shapes.

## V5 visual clarity gate (no change to pacing or rig)

Build a fresh look-development copy of the existing V4 scenes:

    bash pilots/run_v5_preview.sh private/v4-take01 private/v4-take01 private/v5-take01

The second argument holds the exact V4 WAV and SRT files. Do not use the
V4 guide track for a final episode. V5 fits the bell and protagonist together
for both Pip inserts, mutes selected non-story background materials using
object-level overrides, and adjusts EEVEE exposure, key/fill/rim balance,
roughness and render samples. Nori's chart, house-number labels, lamp and
photo remain unmodified. The code is specific to these pilots, not an
automatic shot reframer for arbitrary casts. It keeps every pose,
expression, clip length and camera cut timing. The fast preview is rendered
from Blender geometry at 2240x1260, downsampled to 1920x1080 with Lanczos
and encoded at 30 fps; it is not an upscale of the previous MP4.
It is still a software preview; only native EEVEE shows the final lighting.
Run the evaluated 480-frame regression:

    blender -b -Y --python-exit-code 1 -P pilots/verify_v5.py -- private/v4-take01 private/v5-take01

Render native 1080p keyframes and a short contiguous shot before final:

    blender -b private/v5-take01/Pip-V5.blend -Y --python-exit-code 1 -P pilots/native_render.py -- private/pip-v5-native-check 315 344 100 16

On the M1 8 GB, use a single Blender worker, short frame ranges and resumption
from numbered frames. A sharp frame or software preview does not certify
motion or final lighting. Check the native clip at normal playback speed.

## V6 reference-informed surface/lighting pass

The existing V5 masters remain unchanged. Use the commands in
REFERENCE_CINEMATIC.md to build the separate V6 shot copies, then:
    
    blender -b -Y --python-exit-code 1 -P pilots/verify_v6.py -- private/v5-take01 private/v6-take01

This checks evaluated 480-frame motion, camera, facial geometry, protected
material slots, markers, actions and packed audio metadata. Use
pilots/native_render.py on the V6 files for real native frames and clips.
Existing software rasterizer cannot show the V6 procedural texture graphs
or native lighting. Do not deliver the old software preview as V6.
The V6 look pass intentionally retains prior duration/cuts: existing pilot
pacing was already revised in V3. New shot plans are checked separately by
shot_timing.py. Real Kokoro alignment and Nori's support/contact validation
remain prior requirements, not fixes accomplished by a material pass.
