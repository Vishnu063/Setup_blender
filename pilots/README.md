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
