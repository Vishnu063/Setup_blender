from puppet import actor_pose,walk_feet
from pathlib import Path
from math import sin,cos,pi
import json
base=Path(__file__).resolve().parent
# Local coordinates, ground=276. Hip root in walking action moves a cycle in world space.
def sample(name,i,n):
 t=i/30
 if name=='Walk':
  v=165;x=v*t;g=276
  hips=(x,8+4*cos(t*2*pi/.48));p=actor_pose(hips,g,'neutral',tilt=2,headtilt=-2,gesture='walk',phase=t/.96,feet=walk_feet(t,0,v,g))
 elif name=='Reach':
  f=min(1,i/(n-1));x=0;g=276
  wrist=(55+137*(.5-.5*cos(pi*f)),35-166*(.5-.5*cos(pi*f)))
  p=actor_pose((0,0),g,'neutral',tilt=4*f,headtilt=-3,gesture='idle',wrist=wrist)
 elif name=='Reaction':
  x=0;g=276;u=min(1,i/12)
  p=actor_pose((0,3*sin(pi*u)),g,'neutral' if i<5 else 'shock' if i<24 else 'determined',tilt=-8*u,headtilt=-6*u,gesture='shock' if i>5 else 'idle')
 else:
  x=0;g=276;p=actor_pose((0,2*sin(t*2*pi*.7)),g,'neutral',tilt=.7*sin(t*2*pi*.7),headtilt=.8*sin(t*2*pi*.7),gesture='idle')
 return dict(frame=i+1,root=[x,0],pieces=p[0])
data={'rest':actor_pose((0,0),276)[0],'actions':{}}
for name,n in [('Idle',61),('Walk',30),('Reach',31),('Reaction',46)]:
 data['actions'][name]=[sample(name,i,n) for i in range(n)]
(base/'assets'/'action_data.json').write_text(json.dumps(data,indent=1))
