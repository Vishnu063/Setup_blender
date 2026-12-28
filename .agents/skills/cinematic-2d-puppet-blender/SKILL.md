---
name: cinematic-2d-puppet-blender
description: Animate original illustrated 2D cutout puppets with editable planar Blender armatures, layered digital-painted backgrounds, comic expressions, optical 2D camera motion and timed narration. Use for pure 2D What If storytelling; never substitute cel-shaded 3D meshes.
---

# Cinematic 2D Puppet Production

## Direction and routing
This is a separate art profile, not an upgrade of the existing 3D Aura, Fantasy, or Story Lens profiles. It uses original inked 2D artwork and animated cutout skeletons. Never copy identifiable third-party characters, scenes, reference footage, dialogue or music. Preserve the director's script and supplied original character identity. Select one style and avoid silently switching to 3D.

## Prepare artwork before animation
- Commission, draw or use authorized/generated illustrations. Do not use primitive 3D meshes, low-poly rooms or a single rigid whole-character PNG. Separate head, torso, limbs (upper/lower arms and legs), hands and shoes, plus props, with transparent alpha, clean margins, joint overlap and stable scale/pivots.
- Draw consistent front, 3/4 and side variants as needed; do not fake an orbit of a flat image. Keep consistent proportions, clothing and color palette. Prepare neutral, shock, determined, blink and pupil/mouth alternatives as appropriate. Use independently controlled facial parts if dialogue requires them. Build hand grips for each prop.
- Use illustrated backgrounds with foreground, middle and distance masks/plates where available. Author parallax only for genuinely separated layers; a pan of one painted plate is not parallax. Respect landmark and prop continuity. No geometry-generated backgrounds that read as 3D.
- Keep all private art, voice tracks and rendered deliverables outside Git. Never upload a reference video or soundtrack.

## Plan, rig, animate
- Story first: shot breakdown with exact audio timing, new information/action, actor gaze and poses, view-specific artwork, camera, background, continuity, SFX and cut. Use natural speech and human movement speeds, not retimed whole video.
- Build an XY planar armature with stable hierarchy, rigid bone-bound sprite meshes (render as flat drawings), separate root, hips, torso, head, upper/lower limbs, hands and shoes. Pack textures, user-editable actions and expression/hand visibility switches. Do not add extrusion, perspective rotation or 3D lighting. Never claim IK constraints if using a baked analytic IK solver.
- Author a world-space root trajectory and stance targets; solve two-bone limb reach, anchor planted shoes and animate heel/toe support before releasing. Stagger opposing arms, add secondary head and body motion, and prevent visible joint separation/clipping. For a grip, align the predicted contact target and actor hand on each relevant frame; show actual physical contact before prop moves.
- Use sprite swaps intentionally and keep mouth closed for listeners; wide-shock mouth is an expression, not lip sync. Generate/align speech first for actual visible dialogue and use mouth/viseme assets with verified same-audio cue alignment. No claimed phoneme-level lip sync from a waveform envelope.

## Render and audio
- Default native 1920x1080, 30 FPS, 16:9. Blender is the editable rig tool; a true 2D raster compositor may render the episode to reduce hardware load. Name the actual rendering backend. Native rig preview is separate from the final picture render.
- Use 2D pans, zooms, cut-ins and authored depth-layer motion. Keep action readable, shadows stylized, and effects 2D rain/foam/speed streaks, no 3D simulation required. Character art remains crisp at phone size.
- Kokoro ONNX is preferred for zero-budget final narration, or use a supplied licensed voiceover. Never mislabel an existing guide track as fresh Kokoro. Use distinct speaker roles, audio ducking, measured loudness and 48 kHz stereo AAC. Respect the real voice duration rather than forcing dialogue to fit.
- M1 8GB: one render worker, cache sprites, render per-shot checkpoints, use compact lossless intermediate frames when required, and avoid loading every scene simultaneously. Actual render timings depend on hardware.

## Pilot approval and QA
- Create one 30-second pilot. Verify 900 frames at 30 FPS, 1080p, H.264/AAC, full decode, selected action frame sequences and complete playback. Check feet, gripping, relative layer order, eye line, poses, facial reactions, shot rhythm, picture/audio intelligibility and continuity. Record real defects and measurements; only say PASS for verified behavior. Review actual audio or label it pending.
- Stop for the director's approval before scaling to 10 minutes. Preserve previous approved work, rerender only changed shots, do not endlessly add features. Deliver editable puppet, rendered pilot, private assets, reproducible source, and concise QA notes.
- Save private deliverables to explicitly authorized Google Drive via verified connector/CLI when available; otherwise deliver local files and report the blocker. Never publish private assets in a public branch.
