"""Non-destructive per-shot retiming, contact correction and guide lip-sync for V2 scenes."""
import bpy as b, sys, json, math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pace_plan import FPS,END,mapped,CUTS
s=b.context.scene
hero='Pip' if 'Pip' in s.objects else 'Nori'
audio_dir,out_dir=map(lambda x:Path(x).resolve(),sys.argv[-2:])
target=out_dir/(hero+'-V3.blend')
if target.exists():raise FileExistsError(target)
meta=json.loads((audio_dir/(hero+'.json')).read_text())
rig=b.data.objects[hero]
assert (s.frame_start,s.frame_end,s.render.fps)==(1,600,FPS)
def curves(owner):
    anim=owner.animation_data
    if not anim or not anim.action:return []
    if hasattr(anim.action,'fcurves'):return anim.action.fcurves
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    return action_get_channelbag_for_slot(anim.action,anim.action_slot).fcurves
# Retiming scene-local active channels only. Leave reusable inactive actions alone.
owners=set(s.objects)
for ob in s.objects:
    if ob.data and hasattr(ob.data,'animation_data'):owners.add(ob.data)
    if ob.type=='MESH' and ob.data.shape_keys:owners.add(ob.data.shape_keys)
seen=set()
for ob in owners:
    anim=ob.animation_data
    if not anim or not anim.action:continue
    ident=(anim.action.as_pointer(),getattr(anim,'action_slot_handle',0))
    if ident in seen:continue
    seen.add(ident)
    for fc in curves(ob):
        for k in fc.keyframe_points:
            x,l,r=k.co.x,k.handle_left.x,k.handle_right.x
            k.co.x=mapped(hero,x)
            k.handle_left.x=mapped(hero,l)
            k.handle_right.x=mapped(hero,r)
        fc.update()
for marker in s.timeline_markers:marker.frame=round(mapped(hero,marker.frame))
s.frame_end=END
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.filepath='//frames/'+hero+'-V3-'
s.render.use_sequencer=False
if hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=16
# Smooth rounded background forms; retain blocky faces and edges.
for ob in s.objects:
    if ob.type=='MESH' and ob.name.split('.')[0] in ('Coat','Head','Beanie','Puff','Scarf','Coat sleeve','Mitten','Boot','Eye extra','Bell','Bell plunger','Birch','Lamp','Flicker','Brother'):
        if len(ob.data.polygons)>60:
            for poly in ob.data.polygons:poly.use_smooth=True
# Avoid flat self-lit faces and preserve key/rim direction.
for ob in s.objects:
    if ob.type=='LIGHT' and ob.data.type=='AREA':
        ob.data.energy*=.82
        ob.data.size=max(ob.data.size,4)
if hero=='Nori':
    # Add warm fill near the exterior terraced houses (the studio key is at the interior).
    light=b.data.lights.new('Hill moon fill','AREA');light.energy=1550;light.color=(.58,.73,1);light.shape='DISK';light.size=13
    ob=b.data.objects.new('Hill moon fill',light);s.collection.objects.link(ob);ob.location=(32,-7,12)
    ob.rotation_euler=(Vector((34,0,2))-ob.location).to_track_quat('-Z','Y').to_euler()
else:
    # In the rescue close-up keep the top of Pip's cap and the grip visible together.
    cam=s.camera
    for f,scale in [(333,6.55),(354,6.2)]:
        s.frame_set(f)
        cam.location.z+=.57
        cam.keyframe_insert('location',frame=f)
        cam.data.ortho_scale=scale
        cam.data.keyframe_insert('ortho_scale',frame=f)
    for owner in (cam,cam.data):
        for fc in curves(owner):
            for k in fc.keyframe_points:
                if 333<=k.co.x<=354:k.interpolation='LINEAR'
    # A true shoulder-follow target controls the left forearm during the rescue.
    child=b.data.objects['Eli']
    guide=b.data.objects.new('Rescue shoulder contact',None);s.collection.objects.link(guide)
    guide.parent=child;guide.location=(-.47,-.13,2.02);guide.empty_display_size=.13
    arm=rig.pose.bones['ElbowL'];ik=arm.constraints.new('IK');ik.name='Rescue shoulder follow';ik.target=guide;ik.chain_count=2;ik.use_stretch=False
    for old,value in [(1,0),(450,0),(458,.65),(463,1),(494,1),(501,.55),(510,0)]:
        ik.influence=value;ik.keyframe_insert('influence',frame=round(mapped(hero,old)))
    contact=[]
    for f in range(round(mapped(hero,463)),round(mapped(hero,494))+1):
        s.frame_set(f)
        hand=b.data.objects['Hand'].matrix_world.translation
        contact.append((hand-guide.matrix_world.translation).length)
    print('Rescue contact distance m: mean',sum(contact)/len(contact),'max',max(contact))
# Keep the original non-speaking reaction poses, replace approximate syllable keys with measured audio.
mouth=b.data.objects['Mouth'].data.shape_keys.key_blocks['Open']
speech=next(line for line in meta['lines'] if line['role']=='character')
a,z=round(speech['start']*FPS)+1,math.ceil(speech['end']*FPS)+1
for fc in curves(mouth.id_data):
    if fc.data_path==mouth.path_from_id('value'):
        for k in list(fc.keyframe_points):
            if a-5<=k.co.x<=z+5:fc.keyframe_points.remove(k)
        fc.update()
for f,v in [(a-3,0),*meta['mouth'],(z+2,0)]:
    mouth.value=v;mouth.keyframe_insert('value',frame=f)
for fc in curves(mouth.id_data):
    if fc.data_path==mouth.path_from_id('value'):
        for k in fc.keyframe_points:
            if a-3<=k.co.x<=z+2:k.interpolation='LINEAR'
# Replace the guide audio and pack the new source. Avoid modifying V2.
ed=s.sequence_editor_create()
seq=ed.strips if hasattr(ed,'strips') else ed.sequences
for strip in list(seq):
    if strip.type=='SOUND':seq.remove(strip)
strip=seq.new_sound('V3 speech and effects',str(audio_dir/(hero+'.wav')),1,1)
b.ops.file.pack_all()
assert strip.sound.packed_file
s['dialogue_source']=meta['source']
s['timing_revision']='16 second shot-specific retime; 30 FPS; mouth envelope, not phonemes'
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(target))
