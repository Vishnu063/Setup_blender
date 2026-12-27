"""Non-destructive V5 look-development pass for existing Pip/Nori V4 shot copies."""
import bpy as b, sys, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
if not b.app.background: raise RuntimeError('Use background Blender')
s=b.context.scene; hero='Pip' if 'Pip' in s.objects else 'Nori';cam=s.camera
out=Path(sys.argv[-1]).resolve();out.mkdir(parents=True,exist_ok=True)
dest=out/(hero+'-V5.blend')
if dest.exists(): raise FileExistsError(dest)
assert (s.frame_start,s.frame_end,s.render.fps)==(1,480,30)
assert cam.data.type=='ORTHO'
# Preserve the animation and shot timing. Reframe only the story-critical
# inserts where the face and the bell were cropped in V4.
def corners(names):
    dg=b.context.evaluated_depsgraph_get()
    points=[]
    for name in names:
        ob=s.objects.get(name)
        if ob is None: raise ValueError(name)
        o=ob.evaluated_get(dg)
        points.extend(o.matrix_world@Vector(p) for p in o.bound_box)
    return points
def fit_frame(points,horizontal_margin=.12,vertical_margin=.13,min_width=0):
    inv=cam.matrix_world.inverted()
    ps=[inv@p for p in points]
    x0,x1=min(p.x for p in ps),max(p.x for p in ps)
    y0,y1=min(p.y for p in ps),max(p.y for p in ps)
    # Orthographic width at 16:9. Fit both axes with symmetric inset.
    width=max(min_width,(x1-x0)/(1-2*horizontal_margin),(y1-y0)*16/9/(1-2*vertical_margin))
    delta=cam.matrix_world.to_3x3()@Vector(((x0+x1)/2,(y0+y1)/2,0))
    return cam.location+delta,width
ranges=[(1,38,('Cap','Face','Bell','Bell plunger','Hand.001'),4.8),
        (74,107,('Cap','Face','Bell','Bell plunger','Hand.001'),4.6)] if hero=='Pip' else []
# Compute from the unmodified camera before inserting any keys.
changes={};report={'character':hero,'source':'V4','fps':30,'duration_s':16,'native_resolution':[1920,1080]}
for lo,hi,names,width in ranges:
    before=[]
    for f in range(lo,hi+1):
        s.frame_set(f)
        pts=corners(names)
        p=[world_to_camera_view(s,cam,v) for v in pts]
        before.append(sum(0<=q.x<=1 and 0<=q.y<=1 and q.z>0 for q in p)/len(p))
        changes[f]=fit_frame(pts,min_width=width)
    report[f'insert_{lo}_{hi}_before_min_visible_corner_fraction']=min(before)
# Preserve adjacent original camera frames exactly.
for lo,hi,_,_ in ranges:
    for f in (lo-1,hi+1):
        if 1<=f<=480 and f not in changes:
            s.frame_set(f);changes[f]=(cam.location.copy(),cam.data.ortho_scale)
for f,(loc,width) in sorted(changes.items()):
    s.frame_set(f);cam.location=loc;cam.data.ortho_scale=width
    cam.keyframe_insert('location',frame=f);cam.data.keyframe_insert('ortho_scale',frame=f)
def curves(owner):
    a=owner.animation_data
    if not a or not a.action:return []
    if hasattr(a.action,'fcurves'):return a.action.fcurves
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    return action_get_channelbag_for_slot(a.action,a.action_slot).fcurves
for owner in (cam,cam.data):
    for fc in curves(owner):
        if fc.data_path in ('location','ortho_scale'):
            for key in fc.keyframe_points:
                if int(key.co.x) in changes:key.interpolation='LINEAR'
for lo,hi,names,_ in ranges:
    minima=[]
    for f in range(lo,hi+1):
        s.frame_set(f);p=[world_to_camera_view(s,cam,v) for v in corners(names)]
        minima.append(min(min(q.x,1-q.x,q.y,1-q.y) for q in p))
    report[f'insert_{lo}_{hi}_after_min_screen_margin']=min(minima)
    assert min(minima)>.07
# Recede only the scenery, not the character or the story-critical signs,
# bell, lamp, photo, number labels or actual windows that change state.
prefixes=('Skyline','Glass','Mullion','Girder','Transom','Window frame','Concourse','Inlay') if hero=='Pip' else ('Ridge','Terrace','Room','Shelf','Book','Cabinet')
mats={}
for o in s.objects:
    if o.type!='MESH' or o.parent or o.name.split('.')[0] not in prefixes or not o.active_material:continue
    m=o.active_material
    if m.name not in mats:
        n=m.copy();n.name='V5 depth '+m.name
        r,g,bl,a=m.diffuse_color
        # Quiet midtone of same value range, slightly cooler. Reduce contrast,
        # not all saturation; keep the original cast colours.
        l=.2126*r+.7152*g+.0722*bl
        q=tuple(max(0,min(1,c*.78+l*.13+t*.09)) for c,t in zip((r,g,bl),(.10,.16,.22)))+(a,)
        n.diffuse_color=q
        if n.use_nodes:
            for node in n.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    node.inputs['Base Color'].default_value=q
                    node.inputs['Roughness'].default_value=.82
                    node.inputs['Emission Color'].default_value=q
                    node.inputs['Emission Strength'].default_value=.15
                elif node.type=='EMISSION' and not node.inputs[0].is_linked:node.inputs[0].default_value=q
        mats[m.name]=n
    # Object material override: shared geometry may also occur in hero props.
    o.material_slots[0].link='OBJECT';o.material_slots[0].material=mats[m.name]
report['background_material_variants']=len(mats)
# Native quality: calmer fill, visible contour rim, no depth-of-field haze
# on eyes/text, no blur on quick hands. Preserve the approved material style.
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_sequencer=False;s.render.use_persistent_data=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.08 if hero=='Pip' else .18
if hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=32
if hasattr(s.eevee,'use_gtao'):s.eevee.use_gtao=True
if hasattr(s.render,'use_motion_blur'):s.render.use_motion_blur=False
cam.data.dof.use_dof=False
if hero=='Pip':
    s.objects['V4 face fill'].data.energy=360
    s.objects['V4 cool rim'].data.energy=920
    s.objects['V4 warm station key'].data.energy=820
else:
    s.objects['V4 window fill'].data.energy=540
    s.objects['V4 warm practical key'].data.energy=630
    # Softer roughness of facial surfaces avoids waxy highlights.
    for obj in [s.objects['Face'],s.objects['Bob']]:
        m=obj.active_material
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=.72
s.render.filepath='//frames/'+hero+'-V5-'
s['v5_clarity_report']=json.dumps(report)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(dest))
(out/(hero+'-V5-clarity.json')).write_text(json.dumps(report,indent=2))
print('CLARITY',report)
