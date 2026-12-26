"""Convert blank-line separated script blocks into storyboard jobs."""
import re
from pathlib import Path

PARTS = {'head','mouth','coat','shoe','hand','sleeve','thigh','shin','background'}

def artwork(folder):
    if not folder:
        return {}
    files = {p.stem:str(p.resolve()) for p in Path(folder).glob('*.png') if p.stem in PARTS}
    if not files:
        raise ValueError('No supported artwork. See README for PNG names.')
    for path in files.values():
        with open(path,'rb') as image:
            if image.read(8)!=b'\x89PNG\r\n\x1a\n':
                raise ValueError(f'Invalid PNG: {path}')
    return files

def parse(text, narrator='am_michael', actor='am_fenrir'):
    if actor==narrator:
        raise ValueError('Use distinct actor and narrator voices')
    result=[]
    for i,block in enumerate(re.split(r'\n\s*\n',text.strip()),1):
        lines=block.splitlines()
        place,action,duration='park','idle','10'
        camera,fx='auto','none'
        if lines and lines[0].startswith('['):
            header=re.fullmatch(r'\[(park|pier) (idle|walk|run|fly) (\d+)(?: (wide|close|track|auto) (none|spark|pulse|burst))?\]',lines.pop(0))
            if not header:
                raise ValueError(f'Shot {i}: expected [park fly 10] or similar')
            place,action,duration,angle,effect=header.groups()
            if angle:
                camera,fx=angle,effect
        seconds=int(duration)
        if not 1<=seconds<=60:
            raise ValueError(f'Shot {i}: duration must be 1–60 seconds')
        speech=[]
        for line in lines:
            speaker,sep,words=line.partition(':')
            if sep and speaker.lower() in ('max','actor','narrator'):
                voice=actor if speaker.lower()!='narrator' else narrator
            else:
                voice,words=narrator,line
            if not words.strip():
                raise ValueError(f'Shot {i}: missing dialogue')
            speech.append([None,voice,words.strip()])
        if not speech:
            raise ValueError(f'Shot {i}: empty script')
        result.append(dict(location=place,action=action,seconds=seconds,
                           move=0 if action=='idle' else min(seconds,6),
                           camera=camera,fx=fx,speech=speech,character_voice=actor,drop=False))
    return result

def timestamp(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000)
    m,ms=divmod(ms,60000)
    s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

def subtitles(jobs):
    offset=0
    cues=[]
    for job in jobs:
        for start,end,line in job.get('cues',[]):
            cues.append(f'{len(cues)+1}\n{timestamp(offset+start)} --> {timestamp(offset+end)}\n{line}\n')
        offset+=job['seconds']
    return '\n'.join(cues)
