"""Run inside interactive Blender only. Append a trusted scene without opening a file."""
from pathlib import Path
import bpy

def show(path,scene_name=None):
    window=bpy.context.window
    if not window or bpy.app.background:
        raise RuntimeError('Use a live Blender window')
    area=next((a for a in window.screen.areas if a.type=='VIEW_3D'),None)
    if not area:
        raise RuntimeError('Open a Layout workspace with a 3D viewport')
    source=Path(path).expanduser().resolve(strict=True)
    with bpy.data.libraries.load(str(source),link=False) as (available,target):
        choice=scene_name or next(iter(available.scenes))
        if choice not in available.scenes:
            raise ValueError(list(available.scenes))
        target.scenes=[choice]
    shot=target.scenes[0]
    if not shot.camera:
        raise ValueError('Appended scene has no camera')
    window.scene=shot
    shot.frame_set(shot.frame_start)
    space=area.spaces.active
    space.shading.type='MATERIAL'
    space.region_3d.view_perspective='CAMERA'
    region=next(r for r in area.regions if r.type=='WINDOW')
    with bpy.context.temp_override(window=window,area=area,region=region):
        if not window.screen.is_animation_playing:
            bpy.ops.screen.animation_play()
    return shot.name,window.screen.is_animation_playing
