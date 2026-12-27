# Story Lens V2 previews

Use Blender 4.3.2 on PATH, C++17, Python with NumPy and SciPy, FFmpeg with libass, libx264 and Flite for scratch speech, plus ffprobe. Run from the repository root with existing clean private/story/Pip.blend and Nori.blend from characters/story/build_cast.py.

    bash pilots/run.sh private/v2-take01

Use a new destination each time. For recorded or Kokoro speech add a second directory argument containing WAV files named Pip0.46, Pip6.12, Pip9.16, Pip11.3, Pip17.88, Nori0.23, Nori5.9, Nori10.45 and Nori13.72 with .wav extensions. Match the timings and lines in sound.py. Check syllables and captions manually after replacing voices.

The two 600-frame Blender scenes include packed guide mixes, camera markers and FK staging. Captions are composited into MP4 only. The quick CPU renderer handles orthographic rigid geometry and a mouth approximation. Feed only its own locally generated mesh stream. Native EEVEE materials, shadows and text can differ. Check native frames and contact poses before final rendering. No automatic phoneme alignment, IK guarantees, uploads or episode approvals. Test Blender 5.x locally before production.
