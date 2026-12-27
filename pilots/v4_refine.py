"""V4 refinement of an existing sixteen-second scene. Preserve original input and unused actions."""
import bpy as b, math, json, sys
from pathlib import Path
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from v4_motion import PIP_STEPS,foot_at
audio_dir,out=map(lambda x:Path(x).resolve(),sys.argv[-2:])
s=b.context.scene;hero='Pip' if 'Pip' in s.objects else 'Nori';rig=b.data.objects[hero]
assert (s.frame_start,s.frame_end,s.render.fps)==(1,480,30)
dest=out/f'{hero}-V4.blend'
if dest.exists():raise FileExistsError(dest)
meta=json.loads((audio_dir/f'{hero}-visemes.json').read_text())
report={'character':hero,'voice':meta['voice'],'alignment':meta['alignment']}
D=b.data
def curves(owner):
    a=owner.animation_data
    if not a or not a.action:return []
    if hasattr(a.action,'fcurves'):return a.action.fcurves
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    return action_get_channelbag_for_slot(a.action,a.action_slot).fcurves
def clear(owner,path,index=None):
    for fc in list(curves(owner)):
        if fc.data_path==path and (index is None or fc.array_index==index):
            fc.keyframe_points.clear();fc.update()
def key(owner,path,f,val,index=None):
    if index is None:setattr(owner,path,val);owner.keyframe_insert(path,frame=f)
    else:getattr(owner,path)[index]=val;owner.keyframe_insert(path,index=index,frame=f)
def linear(owner,path):
    for fc in curves(owner):
        if fc.data_path==path:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def empty(name):
    o=D.objects.new(name,None);s.collection.objects.link(o);o.empty_display_size=.12;return o
def track(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,target,power,color,size):
    d=D.lights.new(name,'AREA');o=D.objects.new(name,d);s.collection.objects.link(o)
    o.location=loc;track(o,target);d.energy=power;d.color=color;d.shape='DISK';d.size=size
    return o

# Motion: sample the old staging and root yaw before changing the pose.
root={}
for f in range(1,481):
    s.frame_set(f);root[f]=(rig.location.copy(),rig.rotation_euler.z)
