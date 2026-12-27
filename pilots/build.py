"""Run in background on an unmodified Story Lens starter. Output a separate shot file."""
import bpy as b, math as m, random, sys, os
from mathutils import Vector
from pathlib import Path
if not b.app.background: raise RuntimeError('Background only')
s=b.context.scene
D=b.data
def curves(obj):
    anim=obj.animation_data
    if hasattr(anim.action,'fcurves'):return anim.action.fcurves
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    return action_get_channelbag_for_slot(anim.action,anim.action_slot).fcurves
pip='Pip' in D.objects
name='Pip' if pip else 'Nori'
dest=Path(sys.argv[-1]).resolve()
file=dest/(name+'-V2.blend')
if file.exists(): raise FileExistsError(file)
rig=D.objects[name];cam=s.camera
D.objects.remove(D.objects['Ground'],do_unlink=True)
rig.animation_data.action=None
s.frame_end=600;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.fps=30
s.render.filepath='//frames/'+name+'-';s.render.image_settings.file_format='PNG'
s.render.engine='BLENDER_EEVEE_NEXT' if b.app.version[0]<5 else 'BLENDER_EEVEE'
s.view_settings.view_transform='Standard'
s.world.color=(.2,.27,.4)
random.seed(16)
navy='172439';cream='FFF0C8';amber='FFB43C';red='F45545';teal='168C91';blue='436491';mint='77F4E6';night='101A34';rose='D14B62';white='FFFDF2'
def mat(c):
    if D.materials.get(c):return D.materials[c]
    a=D.materials.new(c);a.use_nodes=True
    a.diffuse_color=tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
    p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=a.diffuse_color
    p.inputs['Emission Color'].default_value=a.diffuse_color;p.inputs['Emission Strength'].default_value=1 if c in (cream,mint,white) else .45
    return a
def empty(n,p=(0,0,0)):
    o=D.objects.new(n,None);s.collection.objects.link(o);o.location=p;o.empty_display_size=.1;return o
meshes={}
def shape(n,p,sz,c,g=None,kind=0,a=0):
    if (kind,c) not in meshes:
        if kind==1:b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=.5)
        elif kind==2:b.ops.mesh.primitive_cylinder_add(vertices=64,radius=.5,depth=1)
        else:b.ops.mesh.primitive_cube_add(size=1)
        o=b.context.object;o.data.materials.append(mat(c));meshes[kind,c]=o.data
    else:
        o=D.objects.new(n,meshes[kind,c]);s.collection.objects.link(o)
    o.name=n;o.parent=g;o.location=p;o.scale=sz;o.rotation_euler.y=a
    if kind==2:o.rotation_euler.x=m.pi/2
    return o
def ball(n,p,sz,c,g=None):return shape(n,p,sz,c,g,1)
def disc(n,x,y,z,r,c,g=None):return shape(n,(x,y,z),(r,r,.07),c,g,2)
def txt(st,x,y,z,h,c=cream,g=None):
    f=D.curves.new(st,'FONT');f.body=st;f.align_x='CENTER';f.align_y='CENTER';f.size=h;f.offset=.004
    o=D.objects.new(st,f);s.collection.objects.link(o);o.parent=g;o.location=(x,y,z);o.rotation_euler.x=m.pi/2;f.materials.append(mat(c));return o
def keys(o,prop,rows):
    for f,val in rows:
        setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def move(o,*rows):keys(o,'location',rows)
def rot(o,*rows):keys(o,'rotation_euler',rows)
def visible(o,start,end=600):
    size=tuple(o.scale);off=(.00001,)*3
    keys(o,'scale',[(start-1,off),(start,size),(end,size),(end+1,off)])
def openmouth(rows):
    a=D.objects['Mouth'].data.shape_keys.key_blocks['Open']
    keys(a,'value',rows)
def group(n):
    return [o for o in list(D.objects) if o.name.split('.')[0]==n]
