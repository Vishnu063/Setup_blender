"""Editable planar cutout rig. Coordinates are image pixels, positive y downward.
The same named bones and rest dimensions are used by build_blender.py.
No 3D character geometry is generated."""
from math import sin,cos,pi,atan2,degrees,hypot,sqrt
import math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFilter
ASSETS=Path(__file__).resolve().parent/'assets'
LTH,LCA=112.,108.
LUA,LFA=96.,88.
# render size and anchor in image fractions. Segments use bone-length-derived height.
DIMS={
 'head_neutral':(224,234,.5,.95),'head_shock':(224,234,.5,.95),
 'head_determined':(224,234,.5,.95),'torso':(162,192,.5,.87),
 'upper_arm':(60,116,.5,.11),'forearm':(50,106,.5,.09),
 'hand_open':(40,63,.47,.11),'hand_grip':(44,58,.45,.10),
 'thigh':(69,132,.5,.09),'shin':(59,128,.5,.09),
 'shoe':(91,65,.27,.10),'backpack':(103,107,.51,.12)
}
def clamp(x,a=0.,b=1.):return max(a,min(b,x))
def smooth(x): x=clamp(x);return x*x*(3-2*x)
def lerp(a,b,u):return a+(b-a)*u
def point(p,angle,l):
 a=math.radians(angle);return p[0]+sin(a)*l,p[1]+cos(a)*l
def angle(a,b):return degrees(atan2(b[0]-a[0],b[1]-a[1]))
def ik(a,b,l1,l2,side):
 dx=b[0]-a[0];dy=b[1]-a[1];r=hypot(dx,dy);ux=dx/max(r,.001);uy=dy/max(r,.001)
 d=clamp(r,abs(l1-l2)+.01,l1+l2-.01); bb=(a[0]+ux*d,a[1]+uy*d)
 along=(l1*l1+d*d-l2*l2)/(2*d)
 h=sqrt(max(0,l1*l1-along*along))
 return (a[0]+along*ux-side*uy*h,a[1]+along*uy+side*ux*h),bb
def piece(name,anchor,rot=0,scale=1,flip=False):
 return dict(name=name,x=round(anchor[0],4),y=round(anchor[1],4),rot=round(rot,4),scale=scale,flip=flip)
def transform(pivot,local,rot):
 a=math.radians(rot);x,y=local
 return pivot[0]+cos(a)*x+sin(a)*y,pivot[1]-sin(a)*x+cos(a)*y
def stance(q,base_floor,offset):
 return q+offset,base_floor-52
def walk_feet(t,x0,v,ground,period=.96):
 # alternating world-space contacts; each foot remains at a fixed x for its 56% stance.
 # The foot during swing follows an eased arc from old anchor to next anchor.
 stride=v*period
 def one(shift):
  raw=t/period+shift; cycle=math.floor(raw); p=raw-cycle
  anchor=x0+stride*(cycle-shift)+stride*.28
  if p<.56: return (anchor,ground-56), True
  u=(p-.56)/.44;return (anchor+stride*smooth(u),ground-56-44*sin(pi*u)),False
 return one(0),one(.5)
