"""Build a genuine editable Blender armature with rigid 2D textured cutout sprites.
Run: blender -b -Y --python-exit-code 1 -P build_blender.py
All illustration planes lie in the XY viewing plane, with tiny Z ordering only.
"""
import bpy, json, math, os, sys
from mathutils import Matrix,Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent;ASSET=ROOT/'assets';OUT=ROOT/'deliverables';OUT.mkdir(exist_ok=True)
DIMS={'head_neutral':(224,234,.5,.95),'head_shock':(224,234,.5,.95),'head_determined':(224,234,.5,.95),'torso':(162,192,.5,.87),'upper_arm':(60,116,.5,.11),'forearm':(50,106,.5,.09),'hand_open':(40,63,.47,.11),'hand_grip':(44,58,.45,.10),'thigh':(69,132,.5,.09),'shin':(59,128,.5,.09),'shoe':(91,65,.27,.10),'backpack':(103,107,.51,.12)}
data=json.loads((ASSET/'action_data.json').read_text())
names=['Far_Thigh','Far_Shin','Far_Shoe','Near_Thigh','Near_Shin','Near_Shoe','Far_UpperArm','Far_Forearm','Far_Hand','Backpack','Torso','Near_UpperArm','Near_Forearm','Near_Hand','Head']
parents=['Root','Far_Thigh','Far_Shin','Root','Near_Thigh','Near_Shin','Torso','Far_UpperArm','Far_Forearm','Torso','Root','Torso','Near_UpperArm','Near_Forearm','Torso']
rest=dict(zip(names,data['rest']));z={n: .02*(i+1) for i,n in enumerate(names)}
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE_NEXT';s.render.fps=30;s.frame_start=1;s.frame_end=61
s.render.resolution_x=1080;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.world=bpy.data.worlds.new('Illustration Studio');s.world.color=(.06,.08,.12)
rigdata=bpy.data.armatures.new('Nori_2D_Skeleton');rig=bpy.data.objects.new('Nori_2D_Armature',rigdata);s.collection.objects.link(rig);rig.show_in_front=True
rigdata.display_type='OCTAHEDRAL'
rig['face_index']=0;rig.id_properties_ui('face_index').update(min=0,max=2,description='0 neutral, 1 shock, 2 determined')
rig['far_grip']=0;rig['near_grip']=0
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
root=rigdata.edit_bones.new('Root');root.head=(0,0,0);root.tail=(0,.5,0);root.use_deform=False;root.align_roll(Vector((0,0,1)))
def xyz(p):return Vector((p['x']/100.,-p['y']/100.,0))
for n in names:
 p=rest[n];b=rigdata.edit_bones.new(n);b.head=xyz(p)
 if n.endswith('Thigh'): nxt=n.replace('Thigh','Shin')
 elif n.endswith('Shin'):nxt=n.replace('Shin','Shoe')
 elif n.endswith('UpperArm'):nxt=n.replace('UpperArm','Forearm')
 elif n.endswith('Forearm'):nxt=n.replace('Forearm','Hand')
 else:nxt=None
 if nxt:b.tail=xyz(rest[nxt])
 else:
  a=math.radians(p['rot']);direc=Vector((math.sin(a),-math.cos(a),0))
  if n in ('Head','Torso','Backpack'):direc=-direc
  if 'Shoe' in n:direc=Vector((1,0,0))
  b.tail=b.head+direc*(.65 if n=='Head' else .45)
 b.align_roll(Vector((0,0,1)))
for n,par in zip(names,parents):rigdata.edit_bones[n].parent=rigdata.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
def material(name):
 m=bpy.data.materials.new('Drawn_'+name);m.use_nodes=True
 if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
 nt=m.node_tree;nt.nodes.clear()
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ASSET/'sprites'/f'{name}.png'),check_existing=True);tex.image.alpha_mode='STRAIGHT';tex.interpolation='Linear'
 trans=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');mix=nt.nodes.new('ShaderNodeMixShader');out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(tex.outputs['Color'],em.inputs['Color']);nt.links.new(tex.outputs['Alpha'],mix.inputs[0]);nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface']);return m
mats={}
def sprite(n,art,property_name=None,visible_value=0):
 p=rest[n];w,h,ax,ay=DIMS[art];ang=math.radians(p['rot']);co=math.cos(ang);si=math.sin(ang)
 pos=[]
 for u,v in [(0,0),(1,0),(1,1),(0,1)]:
  x=(u-ax)*w;y=(v-ay)*h
  pos.append(((p['x']+co*x+si*y)/100.,-(p['y']-si*x+co*y)/100.,z[n]))
 mesh=bpy.data.meshes.new('Illustration_'+n+'_'+art);mesh.from_pydata(pos,[],[(0,3,2,1)]);mesh.update()
 uv=mesh.uv_layers.new(name='ArtworkUV')
 mapping={0:(0,1),1:(1,1),2:(1,0),3:(0,0)}
 for poly in mesh.polygons:
  for li in poly.loop_indices:uv.data[li].uv=mapping[mesh.loops[li].vertex_index]
 obj=bpy.data.objects.new(n+'__'+art,mesh);s.collection.objects.link(obj)
 if art not in mats:mats[art]=material(art)
 mesh.materials.append(mats[art]);g=obj.vertex_groups.new(name=n);g.add(list(range(4)),1,'REPLACE')
 mod=obj.modifiers.new('Rigid 2D bone binding','ARMATURE');mod.object=rig
 # Direct rigid vertex binding, not a model or extruded 3D geometry.
 if property_name:
  for prop in ('hide_render','hide_viewport'):
   drv=obj.driver_add(prop).driver;drv.type='SCRIPTED';v=drv.variables.new();v.name='state';v.targets[0].id=rig;v.targets[0].data_path='["'+property_name+'"]';drv.expression=f'state != {visible_value}'
 return obj