def eyes():
    for n in ['Eye','Iris','Glint']:
        for o in group(n):
            vals=[(1,1),(600,1)]
            for f in ([91,162,238,318,494,566] if pip else [189,297,403,528]):
                vals.extend([(f-2,1),(f,.03),(f+1,.03),(f+3,1)])
            vals.extend([(351,1.25),(395,1.23),(442,.8),(505,1.12)] if pip else [(332,1.18),(381,.88),(545,1.23)])
            keys(o,'scale',[(f,(1,1,q)) for f,q in sorted(vals)])
            if n!='Eye':
                x,y,z=o.location
                move(o,*[(f,(x+u,y-.048,z+v)) for f,u,v in [(1,0,0),(304,0,0),(309,-.027,0),(342,-.027,0),(348,-.014,-.017),(421,-.014,-.017),(430,.026,0),(542,.026,0),(545,0,.032)]])
    for o in group('Brow'):
        d=1 if o.name.endswith('001') else -1
        rot(o,*[(f,(0,d*q,0)) for f,q in [(1,.15),(101,.15),(121,.45),(190,-.25),(255,.14),(285,.14),(317,.44),(360,.44),(393,-.36),(455,-.36),(502,.26),(538,.26),(550,.55),(600,.45)]])
eyes()
def pose(q,rows):
    rot(rig.pose.bones[q],*rows)
def shot(f,end,label,p,q,w,target,finish=None,w2=None):
    s.timeline_markers.new(label,frame=f)
    for t,loc,at,scale in [(f,p,target,w),(end,q,finish or target,w2 or w)]:
        cam.location=loc;cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=scale
        for prop in ['location','rotation_euler']:cam.keyframe_insert(prop,frame=t)
        cam.data.keyframe_insert('ortho_scale',frame=t)
def front(f,e,label,x,y,z,w,w2=None,dx=0,dy=1):
    shot(f,e,label,(x,y-14,z+dy),(x+dx,y-14,z+dy),w,(x,y,z),(x+dx,y,z),w2)
def shadow(x,y,w,g=None):
    return ball('Ground contact',(x,y,.014),(w,.78,.026),'556375' if pip else night,g)
def person(n,x,y,size,c,hat,child=False):
    a=empty(n,(x,y,0));a.scale=(size,)*3
    shadow(0,0,1.3,a)
    ball('Coat',(0,0,1.58),(1,.63,1.34),c,a)
    shape('Coat hem',(0,0,1.22),(.88,.45,.45),c,a)
    ball('Head',(0,0,2.68),(1.23,1.1,1.23),navy,a)
    ball('Beanie',(0,0,3.13),(1.31,1.15,.7),hat,a)
    ball('Puff',(0,0,3.53),(.35,.35,.35),cream,a)
    ball('Scarf',(0,0,2.12),(1.1,.76,.25),amber,a)
    for d in [-1,1]:
        ball('Eye extra',(.21*d,-.515,2.68),(.162,.09,.27),cream,a)
        shape('Trouser',(.23*d,0,.68),(.32,.34,.99),navy,a)
        ball('Boot',(.23*d,-.1,.165),(.425,.62,.33),hat,a)
        arm=empty('Sleeve pivot');arm.parent=a;arm.location=(.47*d,0,1.93)
        ball('Coat sleeve',(0,0,-.35),(.29,.38,1),c,arm)
        ball('Mitten',(0,0,-.81),(.32,.34,.35),navy,arm)
        t=449 if child else random.randint(496,521)
        rot(arm,(t-4,(0,-d*.12,0)),(t+6,(-.65,-d*1.4,0)),(t+21,(-.4,-d*.82,0)),(570,(0,-d*.21,0)))
    return a