def actor_pose(hip,ground,expression='neutral',tilt=0,headtilt=0,gesture='idle',phase=0.,wrist=None,feet=None,scale=1):
 # coordinate space: canonical unscaled puppet; hip may be located anywhere; scale applied about hip.
 hx,hy=hip
 def world(q):return (hx+(q[0]-hx)*scale,hy+(q[1]-hy)*scale)
 def P(n,q,r=0,flip=False):return piece(n,world(q),r,scale,flip)
 root=(hx,hy)
 far_h=transform(root,(-37,7),tilt);near_h=transform(root,(36,5),tilt)
 if feet is None: feet=[((hx-47,ground-56),True),((hx+46,ground-56),True)]
 else: feet=[((hx+(f[0][0]-hx)/scale,hy+(f[0][1]-hy)/scale),f[1]) for f in feet]
 out=[]; contacts=[]
 for side,(r,foot) in enumerate(zip([far_h,near_h],feet)):
  (ankle,planted)=foot
  knee,actual=ik(r,ankle,LTH,LCA,-1) # knee toward screen right
  # Keep stance shoes horizontal, allow a modest swing rotation.
  out += [P('thigh',r,angle(r,knee)),P('shin',knee,angle(knee,actual)),P('shoe',actual,0 if planted else -9)]
  contacts.append(dict(foot=['far','near'][side],target=world(ankle),actual=world(actual),planted=planted))
 fs=transform(root,(-54,-137),tilt); ns=transform(root,(52,-137),tilt)
 sw=sin(phase*2*pi)
 if gesture=='walk':
  fa,na=-22*sw,22*sw;fb,nb=fa-13,na-20
 elif gesture=='shock':
  fa,na=-26,33;fb,nb=-36,65
 elif gesture=='resolve':
  fa,na=-7,12;fb,nb=-14,35
 else:
  fa,na=-8,13;fb,nb=-8,24
 def arm(start,a,b,reach=None):
  if reach is not None:
   end=(hx+(reach[0]-hx)/scale,hy+(reach[1]-hy)/scale)
   elbow,hand=ik(start,end,LUA,LFA,1)
  else:elbow=point(start,a,LUA);hand=point(elbow,b,LFA)
  return [P('upper_arm',start,angle(start,elbow)), P('forearm',elbow,angle(elbow,hand)),P('hand_grip' if reach is not None or gesture=='resolve' else 'hand_open',hand,angle(elbow,hand))],world(hand)
 far,_=arm(fs,fa,fb)
 out.extend(far)
 out.append(P('backpack',transform(root,(-64,-144),tilt),tilt-4))
 out.append(P('torso',root,tilt))
 near,hand=arm(ns,na,nb,wrist)
 out.extend(near)
 neck=transform(root,(6,-168),tilt)
 out.append(P('head_'+expression,neck,headtilt+tilt))
 return out,contacts,hand
@lru_cache(maxsize=128)
def scaled(name,w,h,flip):
 im=Image.open(ASSETS/'sprites'/f'{name}.png').convert('RGBA').resize((w,h),Image.Resampling.LANCZOS)
 if flip:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 return im
def draw_piece(canvas,p):
 name=p['name'];w,h,ax,ay=DIMS[name];s=p['scale'];w=max(1,round(w*s));h=max(1,round(h*s));rot=p['rot'];flip=p['flip']
 im=scaled(name,w,h,flip)
 if flip:ax=1-ax
 # Pivot-preserving 2D rotation; y-down coordinate math.
 if abs(rot)>.03:
  a=math.radians(rot);dx=(ax-.5)*w;dy=(ay-.5)*h
  im=im.rotate(rot,resample=Image.Resampling.BICUBIC,expand=True)
  px=im.width/2+cos(a)*dx+sin(a)*dy;py=im.height/2-sin(a)*dx+cos(a)*dy
 else:px=ax*w;py=ay*h
 canvas.alpha_composite(im,(round(p['x']-px),round(p['y']-py)))
def draw_actor(canvas,pose,ground=None,shadow=True):
 pieces,contacts,hand=pose
 if shadow and ground:
  root=next(p for p in pieces if p['name']=='torso')
  x=root['x'];s=root['scale']
  sh=Image.new('RGBA',(int(200*s),int(38*s)),(0,0,0,0));d=ImageDraw.Draw(sh)
  d.ellipse((12,5,sh.width-12,sh.height-5),fill=(25,16,20,80))
  sh=sh.filter(ImageFilter.GaussianBlur(7*s))
  canvas.alpha_composite(sh,(round(x-sh.width/2),round(ground-sh.height*.65)))
 for p in pieces:draw_piece(canvas,p)
 return contacts,hand
