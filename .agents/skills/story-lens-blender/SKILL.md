---
name: story-lens-blender
description: Direct original comic superpower stories with Pip or blocky 3D survival mysteries with Nori. Select one mode from the screenplay and prepare a reviewed 20-second Blender pilot.
---

# Story Lens

Use for an explicit Story Lens request, Pip or Nori, a narrated ability puzzle, or a blocky survival mystery. An explicit different skill wins. For mixed requests ask which visual treatment leads before changing rigs. Follow .agents/workflows/story-lens.md. Preserve existing Aura and Fantasy scripts and characters. These are two new treatments with their own original rigs. Only reuse the existing profiles for technical output validation.

## 1. Route the script
Start each screenplay with the header produced by story_lens.py. Use one mode per project. Preserve supplied lines. In shot notes record time range, camera, subject, visible action, expression, sound, caption, transition and changed state. Use the actual Kokoro WAV duration before locking cuts. Narrative beats may span several shots.

## 2. Comic mode / Pip
Use a charcoal round face, teal cap, coral headphones, yellow jacket, high-contrast eyes and stepped color bands. Pip is a sound courier who notices tiny details. Lead a turn with the eyes and tip the cap toward the sound. Keep a clear silhouette against a layered, inhabited backdrop. Use contour lines in the shot assembly and protect the eye whites from bloom. Establish the prop, show an unexpected reaction, then pull wide for the consequence. Use short uppercase speech bubbles only for character dialogue, with tails tracking the speaker. Use a separate legible background behind text. Let narration describe the dilemma while the image supplies the joke. Alternate scale on a change of information. No mandatory cut interval.

## 3. Survival mode / Nori
Nori repairs town signals. Preserve her twin buns, mint clips, teal parka, pack and amber collar. Use a spatial 3D set, rigid shoulder and hip arcs, compact poses, eyes and mouth readable at mobile size. Show the safety rule in an establishing wide. Follow with a violation, the witness reaction and a costly choice. Carry one landmark across cuts. Shift from cool daylight to local practical light while preserving skin tones. Frame over shoulders for discovery and close on the deciding expression. Use short lower-center yellow captions with dark strokes, timed to speech. Leave room for hands and faces. Avoid comic bubbles unless explicitly requested.

## 4. Reference boundaries
Study notes from timeline thumbnails, not a measurement of motion, audio or original production tools.
- https://www.youtube.com/watch?v=u5XXfXkdz1g — 00:01 foreground object, 00:04 watch close-up, 00:08 stadium wide, 04:06 travel insert, 08:36 comic dialogue.
- https://www.youtube.com/watch?v=c0KmOCOywLw — 00:08 overhead geography, 00:48 view through a window, 02:26 eye reaction, 04:35 dark reverse angle, 09:11 distressed close-up.
Use original plots, costumes, props, staging and lines. Never import video frames or soundtrack as assets.

## 5. Actor contract
These are starter FK rigs. Append the complete actor hierarchy including its mesh children, excluding the ground, camera and lights. Preserve world transforms. Check the named Listen and Signal actions and Mouth > Open. Make additional poses and blink controls as needed. Key Open from actual dialogue on a shot copy. This single shape gives approximate mouth opening only. Never load the old R6 face_state or unrelated V3 actions on these rigs. For final renders add and validate contact and limb controls as needed. Preserve the approved master.

## 6. Review
Read SHOT_REVIEW.md and private lessons first. Show a muted viewer the rule, choice and consequence. If any is unclear, fix staging. Check the hand anchor and support foot frame by frame, caption contrast, lighting, prop continuity, spoken timing and sound separately. Retest before recording lessons. Stop after the 20-second pilot until explicitly approved.

## V2 continuity checks

For comic rescues establish danger, victim and exit together. Show the rescuer looking at the victim, then contact before shared motion. Scrub the grip, feet and shard paths through release. Stagger passenger reactions. Hold a safe wide after impact.
For survival choices repeat a distinctive door color and number across house, circuit and family photo. Hold before and after the outage. Show the spare in hand and both sockets before the reach. Check on a phone with sound off that the cost of the choice is clear.
Record timestamped failures and verify corrections on the new cut. A container check cannot certify acting or contact.

## Normal speed, revised V3 direction

User feedback after V2: the action and story feel too slow. Time the shot plan
from actual spoken line durations and meaningful on-screen actions. Cut on
the next event as soon as the previous one reads. Avoid repeated static
reaction shots, delayed gestures and slow decorative zooms. Brief dramatic
holds are deliberate and justified by the story. Keep frame rate unchanged;
use shot-specific keyframe timing with eased body motion and hard camera cuts.
Check normal-speed playback before calling a pilot ready. For rescue actions,
maintain hand contact through the pull with a non-stretch IK or verified
constraint. Check actual foot contact separately. Check eyes, mouth and
reaction on the spoken words. Use measured Kokoro dialogue with clear
speaker roles and explicit cue ranges; label waveform-based sync as approximate.
Verify the actual native EEVEE render for framing, lighting and shadows.
Preview rasterization alone cannot certify the final lighting.

## V4 character performance and native render gate

Prefer alternating support and swing phases with world-space stance anchors.
Use an analytical two-bone solve when iterative IK stalls near extension;
verify evaluated tails against anchors and sole height and horizontal drift
through every support interval. Avoid crossing feet during pulls and inspect
both shoes during direction changes. Do not reuse the Pip shot-local control
schedule for an unrelated rig. Rigid R6 step pivots require their own support
validation. Verify the actor's hand and target during the full contact interval
with the actual pose. Lead expressions with a gaze shift, asymmetrical brow
movement and a short blink appropriate to the beat. Make facial acting visible
between lines as well as while speaking. Use the exact generated speech stem
and transcript for timed mouth shapes. Kokoro requires a verified acoustic
aligner (Rhubarb or PocketSphinx phoneme alignment); if unavailable, record
the explicit guide-only status and never certify Kokoro lip sync. Use distinct
warm and cool light sources and actual native EEVEE test motion, then render
full quality on the local machine once approved. Keep the CPU preview labeled.

## Clarity gate (V5)
Keep the approved cast and normal playback speed. Establish clear visual
hierarchy: the face or hand/prop contact is readable first, then the setting.
Do not crop a face accidentally during key reactions. Use a native 1080p
render for final picture approval, soft directional lighting and controlled
shadow contrast; keep comic outlines and facial details crisp. Render short
1080p geometry previews for iteration, clearly distinguish them from native
EEVEE, and never pass an upscale off as a source-resolution render.
Read SHOT_REVIEW.md before marking a pilot ready. Preserve the original
shot timing, rig and expressions when only clarity is requested. Verify
motion and dialogue at normal playback; record remaining guide-voice and
physical-contact blockers. No full episode until the director approves.

## V6 reference-informed refinements
Follow REFERENCE_CINEMATIC.md and SHOT_REVIEW.md. Use meaningful short cuts
and deliberate holds, with an action or state change visible on each shot.
Use the native original profile, material separation and controlled warm/cool
lighting. Preserve approved character identity and facial clarity. Do not
copy third-party designs, scenes or audio. Generate actual Kokoro stems first,
validate frame ranges and speech slots with shot_timing.py, then review
normal-speed motion and original synchronized audio. Follow the pilot gate.
