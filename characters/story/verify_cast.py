"""Run in background Blender with -- /path/to/cast."""
from pathlib import Path
import bpy
import sys
if not bpy.app.background:
    raise RuntimeError('Use background mode')
for name,count in [('Pip',11),('Nori',7)]:
    path=Path(sys.argv[-1]).resolve()/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
    rig=bpy.data.objects[name]
    assert len(rig.pose.bones)==count
    assert bpy.data.objects['Mouth'].data.shape_keys.key_blocks['Open']
    for action,part in [('Listen','Head'),('Signal','Hand')]:
        rig.animation_data.action=bpy.data.actions[name+' | '+action]
        poses=[]
        for frame in [1,31,61]:
            bpy.context.scene.frame_set(frame)
            poses.append((rig.pose.bones['Head'].matrix.copy() if part=='Head' else bpy.data.objects['Hand'].matrix_world.copy()))
        deltas = [max(abs(a-b) for x,y in zip(poses[0],p) for a,b in zip(x,y)) for p in poses]
        assert deltas[1] > 0.1 and deltas[2] < 1e-6
        print(name,action,poses[1].translation)
