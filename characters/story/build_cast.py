"""Run only in a fresh background Blender process with -- Pip|Nori output_directory."""
import bpy as b
import sys, math
from pathlib import Path
from mathutils import Vector
if not b.app.background:
    raise RuntimeError("Use background Blender to protect open work")
name,folder=sys.argv[sys.argv.index('--')+1:]
if name not in ('Pip','Nori'): raise ValueError(name)
out=Path(folder).resolve()/name
out.parent.mkdir(parents=True,exist_ok=True)
if any(out.with_suffix(e).exists() for e in ('.blend','.png')): raise FileExistsError(out)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
comic=name=='Pip'
def rgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(h,flat=False):
    m=b.data.materials.new(h);m.diffuse_color=rgb(h);m.use_nodes=True
    t=m.node_tree;n=t.nodes.new;link=t.links.new
    p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgb(h);p.inputs['Roughness'].default_value=.62
    if comic or flat:
        e=n('ShaderNodeEmission');e.inputs[0].default_value=rgb(h)
        if not flat:
            v=n('ShaderNodeVectorMath');v.operation='DOT_PRODUCT';v.inputs[1].default_value=(-.5,-.5,.707)
            link(n('ShaderNodeNewGeometry').outputs['Normal'],v.inputs[0])
            ramp=n('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='CONSTANT'
            r.elements.new(.58)
            r.elements[1].position=.30;r.elements[2].position=.8
            for el,k in zip(r.elements,[.45,.91,1.2]):el.color=tuple(x*k for x in rgb(h)[:3])+(1,)
            link(v.outputs[1],ramp.inputs[0]);link(ramp.outputs[0],e.inputs[0])
        link(e.outputs[0],t.nodes.get('Material Output').inputs[0])
    return m
ink=mat('11172B',True);white=mat('FFF9E9',True);mint=mat('59F5D4',True)
dark=mat('262841');gold=mat('FFAF24');red=mat('FD593D');sea=mat('097C85');cream=mat('FFE4AC');blue=mat('384584');skin=dark if comic else mat('DA8863')
hair=mat('372231');brown=mat('743D36')
rig=b.data.objects.new(name,b.data.armatures.new(name));s.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
def bone(n,x,z,end,parent=None):
    q=rig.data.edit_bones.new(n);q.head=(x,0,z);q.tail=(x,0,end)
    if parent:q.parent=rig.data.edit_bones[parent]
bone('Root',0,0,.3);bone('Chest',0,1.23,2.48,'Root');bone('Head',0,2.48,3.55,'Chest')
for k,d in [('L',1),('R',-1)]:
    x=d*(.59 if comic else .77)
    bone('Arm'+k,x,2.33,1.8 if comic else 1.24,'Chest')
    bone('Leg'+k,d*.28,1.27,.72 if comic else .13,'Root')
    if comic:
        bone('Elbow'+k,x,1.8,1.27,'Arm'+k);bone('Knee'+k,d*.28,.72,.15,'Leg'+k)
b.ops.object.mode_set(mode='OBJECT')
for q in rig.pose.bones:q.rotation_mode='XYZ'
def obj(n,p,size,m,bone='Head',bevel=None,rot=0):
    if bevel is None:b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=p)
    else:b.ops.mesh.primitive_cube_add(location=p)
    o=b.context.object;o.name=n;o.dimensions=size;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        z=o.modifiers.new('Soft edge','BEVEL');z.width=bevel;z.segments=4
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    elif bevel is None:b.ops.object.shade_smooth()
    o.rotation_euler.y=rot;o.data.materials.append(m)
    if bone:
        world=o.matrix_basis.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=bone;o.matrix_world=world
    return o
def chest(n,p,size,m,r=.03,a=0):return obj(n,p,size,m,'Chest',r,a)
w=.88 if comic else 1.02
chest('Jacket',(0,0,1.86),(w,.66,1.23),gold if comic else sea,.18 if comic else .065)
chest('Hem',(0,0,1.33),(w+.02,.68,.15),dark,.06)
chest('Zipper',(0,-.34,1.87),(.045,.04,1.01),ink)
chest('Pocket',(0,-.38,1.61),(.67,.12,.33),red if comic else dark,.06)
chest('Pocket welt',(0,-.45,1.69),(.56,.024,.038),cream)
chest('Pull',(.19,-.47,1.64),(.05,.025,.13),gold)
chest('Collar',(0,0,2.42),(1.08,.86,.31),red if comic else gold,.14)
chest('Pack',(0,.41,1.92),(.91,.49,1.01),blue if comic else gold,.1)
for k,d in [('L',1),('R',-1)]:
    arm='Arm'+k;leg='Leg'+k;x=d*(.59 if comic else .77);y=d*.28
    chest('Harness',(d*.32,-.336,2.085),(.11,.08,.43),dark)
    chest('Reflector',(d*.32,-.39,2.05),(.108,.03,.11),mint,.01)
    if comic:
        obj('Sleeve',(x,0,2.06),(.32,.46,.69),gold,arm,.15)
        arm='Elbow'+k
        obj('Sleeve',(x,0,1.64),(.31,.4,.53),gold,arm,.14)
        obj('Thigh',(y,0,1.02),(.35,.44,.76),dark,leg,.16)
        leg='Knee'+k
    obj('Cuff',(x,0,1.47),(.35 if comic else .5,.52,.16),red if comic else gold,arm,.055)
    if not comic:obj('Parka',(x,0,1.95),(.5,.63,.94),sea,arm,.07)
    obj('Hand',(x,0,1.26),(.34 if comic else .48,.49,.36),skin,arm,.145 if comic else .06)
    if comic:obj('Thumb',(x-d*.13,-.16,1.31),(.17,.19,.18),dark,arm)
    obj('Pants',(y,0,.54 if comic else .76),(.33 if comic else .52,.52,.69 if comic else 1.08),blue,leg,.095)
    obj('Shoe',(y,-.09,.215),(.47 if comic else .54,.79,.36),red if comic else dark,leg,.12)
    obj('Sole',(y,-.09,.068),(.48 if comic else .55,.8,.136),cream,leg,.055)
    for j in range(2):obj('Lace',(y,-.469,.225+j*.066),(.25,.035,.035),white,leg,.014)
