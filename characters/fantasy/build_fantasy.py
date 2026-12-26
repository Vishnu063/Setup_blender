import os
"""Generate original blocky avatar. Run with Blender Python after make_faces.py."""
import bpy as b
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
import sys,json
out=Path(os.environ.get('FANTASY_OUTPUT', 'private/characters/fantasy')).resolve();out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='Fantasy Hero | Studio';s.render.fps=30;s.frame_start=1;s.frame_end=300
s.render.engine='BLENDER_EEVEE_NEXT';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG'
def col(n):
 c=b.data.collections.new(n);s.collection.children.link(c);return c
hero=col('FANTASY HERO | Parts');stage=col('Studio | removable');rigcol=col('FANTASY HERO | Rig')
def move(o,c):
 for q in list(o.users_collection):q.objects.unlink(o)
 c.objects.link(o);return o
def mat(n,rgb,rough=.45,metal=0):
 m=b.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
skin=mat('Charcoal satin',(.033,.042,.067));teal=mat('Deep turquoise cotton',(.025,.43,.48));teal2=mat('Teal seam',(.02,.24,.28));orange=mat('Amber ribbing',(.95,.31,.025));white=mat('Ivory sneaker',(.86,.84,.74));dark=mat('Midnight cargo',(.035,.047,.073));hair=mat('Graphite hair',(.025,.03,.053));hair2=mat('Hair accent',(.05,.063,.10));lens=mat('Amber lens',(.56,.12,.018),.23,.4);gold=mat('Gold lightning',(.97,.58,.035),.31,.2);black=mat('Rubber',(.012,.019,.032));floor=mat('Studio slate',(.055,.10,.15));bindings=[]
def add(o,m,bone,c=hero):
 move(o,c);o.data.materials.append(m)
 if bone:bindings.append((o,bone))
 return o
def box(n,loc,dim,rad,m,bone=None,c=hero):
 b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=n;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rad:
  v=o.modifiers.new('Soft machined edges','BEVEL');v.width=rad;v.segments=3
  v=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return add(o,m,bone,c)
def ell(n,loc,scale,m,bone):
 b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc);o=b.context.object;o.name=n;o.scale=scale
 for p in o.data.polygons:p.use_smooth=True
 return add(o,m,bone)
def torus(n,loc,major,minor,m,bone,rot=(pi/2,0,0),scale=(1,1,1)):
 b.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=loc,major_radius=major,minor_radius=minor,rotation=rot);o=b.context.object;o.name=n;o.scale=scale
 for p in o.data.polygons:p.use_smooth=True
 return add(o,m,bone)
def tube(n,points,r,m,bone):
 cu=b.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.resolution_u=12;cu.bevel_resolution=3;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for p,v in zip(sp.bezier_points,points):p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
 o=b.data.objects.new(n,cu);hero.objects.link(o);cu.materials.append(m);bindings.append((o,bone));return o
def badge(n,loc,scale,m,bone):
 pts=[(-.03,.11),(.065,.11),(.014,.018),(.085,.018),(-.066,-.13),(-.024,-.025),(-.087,-.025)]
 vs=[(loc[0]+x*scale,loc[1],loc[2]+z*scale) for x,z in pts]
 me=b.data.meshes.new(n);me.from_pydata(vs,[],[tuple(range(7))]);o=b.data.objects.new(n,me);hero.objects.link(o);me.materials.append(m);v=o.modifiers.new('Enamel depth','SOLIDIFY');v.thickness=.008;bindings.append((o,bone));return o
