"""Build an editable 2D puppet on depth-separated layers in a new Blender process."""
import bpy, sys, json, random, math
from math import sin, cos, pi
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import gait, joint, ease

root=Path(sys.argv[-1])
job=json.loads((root/'job.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Shot_'+root.name
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=2
sc.cycles.use_denoising=False
sc.view_settings.view_transform='Standard'
sc.render.fps=24
sc.frame_end=job['seconds']*24
sc.render.resolution_percentage=100
sc.render.resolution_x=job['height']*16//9
sc.render.resolution_y=job['height']
sc.render.filepath=str(root/'frame_')
sc.render.image_settings.file_format='PNG'
random.seed(11)
park=job['location']=='park'
ink='14172b'
gold=job.get('hoodie','f9b521')
mats={}
def shape(name,points,y,col,x=0,z=0):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(a,0,b) for a,b in points],[],[list(range(len(points)))])
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(ob)
    ob.location=(x,y,z)
    if col not in mats:
        mat=bpy.data.materials.new(col)
        mat.use_nodes=True
        nt=mat.node_tree
        em=nt.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(col))+(1,)
        nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
        mats[col]=mat
    mesh.materials.append(mats[col])
    return ob

def rect(x,z,w,h,y,c,name='Set'):
    return shape(name,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],y,c,x,z)
def oval(x,z,w,h,y,c,name='Detail'):
    return shape(name,[(w*cos(i*pi/48),h*sin(i*pi/48)) for i in range(96)],y,c,x,z)
def key(ob,x,z,angle=0,sx=1,sz=1):
    ob.location.x=x
    ob.location.z=z
    ob.rotation_euler.y=angle
    ob.scale=(sx,1,sz)
    for prop in ('location','rotation_euler','scale'):
        ob.keyframe_insert(data_path=prop,frame=f)

cam=bpy.data.cameras.new('Tracking lens')
sc.camera=co=bpy.data.objects.new('Camera',cam)
sc.collection.objects.link(co)
co.rotation_euler.x=pi/2
cam.lens=50
comic_mode=job.get('comic',False)
if comic_mode:
    import comic
    comic.arena(rect,oval,shape)
    rain=[]
    sc.cycles.samples=4 if job['height']<=360 else 12
    cam.dof.use_dof=True
    cam.dof.aperture_fstop=2.4
else:
    rect(5,2,80,35,16,'abdede' if park else '1b304e')
    oval(4,4,1,1,12,'ffda84' if park else 'e1eeee')
    for i in range(-12,28):
        h=random.uniform(1.6,4)
        rect(i,h/2-1,.96,h,8,'75ac9b' if park else '284461')
        if park:
            oval(i,1,.98,.8,7,'659988')
        else:
            for k in range(4):
                rect(i-.19,k*.36-.5,.15,.18,7.9,random.choice(['526985','edb869']))
    for i in range(-4,10):
        a=i*2.6
        if park:
            rect(a,1,.17,3,3,'765347')
            for j in range(3):
                oval(a+.38*(j-1),2.1+.4*(j%2),.68,.73,2.9-.01*j,['38766a','459377','77af70'][j])
        else:
            rect(a,.91,.045,2.4,3,ink)
            oval(a,2.13,.11,.16,2.9,'ffd890')
            rect(a,0,2.61,.09,2.8,ink)
    rect(6,-2,55,4.45,1,'b5b97b' if park else '425671')
    for i in range(-20,50):
        rect(.47*i,-.32,.014,1, .92,'99996a' if park else '344661')
    for i in range(-3,10):
        rect(i*2,-.63,.09,1,-1.4,'486854' if park else ink)
    rect(6,-.19,45,.055,-1.45,'486854' if park else ink)
    rain=[] if park else [(rect(0,0,.006,.085,-.7,'97cbdf','Rain'),random.uniform(-4,17),random.random()*4) for _ in range(90)]
shadow=oval(0,0,.42,.044,.1,'aa5d44' if comic_mode else ('75865c' if park else '29394e'),'Shadow')
legs=[]
arms=[]
for i in range(2):
    y=-.035*i
    legs.append((rect(0,0,.143,1,y,'202947','Thigh'),rect(0,0,.134,1,y-.002,'273453','Shin'),oval(0,0,.071,.072,y-.003,'273453','Knee'),oval(0,0,.133,.062,y-.006,ink,'Shoe')))
    y=-.06-.08*i
    arms.append([rect(0,0,.117,1,y,gold,'Sleeve') for _ in range(2)]+[oval(0,0,.059,.059,y-.002,gold,'Elbow'),oval(0,0,.076,.077,y-.004,ink,'Hand')])
