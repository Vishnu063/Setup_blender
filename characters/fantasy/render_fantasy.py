import os
import bpy as b,sys,json
from pathlib import Path
from mathutils import Vector
from math import sin,pi
p=Path(os.environ.get('FANTASY_OUTPUT', 'private/characters/fantasy')).resolve();s=b.context.scene;rig=b.data.objects['FANTASY_R6_RIG'];cam=s.camera
cam.animation_data_clear()
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=2;s.render.threads_mode='FIXED';s.render.threads=8
def camera(pos,target=(0,0,1.65),scale=4.0):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
def rest():
 rig.animation_data.action=None
 for q in rig.pose.bones:q.location=(0,0,0);q.rotation_euler=(0,0,0)
 rig['face_state']=0;rig.update_tag();b.context.view_layer.update()
if '--stills' in sys.argv:
 rest();s.render.resolution_x=680;s.render.resolution_y=740
 for name,pos in [('front',(0,-8,2.6)),('three-quarter',(4,-8,3.2)),('back',(3,8,3.1))]:
  camera(pos,scale=3.65);s.render.filepath=str(p/f'Fantasy-{name}.png');b.ops.render.render(write_still=True)
 rig.animation_data.action=b.data.actions['R6 | 10s Demo'];s.frame_set(175);camera((2,-8,3.1),(0,-.65,1.65),4.1);s.render.filepath=str(p/'Fantasy-cheer.png');b.ops.render.render(write_still=True)
else:
 s.render.resolution_x=640;s.render.resolution_y=360;s.cycles.samples=2;s.cycles.use_adaptive_sampling=False;s.render.use_persistent_data=True
 rig.animation_data.action=b.data.actions['R6 | 10s Demo']
 camera((3,-8,2.8),(0,0,1.7),6.1)
 frames=p/'frames';frames.mkdir(exist_ok=True)
 for f in range(1,301):
  s.frame_set(f);u=max(0,min(1,(f-91)/60));lift=.8*sin(pi*u)**2;camera((3,-8,2.8+lift),(0,0,1.7+lift),6.1);s.render.filepath=str(frames/f'{f:04}.png')
  if not Path(s.render.filepath).exists():b.ops.render.render(write_still=True)