# Six-part body with rigid segmented shoulder/hip pivots. Accessories follow parent parts.
box('Hoodie torso',(0,0,1.68),(.86,.52,.83),.12,teal,'torso')
box('Rib waistband',(0,0,1.28),(.84,.53,.15),.045,orange,'torso')
box('Kangaroo pouch',(0,-.276,1.48),(.52,.058,.25),.055,teal2,'torso')
badge('Chest flash',(0,-.272,1.79),1.25,white,'torso')
for x in [-.18,.18]:tube('Ivory hoodie cord',[(x,-.26,2.03),(x*1.08,-.295,1.9),(x*1.16,-.315,1.82)],.023,white,'torso')
ell('Orange hood',(0,.18,2.02),(.43,.33,.23),orange,'torso')
box('Backpack',(0,.35,1.74),(.70,.31,.70),.11,dark,'torso');box('Backpack trim',(0,.52,1.74),(.56,.045,.56),.07,teal2,'torso')
# rear bolt double sided
badge('Backpack golden emblem',(0,.551,1.76),1.75,gold,'torso')
for x in [-.31,.31]:tube('Backpack strap',[(x,.24,2.04),(x,-.15,2.04),(x,-.28,1.72),(x,-.18,1.32)],.048,black,'torso')
for side in [-1,1]:
 suf='.L' if side==1 else '.R';x=side*.64
 box('Sleeve'+suf,(x,0,1.70),(.35,.43,.72),.075,teal,'arm'+suf)
 box('Orange cuff'+suf,(x,0,1.30),(.35,.43,.15),.040,orange,'arm'+suf)
 box('Gloved hand'+suf,(x,0,1.14),(.29,.34,.23),.075,skin,'arm'+suf)
 for j in range(3):box('Finger seam'+suf+str(j),(x-.08+j*.08,-.173,1.12),(.015,.012,.115),.006,hair2,'arm'+suf)
 x=side*.244
 box('Cargo leg'+suf,(x,0,.77),(.40,.43,.91),.068,dark,'leg'+suf)
 box('Cargo pocket'+suf,(x+side*.194,0,.86),(.08,.32,.32),.036,hair2,'leg'+suf)
 box('Pocket tab'+suf,(x+side*.239,-.02,.95),(.022,.14,.05),.01,orange,'leg'+suf)
 box('Shoe upper'+suf,(x,-.09,.23),(.44,.69,.31),.105,orange,'leg'+suf)
 box('Ivory sole'+suf,(x,-.09,.075),(.47,.72,.13),.055,white,'leg'+suf)
 box('Ivory toe'+suf,(x,-.32,.20),(.42,.27,.24),.09,white,'leg'+suf)
 for j in range(3):box('Shoelace'+suf+str(j),(x,-.12+j*.075,.385),(.25,.035,.025),.012,white,'leg'+suf)
 # Headphones sit around neck
 ell('Headphone cushion'+suf,(side*.42,-.06,2.02),(.135,.16,.15),black,'torso')
 torus('Headphone orange ring'+suf,(side*.42,-.214,2.02),.107,.026,orange,'torso')
 badge('Headphone flash'+suf,(side*.42,-.246,2.02),.69,gold,'torso')
box('Rounded charcoal head',(0,0,2.57),(1.0,.87,.91),.17,skin,'head')
# Spiky swept hair, graphite tufts and goggles
ell('Hair cap',(0,.08,2.94),(.51,.43,.27),hair,'head')
for i,(x,y,z,rx,rz) in enumerate([(-.42,-.03,2.92,-.25,-.6),(-.28,-.20,3.04,-.2,-.8),(-.08,-.14,3.12,.1,-.75),(.16,-.12,3.13,.25,-.5),(.35,-.01,3.01,.25,.45),(-.35,.22,3.09,.1,-.55),(.15,.28,3.10,.3,.45),(.38,.16,2.94,.15,.4)]):
 o=ell('Swept hair lock %02d'%i,(x,y,z),(.17,.25,.29),hair2 if i%3==0 else hair,'head');o.rotation_euler=(rx,rz,0)
tube('Goggle band',[(-.46,-.16,3.03),(-.26,-.28,3.07),(0,-.32,3.12),(.26,-.28,3.07),(.46,-.16,3.03)],.055,black,'head')
for x in [-.22,.22]:
 ell('Goggle lens',(x,-.36,3.11),(.177,.062,.113),lens,'head')
 torus('Goggle frame',(x,-.403,3.11),.148,.034,orange,'head',scale=(1,.66,1))
# rig: root plus 6 R6 body bones
ad=b.data.armatures.new('Original R6 armature');rig=b.data.objects.new('FANTASY_R6_RIG',ad);rigcol.objects.link(rig);b.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=True
b.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,p=None):
 q=ad.edit_bones.new(n);q.head=h;q.tail=t
 if p:q.parent=ad.edit_bones[p]
bone('root',(0,0,0),(0,0,.25));bone('torso',(0,0,1.26),(0,0,2.08),'root');bone('head',(0,0,2.08),(0,0,3.02),'torso')
for side in [-1,1]:
 suf='.L' if side==1 else '.R';bone('arm'+suf,(side*.64,0,2.06),(side*.64,0,1.14),'torso');bone('leg'+suf,(side*.244,0,1.25),(side*.244,0,.09),'torso')