coat=shape('Hoodie',[(-.215,-.29),(-.19,.12),(-.123,.25),(.12,.25),(.2,.14),(.22,-.29)],-.09,gold)
hood=oval(0,0,.24,.14,-.08,'db8720','Hood')
pocket=shape('Pocket',[(-.13,-.07),(-.08,.04),(.08,.04),(.13,-.07)],-.101,'df911b')
cords=[rect(0,0,.012,.136,-.12,'fff4da','Drawstring') for _ in range(2)]
rim=oval(0,0,.361,.361,-.19,'65eafa','Rim')
head=oval(0,0,.36,.36,-.2,'101426','Head')
eyes=[(oval(0,0,.071,.099,-.21,'ffffff','Eye'),oval(0,0,.028,.053,-.22,ink,'Pupil'),rect(0,0,.093,.012,-.23,'ffffff','Brow')) for _ in range(2)]
mouth=oval(0,0,.05,.016,-.24,'ffffff','Mouth')
drop=oval(0,0,.038,.059,-.25,'67ebff','Frozen drop')
def limb(o,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]
    key(o,(a[0]+b[0])/2,(a[1]+b[1])/2,math.atan2(dx,dz),1,math.hypot(dx,dz))
def paint(ob,part):
    """Bind a packed, UV-mapped drawing to its animated body part."""
    image=bpy.data.images.load(job['art'][part],check_existing=True)
    if not image.packed_file:
        image.pack()
    mat=bpy.data.materials.new('Drawing '+part)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=image
    shade=nodes.new('ShaderNodeEmission')
    transparent=nodes.new('ShaderNodeBsdfTransparent')
    mix=nodes.new('ShaderNodeMixShader')
    link(tex.outputs['Color'],shade.inputs[0])
    link(tex.outputs['Alpha'],mix.inputs[0])
    link(transparent.outputs[0],mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nodes.get('Material Output').inputs[0])
    mesh=ob.data
    x=max(abs(v.co.x) for v in mesh.vertices)
    z=max(abs(v.co.z) for v in mesh.vertices)
    if part=='head':
        x=z*image.size[0]/image.size[1]
    mesh.clear_geometry()
    mesh.from_pydata([(-x,0,-z),(x,0,-z),(x,0,z),(-x,0,z)],[],[(0,1,2,3)])
    mesh.update()
    uv=mesh.uv_layers.new()
    for loop,coord in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):
        loop.uv=coord
    mesh.materials.clear()
    mesh.materials.append(mat)

def hide(ob):
    ob.hide_render=True
    ob.hide_viewport=True

parts=job.get('art',{})
if 'background' in parts:
    plate=rect(3,2,22,12.375,6,'ffffff','Painted backdrop')
    paint(plate,'background')
if 'head' in parts:
    paint(head,'head')
    hide(rim)
    for group in eyes:
        for item in group:
            hide(item)
    if 'mouth' not in parts:
        hide(mouth)
if 'mouth' in parts:
    paint(mouth,'mouth')
if 'coat' in parts:
    paint(coat,'coat')
    for item in [hood,pocket,*cords]:
        hide(item)
for group in legs+arms:
    for ob in group:
        part=ob.name.split('.')[0].lower()
        if part in parts:
            paint(ob,part)
flying=job['action']=='fly'
effect=job.get('fx','none')
camera=job.get('camera','auto')
# Keep the pier and framing continuous across the text storyboard cuts.
origin=job.get('origin',0)
sparks=[]
if effect!='none':
    for i in range(22):
        sparks.append(oval(0,0,.012,.026,.18,'74edff' if i%3 else 'f7fffc','Mote'))
    core=oval(0,0,.039,.039,-.25,'e8ffff','Light')
    halo=oval(0,0,.062,.062,-.24,'29d9ff','Corona')
