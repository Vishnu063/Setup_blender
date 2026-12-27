# Fallen God review and repeatable checks

The director reported multiple mistakes. These notes cover selected Drive playback frames. Times are approximate. Audio, source resolution, continuous motion and lip sync were not assessed. Check the local export before assigning a cause. Keep private footage, Drive links and reports out of Git.

| Time | Visible evidence | Correction and acceptance test |
|---|---|---|
| 00:04 | The upright blade overlaps the guard's forearm. A rectangular block hides Kai's lower pose. | Stage the guard in three-quarter profile. Attach the grip to a hand socket. Show Kai's support and restraints before pushing in. The blade and wrist must read separately at phone size. |
| 00:12 | The violet close-up cuts through the mouth and leaves the contact point ambiguous. | Hold a side view through approach, barrier contact and fracture. Cut to the eyes after the break. Check the frame before, at and after contact with glow disabled. |
| 00:33 | Bare counters flank a largely empty fountain square. | Dress the nearest stall with fruit, place the cart on Kai's path and animate the catch. Add staggered shoppers using linked assets. Keep a clear path between Kai and Mira. |
| 05:49 | Pale gold figures blend into the warm architecture. | Separate values with a cooler background or rim. Check the flashback in grayscale. Keep halo fragments distinct from the figures. |
| 08:07–08:14 | A two-arm casting close-up cuts to a stride with a thin ground ring. A large flat pink shape behind the actors competes with the duel. | Inspect materials and effect layers before diagnosing the pink region. Carry the charge through the cut, separate the fighters from debris, show the opponent's response and maintain the direction of force. |
| 09:53 | Kai faces camera in the square during the closing line. | Check the remaining seconds against the planned overlook, palm spark and reaction. Reserve enough screen time to see the final clue. |

## Before accepting a shot

1. Map script events to frame ranges, actor, target, emotion, prop, camera and expected visible result. Watch muted. Can a viewer identify who acts, what changes and who reacts? Fix blocking before adding effects.
2. Review at normal speed and scrub contacts. On a static floor measure evaluated support vertices in world units against the actual surface. Flag gaps or penetration over 5 mm and planted anchor drift over 1 cm per stance. Track a heel or toe during a roll. Exclude intentional airborne phases. Earlier studio tests measured 36–61 mm walk gaps and 58–82 mm idle gaps on V1, separate from the video observations.
3. Compare both sides of every cut for eyeline, grip, costume, effect state and screen direction. Inspect the full frame at phone size. Keep captions clear of the action and group words by meaning. Listen to actual Kokoro dialogue against the mouth and subtitle cues. Mark unavailable checks as pending.
4. Run `python3 aura_pipeline.py check-video fantasy final private/pilot.mp4 20` using the actual path, profile and phase. Use preview for 720p. The decoded scan flags black, freeze and silence intervals. Inspect intentional holds and pauses in context. A clean scan cannot establish story quality or speech sync.
5. Save a private row per finding with shot ID, time, expected action, observed result, suspected cause, change, before/after evidence and status. Re-render affected shots and both adjacent cuts. Keep unresolved flags open. Only after verifying a fix, use `python3 aura_pipeline.py lesson fantasy "defect" "fix" "evidence" "result"` with actual values and profile. Read relevant entries again before the next production. Never assume a recorded lesson fixes the rig automatically.

## Pacing feedback (Pip and Nori V2)

The director found the pace too slow. Rehearse the same story in less time
with individual cut and action timing. Retain conversational narration
tempo, avoid overlong silent holds, and preserve contact and reaction beats.
The tested V3 target is 16 seconds at 30 fps; this is not a mandate to
speed up every story. Check speech slot length, cut adjacency, and actual
world-space grip through action. The short CPU-rendered previews and
native EEVEE key frames are separate evidence.

## V4 motion and dialogue checks
Pip's baked analytical IK was tested through the 480-frame rehearsal: the
maximum evaluated ankle-tail mismatch was below 0.001 mm, support target
drift was zero to measurement precision, flat sole height error was below
0.001 mm and the rescue hand-to-shoulder target gap was about 10 mm. An
intermediate step created a shoe overlap during the backwards pull; its
right-foot landing was rescheduled and the centre separation was measured
again. Centre separation alone is not a mesh collision test. The Nori
lamp-reach target gap was about 60 mm; the rigid step turn still lacks
world-locked support verification. Guide Flite phoneme cues were extracted
from the same synthesized lines with waveform correlation above 0.98. Do
not promote those results into a claim of real Kokoro alignment.

## V5 clarity before episode approval
The director requested clearer video, not a new cast or slower pacing.
Reframe so the face, hands and story prop remain in view together when
their interaction matters; avoid unintentional head crops and reserve
caption space. Use deliberately cropped inserts only when they communicate
one specific story event. Reduce background competition without recolouring
the approved characters. Preserve story-critical signage, switches, lamps
and props. Avoid face blur, clipped highlights and heavy bloom. Render
at actual 1920x1080 (not upscale) with antialiased edges and readable
captions. Verify with normal-speed playback and separate native EEVEE
keyframes or contiguous clips; identify which rendering path actually
produced each result. Do not certify native EEVEE using software exports.
For these pilots, all 480 evaluated pose, mouth and attached-object frames
matched the V4 copies; Pip's bell inserts increased minimum visible
bounding-corner fractions from 57.5/60 percent to all corners inside
with at least 13 percent screen margin. This is a framing measure, not a
rig collision or final picture-quality guarantee.

## V6 uploaded reference
Sampled 3D frames support stronger material separation, warm/cool contrast,
and information-led editorial cuts. See REFERENCE_CINEMATIC.md for exact
sample windows and limits. No audio track was present; production audio
targets are proposed, not measured from the reference. For each newly planned
shot, validate contiguous frames and actual speech slots with shot_timing.py.
Do not accept the plan until normal-speed playback shows a readable action
and consequence. Review surface look on the native EEVEE output with
protected faces and original materials intact. Mark all untested motion,
Kokoro alignment, and native final render checks pending.