b.ops.object.mode_set(mode='OBJECT');b.context.view_layer.update()
for o,n in bindings:
 world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=n;o.matrix_world=world
# stepped face atlas: separate packed image planes, driven hide_render/hide_viewport
states=['neutral','speak_a','speak_o','shock','grit','sad','angry','happy']
rig['face_state']=0;rig.id_properties_ui('face_state').update(min=0,max=len(states)-1,description='0 neutral, 1 A, 2 O, 3 shock, 4 grit, 5 sad, 6 angry, 7 happy')
for i,name in enumerate(states):
 me=b.data.meshes.new('Face '+name);me.from_pydata([(-.405,-.443,2.15),(.405,-.443,2.15),(.405,-.443,2.83),(-.405,-.443,2.83)],[],[(0,1,2,3)])
 uv=me.uv_layers.new();coords=[(0,0),(1,0),(1,1),(0,1)]
 for loop in me.loops:uv.data[loop.index].uv=coords[loop.vertex_index]
 o=b.data.objects.new('FACE | '+name,me);hero.objects.link(o)
 m=b.data.materials.new('Decal '+name);m.use_nodes=True;nodes=m.node_tree.nodes;nodes.clear();im=nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(out/'faces'/f'{name}.png'));im.image.pack()
 tr=nodes.new('ShaderNodeBsdfTransparent');em=nodes.new('ShaderNodeEmission');mx=nodes.new('ShaderNodeMixShader');op=nodes.new('ShaderNodeOutputMaterial')
 links=m.node_tree.links;links.new(im.outputs['Color'],em.inputs['Color']);links.new(im.outputs['Alpha'],mx.inputs[0]);links.new(tr.outputs[0],mx.inputs[1]);links.new(em.outputs[0],mx.inputs[2]);links.new(mx.outputs[0],op.inputs['Surface'])
 me.materials.append(m);world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone='head';o.matrix_world=world
 for attr in ['hide_render','hide_viewport']:
  d=o.driver_add(attr).driver;d.type='SCRIPTED';d.expression=f'state != {i}';v=d.variables.new();v.name='state';v.targets[0].id=rig;v.targets[0].data_path='["face_state"]'
for q in rig.pose.bones:q.rotation_mode='XYZ'
# create reusable actions, all poses keyed explicitly
rig.animation_data_create()
def pose(f,root=(0,0,0),a=0,l=0,head=0,face=0,arms=None,legs=None,tilt=0):
 for q in rig.pose.bones:
  q.location=(0,0,0);q.rotation_euler=(0,0,0);q.scale=(1,1,1)
 q=rig.pose.bones['root'];q.location=q.bone.matrix_local.to_3x3().inverted()@Vector(root)
 rig.pose.bones['torso'].rotation_euler.x=tilt;rig.pose.bones['head'].rotation_euler.z=head
 for i,suf in enumerate(['.L','.R']):
  rig.pose.bones['arm'+suf].rotation_euler.x=(arms[i] if arms else a*(-1)**i)
  rig.pose.bones['leg'+suf].rotation_euler.x=(legs[i] if legs else l*(-1)**i)
 for q in rig.pose.bones:
  q.keyframe_insert('location',frame=f,group=q.name);q.keyframe_insert('rotation_euler',frame=f,group=q.name)
 rig['face_state']=face;rig.keyframe_insert(data_path='["face_state"]',frame=f,group='Face')
def action(n,frames,fn):
 ac=b.data.actions.new('R6 | '+n);ac.use_fake_user=True;rig.animation_data.action=ac
 for f in range(1,frames+1):fn(f,(f-1)/max(1,frames-1))
 # face must be constant; body linear at baked 30 FPS
 for fc in ac.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='["face_state"]' else 'LINEAR'
 rig.animation_data.action=None;return ac
def gait(f,t,run=False):
 p=2*pi*t;v=sin(p);pose(f,(0,0,.04*abs(v)),a=.6*v,l=(.58 if run else .35)*v,tilt=.10 if run else .025)