if comic:
    obj('Face',(0,0,3.13),(1.51,1.45,1.5),dark)
    obj('Cap',(0,0,3.67),(1.61,1.51,.76),sea)
    obj('Visor',(-.15,-.65,3.53),(1.73,.81,.13),sea)
    obj('Button',(0,0,4.05),(.2,.2,.1),gold)
    obj('Patch',(0,-.731,3.76),(.23,.065,.23),gold,'Head',.03,.785)
    for d in [-1,1]:obj('Headphone',(d*.739,0,3.12),(.27,.57,.65),red)
else:
    obj('Face',(0,0,3.08),(1.38,1.17,1.22),skin,'Head',.23)
    obj('Bob',(0,.15,3.21),(1.58,1.25,1.43),hair,'Head',.32)
    for d in [-1,1]:
        obj('Side lock',(d*.665,-.35,3.18),(.25,.45,.92),hair,'Head',.12)
        obj('Bun',(d*.66,.06,3.77),(.57,.61,.58),hair)
        obj('Tie',(d*.56,-.12,3.6),(.35,.41,.15),gold,'Head',.06,d*.42)
    for i in range(5):obj('Fringe',(-.53+i*.253,-.525,3.60+.05*math.cos(i)),(.43,.29,.53),hair,'Head',None,.57)
    for i in range(2):obj('Hair clip',(.565,-.655,3.43+i*.09),(.25,.06,.055),mint,'Head',.02,-.25)
for d in [-1,1]:
    y=-.682 if comic else -.586
    eye=obj('Eye',(d*.247,y,3.12),(.305,.105,.386),white)
    if comic:eye.rotation_euler.z=d*.29
    else:
        obj('Iris',(d*.247,-.642,3.11),(.19,.036,.272),ink)
        obj('Glint',(d*.247-.027,-.662,3.18),(.067,.02,.075),white)
        for j in range(3):obj('Freckle',(d*(.32+.055*j),-.59,2.90+.03*(j%2)),(.035,.018,.035),brown)
    obj('Brow',(d*.24,y+.015,3.359),(.286,.068,.047),white if comic else ink,'Head',.02,d*.18)
mouth=obj('Mouth',(0,-.684 if comic else -.594,2.843),(.184,.051,.057),white if comic else ink)
mouth.shape_key_add(name='Basis');key=mouth.shape_key_add(name='Open')
for v in key.data:v.co.z*=3
rig['usage']='Pose bones in Pose Mode. Mouth > Shape Keys > Open. Actions stored with fake users.'
for title in ['Listen','Signal']:
    ac=b.data.actions.new(name+' | '+title);ac.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=ac
    for f in [1,16,31,46,61]:
        u=math.sin((f-1)*math.pi/60)**2
        for q in rig.pose.bones:
            q.rotation_euler=(0,0,0)
            if q.name=='Head':q.rotation_euler.y=.24*u;q.rotation_euler.z=-.1*u
            if q.name.startswith('Arm'):q.rotation_euler.z=(-1 if q.name.endswith('L') else 1)*.155
            if q.name=='ArmL' and title=='Signal':q.rotation_euler.x=-1.45*u
            q.keyframe_insert('rotation_euler',frame=f)
s.frame_start=1;s.frame_end=60;s.render.fps=30;s.frame_set(1)
obj('Ground',(0,0,-.05),(100,100,.1),mat('D1DEE2' if comic else 'C9D8D4'),None,0)
s.world=b.data.worlds.new('Studio');s.world.color=(.46,.50,.60)
for p,power in [((-4,-4,7),530),((4,2,5),680)]:
    b.ops.object.light_add(type='AREA',location=p);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=5;o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(2.45,-10,3.6));cam=b.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=4.95;cam.rotation_euler=(Vector((0,0,2))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=720;s.render.resolution_y=900;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard' if comic else 'AgX'
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.max_bounces=2
s.render.filepath='//preview-'+name+'.png'
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
for sc in b.data.screens:
    for a in sc.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
b.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')))
s.render.filepath=str(out.with_suffix('.png'))
b.ops.render.render(write_still=True)
