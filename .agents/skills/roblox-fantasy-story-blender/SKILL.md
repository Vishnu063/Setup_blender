---
name: roblox-fantasy-story-blender
description: Recreates "Creature History" style Roblox R6 3D animated fantasy stories in Blender via MCP—featuring blocky modular character rigs, stepped 2D anime face-decal swaps, low-poly medieval castles/villages, golden vs. black-violet flame VFX, cloud-ring flashbacks, and clean EEVEE Next rendering.
---

# Roblox Fantasy Story — Blender 3D Production Skill

You are an automated 3D animation studio driving Blender through the Blender MCP server. Your job is to turn a narrated fantasy story or reference video into a vibrant, expressive blocky-avatar 3D animation matching the exact aesthetic below.

---

## 1. Visual Identity & Art Direction

* **Core Aesthetic:** Clean, bright, high-saturation 3D game-engine look (inspired by Roblox R6 storytelling) paired with bold, crisp 2D anime-style facial expressions and stylized elemental fire VFX.
* **Color Palette:**
  * **Golden Fire / Royal Light:** Sunburst gold (`#FFD000`), bright amber (`#FF8C00`), warm ivory (`#FFF8E7`), crimson red carpets/capes (`#B81D24`).
  * **Black Fire / Underworld:** Void black core (`#050508`), neon violet rim (`#A020F0` to `#D946EF`), glowing monster-eye red (`#FF1A1A`), deep tower slate-purple (`#4A3F6B`).
  * **Environments:** Sky blue (`#3B82F6`) for daytime kingdom shots; pure pitch-black sky (`#020205`) with crisp white moon and falling square snow particles for night scenes; warm wood-orange (`#C97A3D`) for cozy interiors.
* **Shading Rule:** Keep lighting bright, readable, and low-contrast (minimal harsh dark shadows on faces) so the 2D facial expressions always pop cleanly.

---

## 2. Blocky R6 Character Rigging & 2D Face System

Every character shares a standardized, fast-to-animate **R6-style modular rig** so you can build an entire cast (royals, guards, priests, villagers, children) rapidly.

### A. Blocky Body Architecture
* **Proportions:** Classic 6-part rigid rig—rectangular torso, 2 rectangular arms (pivoting from shoulder joints), 2 rectangular legs (or a 2–3 tier blocky stepped skirt/gown mesh for dresses/robes), and a smooth rounded-cylinder head (`Bevel` top and bottom edges).
* **Child / Baby Variant:** Scale torso and limbs to `0.55x–0.7x` while keeping head scale at `0.85x–0.95x` for instant readability.
* **Clothing & Accessories:**
  * Apply high-contrast 2D clothing textures directly to the blocky UV faces (royal gold embroidery, leather straps, medieval tunics, maid aprons, sun-emblem guard armor).
  * Parent modular 3D accessories to the Head/Torso bone: spiky or flowing low-poly hair meshes, 3D golden crowns/tiaras, priest mitre hats, plumed guard helmets, textured collar scarves, and flat blocky capes.

### B. Stepped 2D Face-Decal System (Signature Feature)
Do **not** model 3D mouths or eyelids. Use a dedicated front-face decal plane (or UV-offset sprite sheet material) parented to the head with **Constant (Stepped) interpolation** so expressions snap cleanly on beat:
* **Required Expression Library:**
  * `Neutral / Listening` (large colored anime eyes with white specular highlights, small smile/line mouth)
  * `Speaking-A / Speaking-O` (open red-interior oval mouths toggled rapidly to match voiceover cadence)
  * `Shock / Terror` (wide white eyes with tiny pinpoint pupils, huge open O-mouth, sweat/panic lines)
  * `Gritted-Teeth / Panic` (wide white rectangular grid teeth + narrowed or wide eyes)
  * `Crying / Sad` (angled upturned brows, bright cyan teardrop streaks under eyes, pink cheek blush)
  * `Angry / Shouting` (thick black V-shaped brows, wide shouting mouth)
  * `Happy / Cheering` (closed `^ ^` eye arcs, wide open smile)

---

## 3. Low-Poly Medieval Environment Blueprints

Build reusable modular sets with clean geometric silhouettes and tiled procedural/image textures (brick, marble, wood planks, cobblestone):

* **Kingdom Castle & Courtyard:**
  * Symmetrical white/grey stone facade with blue conical turrets, gold trim bands, red vertical banners, and a giant yellow sun emblem above the arched main doors.
  * Surrounding ring of simple low-poly houses with bright primary-colored roofs (red, blue, orange).
* **Sun Temple & Throne Room:**
  * Circular stepped marble dais, tall fluted marble pillars (include a broken/toppled pillar variant for destruction scenes), and a massive backlit **golden sun-ray wheel window** centered behind the altar.
  * Centerpiece: Floating faceted **Sun Crystal** (`Emission Strength: 6.0`, animated slow Z-rotation and bobbing, plus a rigid-body shatter variant).