action('Idle',60,lambda f,t:pose(f,(0,0,.012*sin(2*pi*t)),head=.05*sin(2*pi*t)))
action('Walk',30,gait);action('Run',24,lambda f,t:gait(f,t,True))
action('Jump',45,lambda f,t:pose(f,(0,0,.85*sin(pi*t)**2),arms=(1.3*sin(pi*t),1.3*sin(pi*t)),legs=(.36*sin(pi*t),-.27*sin(pi*t)),face=3 if .2<t<.8 else 0))
action('Cheer',60,lambda f,t:pose(f,arms=(2.6*sin(pi*t),2.6*sin(pi*t)),face=7))
action('Kneel',45,lambda f,t:pose(f,(0,.0,-.40*sin(pi*t)**2),legs=(.82*sin(pi*t),-.55*sin(pi*t)),arms=(.7*sin(pi*t),.7*sin(pi*t)),face=5))
action('Glide',60,lambda f,t:pose(f,(0,-1.5*t,.75*sin(pi*t)),arms=(1.25,1.25),legs=(.15,-.15),tilt=.5,face=7))
action('Land',36,lambda f,t:pose(f,(0,0,.5*(1-t)**2),legs=(.25*sin(pi*t),-.25*sin(pi*t)),arms=(.3,.3)))
def demo(f,t):
 sec=(f-1)/30
 if sec<3:
  p=2*pi*sec;v=sin(p);pose(f,(0,1.0-.55*sec,.055*abs(v)),a=.53*v,l=.36*v)
 elif sec<5:
  u=(sec-3)/2;pose(f,(0,-.65,.8*sin(pi*u)**2),arms=(1.2*sin(pi*u),1.2*sin(pi*u)),legs=(.4*sin(pi*u),-.27*sin(pi*u)),face=3 if .12<u<.86 else 0)
 elif sec<7:
  u=(sec-5)/2;pose(f,(0,-.65,0),arms=(2.5*sin(pi*u),2.5*sin(pi*u)),face=7)
 else:
  u=sec-7;pose(f,(0,-.65,0),head=.09*sin(2*pi*u/3),arms=(.28*sin(pi*u),-.18),face=[0,1,2,1,0,3,7,6,5,4][min(9,int(u*10/3))])
demoac=action('10s Demo',300,demo)
rig.animation_data.action=None;pose(1);rig.animation_data.action=None;rig['face_state']=0
# remove temporary action created by pose; preserve demo and named actions.
for ac in list(b.data.actions):
 if not ac.name.startswith('R6 | '):b.data.actions.remove(ac)
# studio
box('Studio stage',(0,0,-.11),(200,200,.1),0,floor,None,stage)
w=b.data.worlds.new('Studio ambient');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.18,.26,.37,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45;s.world=w
def light(n,p,color,power,size):
 d=b.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.size=size;o=b.data.objects.new(n,d);stage.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,1.6))-o.location).to_track_quat('-Z','Y').to_euler()
light('Warm key',(-3,-5,6),(1,.82,.65),500,4);light('Cool fill',(4,-3,4),(.64,.84,1),380,3);light('Warm rim',(2,4,5),(1,.52,.22),750,3)
cd=b.data.cameras.new('Camera');cam=b.data.objects.new('Camera',cd);stage.objects.link(cam);s.camera=cam;cd.type='ORTHO';cd.ortho_scale=5.4
def camera(p,target=(0,0,1.65)):
 cam.location=p;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
cd.ortho_scale=6.4
for f in range(1,301):
 u=max(0,min(1,(f-91)/60));lift=.8*sin(pi*u)**2
 camera((3,-8,2.8+lift),(0,0,1.7+lift));cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
rig.animation_data.action=demoac;s.frame_set(1)
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
if (out/'Fantasy-Hero.blend').exists():raise FileExistsError('Choose a fresh FANTASY_OUTPUT to preserve the master')
b.ops.wm.save_as_mainfile(filepath=str(out/'Fantasy-Hero.blend'))
if '--build-only' in sys.argv:sys.exit(0)
# stills, use EEVEE if supported, fallback caller can specify CPU Cycles
if '--cycles' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False
cam.animation_data_clear();cd.ortho_scale=5.4
s.render.resolution_x=960;s.render.resolution_y=720
rig.animation_data.action=None
for q in rig.pose.bones:q.location=(0,0,0);q.rotation_euler=(0,0,0)
rig['face_state']=0;rig.update_tag();b.context.view_layer.update()
for n,pos in [('front',(0,-8,2.6)),('three-quarter',(4,-8,3.2)),('back',(3,8,3.1))]:
 camera(pos);s.render.filepath=str(out/f'Fantasy-{n}.png');b.ops.render.render(write_still=True)
