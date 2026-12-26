import os
from PIL import Image,ImageDraw
from pathlib import Path
out=Path(os.environ.get('FANTASY_OUTPUT', 'private/characters/fantasy')).resolve()/'faces';out.mkdir(parents=True,exist_ok=True)
states=['neutral','speak_a','speak_o','shock','grit','sad','angry','happy']
for s in states:
 im=Image.new('RGBA',(768,640));d=ImageDraw.Draw(im)
 def ellipse(b,fill,outline=None,width=1):d.ellipse(b,fill,outline,width)
 def line(p,fill,width=20):d.line(p,fill,width,joint='curve')
 white='#fff6eb';black='#141b2a';iris='#312920'
 for cx in [230,538]:
  if s=='happy':
   d.arc((cx-85,180,cx+85,326),180,360,white,29)
  else:
   h=200 if s=='shock' else 170
   ellipse((cx-91,175,cx+91,175+h),white)
   px=cx+(15 if s=='neutral' else 0);pw=24 if s=='shock' else 52
   ellipse((px-pw,219,px+pw,219+106),iris);ellipse((px-pw+11,232,px+pw-8,304),black)
   ellipse((px-22,228,px+2,251),'#ffffff')
   if s=='sad':line([(cx+50,336),(cx+60,410)],'#47cfff',19)
  if s=='angry':line([(cx-90,139 if cx<300 else 174),(cx+90,174 if cx<300 else 139)],white,29)
  elif s=='sad':line([(cx-78,163 if cx<300 else 128),(cx+78,128 if cx<300 else 163)],white,25)
  else:d.arc((cx-90,100,cx+90,176),188,352,white,25)
 if s=='neutral':
  d.rounded_rectangle((315,418,453,445),13,fill=white)
 elif s=='grit':
  d.rounded_rectangle((265,402,503,480),20,fill=white)
  for x in range(300,500,35):line([(x,405),(x,477)],black,7)
  line([(270,440),(500,440)],black,7)
 elif s=='sad':
  d.arc((306,415,462,500),190,350,white,18)
 else:
  w,h=(170,128) if s in ['speak_a','angry'] else (115,145) if s in ['speak_o','shock'] else (210,126)
  ellipse((384-w//2,401,384+w//2,401+h),'#160e18')
  if s not in ['shock','speak_o']: d.rounded_rectangle((384-w//2+20,410,384+w//2-20,432),10,white)
  ellipse((349,401+h-43,419,401+h-8),'#ee6670')
 if s=='shock':d.polygon([(660,160),(678,200),(642,200)],fill='#79e6ff')
 im.save(out/(s+'.png'))