s.frame_set(1)
if hero=='Pip':
    # Each leg has a world ankle target. Shoes follow the same target with the rest offset.
    ankle={};poles={};steps={};initial={};shoe_set={}
    for side,d in [('L',1),('R',-1)]:
        o=empty('V4 foot '+side);ankle[side]=o
        bone=rig.pose.bones['Knee'+side];world=rig.matrix_world@bone.tail
        o.location=world;o.rotation_euler.z=root[1][1]
        initial[side]=(*world,root[1][1])
        b.context.view_layer.update()
        shoe_set[side]=[x for x in s.objects if x.parent==rig and x.parent_bone==bone.name and x.name.split('.')[0] in ('Shoe','Sole','Lace')]
        for x in shoe_set[side]:
            w=x.matrix_world.copy();x.parent=o;x.parent_type='OBJECT';x.parent_bone='';x.matrix_world=w
        pole=empty('V4 knee pole '+side);poles[side]=pole
        ik=bone.constraints.new('IK');ik.name='V4 grounded foot';ik.target=o;ik.pole_target=pole;ik.chain_count=2;ik.use_stretch=False
        # Downward rest bones have local X lateral. Calibrate the pole plane below.
        ik.pole_angle=math.pi/2
        def anchor(f,d=d):
            p,yaw=root[f];return (p.x+d*.28*math.cos(yaw),p.y+d*.28*math.sin(yaw),.15,yaw)
        steps[side]={f:foot_at(f,PIP_STEPS[side],anchor,initial[side],.19 if side=='L' else .205) for f in range(1,481)}
    clear(rig,'location',2)
    minz=0;max_horizontal=0
    for f in range(1,481):
        p,yaw=root[f];active=250<=f<=430
        # Lower pelvis only enough to permit the planted distance. No joint scaling or stretch.
        z=-.035 if active else 0.
        for side,d in [('L',1),('R',-1)]:
            target,plant=steps[side][f]
            hip=Vector((p.x+d*.28*math.cos(yaw),p.y+d*.28*math.sin(yaw),1.27))
            dx=hip.x-target[0];dy=hip.y-target[1];h=math.hypot(dx,dy)
            max_horizontal=max(max_horizontal,h)
            reach=1.118 if h>.018 else 1.12
            z=min(z,target[2]+math.sqrt(max(.001,reach*reach-h*h))-1.27)
            key(ankle[side],'location',f,target[:3])
            key(ankle[side],'rotation_euler',f,(0,0,target[3]))
            # Keep knee bending in character-forward direction through the pivot.
            pole=hip+Vector((math.sin(yaw)*1.8,-math.cos(yaw)*1.8,-.52))
            key(poles[side],'location',f,pole)
        key(rig,'location',f,z,index=2);minz=min(minz,z)
    for owner in [rig,*ankle.values(),*poles.values()]:linear(owner,'location')
    # Bake an analytical two-bone IK solution. The iterative solver can stall on
    # straight legs; retain the named targets and constraints for later rig editing,
    # but disable the constraints during this deterministic shot-specific bake.
    prior={}
    for side in 'LR':
        rig.pose.bones['Knee'+side].constraints['V4 grounded foot'].influence=0
        for bn in ('Leg'+side,'Knee'+side):
            p=rig.pose.bones[bn];clear(rig,p.path_from_id('rotation_euler'))
            p.rotation_mode='QUATERNION'
    def put_bone(p,start,end,lateral,f):
        y=(end-start).normalized()
        x=lateral-y*lateral.dot(y)
        if x.length<1e-7:x=Vector((1,0,0))-y*y.x
        x.normalize();z=x.cross(y).normalized()
        world=Matrix((x,y,z)).transposed().to_4x4();world.translation=start
        p.matrix=rig.matrix_world.inverted()@world
        q=p.rotation_quaternion.copy()
        if p.name in prior and prior[p.name].dot(q)<0:q.negate()
        prior[p.name]=q.copy();p.rotation_quaternion=q
        p.keyframe_insert('rotation_quaternion',frame=f);p.keyframe_insert('location',frame=f)
        b.context.view_layer.update()
    for f in range(1,481):
        s.frame_set(f)
        # Correct root reach against the evaluated anchors, including pivot yaw.
        need=0
        for side in 'LR':
            h=rig.matrix_world@rig.pose.bones['Leg'+side].head
            t=ankle[side].matrix_world.translation
            horizontal=(Vector((h.x-t.x,h.y-t.y,0))).length
            maxvert=math.sqrt(max(.001,1.1198**2-horizontal**2))
            need=min(need,t.z+maxvert-h.z)
        if need<0:
            key(rig,'location',f,rig.location.z+need,index=2)
            b.context.view_layer.update()
        yaw=rig.rotation_euler.z
        lateral=Vector((math.cos(yaw),math.sin(yaw),0))
        forward=Vector((math.sin(yaw),-math.cos(yaw),0))
        for side in 'LR':
            leg,knee=rig.pose.bones['Leg'+side],rig.pose.bones['Knee'+side]
            h=rig.matrix_world@leg.head;t=ankle[side].matrix_world.translation.copy()
            delta=t-h;d=delta.length;a=leg.bone.length;c=knee.bone.length
            if d>a+c+.0005:raise ValueError(f'Unreachable foot {side} at {f}: {d}')
            axis=delta.normalized();along=(a*a-c*c+d*d)/(2*d)
            perp=forward-axis*forward.dot(axis)
            if perp.length<.001:perp=lateral-axis*lateral.dot(axis)
            k=h+axis*along+perp.normalized()*math.sqrt(max(0,a*a-along*along))
            put_bone(leg,h,k,lateral,f);put_bone(knee,k,t,lateral,f)
    linear(rig,'location')
    for side in 'LR':
        for bn in ('Leg'+side,'Knee'+side):
            p=rig.pose.bones[bn];linear(rig,p.path_from_id('rotation_quaternion'));linear(rig,p.path_from_id('location'))
    # More convincing arm swing and torso lean during the short sprint. The grab constraint remains.
    chest=rig.pose.bones['Chest']
    for f,x,y,z in [(1,0,0,0),(281,0,0,0),(294,.09,-.045,0),(305,-.12,.03,-.04),(313,-.18,-.035,.04),(321,-.14,.03,-.05),(329,-.08,-.025,.04),(339,.015,0,0),(345,0,0,0),(355,.08,.03,.02),(366,.10,-.03,-.025),(378,0,0,0),(426,0,0,0),(480,0,0,0)]:
        key(chest,'rotation_euler',f,(x,y,z))
    for bone,side in [(rig.pose.bones['ArmR'],'R'),(rig.pose.bones['ElbowR'],'R')]:
        for f,ang in [(298,-.22),(305,-.8),(312,.27),(320,-.86),(327,.28),(334,-.55),(341,-.18),(350,-.22),(358,-.46),(368,-.32),(381,-.12)]:
            if bone.name.startswith('Elbow'):ang=-.47-abs(ang)*.25
            bone.rotation_euler.x=ang;bone.keyframe_insert('rotation_euler',index=0,frame=f)
    # Verify evaluated knee tails and flat shoe soles for all stance samples.
    contact=[];stance=[];drift=[];solez=[];last={}
    for f in range(1,481):
        s.frame_set(f)
        for side,name in [('L','Sole'),('R','Sole.001')]:
            p=ankle[side].matrix_world.translation
            tail=rig.matrix_world@rig.pose.bones['Knee'+side].tail
            contact.append((tail-p).length)
            if steps[side][f][1]:
                sole=D.objects[name];h=min((sole.matrix_world@Vector(v)).z for v in sole.bound_box)
                solez.append(h)
                if side in last and last[side][0]==f-1:drift.append((p-last[side][1]).length)
                last[side]=(f,p.copy())
            else:last.pop(side,None)
        if 345<=f<=374:
            ik=rig.pose.bones['ElbowL'].constraints.get('Rescue shoulder follow')
            if ik and ik.influence>.99:stance.append((D.objects['Hand'].matrix_world.translation-ik.target.matrix_world.translation).length)
    report.update(foot_solver='analytical IK baked; live constraints stored disabled',foot_tail_max_m=max(contact),stance_height_max_abs_m=max(abs(x) for x in solez),stance_drift_max_m=max(drift),root_min_z_m=min(k.co.y for fc in curves(rig) if fc.data_path=='location' and fc.array_index==2 for k in fc.keyframe_points),max_horizontal_m=max_horizontal,rescue_max_m=max(stance) if stance else None)
    print('MOTION',report)
    if max(contact)>.015:raise ValueError('Foot solve exceeds 15 mm tolerance')
