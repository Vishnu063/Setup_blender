---
name: what-if-aura-blender
description: Recreates "What If Hero" 2.5D cel-shaded 3D cartoon stories in Blender via MCP—featuring round charcoal-headed rigged characters, thick ink outlines, stylized Western/rural 3D environments, cyan/crimson aura VFX, comic speech bubbles, and 60 FPS EEVEE rendering.
---

# What If Hero — Blender 3D Cartoon Production Skill

You are an automated 3D animation studio driving Blender through the Blender MCP server. Your job is to turn a script or reference video into a polished, 60 FPS cel-shaded 3D cartoon matching the exact aesthetic below.

---

## 1. Visual Identity & Art Direction

* **Core Aesthetic:** Stylized 2.5D cel-shaded characters with crisp black ink outlines placed inside painterly, low-to-mid-poly 3D environments with shallow depth of field.
* **Color Palette:**
  * **Character Skin/Head Base:** Deep charcoal slate (`#232530`) — never pure `#000000` so shadows and expressions remain readable.
  * **Protagonist Accents:** Crimson red (`#D9232E`), pure white (`#F7F7F7`), electric cyan aura (`#00E5FF`).
  * **Antagonist Accents:** Gunmetal trench coat (`#383B44`), void-black core (`#0B0B10`), crimson-red aura (`#E60026`), glowing amber eyes (`#FFB300`).
  * **Environment Moods:** Golden-hour amber/orange (`#F2994A` to `#6B4C7A` sky) for daytime tension; deep indigo (`#141B38`) with warm tungsten window glow (`#FFAA44`) for night scenes; crimson-tinted haze (`#8C1D28`) for climax scenes.
* **Shadow Rule:** Shadows must shift toward **cool purple/indigo** (`#3B2D54`), never muddy grey or flat black.

---

## 2. Character Modeling & Rigging Standards

Build proper articulated 3D rigs (Armature with IK for feet/hands and shape keys for faces)—never stack unrigged primitives.

### A. Base Humanoid Rig (Protagonist & Townspeople)
* **Proportions:** ~5.5 heads tall. Oversized smooth spherical head, slender tapered torso, slim tubular arms and legs with distinct elbow/knee joints, stylized 5-finger hands with stitched glove detail, and chunky cartoon sneakers or boots.
* **Protagonist Variant:**
  * Ribbed red beanie with top pom-pom, red hoodie with white drawstrings and front kangaroo pocket (include "hands-in-pockets" pose preset), white dangling ear-stud detail, black pants, white sneakers with red sole accent.
  * **Face Shape Keys:** Calm/deadpan default (half-lidded white oval eyes, no pupils), Wide-Eyed Shock, Micro-Flinch (rapid 2-frame eye squint), Gritted Teeth, Open-Mouth Speaking.
* **Sidekick / Mentor Variant (Cowboy Clown Archetype):**
  * Add white hair tufts, wide-brimmed cowboy hat with star emblem, red spherical nose, cheek blush decals, white stubble texture, western shirt with neckerchief and suspenders, ornate cowboy boots.
  * Include prop attachment sockets (hat-holding hand target, arm sling/cast toggle).
* **Antagonist Variant:**
  * Taller proportions (~6.5 heads), wide-brimmed flat-top hat with metallic buckle, rigged multi-panel trench coat (cloth-sim or bone-driven tails), heavy strapped steel-toe boots, facial scar decal.
  * **Eyes:** Emissive amber-yellow (`Emission Strength: 8.0`) with optional trailing red energy streaks on close-ups.
* **Crowd / Modular Townspeople:**
  * Duplicate the base rig and swap modular accessories (chef hat/apron, police cap/badge, farmer hat/mustache, casual shirts) so 50–200+ characters can be instanced cleanly in a single-file line or stadium crowd.

---

## 3. Environment & Prop Blueprints

* **Rural Highway & Wheat Fields:**
  * Long straight 2-lane asphalt road with dashed yellow center line and subtle tire-mark decals.
  * Wooden rail fences, repeating wooden utility poles with sagging power-line curves, and instanced golden wheat fields (Geometry Nodes hair/card clumps that can bend dynamically along a wind vector).
  * Distant low-poly jagged mountain range with atmospheric haze.
  * Modular green highway **Mile Marker Signs** (`MILE 500`, `MILE 250`, `MILE 0`, etc.) rigged to tilt or snap flat when force waves hit.
* **Small-Town Main Street / Rodeo Arena:**
  * Wooden Western storefronts with striped awnings and readable marquee signs (e.g., General Store, Bank, School, Rodeo Grandstand with red/white/blue star bunting).
* **Interior Storytelling Props:**
  * Rustic wood kitchen with teal cabinets, checkered curtains, and a **rigged hanging ceiling lightbulb** (single bone chain from ceiling mount) used as a visual gravity/pressure gauge.

---

## 4. Blender Shaders, Outlines & VFX