for n in names:
 art=rest[n]['name']
 if n=='Head':
  for q,k in enumerate(('head_neutral','head_shock','head_determined')):sprite(n,k,'face_index',q)
 elif n.endswith('Hand'):
  prop='far_grip' if n.startswith('Far') else 'near_grip';sprite(n,'hand_open',prop,0);sprite(n,'hand_grip',prop,1)
 else:sprite(n,art)
# Key authored planar poses into actual armature actions. Absolute pose matrices are
# mapped into each bone's local transform so the hierarchy remains editable.
rig.animation_data_create()
order=['Torso','Far_Thigh','Far_Shin','Far_Shoe','Near_Thigh','Near_Shin','Near_Shoe','Far_UpperArm','Far_Forearm','Far_Hand','Backpack','Near_UpperArm','Near_Forearm','Near_Hand','Head']
def action(n,samples):
 a=bpy.data.actions.new('Nori2D_'+n);a.use_fake_user=True;rig.animation_data.action=a
 for pb in rig.pose.bones:pb.rotation_mode='XYZ';pb.matrix_basis=Matrix.Identity(4)
 for sam in samples:
  fr=sam['frame'];s.frame_set(fr);pp=dict(zip(names,sam['pieces']))
  rt=rig.pose.bones['Root'];rt.location=(sam['root'][0]/100.,-sam['root'][1]/100.,0);rt.rotation_euler=(0,0,0)
  rt.keyframe_insert(data_path='location',frame=fr,group='Root');bpy.context.view_layer.update()
  for bname in order:
   pb=rig.pose.bones[bname];p=pp[bname];r=rest[bname];ang=math.radians(p['rot']-r['rot'])
   dst=Matrix.Translation(xyz(p)) @ Matrix.Rotation(ang,4,'Z') @ Matrix.Translation(-xyz(r)) @ rigdata.bones[bname].matrix_local
   pb.matrix=dst;bpy.context.view_layer.update()
   pb.keyframe_insert(data_path='location',frame=fr,group=bname);pb.keyframe_insert(data_path='rotation_euler',frame=fr,group=bname);pb.keyframe_insert(data_path='scale',frame=fr,group=bname)
  rig['face_index']={'head_neutral':0,'head_shock':1,'head_determined':2}[pp['Head']['name']]
  rig['far_grip']=int(pp['Far_Hand']['name']=='hand_grip');rig['near_grip']=int(pp['Near_Hand']['name']=='hand_grip')
  for attr in ('face_index','far_grip','near_grip'):rig.keyframe_insert(data_path=f'["{attr}"]',frame=fr)
 for f in a.fcurves:
  for k in f.keyframe_points:k.interpolation='CONSTANT' if f.data_path in ('["face_index"]','["far_grip"]','["near_grip"]') else 'LINEAR'
 return a
acts={n:action(n,l) for n,l in data['actions'].items()}
rig.animation_data.action=acts['Idle'];s.frame_set(1)
# Orthographic camera normal to the illustration plane. No perspective or 3D lights.
camd=bpy.data.cameras.new('Orthographic_2D');cam=bpy.data.objects.new('Orthographic_2D',camd);s.collection.objects.link(cam)
cam.location=(0,.53,12);cam.rotation_euler=(0,0,0);camd.type='ORTHO';camd.ortho_scale=7.6;s.camera=cam
# Flat solid colored backing (not part of the puppet).
mesh=bpy.data.meshes.new('Studio2D_Backdrop');mesh.from_pydata([(-8,-8,-.4),(8,-8,-.4),(8,8,-.4),(-8,8,-.4)],[],[(0,1,2,3)]);mesh.update()
back=bpy.data.objects.new('Studio2D_Backdrop',mesh);s.collection.objects.link(back)
mat=bpy.data.materials.new('Warm Slate');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.08,.12,.16,1);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0]);mesh.materials.append(mat)
# Show the 2D puppet and controls directly in camera view when opened.
for workspace in bpy.data.workspaces:
 for screen in workspace.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
bpy.ops.file.pack_all();bpy.context.view_layer.objects.active=rig
for obj in bpy.context.selected_objects:obj.select_set(False)
rig.select_set(True)
s.render.filepath=str(OUT/'Nori-2D-Rig-Preview.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Nori-2D-Master.blend'))
# Independently verify the actual animated Blender bone positions and packed sprite assets.
rep={'bones':len(rigdata.bones),'sprite_meshes':sum(o.name.startswith(tuple(names)) and o.type=='MESH' for o in s.objects),'actions':{},'packed_images':sum(bool(i.packed_file) for i in bpy.data.images if i.source=='FILE')}
for n,a in acts.items():
 rig.animation_data.action=a;s.frame_set(1);bpy.context.view_layer.update();p1=rig.pose.bones['Near_Hand'].head.copy()
 s.frame_set(max(2,int(a.frame_range[1])));bpy.context.view_layer.update();p2=rig.pose.bones['Near_Hand'].head.copy()
 rep['actions'][n]={'frames':list(a.frame_range),'hand_delta':float((p2-p1).length),'fcurves':len(a.fcurves)}
# Restore approval pose for native rendered preview.
rig.animation_data.action=acts['Idle'];s.frame_set(1);bpy.context.view_layer.update()
(OUT/'rig_report.json').write_text(json.dumps(rep,indent=2))
print('RIG_REPORT',rep,flush=True)
if '--render-preview' in sys.argv:
 if '--cpu-preview' in sys.argv:
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.transparent_max_bounces=32
 bpy.ops.render.render(write_still=True)