else:
    # Nori's rigid R6 legs make a compact staged step-turn. No stretch or new deform bones.
    for f in range(1,481):
        p,a=root[f]
        # Pivot when the feet are offscreen, with a visible step anticipation at the shoulders.
        bob=0
        for start,end in [(158,183),(184,217),(324,348),(349,361),(433,452)]:
            if start<=f<=end:bob+=.024*math.sin(math.pi*(f-start)/(end-start))**2
        if bob:key(rig,'location',f,bob,index=2)
    for f in (1,157,183,217,323,348,361,432,452,480):
        key(rig,'location',f,0,index=2)
    for side,sign in [('L',1),('R',-1)]:
        p=rig.pose.bones['Leg'+side]
        for f,x in [(1,0),(158,0),(170,sign*.13),(182,0),(190,-sign*.13),(205,sign*.12),(217,0),(324,0),(337,sign*.11),(348,0),(356,-sign*.07),(362,0),(480,0)]:
            key(p,'rotation_euler',f,(x,0,sign*.015 if x else 0))
    # Fix the lamp reach with a concrete non-stretch shoulder target.
    target=empty('V4 lamp touch');target.location=(1.16,-.32,2.11)
    arm=rig.pose.bones['ArmL'];ik=arm.constraints.new('IK');ik.name='V4 lamp contact';ik.target=target;ik.chain_count=1;ik.use_stretch=False
    for f,v in [(1,0),(385,0),(400,.55),(409,1),(416,1),(425,0)]:
        ik.influence=v;ik.keyframe_insert('influence',frame=f)
    ds=[]
    for f in range(409,417):
        s.frame_set(f);ds.append((D.objects['Hand'].matrix_world.translation-target.matrix_world.translation).length)
    report['lamp_hand_target_max_m']=max(ds)
    report['rigid_step_turn']='FK step cues; full world-locked foot support not validated'
# Facial acting. Start from the already approved facial positions.
s.frame_set(1)
eye_names=['Eye','Eye.001'];brow_names=['Brow','Brow.001']
base={n:(D.objects[n].location.copy(),D.objects[n].rotation_euler.copy()) for n in eye_names+brow_names}
if hero=='Nori':
    for n in ['Iris','Iris.001','Glint','Glint.001']:base[n]=(D.objects[n].location.copy(),D.objects[n].rotation_euler.copy())
