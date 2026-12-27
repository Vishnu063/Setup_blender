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
                val=o.data.shape_keys.key_blocks['Open'].value
                for row in range(3):mat[row][2]*=1+2*val
            out.write(struct.pack('12f',*(list(mat[0]/scale)+list(mat[1]/scale)+list(mat[2]))))
