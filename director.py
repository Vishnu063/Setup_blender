"""Compile director notes without letting stage directions enter Kokoro."""
import argparse
from pathlib import Path
from screenplay import parse

def clock(t):
    return f'{t//60:02}:{t%60:02}'

def compile_plan(text):
    shots=[]
    notes=['# Episode timeline','', 'Times end at the next cut. Frames are inclusive.','']
    elapsed=count=words=gaps=0
    for n,line in enumerate(text.splitlines(),1):
        if not line.strip():
            continue
        fields=[v.strip() for v in line.split('|')]
        if len(fields)!=10 or not all(fields):
            raise ValueError(f'Line {n} requires ten nonempty fields')
        beat,length,place,action,camera,fx,spoken,pose,move,sound=fields
        b,d=int(beat),int(length)
        if b!=elapsed//10+1 or b>60 or not 2<=d<=6 or elapsed+d>b*10:
            raise ValueError(f'Line {n} breaks beat timing at {clock(elapsed)}')
        count+=1
        if count>3 or spoken.partition(':')[0] not in ('Narrator','Max') or ':' not in spoken:
            raise ValueError(f'Line {n} needs a valid speaker and at most three shots per beat')
        header=f'[{place} {action} {d} {camera} {fx}]'
        shot=header+'\n'+spoken
        parse(shot)
        shots.append(shot)
        words+=len(spoken.partition(':')[2].split())
        gaps+=int(pose.startswith('NEEDS'))
        end=elapsed+d
        notes.extend([f'## {b:02}.{count} · {clock(elapsed)}–{clock(end)} · frames {elapsed*24+1}–{end*24}',
                      '',header,'',spoken,'',f'- Action — {pose}',f'- Camera — {move}',f'- Sound and light — {sound}',''])
        elapsed=end
        if elapsed%10==0:
            count=0
    if elapsed!=600:
        raise ValueError(f'Expected 600 seconds, got {elapsed}')
    return '\n\n'.join(shots)+'\n','\n'.join(notes),f'{len(shots)} shots, 600 seconds, 14400 frames, {words} words, {gaps} NEEDS flags'

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    source=parser.parse_args().source
    story,notes,report=compile_plan(source.read_text(encoding='utf-8-sig'))
    targets=[source.with_name(name) for name in ('story.txt','shots.md')]
    if source.resolve() in [p.resolve() for p in targets]:
        parser.error('Use a separate director.txt source')
    for p,data in zip(targets,(story,notes)):
        p.write_text(data,encoding='utf-8')
    print(report)