# (frame, gaze-x, gaze-height, openness, eyebrow lift, concern); keyframe movements before head reaches target.
acting=(
[(1,0,-.028,.94,0,.03),(31,-.035,-.025,.92,.01,.12),(39,-.028,0,1.10,.035,.24),(72,0,-.03,.92,.02,.12),(106,0,0,1,.0,.02),(121,.018,.017,1.02,.012,-.08),(168,0,0,.98,0,.05),(178,.045,.047,1.25,.062,.22),(210,.04,.035,1.16,.034,.15),(249,.05,-.02,1.03,.017,.37),(280,.026,-.01,.77,-.01,.55),(303,.036,-.01,.81,-.015,.55),(332,.022,-.025,.96,.018,.42),(349,.028,-.027,1.0,.018,.24),(373,.038,.045,1.2,.04,.25),(426,.015,-.012,.86,0,-.1),(456,.02,-.022,.93,.014,-.18),(480,.018,-.02,.91,.012,-.12)]
if hero=='Pip' else
[(1,-.02,.01,1,0,.05),(140,-.025,0,.95,.014,.12),(159,.03,.015,1.18,.045,.20),(184,-.04,-.02,1.04,.025,.30),(213,-.055,-.014,1.16,.036,.32),(219,-.04,-.008,1.13,.032,.37),(248,-.025,0,1.04,.022,.40),(273,-.02,-.035,.88,.012,.51),(278,-.045,-.038,.90,.018,.46),(316,-.045,-.035,.73,-.01,.57),(334,.046,.03,.89,.015,.38),(360,.055,-.015,.95,.02,.2),(402,.042,-.018,.87,.01,.32),(427,.015,.012,.84,.012,.32),(431,-.052,.026,1.21,.055,.31),(447,-.043,.026,1.17,.038,.25),(480,-.019,.01,.96,.02,.23)])
for idx,n in enumerate(eye_names):
    ob=D.objects[n];loc,rot=base[n]
    clear(ob,'scale')
    if hero=='Pip':clear(ob,'location')
    for f,gx,gy,op,br,c in acting:
        if hero=='Pip':
            # Move small distance across curved surface, local Y is vertical.
            key(ob,'location',f,(loc.x+gx,loc.y+gy,loc.z))
        key(ob,'scale',f,(1.04 if op>1.08 else 1,1,op))
    # Blinks key a fast close and slower reopening with a small asymmetry.
    blinks=[54,115,172,238,305,410,463] if hero=='Pip' else [126,207,265,339,407,461]
    for f in blinks:
        for q,z in [(f-2,1),(f,.06),(f+1,.06),(f+4,.98)]:key(ob,'scale',q+idx%2,(1,1,z))
for idx,n in enumerate(brow_names):
    ob=D.objects[n];loc,rot=base[n];clear(ob,'location');clear(ob,'rotation_euler');sign=-1 if idx==0 else 1
    for f,gx,gy,op,br,c in acting:
        key(ob,'location',f,(loc.x,loc.y+br+(0.01 if idx==0 and c>.3 else 0),loc.z+.004))
        key(ob,'rotation_euler',f,(rot.x,sign*(.10+c*.6),rot.z))
if hero=='Nori':
    for n in ('Iris','Iris.001','Glint','Glint.001'):
        ob=D.objects[n];loc,_=base[n];clear(ob,'location');clear(ob,'scale')
        for f,gx,gy,op,br,c in acting:
            key(ob,'location',f,(loc.x+gx*.83,loc.y+gy*.70,loc.z))
            key(ob,'scale',f,(1,1,min(1,op)))
        for f in [126,207,265,339,407,461]:
            for q,z in [(f-2,1),(f,.03),(f+1,.03),(f+4,.98)]:key(ob,'scale',q,(1,1,z))
# Visemes use real per-segment intervals. Create variants in the existing mouth mesh.
mouth=D.objects['Mouth'];sk=mouth.data.shape_keys
# Existing Open is maintained as part of the prior file; remove its old animation on this copy.
clear(sk,sk.key_blocks['Open'].path_from_id('value'))
sk.key_blocks['Open'].value=0
# Shape variants are relative to Basis; facial mesh coordinate Z is height.
shape_params={'A':(.98,.55,0),'B':(1.13,1.18,0),'C':(1.04,2.35,0),'D':(.99,3.20,0),
              'E':(.66,2.72,0),'F':(.52,1.65,0),'G':(1.03,.85,-.007),'H':(1.10,1.65,.006),'X':(1,1,0)}
