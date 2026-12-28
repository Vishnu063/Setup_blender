# Reusable 2D puppet character masters

Select these approved original character designs when using the cinematic 2D puppet production profile. These are editable Blender projects, not rendered videos.

| Character | Blender master |
| --- | --- |
| YellowHood | [YellowHood_V3_1_Puppet.blend](YellowHood_V3_1_Puppet.blend) |
| AuraKid | [AuraKid_V3_1_Puppet.blend](AuraKid_V3_1_Puppet.blend) |

## Use in Antigravity / Blender

1. Open the relevant .blend directly to inspect it, or use File > Append > Object and select both `<Character>_V3_Rig` and `<Character>_V3_Front_Mesh` together. Append rather than link for editable shot-local assets. Alternatively import the character with bpy.data.libraries.load(link=False) and link both objects to the shot collection.
2. Preserve the rig, artwork, alpha material, mesh topology and shape keys. Keep the character in the front-facing 2D plane, preserving its scale and proportions. Use 2D camera pans, push-ins and separate native Blender environment objects.
3. Choose an existing body action in the Action Editor, or animate the pose bones directly. Assign action slots appropriately for the armature and the separate shape-key animation. Master actions are intentionally not active on load.
4. Verify feet, skinning, facial shape keys, contact poses, clipping, timing and silhouette in the rendered shot. Reframe the master camera to include the entire silhouette; the included camera is an inspection aid, not a finished shot camera.
5. Save working scenes elsewhere; do not overwrite these master files. Use a single render worker and 720p previews on M1 8 GB, then 1080p/30 FPS after approval.

## What's included and what was verified

Each file retains the original 44-bone armature, 22 shape-key blocks, 18 actions (17 body and one facial), two active leg IK constraints and original optional arm IK constraints. The original illustrated appearance is retained using packed RGBA artwork on the editable deforming mesh. Skin weights were repaired using the pilot mesh and checked for zero unweighted vertices. Both saved files reopened and rendered standalone in Blender; no linked libraries, scripts or audio embedded. The original input masters and pilot remain unchanged. A legacy missing source-path packing warning was observed during export; the final files were reopened with their artwork packed and rendered successfully.

These are textured 2D puppets animated inside Blender, not untextured hand-drawn vector rigs, full 3D characters, or static flattened video frames. Only front artwork is included; creating independent side/rear views is future work. Preserved actions require per-shot retesting after the skin-weight correction; accurate phoneme lip sync and full animation/contact quality are not guaranteed by the asset alone.

These files belong only to the 2D puppet production path; they do not replace other visual profiles. No episode footage, narration, credentials, or unrelated private files are stored here.

See [manifest.json](manifest.json) for file sizes and SHA-256 verification.
