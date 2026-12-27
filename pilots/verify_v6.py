"""Verify V6 did not change V5 motion, framing, facial materials or timing."""
import bpy as b, sys, hashlib
from pathlib import Path
from struct import pack

src,dst=map(Path,sys.argv[-2:])
def snapshot(path,actor):
    b.ops.wm.open_mainfile(filepath=str(path.resolve()))
    s=b.context.scene;r=s.objects[actor];cam=s.camera
    h=hashlib.sha256()
    objects=sorted(s.objects,key=lambda o:o.name)
    def matrix(m):
        h.update(pack('16d',*(v for row in m for v in row)))
    for f in range(s.frame_start,s.frame_end+1):
        s.frame_set(f)
        for ob in objects:
            matrix(ob.matrix_world)
        for p in r.pose.bones:
            matrix(p.matrix)
        for k in s.objects['Mouth'].data.shape_keys.key_blocks:
            h.update(pack('d',k.value))
        h.update(pack('2d',cam.data.ortho_scale,cam.data.lens))
    protected={}
    for ob in objects:
        if ob.name.split('.')[0] in ('Face','Eye','Iris','Brow','Glint','Freckle','Mouth','Hair clip','Reflector','Fault','Online','Insert','Window light','Photo','Label','Chime','Bubble'):
            protected[ob.name]=[(sl.material.name if sl.material else None) for sl in ob.material_slots]
    return {'pose_and_camera':h.hexdigest(),'protected':protected,
            'objects':[o.name for o in objects],
            'markers':sorted((m.frame,m.name) for m in s.timeline_markers),
            'actions':sorted(a.name for a in b.data.actions),
            'frame_range':[s.frame_start,s.frame_end,s.render.fps],
            'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
            'dialogue_source':s.get('dialogue_source'),'lip_alignment':s.get('lip_alignment'),
            'packed_sounds':sum(bool(a.packed_file) for a in b.data.sounds)}
for actor in ('Pip','Nori'):
    old=snapshot(src/(actor+'-V5.blend'),actor)
    new=snapshot(dst/(actor+'-V6.blend'),actor)
    for key in old:assert old[key]==new[key],(actor,key)
    assert new['frame_range']==[1,480,30]
    assert new['resolution']==[1920,1080,100]
    assert b.context.scene.render.engine.startswith('BLENDER_EEVEE')
    assert new['packed_sounds']>0
    print(actor,'all 480 object transforms, bone matrices, facial motion, cameras, protected material assignments and packed audio metadata unchanged')