rings=[]
bubble=None
if comic_mode:
    if effect!='none':
        rings=[comic.ring('Pulse',mats[c],w) for c,w in [('29d9ff',.012),('e8ffff',.004),('29d9ff',.006)]]
    if camera=='close':
        bubble=comic.balloon(job,oval,shape,mats)
    if not parts:
        shoulders=[oval(0,0,.059,.059,-.062-.08*i,gold,'Shoulder') for i in range(2)]
    # Duplicate slightly enlarged silhouettes just behind the articulated pieces.
    outlines=[]
    if not parts:
        for ob in [coat,hood,head]+shoulders+[o for g in legs+arms for o in g]:
            border=ob.copy()
            border.data=ob.data.copy()
            sc.collection.objects.link(border)
            border.data.materials[0]=mats[ink]
            border.location.y+=.007
            outlines.append((ob,border))
    if 'head' not in parts:
        # Crescent highlights follow the head and the gaze independently.
        glints=[oval(0,0,.011,.014,-.226,'ffffff','Catchlight') for _ in eyes]
        arc=[i*.039-.9 for i in range(48)]
        edge=shape('Cool rim',[(.355*cos(a),.355*sin(a)) for a in arc]+
                   [((.355-.018*sin(i*pi/47))*cos(a),(.355-.018*sin(i*pi/47))*sin(a))
                    for i,a in reversed(list(enumerate(arc)))],-.205,'63eafd')
        shine=oval(0,0,.103,.019,-.202,'2c3046','Silk')
    if 'coat' not in parts:
        seam=shape('Fold',[(-.2,.06),(-.135,-.167),(-.088,-.14),(-.14,-.25),(.21,-.25),(.212,-.29),(-.214,-.29)],-.1,'c57220')
        welt=rect(0,0,.406,.036,-.106,'ec8c23','Ribbing')
        tips=[oval(0,0,.012,.017,-.126,'ffffff','Cord tip') for _ in cords]
    soles=[oval(0,0,.121,.013,-.078,'fff1cc','Sole') for _ in legs]
