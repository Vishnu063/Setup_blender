"""Compare V4/V5 source scene invariants; launch in background Blender."""
import bpy as b,sys,hashlib,json
from pathlib import Path
from struct import pack
src,dst=map(Path,sys.argv[-2:])
def snapshot(path,h):
 b.ops.wm.open_mainfile(filepath=str(path.resolve()))
 s=b.context.scene;r=s.objects[h];digest=hashlib.sha256()
 # Evaluate every rig pose, including bone-parented face parts and detached shoe targets.
 tracked=sorted([o for o in s.objects if o==r or o.parent==r or o.name.startswith('V4 foot ')],key=lambda o:o.name)
 def mat(m):digest.update(pack('16d',*(v for row in m for v in row)))
 for f in range(1,481):
  s.frame_set(f);mat(r.matrix_world)
  for p in r.pose.bones:mat(p.matrix)
  for o in tracked:mat(o.matrix_world)
  for k in s.objects['Mouth'].data.shape_keys.key_blocks:digest.update(pack('d',k.value))
 return {'frame_range':[s.frame_start,s.frame_end], 'fps':s.render.fps,
    'bones':len(r.pose.bones),'tracked_objects':[o.name for o in tracked],
    'motion_digest':digest.hexdigest(),'dialogue_source':s.get('dialogue_source'),
    'lip_alignment':s.get('lip_alignment'),
    'markers':sorted((m.frame,m.name) for m in s.timeline_markers),
    'actions':sorted(a.name for a in b.data.actions),'packed_sounds':sum(bool(a.packed_file) for a in b.data.sounds)}
for h in ('Pip','Nori'):
 old=snapshot(src/(h+'-V4.blend'),h);new=snapshot(dst/(h+'-V5.blend'),h)
 # Camera-only revisions are permitted to create/extend camera animation.
 for field in old:
  if field=='actions':
   assert set(old[field])<=set(new[field]),field
  else:assert old[field]==new[field],(h,field)
 assert new['packed_sounds']>0
 assert (b.context.scene.render.resolution_x,b.context.scene.render.resolution_y)==(1920,1080)
 print(h,'480 evaluated pose frames, facial motion, markers and packed audio unchanged')