for code,(sx,sz,shift) in shape_params.items():
    name='Viseme '+code
    shape=sk.key_blocks.get(name) or mouth.shape_key_add(name=name)
    for i,v in enumerate(sk.key_blocks['Basis'].data):
        x,y,z=v.co;shape.data[i].co=(x*sx,y,z*sz+shift)
# A subtle smile or worry shape between lines, with a safe neutral reference.
for name,mode in [('Relief',1),('Worry',-1)]:
    shape=sk.key_blocks.get(name) or mouth.shape_key_add(name=name)
    basis=sk.key_blocks['Basis']
    max_x=max(abs(v.co.x) for v in basis.data)
    for i,v in enumerate(basis.data):
        x,y,z=v.co;shape.data[i].co=(x,y,z+mode*.024*(abs(x)/max_x)**1.6)
# Sample the aligned cue at each 30FPS frame; blend one frame at boundaries, preserve silence.
cues=meta['cues']
start=math.floor(cues[0]['start']*30)+1;end=math.ceil(cues[-1]['end']*30)+1
for f in range(start-2,end+3):
    t=(f-1)/30;active=next((c['value'] for c in cues if c['start']<=t<c['end']),'X')
    for code in shape_params:
        k=sk.key_blocks['Viseme '+code];k.value=1 if active==code else 0;k.keyframe_insert('value',frame=f)
for k in sk.key_blocks:
    if k.name.startswith('Viseme '):linear(sk,k.path_from_id('value'))
for f,val in [(1,0),(start-3,0),(end+3,0),(281,.85 if hero=='Pip' else .68),(355,.75 if hero=='Pip' else .52),(425,.10),(480,0)]:
    k=sk.key_blocks['Worry'];k.value=val;k.keyframe_insert('value',frame=f)
if hero=='Pip':
    for f,v in [(1,0),(420,0),(444,.80),(480,.82)]:
        k=sk.key_blocks['Relief'];k.value=v;k.keyframe_insert('value',frame=f)
# Dialogue pack from the exact cue source.
ed=s.sequence_editor_create();seq=ed.strips if hasattr(ed,'strips') else ed.sequences
for strip in list(seq):
    if strip.type=='SOUND':seq.remove(strip)
audio=seq.new_sound('V4 dialogue & effects',str(audio_dir/f'{hero}.wav'),1,1)
b.ops.file.pack_all();assert audio.sound.packed_file
# Native lighting and controlled ambient contrast. Keep scene and palette.
s.render.engine='BLENDER_EEVEE_NEXT' if b.app.version[0]<5 else 'BLENDER_EEVEE'
if hasattr(getattr(s,'eevee',None),'taa_render_samples'):s.eevee.taa_render_samples=24
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.filepath='//frames/'+hero+'-V4-'
s.render.use_sequencer=False
s.view_settings.view_transform='AgX'
# A brighter exposure compensates for AgX without blowing eyes and lamp details.
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.35
for ob in s.objects:
    if ob.type=='LIGHT' and ob.data.type=='AREA':
        ob.data.energy*=.62
if hero=='Pip':
    light('V4 warm station key',(-4,-5,7),(-.5,0,2),1100,(1,.80,.60),4.5)
    light('V4 cool rim',(3,3.5,6),(0,0,2.3),1350,(.49,.76,1),3)
    light('V4 face fill',(0,-6,4),(0,0,2.6),500,(.78,.90,1),5)
else:
    light('V4 window fill',(-4,-4,6),(0,0,2.7),440,(.56,.75,1),4)
    light('V4 warm practical key',(2.6,-2.8,4.8),(0,0,2.6),720,(1,.65,.34),3)
    lamp=D.lights.new('V4 lamp practical','POINT');o=D.objects.new('V4 lamp practical',lamp);s.collection.objects.link(o)
    o.location=(1.44,-.42,2.42);lamp.color=(1,.69,.32);lamp.shadow_soft_size=.5
    for f,v in [(1,70),(401,70),(409,20),(412,65),(416,12),(420,70),(427,70),(430,15),(435,70),(480,70)]:
        key(lamp,'energy',f,v)
# Native lighting is supported in editable file; avoid heavy volumes or motion blur on low-memory hardware.
s['dialogue_source']=meta['voice'];s['lip_alignment']=meta['alignment']
s['v4_motion_report']=json.dumps(report)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(dest))
(out/f'{hero}-V4-report.json').write_text(json.dumps(report,indent=2))
print('V4 REPORT',report)