peak=0
for f in range(1,sc.frame_end+1):
    t=(f-1)/24
    x,feet,bob,swing=gait(t,job['move'],job['action'])
    lift=0
    if flying:
        travel=ease(t/job['move'])
        height=ease((t-.29)/1.18) if comic_mode else ease(t/1.15)
        lift=height*(1.65+.09*sin(3*t))
        x=min(6,job['move']*2)*travel
        bob=swing=0
        feet=[(x+side*.13-height*(.24+side*.06),lift+height*(.09+.05*side*sin(4*t))) for side in (-1,1)]
    x+=origin
    feet=[(px+origin,pz) for px,pz in feet]
    dt=t-job['move']
    turn=ease((dt-.4)/.65)-ease((dt-job['hold'])/.65)
    reach=ease((dt-job['hold'])/.85)
    if not job.get('drop',job['location']=='pier'):
        reach=0
    if effect!='none':
        beat=(.5+.5*cos(2*pi*1.22*t))**5
        power={'spark':.18,'pulse':.34+.52*beat,'burst':.3+.7*ease(t/.9)}[effect]
        px=x+.61+.047*sin(3*t)
        pz=1.37+lift+.083*cos(2*t)
        key(core,px,pz,0,.58+power,.58+power)
        key(halo,px,pz,0,.68+power,.68+power)
        for n,mote in enumerate(sparks):
            angle=2*pi*n/len(sparks)+t*.74
            r=(.64+.12*sin(4*t+n))*power
            size=.35+.62*power
            key(mote,px+r*cos(angle),pz+r*sin(angle),angle,size,size)
    key(shadow,x,0,0,1/(1+lift),1)
    if comic_mode and flying:
        # Anticipate the lift, then let the knees trail the torso.
        bob-=.07*sin(pi*min(1,t/.52))**2
    hip=.733+bob+lift
    if comic_mode and not flying and job["action"]!="run":
        hip+=.037
    for i,(a,b,k,shoe) in enumerate(legs):
        p=(x+(2*i-1)*.045,hip)
        q=(feet[i][0],feet[i][1]+.067)
        peak=max(peak,math.dist(p,q)/.8)
        j=joint(p,q,.4)
        limb(a,p,j)
        limb(b,j,q)
        key(k,*j)
        key(shoe,q[0]+.038,q[1]-.005)
        if comic_mode and 'shoe' not in parts:
            key(soles[i],q[0]+.038,q[1]-.052)
    z=hip+.225+.008*sin(4*t)
    key(coat,x,z)
    key(hood,x-.045,z+.162)
    if comic_mode and 'coat' not in parts:
        key(seam,x,z)
        key(welt,x,z-.269)
    key(pocket,x+.04*(1-turn),z-.17)
    for i,cord in enumerate(cords):
        key(cord,x+.07*(1-turn)+.067*(2*i-1),z+.07,.13*sin(t*10+i))
        if comic_mode and 'coat' not in parts:
            theta=cord.rotation_euler.y
            key(tips[i],cord.location.x-.068*sin(theta),cord.location.z-.068*cos(theta))
        a,b,k,hand=arms[i]
        side=2*i-1
        s=(x+side*(turn*.11+.04),z+.119)
        if comic_mode and not parts:
            key(shoulders[i],*s)
        end=(x+side*(.13+.25*swing+.12*turn),z-.34+.055*abs(swing))
        if flying:
            end=(s[0]+side*(.12+.38*height),s[1]-.48+.55*height+.045*sin(3*t))
        elif i:
            end=(end[0]*(1-reach)+(x+.55)*reach,end[1]+reach*.69+.09*turn*sin(t*5))
        j=joint(s,end,.31)
        if comic_mode:
            # Keep the elbow on its own side of the torso during a gesture.
            bend=1 if side>0 else -1
            if flying:
                bend=side*(1-.68*height)
            mid=((s[0]+end[0])/2,(s[1]+end[1])/2)
            j=tuple(m+bend*(v-m) for m,v in zip(mid,j))
        limb(a,s,j)
        limb(b,j,end)
        key(k,*j)
        key(hand,*end)
    reaction=math.sin(math.pi*min(1,t/1.1)) if comic_mode and camera=='close' else 0
    hz=z+.52+.037*reaction
    if comic_mode and 'head' not in parts:
        key(edge,x,hz,-.21)
        key(shine,x-.15,hz+.256,-.49)
    key(rim,x+.016*reach,hz)
    key(head,x,hz,.06*sin(3*t) if flying else 0)
    gaze=ease((dt-.25)/.5)-ease((dt-job['hold']+.14)/.5)
    blink=max(.055,min(1,abs((t+(.14 if comic_mode and camera=='close' else .6))%3.15-1.575)*10))
    for i,(white,pupil,brow) in enumerate(eyes):
        ex=x+.158*(1-turn)+(2*i-1)*(.085+.028*turn)
        key(white,ex,hz+.025,0,1,blink)
        key(pupil,ex+.026*(1-gaze),hz+.026,0,1,blink)
        key(brow,ex,hz+.168+.024*turn+.029*reaction,.14*(2*i-1)+.25*reaction)
        if comic_mode and 'head' not in parts:
            key(glints[i],ex+.026*(1-gaze)-.009,hz+.026+.024*blink,0,1,blink)
    v=job['mouth'][f-1]
    key(mouth,x+.16*(1-turn),hz-.139,0,1-.28*v-.41*reaction,1+2.55*v+reaction)
    key(drop,x+.62,z+.44,0,reach,reach)
    push=0 if flying else ease((dt-.2)/2)
    key(co,x+.34-.21*push,.89+.36*push+lift*1.04)
    distance=5.6-1.55*push
    if camera=='wide':
        distance=6.45-.53*ease(t/job['seconds'])
        key(co,x+.49,1.02+lift)
    elif camera=='close':
        distance=2.96-.31*ease(t/job['seconds'])
        key(co,x+.19,1.4+lift)
    elif camera=='track':
        distance=5.82+.5*ease(t/job['seconds'])
        key(co,x+.42,.98+lift)
    if comic_mode:
        for ob,border in outlines:
            key(border,ob.location.x,ob.location.z,ob.rotation_euler.y,
                1.05 if ob==head or ob==coat else 1.16,ob.scale.z*(1.16 if ob in shoulders else 1.044))
        for i,ring in enumerate(rings):
            phase=(t*.79+i*.32)%1
            radius=(.38+.87*phase)*(.39 if effect=='spark' else 1)
            # Contract to zero at the wrap so the ring never jumps across the frame.
            ring.data.bevel_depth=(.011,.005,.008)[i]*sin(pi*phase)**2+.00001
            ring.data.keyframe_insert(data_path='bevel_depth',frame=f)
            key(ring,px if effect=="spark" else x,pz if effect=="spark" else 1.04+lift,0,radius,radius)
        if bubble:
            objects,lines=bubble
            key(co,x+.31,1.45+lift)
            distance=4.16-.16*ease(t/job['seconds'])
            visible=not lines or lines[0][0]<=t<lines[0][1]+.14
            for ob in objects:
                key(ob,x+.78,1.64+lift,0,int(visible),int(visible))
            if rings:
                for mote in sparks:
                    key(mote,x,0,0,0,0)
                key(core,x+.51,1.09+lift)
                key(halo,x+.51,1.09+lift)
        cam.dof.focus_distance=distance-.19
        cam.dof.keyframe_insert(data_path='focus_distance',frame=f)
    co.location.y=-distance
    co.keyframe_insert(data_path='location',frame=f)
    for o,rx,rz in rain:
        ry=(rz-min(t,job['move']+.4)*2.8)%4-1
        visible=0 if abs(rx-x)<.42 and abs(ry-hz)<.49 else 1
        key(o,rx,ry,.12,visible,visible)
(root/'metrics.json').write_text(json.dumps({'peak_leg_reach':peak,'travel':x-origin}))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'shot.blend'))
