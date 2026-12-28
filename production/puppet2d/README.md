# Pure 2D illustrated puppet prototype
Use this profile only for an explicit pure-2D request. Separate 3D profiles remain intact.

## Available reusable code
- puppet.py: transparent sprite drawing, planar pose geometry, analytic two-bone reach and alternating stance/swing trajectories.
- build_action_data.py: sample reusable Idle, Walk, Reach and Reaction actions for the original Nori-style cutout layout.
- build_blender.py: actual editable Blender 4.3+ character armature, rigid planar sprite meshes, packed textures, actions and stepped visual states.

The private artwork and episode-specific timing/audio are not included. Copy these source files into a new private project; put original art in assets/sprites with names head_neutral, head_shock, head_determined, torso, upper_arm, forearm, hand_open, hand_grip, thigh, shin, shoe, backpack (PNG). Art must have compatible pivots and proportions; adjust DIMS for the supplied character. Use Python Pillow; no paid service. Run python3 build_action_data.py, then blender -b -Y --python-exit-code 1 -P build_blender.py. The builder saves the editable master and rig report under deliverables. Blender must be installed and its render backend verified. The builder does not render by default; append `-- --render-preview --cpu-preview` for an explicit Cycles CPU still, or omit the CPU flag to try EEVEE. The action data drives baked FK poses, not live IK constraint handles. The user-provided private pilot source can reuse the same drawing function and render at 1080p 30 FPS via Pillow/FFmpeg.

This is a first tested character pipeline, not a universal episode generator. One view, three face variants, manually authored scene timing, no phoneme-level lip sync, and no automatic layered-background extraction. Extend only as required by the director's actual story. Avoid excessive benchmark development, and stop for the 30-second pilot review.
