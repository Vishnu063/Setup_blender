"""Optional illustrated arena, speech balloons and animated aura for Blender."""
import bpy
import math
import textwrap

def arena(rect, oval, shape):
    rect(6,3,72,24,14,'73869a')
    for i in range(-6,15):
        oval(i*2,3.9+.35*math.sin(i),2,1.0,11,'9ba6ad')
    for i in range(-3,10):
        x=i*2.8
        rect(x,1.2,2.76,4,8,'884539')
        shape('Roof',[(x-1.52,3),(x,4.05),(x+1.52,3)],7.95,'502f33')
        rect(x,2.42,.9,.73,7.8,'e8c595')
        rect(x,2.42,.69,.55,7.7,'4f4246')
        rect(x,2.42,.046,.6,7.6,'e8c595')
        rect(x,1.4,.1,3.3,4,'493035')
        shape('Pennant',[(x,2.96),(x+.66,2.96),(x+.66,2.03),(x+.33,2.24),(x,2.03)],3.9,'172e49')
        shape('Emblem',[(x+.33,2.84),(x+.49,2.6),(x+.33,2.36),(x+.17,2.6)],3.8,'fcc566')
    for i in range(7):
        rect(6,i*.26,52,.255,3+i*.3,['784435','ab6944'][i%2])
    for i in range(-5,23):
        rect(i,.2,.095,1.68,2.1,'61372c')
    for z in (.32,.83):
        rect(6,z,48,.135,2,'e7ab68')
    rect(6,-2,50,4.35,1,'d89d61')
    for i in range(-10,70):
        rect(i*.3,-.03-.17*(i%4),.22,.026,.99,'b47a4d')
    rect(6,-.33,54,.16,-1.35,'462c30')
    for i in range(-4,20):
        rect(i*1.55,-.49,.19,.8,-1.4,'402832')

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
    data.offset=0
    data.materials.append(mats['0b1220'])
    text=bpy.data.objects.new('Dialogue',data)
    bpy.context.collection.objects.link(text)
    text.rotation_euler.x=math.pi/2
    text.location.y=-.33
    objects.append(text)
    return objects,lines
