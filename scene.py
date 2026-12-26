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
    return shape(name,[(w*cos(i*pi/24),h*sin(i*pi/24)) for i in range(48)],y,c,x,z)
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
shadow=oval(0,0,.42,.044,.1,'75865c' if park else '29394e','Shadow')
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
peak=0
for f in range(1,sc.frame_end+1):
    t=(f-1)/24
    x,feet,bob,swing=gait(t,job['move'],job['action'])
    dt=t-job['move']
    turn=ease((dt-.4)/.65)-ease((dt-job['hold'])/.65)
    reach=ease((dt-job['hold'])/.85)
    key(shadow,x,0)
    hip=.733+bob
    for i,(a,b,k,shoe) in enumerate(legs):
        p=(x+(2*i-1)*.045,hip)
        q=(feet[i][0],feet[i][1]+.067)
        peak=max(peak,math.dist(p,q)/.8)
        j=joint(p,q,.4)
        limb(a,p,j)
        limb(b,j,q)
        key(k,*j)
        key(shoe,q[0]+.038,q[1]-.005)
    z=hip+.225+.008*sin(4*t)
    key(coat,x,z)
    key(hood,x-.045,z+.162)
    key(pocket,x+.04*(1-turn),z-.17)
    for i,cord in enumerate(cords):
        key(cord,x+.07*(1-turn)+.067*(2*i-1),z+.07,.13*sin(t*10+i))
        a,b,k,hand=arms[i]
        side=2*i-1
        s=(x+side*(turn*.11+.04),z+.119)
        end=(x+side*(.13+.25*swing+.12*turn),z-.34+.055*abs(swing))
        if i:
            end=(end[0]*(1-reach)+(x+.55)*reach,end[1]+reach*.69+.09*turn*sin(t*5))
        j=joint(s,end,.31)
        limb(a,s,j)
        limb(b,j,end)
        key(k,*j)
        key(hand,*end)
    hz=z+.52
    key(rim,x+.016*reach,hz)
    key(head,x,hz)
    gaze=ease((dt-.25)/.5)-ease((dt-job['hold']+.14)/.5)
    blink=max(.055,min(1,abs((t+.6)%3.15-1.575)*10))
    for i,(white,pupil,brow) in enumerate(eyes):
        ex=x+.158*(1-turn)+(2*i-1)*(.085+.028*turn)
        key(white,ex,hz+.025,0,1,blink)
        key(pupil,ex+.026*(1-gaze),hz+.026,0,1,blink)
        key(brow,ex,hz+.168+.024*turn,.14*(2*i-1))
    v=job['mouth'][f-1]
    key(mouth,x+.16*(1-turn),hz-.139,0,1-.28*v,1+2.55*v)
    key(drop,x+.62,z+.44,0,reach,reach)
    push=ease((dt-.2)/2)
    key(co,x+.34-.21*push,.89+.36*push)
    co.location.y=-5.6+1.55*push
    co.keyframe_insert(data_path='location',frame=f)
    for o,rx,rz in rain:
        ry=(rz-min(t,job['move']+.4)*2.8)%4-1
        visible=0 if abs(rx-x)<.42 and abs(ry-hz)<.49 else 1
        key(o,rx,ry,.12,visible,visible)
(root/'metrics.json').write_text(json.dumps({'peak_leg_reach':peak,'travel':x}))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'shot.blend'))
