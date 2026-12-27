"""Frame-accurate editorial preflight for new original scripts.

The reference's video is silent, so suggested narration tempo is a production
target, NOT a measurement. Warnings require human playback review.
"""
import argparse
import json
from pathlib import Path
import math

REQUIRED = ('subject', 'action', 'change', 'camera', 'expression', 'lighting', 'sound', 'transition')

def validate_plan(plan):
    fps = plan['fps']
    total = plan['total_frames']
    if type(fps) is not int or fps not in (24,30,60) or type(total) is not int or total <= 0:
        raise ValueError('Use a supported integer FPS and positive total_frames')
    shots=plan['shots']
    if not shots: raise ValueError('Missing shots')
    cursor=0
    warnings=[]
    for i, shot in enumerate(shots,1):
        a,z=shot['start_frame'],shot['end_frame']
        if type(a) is not int or type(z) is not int or a!=cursor or z<=a or z>total:
            raise ValueError(f'Shot {i}: gap, overlap, invalid frames or duration')
        for field in REQUIRED:
            if not isinstance(shot.get(field),str) or not shot[field].strip():
                raise ValueError(f'Shot {i}: missing {field}')
        duration=(z-a)/fps
        if duration>3 and not str(shot.get('hold_reason','')).strip():
            warnings.append(f'Shot {i}: {duration:.2f}s; justify hold or cut on new information')
        if duration<.5 and not shot.get('insert',False):
            warnings.append(f'Shot {i}: very short; confirm action reads at normal speed')
        if i>1 and shot['change'].strip().lower()==shots[i-2]['change'].strip().lower():
            warnings.append(f'Shot {i}: repeats preceding state; confirm it advances the story')
        cursor=z
    if cursor!=total:raise ValueError('Timeline does not cover intended duration')
    # Audio is on a separate timeline, so lines may continue across picture cuts.
    for i,line in enumerate(plan.get('speech',[]),1):
        a,z=line['start_frame'],line['end_frame']
        if type(a) is not int or type(z) is not int or not 0<=a<z<=total:
            raise ValueError(f'Line {i}: invalid slot')
        if not str(line.get('speaker','')).strip() or not str(line.get('text','')).strip():
            raise ValueError(f'Line {i}: missing speaker or text')
        measured=line.get('measured_seconds')
        if measured is None:
            warnings.append(f'Line {i}: generate actual Kokoro stem before locking timing')
            continue
        if not isinstance(measured,(int,float)) or not math.isfinite(measured) or measured<=0:
            raise ValueError(f'Line {i}: invalid measured duration')
        if measured>(z-a)/fps+1/fps:
            raise ValueError(f'Line {i}: actual speech overflows its slot; rewrite or reblock')
        wpm=60*len(line['text'].split())/measured
        if not 125<=wpm<=190:
            warnings.append(f'Line {i}: {wpm:.0f} WPM; listen for unnatural delivery')
        if line.get('engine')!='kokoro-onnx':
            warnings.append(f'Line {i}: not verified Kokoro; production voice pending')
    return {'fps':fps,'duration_seconds':total/fps,'shot_count':len(shots),'warnings':warnings}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('plan',type=Path)
    a=p.parse_args()
    print(json.dumps(validate_plan(json.loads(a.plan.read_text())),indent=2))
