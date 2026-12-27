"""Reference-informed V6 native look pass for original V5 pilot copies."""
import bpy as b, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from v6_surface import apply_surfaces

if not b.app.background: raise RuntimeError('Background only')
s=b.context.scene
hero = 'Pip' if 'Pip' in s.objects else 'Nori'
out=Path(sys.argv[-1]).resolve()
out.mkdir(parents=True,exist_ok=True)
dest=out/(hero+'-V6.blend')
if dest.exists(): raise FileExistsError(dest)
assert s.camera and (s.frame_start,s.frame_end,s.render.fps)==(1,480,30)
assert s.render.engine.startswith('BLENDER_EEVEE')
sets = {
 'Pip': {'Tile':'stone','Concourse':'plaster','Girder':'metal','Kiosk':'plaster','Counter':'wood','Parcel':'wood','Brass bezel':'metal','Bell':'metal'},
 'Nori': {'Floor':'stone','Terrace':'stone','Room':'plaster','House':'plaster','Roof':'stone','Chimney':'stone','Step':'stone','Shelf':'wood','Bench':'wood','Desk front':'wood','Return desk':'wood','Wall panel':'metal','Map frame':'metal','Lamp base':'metal','Stem':'metal','Trim':'metal'}
}
def classify(o):
    token=o.name.split('.')[0]
    if o.parent is None and token in sets[hero]:
        return sets[hero][token],False
    if hero=='Nori' and o.parent==s.objects[hero] and token in {'Jacket','Parka','Pants','Cuff','Collar','Pack','Pocket','Hem','Harness'}:
        return 'cloth',True
    return None
# Preserve Pip's graphic material bands; texture his set more gently.
report=apply_surfaces(list(s.objects),classify,.55 if hero=='Pip' else 1.0)
if not report['modified']:raise RuntimeError('No surfaces updated')
# The images have distinct practical & opposing ambient light, not a
# uniform scene-wide saturation boost. Existing face light remains soft.
def light(name,energy,color):
    ob=s.objects.get(name)
    if ob is None or ob.type != 'LIGHT':raise ValueError(name)
    # preserve any animated light's energy and keyframes
    if ob.data.animation_data and ob.data.animation_data.action:
        return
    ob.data.energy=energy;ob.data.color=color
if hero=='Nori':
    light('Area',135,(.78,.85,1))
    light('Area.001',190,(.70,.80,1))
    light('V4 window fill',420,(.50,.69,1))
    light('V4 warm practical key',860,(1,.72,.43))
    light('Hill moon fill',1100,(.52,.66,1))
    s.view_settings.exposure=.20
else:
    light('Area',170,(.82,.91,1))
    light('Area.001',250,(.68,.82,1))
    light('V4 warm station key',970,(1,.79,.56))
    light('V4 cool rim',1100,(.52,.74,1))
    light('V4 face fill',370,(.81,.91,1))
    s.view_settings.exposure=.12
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.use_persistent_data=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_sequencer=False
if hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=32
# Keep same timing, cameras, stage actions and protected faces. No global DOF.
marks=sorted(m.frame for m in s.timeline_markers if 1<=m.frame<=480)
report.update({'character':hero,'version':'V6','fps':30,'frames':480,
  'cut_durations_seconds':[(z-a)/30 for a,z in zip(marks,marks[1:]+[481])],
  'source_audio':'unchanged; check source metadata, not certified Kokoro',
  'renderer':s.render.engine,'source':'V5'})
s['v6_reference_look_report']=json.dumps(report)
s.render.filepath='//frames/'+hero+'-V6-'
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(dest))
(out/(hero+'-V6-report.json')).write_text(json.dumps(report,indent=2))
print('V6 surfaces:',len(report['modified']),'variants:',report['variants'])
