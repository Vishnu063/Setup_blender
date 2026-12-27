"""Render a contiguous native EEVEE shot at its real scene frame rate.
Usage: blender -b scene.blend -Y -P pilots/native_render.py -- directory first last percent samples
"""
import bpy as b,sys
from pathlib import Path
out=Path(sys.argv[-5]).resolve()
first,last,percent,samples=map(int,sys.argv[-4:])
s=b.context.scene
if not s.render.engine.startswith('BLENDER_EEVEE'):raise ValueError('Native EEVEE scene required')
if not s.frame_start<=first<=last<=s.frame_end:raise ValueError('Range outside source timeline')
if not 1<=percent<=100 or samples<1:raise ValueError('Invalid render settings')
out.mkdir(parents=True,exist_ok=True)
if list(out.glob('frame-*.png')):raise FileExistsError('Choose a fresh render directory')
s.frame_start=first;s.frame_end=last;s.render.resolution_percentage=percent
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
if hasattr(getattr(s,'eevee',None),'taa_render_samples'):s.eevee.taa_render_samples=samples
s.render.use_sequencer=False;s.render.filepath=str(out/'frame-')
b.ops.render.render(animation=True)
assert len(list(out.glob('frame-*.png')))==last-first+1
