import bpy as b,numpy as np,sys,struct
s=b.context.scene
dest,frames=sys.argv[-2:]
choose=range(s.frame_start,s.frame_end+1) if frames=='all' else [int(q) for q in frames.split(',')]
s.frame_set(1);deps=b.context.evaluated_depsgraph_get()
obs=[o for o in s.objects if o.type in ('MESH','FONT')]
with open(dest,'wb') as out:
    out.write(struct.pack('i',len(obs)))
    for ob in obs:
        o=ob.evaluated_get(deps);me=o.to_mesh();me.calc_loop_triangles()
        v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v)
        f=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',f)
        rgb=[255*max(0,1.055*c**(1/2.4)-.055) for c in ob.active_material.diffuse_color[:3]]
        out.write(struct.pack('ii3f',len(v)//3,len(f)//3,*rgb));out.write(v.tobytes());out.write(f.tobytes());o.to_mesh_clear()
    for i in choose:
        s.frame_set(i);cam=s.camera;view=cam.matrix_world.inverted();scale=cam.data.ortho_scale
        for o in obs:
            mat=view@o.matrix_world
            if o.name=='Mouth':
                keys=o.data.shape_keys.key_blocks
                if keys.get('Viseme A'):
                    # Approximate the V4 native shape-key geometry in the fast rigid preview.
                    dims={'A':(.98,.55),'B':(1.13,1.18),'C':(1.04,2.35),'D':(.99,3.20),'E':(.66,2.72),'F':(.52,1.65),'G':(1.03,.85),'H':(1.10,1.65),'X':(1,1)}
                    sx=1+sum((p[0]-1)*keys['Viseme '+c].value for c,p in dims.items())
                    sz=1+sum((p[1]-1)*keys['Viseme '+c].value for c,p in dims.items())
                    for row in range(3):mat[row][0]*=sx;mat[row][2]*=sz
                else:
                    val=keys['Open'].value
                    for row in range(3):mat[row][2]*=1+2*val
            out.write(struct.pack('12f',*(list(mat[0]/scale)+list(mat[1]/scale)+list(mat[2]))))