if pip:
    # Station concourse
    shape('Tile',(0,1,-.08),(40,20,.16),'C6D6CD')
    for i in range(-10,11):
        shape('Inlay',(i*1.8,0,.002),(.018,18,.003),'96B2B2')
    for y in range(-6,7):shape('Inlay',(0,y,.004),(36,.017,.004),'96B2B2')
    shape('Safety stripe',(0,-.74,.007),(35,.1,.004),amber)
    shape('Concourse',(0,5,4),(35,.2,12),'27435A')
    for i in range(-4,5):
        x=i*3.35
        shape('Window frame',(x,4.82,3.6),(3.09,.1,6.75),teal)
        shape('Glass',(x,4.73,3.6),(2.83,.08,6.46),'A7DFEB')
        for j in range(6):
            h=random.uniform(1.6,4.3)
            shape('Skyline',(x-1.2+.48*j,4.65,h/2),(.47,.06,h),'6997B2')
        for z in [1.2,3.6,5.6]:shape('Mullion',(x,4.55,z),(3,.09,.082),navy)
        shape('Girder',(x-1.61,4.42,3.5),(.21,.17,8),navy)
        shape('Transom',(x,4.42,4.9),(.07,.07,4.1),navy)
    for x,st in [(-3.7,'NORTH   /   04'),(6.35,'EXPRESS   >')]:
        shape('Platform board',(x,3.94,4.8),(4.34,.16,.81),navy)
        txt(st,x,3.8,4.8,.44,amber)
    for i,x in enumerate([-6,-4.6,-3.45,-2.93,-.65,.38,3.48,4.6,5.8,7.2]):
        a=person('Passenger',x,2.5+(i%3)*.46,.60+.08*(i%3),[blue,teal,rose][i%3],[red,navy,'914F47',amber][i%4])
        r=.16*(-1)**i
        rot(a,(1,(0,0,r)),(300,(0,0,-r)),(480,(0,0,r)),(510+i,(.13,0,(-.63 if x>2 else .63))),(583,(0,0,0)))
        if i in [1,6,7]:
            shape('Suitcase',(.67,-.13,.54),(.65,.39,.99),red,a)
            shape('Strap',(.67,-.34,.54),(.09,.03,.98),cream,a)
    x=1.85
    disc('Outer clock',x,2.05,5.03,3.47,navy)
    disc('Brass bezel',x,1.94,5.03,3.25,amber)
    disc('Dial',x,1.82,5.03,2.98,cream)
    for i in range(12):
        a=i*m.pi/6
        shape('Index',(x+1.29*m.sin(a),1.73,5.03+1.29*m.cos(a)),(.09,.04,.23),navy,None,0,a)
    for a,h in [(-.74,.77),(1.16,1.08)]:
        shape('Hand clock',(x+.5*h*m.sin(a),1.68,5.03+.5*h*m.cos(a)),(.09,.05,h),navy,None,0,a)
    disc('Pin',x,1.56,5.03,.19,red)
    for i in range(5):
        a=i*1.25;visible(shape('Fracture',(x+.57*m.sin(a),1.5,5.03+.57*m.cos(a)),(.041,.025,1.17),navy,None,0,a),494+i)
    for i in range(25):
        o=shape('Shard',(0,0,0),(.13+.17*random.random(),.028,.24),random.choice([white,mint,'54B2CD']))
        t=random.randint(495,506);u=random.uniform(-.82,.82)
        move(o,*[(t+j,(x+u*(.65+j/36),.19+u*.22,4.8-.0052*j*j)) for j in range(0,30,3)],(t+30,(x+u*1.6,.15,.11)),(t+33,(x+u*1.7,.14,.27)),(t+38,(x+u*1.81,.11,.06)))
        rot(o,(t,(0,u,0)),(t+38,(1.55,u*9,0)));visible(o,t)
    child=person('Eli',x,0,.655,red,blue,True)
    move(child,(1,(x,0,0)),(464,(x,0,0)),(472,(1.58,0,.05)),(487,(.25,0,.11)),(494,(-.08,0,0)),(600,(-.08,0,0)))
    rot(child,(1,(0,0,-.16)),(408,(0,0,-.16)),(440,(-.11,0,-.59)),(466,(0,0,-.5)),(482,(0,-.12,-.56)),(499,(0,0,-.27)),(557,(0,0,-.73)))
    shape('Kiosk',(-3.09,-1.06,.79),(2.7,.95,1.58),teal)
    shape('Counter',(-3.09,-1.06,1.59),(2.95,1.1,.13),amber)
    txt('PARCELS',-3.09,-1.57,.92,.39)
    for i in range(2):
        shape('Parcel',(-3.95,-1.01,1.86+i*.4),(.82,.68,.39),'CA7747')
        shape('Tape',(-3.95,-1.01,1.86+i*.4),(.16,.7,.395),cream)
    ball('Bell',(-2.59,-1.05,1.69),(.86,.86,.51),amber)
    ball('Bell plunger',(-2.59,-1.05,1.97),(.22,.22,.15),red)
    for i in [-1,1]:
        for j in range(3):
            o=shape('Chime',(-2.59+i*(.51+j*.06),-1.08,1.82+j*.17),(.061,.043,.24),mint,None,0,i*1.05)
            visible(o,8+j*2,26+j*2)
    rig.location=(-2,0,0)
    move(rig,(1,(-2,0,0)),(389,(-2,0,0)),(408,(-2.13,0,0)),(429,(-1.06,0,.04)),(447,(.10,0,.02)),(462,(.68,0,0)),(464,(.68,0,0)),(472,(.41,0,0)),(487,(-.92,0,0)),(494,(-1.25,0,0)),(600,(-1.25,0,0)))
    rot(rig,(1,(0,0,0)),(341,(0,0,0)),(398,(0,0,1.24)),(445,(0,0,1.24)),(458,(0,0,.1)),(501,(0,0,.07)),(558,(0,0,.36)))
    pose('Head',[(f,(-u,v,w)) for f,u,v,w in [(1,-.13,-.2,0),(69,-.29,-.29,.15),(151,-.21,-.3,.04),(198,.04,.24,-.22),(262,.02,.03,0),(279,.31,1,0),(335,.25,1.1,0),(366,-.29,.55,0),(407,-.08,-.23,0),(466,-.4,.48,0),(501,.3,.58,0),(552,-.4,.67,.12),(596,-.36,.66,.05)]])
    pose('ArmR',[(f,(a,0,.09)) for f,a in [(1,-1.53),(82,-1.53),(119,-1.21),(132,-1.21),(155,-.44),(186,-1.86),(218,-1.7),(264,-.25),(405,-.2),(431,-.94),(451,.21),(475,-.55),(521,-.15)]])
    pose('ElbowR',[(1,(-.37,0,0)),(118,(0,0,0)),(178,(-.88,0,0)),(256,(0,0,0))])
    pose('ArmL',[(f,(a,0,u)) for f,a,u in [(1,-.16,-.18),(375,-.16,-.18),(417,-1,-.21),(443,-.6,-.12),(460,-.06,-.25),(495,-.06,-.25),(505,-.2,-.15),(565,-.21,-.31)]])
    for side,d in [('L',1),('R',-1)]:
        pose('Leg'+side,[(f,(d*a,0,0)) for f,a in [(1,0),(404,0),(419,.52),(430,-.49),(441,.48),(456,-.29),(467,0),(477,.32),(488,-.29),(501,0)]])
        pose('Knee'+side,[(f,(a,0,0)) for f,a in [(1,0),(403,0),(419,.43 if d>0 else 0),(430,.44 if d<0 else 0),(442,.32 if d>0 else 0),(456,0)]])
    sh=shadow(-2,0,1.36);move(sh,*[(int(k.co.x),(k.co.y,0,.014)) for k in curves(rig).find('location',index=0).keyframe_points])
    openmouth([(1,0),(89,.4),(151,0),(184,0),(190,.94),(195,.23),(201,1),(210,0),(279,1),(371,.15),(407,1),(439,0),(570,.23)])
    front(1,52,'Four seconds early',-2.59,-1,2.11,2.8,2.19,0,3)
    front(53,99,'Wait',-2,0,3.14,3.13,2.67)
    front(100,145,'Press',-2.59,-1,2.05,2.79,2.35,0,3)
    front(146,260,'Answer',-1.40,0,2.8,5.06,4.87)
    front(261,303,'Warning',1.85,1.9,5.03,6.85,6.12)
    front(304,348,'Below the dial',.18,1,3.2,12.64,12.12)
    front(349,383,'Look up',1.85,0,1.73,2.93,2.55)
    front(384,412,'Decide',-1.92,0,3.17,4.5,4.3)
    front(413,449,'Sprint',-.57,0,2.03,8.15,7.87,1.33)
    front(450,474,'Catch',1.35,0,1.83,5.12,4.8,-.22)
    front(475,544,'Shatter',1,1,3.21,12.25,12.69)
    front(545,600,'Safe',-.3,0,2.16,8.22,8.15)
    bubble=empty('Reply',(-.18,-1.5,3.32))
    ball('Stroke',(0,0,0),(1.58,.06,.76),navy,bubble)
    ball('Bubble',(0,-.04,0),(1.49,.06,.67),white,bubble)
    txt('HELLO?',0,-.105,.01,.28,navy,bubble)
    shape('Tail',(-.61,-.015,-.25),(.11,.04,.52),white,bubble,0,.98)
    visible(bubble,183,234)