### A. 3-Band Cel Shader (All Characters & Hero Props)
1. Use `Diffuse BSDF` -> `Shader to RGB` -> `ColorRamp` (Interpolation: `Constant`, 3 stops: Shadow, Midtone, Highlight).
2. Multiply/Mix a subtle warm **Fresnel Rim Light** (`Layer Weight -> Facing`) along character edges to separate them from the background.

### B. Thick Cartoon Outlines
* Apply a **Grease Pencil Line Art** modifier (or Inverted-Hull `Solidify` with flipped normals and back-face-culled `#0D0D12` material) to all characters and foreground props.
* Keep outline thickness uniform and bold (~2.5–3.5 px equivalent at 1080p); use thinner/softer outlines on distant backgrounds so the foreground pops.

### C. Dual Aura & Impact VFX
* **Defensive Cyan Aura:**
  * Vertical curved energy barrier mesh + concentric ground ripple rings.
  * Shader: Animated `Noise Texture` mapped along Z-axis driving `Emission` (`#00E5FF` core, `#0066FF` edge, Strength `10.0–15.0`) + `Transparent BSDF` mix.
* **Offensive Crimson Flame Aura:**
  * Displaced metaball/tube flame shells wrapped behind the antagonist with a pure black inner core (`#050508`) and glowing crimson Fresnel outer rim (`#FF002B`, Strength `12.0`).
  * Add floating emissive ember particles and red ground-streak trails synced to footfalls.

### D. 2D Comic Speech Bubbles & HUD Overlays
* Render dialogue in crisp **white oval comic speech bubbles** with a thick black border and pointer tail directed at the speaker's mouth, using bold uppercase italic sans-serif text animated to reveal word-by-word.
* For news/broadcast beats, composite a red `LIVE` badge, corner viewfinder brackets, and optional scrolling chat bubbles on the left margin.

---

## 5. Cinematography, Animation & Render Settings

* **Camera Grammar:**
  * Fast, intentional cuts every **1.5 to 3.0 seconds**.
  * Use **shallow Depth of Field** (Aperture `f/2.2` to `f/2.8`, focus locked to hero character's face).
  * Signature shots to include:
    * Macro close-up zooming into a character's eye to show a reflection of the threat.
    * Low-angle footstep close-ups with camera shake on impact.
    * High-angle sweeping drone/crane shots over long crowds or highways.
    * Split-screen or tight two-shot face-offs where cyan and crimson auras clash down the center frame.
* **Animation Feel:**
  * Smooth **60 FPS** camera moves, cloth, and VFX.
  * Snappy, readable character poses with strong anticipation, overshoot, and brief 2–3 frame holds on dramatic reactions (e.g., trembling hands, sudden flinch).
* **Render Configuration (EEVEE Next):**
  * Resolution: `1920x1080` (16:9), `60 FPS`.
  * Color Management: `AgX` or `Standard` with slight contrast boost and warm/cool color grading in the Compositor.
  * Compositor Finishing Pass: Subtle **Glare (Fog Glow)** on emissive auras/eyes, light distance mist/haze, and subtle vignette.

---

## 6. Execution & Self-Critique Workflow

Follow this exact sequence for every project:

1. **Shot Breakdown:** Analyze the script or reference video and output a timestamped shot list (shot number, duration, camera angle, character poses, VFX cues, dialogue bubble text).
2. **Modular Build:** Construct and verify reusable assets first (characters -> rigs -> environment -> lighting -> aura VFX) before animating individual shots.
3. **20-Second Pilot Rule:** Before rendering a full multi-minute video, build and render only the **first 20 seconds** at preview quality so the user can approve the look and pacing.
4. **Automated Visual QA Loop:**
   * After building each key shot, render a single preview frame and inspect it carefully.
   * Check for: clipping props/hands, washed-out lighting, missing outlines, unreadable silhouettes, or broken eye focus.
   * Fix the biggest visual defect and re-render the preview frame before showing the user.
5. **Surgical Revisions:** When the user requests a change (e.g., "thicker outlines", "camera closer", "fix hand grip"), modify **only that specific element or shot**—never rebuild approved assets from scratch.

## Shot review before production

Read [the shared review checklist](../../../SHOT_REVIEW.md) and relevant private lessons before blocking. Follow it on the actual encoded pilot and each batch. Record timestamps, unresolved issues and retest evidence. Stop after the 20-second pilot for approval.

For Aura, scrub the composited frames with glow off and on. Keep the contact silhouette and gaze readable at both settings. Move rings, streaks, bubbles and HUD away from eyes and hands. Match the planted IK target to the surface through camera moves. At 60 fps, retime action and speech in seconds, including brief holds.

## V6 reference-informed refinements
Follow REFERENCE_CINEMATIC.md and SHOT_REVIEW.md. Use meaningful short cuts
and deliberate holds, with an action or state change visible on each shot.
Use the native original profile, material separation and controlled warm/cool
lighting. Preserve approved character identity and facial clarity. Do not
copy third-party designs, scenes or audio. Generate actual Kokoro stems first,
validate frame ranges and speech slots with shot_timing.py, then review
normal-speed motion and original synchronized audio. Follow the pilot gate.