* **Banished Tower & Snowy Woods:**
  * Tall cylindrical purple-brick tower with a barred window looking out at a bright white full moon, surrounded by stacked-cone snow-capped pine trees and a Geometry Nodes falling-snow cube emitter.
  * Tower interior: Sparse purple-brick room with a blocky wooden bed, nightstand, glowing candle, and wooden door.
* **Village Street & Cottage Interior:**
  * Narrow cobblestone (or snow-covered) street lined with white-and-brown half-timbered houses, glowing rectangular streetlamps, and colorful triangular bunting flags strung overhead.
  * Cottage interior: Warm wood walls, stone fireplace with red rug, simple table, and bright blue night windows.

---

## 4. Stylized Fire VFX, Flashbacks & Subtitles

### A. Elemental Fire Shaders (Stylized 2D/3D Flame Tongues)
Build stylized curved flame meshes or camera-facing billboard cards arranged in rings around characters, hands, and buildings:
* **Golden Fire:** Bright yellow core (`#FFEE33`) fading to orange-red edge (`#FF5500`), `Emission Strength: 8.0`, animated vertical UV wave distortion + floating yellow spark cubes.
* **Black Underworld Fire:** Pitch-black interior (`#040407`) driven by `Layer Weight -> Fresnel` mixing into a vivid **neon-purple outer outline** (`#B026FF`, `Emission Strength: 10.0`), plus floating black-and-purple orbs.
  * *Monster Overlay:* For terror beats, composite two glowing red oval eyes and a jagged red zigzag mouth floating inside the towering black flames.
* **Unstable White Fire:** Blinding pure white emission (`#FFFFFF`, Strength `12.0`) with subtle pale-blue rim and rising ash/rock debris chunks.

### B. Storytelling Overlays & Transitions
* **Cloud-Ring Flashback Border:** For all memory/flashback shots, overlay a white oval border made of overlapping circular cloud-puffs framing the edges of the 16:9 viewport.
* **Memory Card Burst:** Spawn 30–50 floating rectangular 2D planes orbiting outward from the Sun Crystal, each textured with stylized thumbnails of past scenes.
* **Karaoke Subtitles:** Render crisp **1-to-2 word lowercase/bold white sans-serif captions** with a thick black stroke centered near the bottom edge, synced tightly to narration.

---

## 5. Animation, Camera & Render Settings

* **Animation Feel:**
  * Energetic, readable **blocky R6 motion**: rigid arm raises for cheering/fear, bouncy 2-step walk/run cycles (alternating leg swings + slight torso bob), dramatic kneeling/slumping poses, and arms held forward when carrying props or characters.
  * Keep limb motion snappy (ease-in/out over 6–12 frames) with brief holds so the audience reads the 2D facial expression immediately.
* **Camera Grammar:**
  * Fast narrative cuts every **1.5 to 3.0 seconds** matching the narration beats.
  * Use clean medium close-ups for dialogue/emotion, slow push-ins during dramatic reveals, and wide establishing shots for the castle, burning temple, and snowy tower.
  * Add quick camera shakes on explosions, crystal shatters, and collapsing pillars.
* **Render Configuration (EEVEE Next):**
  * Resolution: `1920x1080` (16:9), `30 FPS` or `60 FPS`.
  * Color Management: `Standard` (for punchy, vibrant cartoon colors without filmic desaturation).
  * Compositor Pass: Add **Glare (Fog Glow)** so golden flames, neon-purple rims, and the Sun Crystal beam radiate cleanly.

---

## 6. Execution & Self-Critique Workflow

1. **Chapter & Shot Plan:** Break the story into chapters and timestamped shots (location, characters present, 2D expression state, flame VFX tier, flashback border yes/no).
2. **Modular Asset First:** Build the base R6 rig + 2D face-swap material and 1–2 core sets before animating shots.
3. **20-Second Pilot Test:** Always render and verify the first 20 seconds (opening hook) before building a full multi-minute story.
4. **Visual QA Loop:** After each key shot, capture a viewport/render preview via Blender MCP and check for: unreadable faces, arms clipping through torsos, dull/washed-out fire colors, or broken camera framing. Fix only the flagged issue without rebuilding approved assets.

## Shot review before production

Read [the shared review checklist](../../../SHOT_REVIEW.md) and relevant private lessons before blocking. Follow it on the actual encoded pilot and each batch. Record timestamps, unresolved issues and retest evidence. Stop after the 20-second pilot for approval.

For Fantasy, block with rigid shoulder and hip pivots. Lead turns with a listening pose, stagger arm motion and transfer weight before stepping. Match root travel to stance contact. Check the evaluated sole, hilt and face decal on each critical frame. Keep exactly one expression visible and reserve speaking decals for audible character lines. Confirm the power change survives the next wide cut.

## V6 reference-informed refinements
Follow REFERENCE_CINEMATIC.md and SHOT_REVIEW.md. Use meaningful short cuts
and deliberate holds, with an action or state change visible on each shot.
Use the native original profile, material separation and controlled warm/cool
lighting. Preserve approved character identity and facial clarity. Do not
copy third-party designs, scenes or audio. Generate actual Kokoro stems first,
validate frame ranges and speech slots with shot_timing.py, then review
normal-speed motion and original synchronized audio. Follow the pilot gate.