else:
    # A terraced neighbourhood. The cyan door and 07 match the control panel.
    X=34
    shape('Dusk',(X,9,4),(60,.5,35),'263B68')
    disc('Moon',X+5,8.4,7.4,2.26,cream)
    for i in range(50):
        disc('Star',X+random.uniform(-14,14),8.25,random.uniform(4.5,11),random.uniform(.028,.099),cream)
    for i in range(24):
        shape('Ridge',(X+random.uniform(-18,18),7,random.uniform(-3,-.2)),(7,1,7),random.choice([night,'203451','162D48']),None,0,.78)
    for row in range(3):
        y=3.7*(row-1);z=(row-1)*1.03-(1.64 if row==0 else 0)
        shape('Terrace',(X,y,z-1.6),(32,4,3.2),'293D52')
        shape('Curb',(X,y-1.43,z),(32,.12,.055),'9BB5C0')
        for j in range(-3,4):
            x=X+j*3.23+.79*(row-1);hero=j==0 and row==1
            h=2.23 if hero else random.uniform(1.55,2.27)
            c='0D9996' if hero else random.choice(['536292','89516B','355D72','507E80'])
            shape('House',(x,y,z+h/2),(2.33,1.79,h),c)
            shape('Cornice',(x,y,z+h),(2.57,2,.14),night)
            shape('Roof',(x,y,z+h),(1.75,1.96,1.75),'36526B' if not hero else '086375',None,0,.785)
            shape('Chimney',(x+.73,y+.22,z+h+.38),(.31,.35,.93),navy)
            shape('Door',(x+.58,y-.935,z+.59),(.58,.13,1.18),navy)
            shape('Step',(x+.58,y-1.08,z+.084),(.89,.36,.17),'819EA7')
            shape('Window frame',(x-.42,y-.937,z+1),(.98,.13,1.01),night)
            lamp=shape('Window light',(x-.42,y-1.016,z+1),(.82,.04,.85),cream if hero else random.choice([amber,'FFD493','FFE8AE']))
            shape('Mullion',(x-.42,y-1.055,z+1),(.047,.04,.9),navy)
            shape('Sill',(x-.42,y-1.057,z+.96),(.92,.03,.048),navy)
            if hero:
                txt('07',x+.58,y-1.04,z+.87,.35,mint)
                visible(lamp,1,101)
                for start in [104,110]:visible(shape('Flicker',(x-.42,y-1.016,z+1),(.82,.04,.85),cream),start,start+2)
            if j!=0 or row!=1:
                ball('Birch',(x-1.26,y-.62,z+1.16),(.68,.72,1.47),random.choice(['1B4354','176961','163952']))
                shape('Trunk',(x-1.26,y-.62,z+.51),(.11,.09,1.02),night)
    front(1,64,'One rule',X-1,0,2.42,19.6,14.4,.86,4.2)
    front(65,135,'Number seven',X,0,1.28,6.67,4.87,0,1.6)
    # Dispatch room
    shape('Room',(0,3.2,4),(21,.3,10),'24314F')
    shape('Floor',(0,0,-.1),(18,10,.2),night)
    for x in range(-8,9):
        shape('Wall panel',(x,2.98,3),(.024,.06,7),'314468')
    for i in [-3.6,4.55]:
        shape('Shelf',(i,2.5,2.46),(1.85,.68,.12),'A86642')
        for j in range(6):
            h=random.uniform(.41,.9)
            shape('Manual',(i-.72+j*.26,2.5,2.52+h*.5),(.235,.44,h),random.choice([red,teal,blue,amber]))
            shape('Band',(i-.72+j*.26,2.237,2.67),(.2,.04,.042),cream)
    shape('Map frame',(.25,2.76,3.4),(4.97,.23,3.23),teal)
    shape('Control panel',(.25,2.56,3.4),(4.79,.19,3.04),night)
    txt('H I L L    /    G R I D',.26,2.39,4.64,.24,mint)
    for i in range(9):
        x=.25+(i%3-1)*1.39;z=4-(i//3)*.828
        shape('Bus',(x,2.419,z),(1.34,.03,.047),'44798E')
        shape('Label',(x,2.36,z),(1.05,.06,.61),teal if i==6 else '374D6F')
        txt('%02d'%(i+1),x-.21,2.28,z,.274,white)
        disc('Bulb',x+.226,2.29,z,.228,night)
        o=disc('Online',x+.226,2.2,z,.162,cream)
        if i==6:
            visible(o,1,184)
            for t in [191,209,227,245,263,281,299,317,335,353,371,389,407,425,443,461,479,497,515,533,551,569,587]:
                visible(disc('Fault',x+.226,2.19,z,.162,red),t,t+9)
            shape('Alert',(x,2.41,z-.365),(1,.02,.052),red)
    shape('Alarm panel',(3.45,2.53,3.22),(1.13,.23,2.03),blue)
    for i,st in enumerate(['HOME','07']):
        txt(st,3.45,2.31,3.99-i*.96,.21,cream)
        shape('Brass socket',(3.45,2.27,3.63-i*.96),(.78,.19,.46),amber)
        shape('Insert',(3.45,2.13,3.63-i*.96),(.67,.16,.29),mint if i==0 else night)
    shape('Bench',(.15,1.48,1.32),(9,1.37,.18),'9D5F47')
    shape('Desk front',(.15,1.8,.62),(9,.48,1.3),'493548')
    shape('Lamp base',(1.44,-.42,1.49),(.65,.53,.14),amber)
    shape('Stem',(1.44,-.42,1.93),(.099,.13,.88),amber)
    ball('Lamp',(1.44,-.42,2.42),(.67,.53,.68),cream)
    for z in [2.12,2.74]:ball('Trim',(1.44,-.42,z),(.45,.41,.11),amber)
    # personal photograph
    shape('Photo frame',(-2,1.29,2.09),(1.24,.12,1.35),cream)
    shape('Photo',(-2,1.2,2.15),(1.09,.05,1),blue)
    ball('Brother',(-2,1.12,2.27),(.63,.08,.62),'E99868')
    ball('Hair',(-2,1.04,2.52),(.71,.1,.28),'382439')
    for d in [-1,1]:disc('Pupil',-2+d*.13,1.025,2.26,.061,navy)
    txt('FINN   /   07',-2,1.08,1.78,.16,white)
    for j in range(3):shape('Book',(-3.44,1.41,1.52+j*.18),(1.07,.7,.173),[blue,teal,red][j])
    shadow(0,0,1.6)
    pose('Head',[(f,(x,y,z)) for f,x,y,z in [(1,.09,0,0),(212,0,0,0),(271,.16,-.45,0),(312,.04,-.26,-.09),(344,.15,-.3,-.11),(365,.4,-.45,-.08),(408,.31,-.39,0),(439,.04,.6,0),(503,.06,.20,0),(536,.06,.20,0),(545,-.12,-.26,.17),(560,.09,.22,-.04),(600,.045,.12,.03)]])
    rot(rig,(1,(0,0,3.15)),(208,(0,0,3.15)),(245,(0,0,4.1)),(298,(0,0,6.2)),(410,(0,0,6.2)),(475,(0,0,6.97)),(544,(0,0,6.97)),(581,(0,0,6.68)))
    pose('ArmL',[(1,(-.18,0,-.13)),(435,(-.17,0,-.13)),(476,(-.4,0,-.12)),(528,(-1.39,0,-.25)),(548,(-.23,0,-.24)),(580,(-.12,0,-.18))])
    pose('ArmR',[(1,(-.24,0,.16)),(317,(-.31,0,.19)),(368,(-1.51,0,-.31)),(413,(-1.68,0,-.29)),(475,(-.49,0,.13)),(543,(-.4,0,.14)),(567,(-1.19,0,.21))])
    fuse=empty('Spare fuse');fuse.parent=rig;fuse.parent_type='BONE';fuse.parent_bone='ArmR';fuse.location=(0,.20,-.24)
    shape('Core',(0,0,0),(.46,.17,.17),mint,fuse)
    for d in [-1,1]:shape('Cap',(.21*d,0,0),(.09,.225,.22),amber,fuse)
    openmouth([(1,0),(291,0),(309,.56),(318,0),(328,.94),(333,0),(341,1),(346,.1),(351,.9),(356,0),(411,0),(544,0),(550,1),(591,.64)])
    shot(136,198,'Find the switch',(-2.9,-13,4.8),(-2.6,-13,4.5),8.2,(.24,2,3),(.24,2,3),7.32)
    front(246,294,'Brother',-2,1,2.13,3.12,2.83)
    front(295,363,'Recognition',0,0,3.05,3.94,3.25)
    front(364,420,'One spare',-.43,-1,2.60,3.85,3.68,0,1.4)
    front(421,471,'Choose',3.45,2,3.26,4.38,4.01)
    front(472,545,'Reach',.59,0,2.24,5.97,5.05,.33)
    front(546,600,'Knock',0,0,3.04,4.4,3.14)
    # Camera behind the foreground actors for a clean panel insert
    shot(199,245,'Circuit 07',(-1.14,1.65,2.38),(-1.14,1.72,2.38),2.59,(-1.14,2.4,2.38),None,2.34)
    # Use an inset camera on the front side of the panel instead
    for f in (199,245):
        cam.location=(-1.14,1.68,2.38);cam.rotation_euler=(m.pi/2,0,0)
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
    for f in (523,531,539):
        visible(ball('Flicker',(1.44,-.42,2.42),(.692,.55,.697),'785E43'),f,f+3)
    shape('Return desk',(2.15,-.24,1.32),(2.25,2.19,.18),'9D5F47')
for obj in (cam,cam.data):
    for fc in curves(obj):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(file))
