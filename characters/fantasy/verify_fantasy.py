import os
import bpy as b,json
from pathlib import Path
from mathutils import Vector
p=Path(os.environ.get('FANTASY_OUTPUT', 'private/characters/fantasy')).resolve();r=b.data.objects['FANTASY_R6_RIG'];s=b.context.scene
assert len(r.data.bones)==7
faces=[o for o in s.objects if o.name.startswith('FACE | ')]
assert len(faces)==8
assert all(o.parent==r and o.parent_bone=='head' and o.data.materials[0].node_tree.nodes.get('Image Texture').image.packed_file for o in faces)
r.animation_data.action=None
states=['neutral','speak_a','speak_o','shock','grit','sad','angry','happy']
for i,n in enumerate(states):
 r['face_state']=i;r.update_tag();b.context.view_layer.update()
 vis=[o.name for o in faces if not o.hide_render]
 assert vis==['FACE | '+n],(i,vis)
actions={}
for ac in b.data.actions:
 if not ac.name.startswith('R6 | '):continue
 r.animation_data.action=ac
 assert all(k.interpolation=='CONSTANT' for fc in ac.fcurves if fc.data_path=='["face_state"]' for k in fc.keyframe_points)
 start,end=map(int,ac.frame_range);s.frame_set(start);v=[q.matrix.copy() for q in r.pose.bones];motion=0
 for f in range(start,end+1,max(1,(end-start)//12)):
  s.frame_set(f)
  motion=max(motion,max(sum(abs(a[i][j]-q.matrix[i][j]) for i in range(4) for j in range(4)) for a,q in zip(v,r.pose.bones)))
 assert motion>.001,(ac.name,motion)
 actions[ac.name]={'frames':end-start+1,'motion_delta':motion}
assert len(actions)==9
assert actions['R6 | 10s Demo']['frames']==300
parts=[o for o in s.objects if o.parent==r and o.parent_type=='BONE']
assert all(o.parent_bone in r.data.bones for o in parts)
report={'bones':len(r.data.bones),'rigid_body_bones':6,'bone_parented_parts':len(parts),'expressions':states,'packed_face_textures':len(faces),'action_checks':actions,'face_interpolation':'CONSTANT','driver_switches_verified':True,'frame_count':300,'fps':s.render.fps,'saved_engine':s.render.engine,'limitations':'Rigid R6 limbs; no IK, no automatic phoneme alignment or root-foot-lock solver. Studio test only.'}
(p/'rig-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
