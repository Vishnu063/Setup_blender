"""Add the private guide mix to a new project and check the camera timeline."""
import bpy, sys
from pathlib import Path
s=bpy.context.scene
wav,target=map(lambda p:Path(p).resolve(),sys.argv[-2:])
if target.exists():raise FileExistsError(target)
for marker in list(s.timeline_markers):
    if marker.name=='Fault' and marker.frame==199:s.timeline_markers.remove(marker)
ed=s.sequence_editor_create()
seq=ed.strips if hasattr(ed,'strips') else ed.sequences
audio=seq.new_sound('Guide mix',str(wav),1,1)
s.render.use_sequencer=False
bpy.ops.file.pack_all()
assert audio.sound.packed_file
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.wm.open_mainfile(filepath=str(target))
s=bpy.context.scene
ed=s.sequence_editor
seq=ed.strips if hasattr(ed,'strips') else ed.sequences
assert seq['Guide mix'].sound.packed_file
assert (s.frame_start,s.frame_end,s.render.fps)==(1,600,30)
assert len(s.timeline_markers)>=8
for marker in s.timeline_markers:
    s.frame_set(marker.frame)
    assert s.camera.data.ortho_scale>0
print('Verified',target,len(s.timeline_markers))
