"""Optional illustrated arena, speech balloons and animated aura for Blender."""
import bpy
import math
import textwrap

def arena(rect, oval, shape):
    import random
    rng=random.Random(56)
    # Sunset bands and layered mesas, all behind the custom backdrop slot.
    rect(6,4,76,36,16,'53557b')
    for i,color in enumerate(['716182','986580','c87679','ea8a73','ffa46f','ffbf78','ffcf85']):
        rect(6,6.7-i*.89,74,1,15-i*.018,color)
    oval(5.8,4.32,1.74,1.74,13.2,'fff1b8','Setting sun')
    for i in range(18):
        oval(rng.uniform(-6,19),rng.uniform(3,7),rng.uniform(.65,2),.058,
             12+i*.01,'ffbf90','Cloud ribbon')
    for layer,color in enumerate(['c17671','8b5266','643d53']):
        pts=[(-20,-4)]
        for i in range(-8,15):
            x=i*2.4
            z=3.0-.46*layer+rng.uniform(-.6,1)
            pts.extend([(x,z-1.1),(x+.46,z),(x+.63,z+.37),(x+1.5,z+.35),(x+1.76,z-.35)])
        shape('Mesa',pts+[(38,-4)],11-layer,color)
    for i in range(-2,7):
        x=i*3.6
        rect(x,1,.14,4.6,5,'402e44')
        rect(x-.046,1,.024,4.6,4.98,'ef9c63')
        shape('Pennant',[(x,3.23),(x+.64,3.23),(x+.64,2.18),(x+.32,2.41),(x,2.18)],4.9,'172e49')
        shape('Emblem',[(x+.32,3.1),(x+.5,2.84),(x+.32,2.56),(x+.14,2.84)],4.8,'ffc269')
        for j in range(7):
            a=x+.68+j*.413
            h=3.2-.18*math.sin(j*.45)
            shape('Bunting',[(a,h),(a+.39,h),(a+.195,h-.26)],4.75,
                  ['bf4544','fff0bc','30526a'][j%3])
    for i in range(5):
        h=i*.215+.32
        rect(6,h,52,.215,3+i*.24,['784435','ab6944'][i%2])
        rect(6,h+.09,52,.03,2.99+i*.24,'efab6a')
    for i in range(60):
        a=rng.uniform(-3,17)
        h=rng.choice([.68,.91,1.12,1.33])
        tone=rng.choice(['442e46','364159','75384b'])
        depth=2.51+i*.0001
        oval(a,h-.16,.154,.107,depth+.004,tone,'Shoulders')
        oval(a,h,.092,.113,depth,tone,'Crowd')
        if i%3==0:
            oval(a,h+.066,.145,.021,depth-.005,'aa6846','Hat brim')
            rect(a,h+.11,.15,.09,depth-.004,'be794a','Hat')
    for i in range(-5,23):
        rect(i,.2,.095,1.65,2.1,'61372c')
    for z in (.32,.83):
        rect(6,z,48,.135,2,'743b36')
        rect(6,z+.047,48,.036,1.99,'ffc079')
    rect(6,-2,50,4.35,1,'e4a466')
    for i in range(95):
        oval(rng.uniform(-3,17),rng.uniform(-.58,.135),rng.uniform(.012,.15),.012,
             .92+i*.0001,rng.choice(['bf7353','f8c482','da9057']),'Sand')
    rect(6,-.39,54,.16,-1.35,'462c30')
    for i in range(-4,20):
        rect(i*1.55,-.49,.19,.72,-1.4,'402832')

def ring(name,color,width):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=width
    spline=data.splines.new('POLY')
    spline.points.add(79)
    for i,p in enumerate(spline.points):
        angle=i*math.tau/80
        p.co=(math.cos(angle),0,math.sin(angle),1)
    spline.use_cyclic_u=True
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(color)
    return obj

def balloon(job,oval,shape,mats):
    lines=[(a,b,c) for a,b,c in job.get('cues',[])]
    actor=job.get('character_voice','am_fenrir')
    if len(job['speech'])!=1 or job['speech'][0][1]!=actor:
        return []
    label=textwrap.fill(job['speech'][0][2].upper(),14,break_long_words=False)
    if len(label.splitlines())>3 or max(map(len,label.splitlines()))>16:
        return []
    objects=[]
    for n,c in enumerate(('0b1220','ffffff')):
        objects.append(oval(0,0,.402-.015*n,.195-.015*n,-.30-n*.01,c,'Bubble'))
        objects.append(shape('Tail',[(-.20,.015),(-.44+.03*n,-.22+.019*n),(-.05,-.07)],-.305-n*.01,c))
    data=bpy.data.curves.new('Voice','FONT')
    data.body=label
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.size=.075
    data.offset=.0018
    data.materials.append(mats['0b1220'])
    text=bpy.data.objects.new('Dialogue',data)
    bpy.context.collection.objects.link(text)
    text.rotation_euler.x=math.pi/2
    text.location.y=-.33
    objects.append(text)
    return objects,lines
