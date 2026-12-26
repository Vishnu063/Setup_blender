"""Run from a terminal with Python 3.10+."""
import argparse, json, shutil, subprocess, os, wave, struct, math, hashlib
from pathlib import Path
from functools import lru_cache

BASE=Path(__file__).resolve().parent
OLD=Path.home()/'.gemini/antigravity/scratch/WhatIf_SuperSpeed'
BLENDER=os.getenv('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
RATE=24000

def run(*cmd):
    subprocess.run(list(map(str,cmd)),check=True)

def model_path(name):
    for d in [BASE/'private',OLD]:
        if d.is_dir():
            found=next(d.rglob(name),None)
            if found:
                return found
    raise FileNotFoundError(f'Place {name} under private/')

@lru_cache
def voice():
    from kokoro_onnx import Kokoro
    return Kokoro(str(model_path('kokoro-v1.0.onnx')),str(model_path('voices-v1.0.bin')))

def validate(job):
    assert job['location'] in ('park','pier')
    assert job['action'] in ('idle','walk','run')
    assert type(job['seconds']) is int and 1<=job['seconds']<=60
    assert 0<=job['move']<=job['seconds']
    assert (job['move']==0)==(job['action']=='idle')
    for start,speaker,line in job['speech']:
        assert 0<=start<job['seconds'] and speaker and line.strip()

def sound(job,d,silent):
    samples=bytearray(RATE*2*job['seconds'])
    mouth=[0.]*(job['seconds']*24)
    end=0
    if not silent:
        for n,(start,speaker,line) in enumerate(job['speech']):
            a,rate=voice().create(line,voice=speaker,speed=1.,lang='en-us')
            assert rate==RATE
            raw=(a.clip(-1,1)*30000).astype('<i2').tobytes()
            pos=round(start*RATE)*2
            if pos<end or pos+len(raw)>len(samples):
                raise ValueError(f'Overlapping or too long dialogue in {d}, line {n+1}')
            end=pos+len(raw)
            samples[pos:end]=raw
            if speaker==job.get('character_voice','am_fenrir'):
                for k in range(pos//2000,(end+1999)//2000):
                    vals=struct.unpack('<1000h',samples[k*2000:k*2000+2000])
                    mouth[k]=min(1,math.sqrt(sum(x*x for x in vals)/1000)/3200)
    with wave.open(str(d/'speech.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE',''))
        w.writeframes(samples)
    job['mouth']=mouth

def verify(file,seconds,height):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
    video=next(s for s in data['streams'] if s['codec_type']=='video')
    assert int(video['nb_frames'])==seconds*24 and video['r_frame_rate']=='24/1'
    assert video['height']==height and video['width']==height*16//9
    assert any(s.get('sample_rate')=='48000' for s in data['streams'])
    return data

def upload(folder,files):
    if not folder.is_dir():
        raise ValueError('Set --drive to an existing mounted Drive directory')
    dest=folder/'Setup_blender'/files[0].parent.name
    dest.mkdir(parents=True,exist_ok=True)
    for file in files:
        target=dest/file.name
        if not target.exists():
            shutil.copy2(file,target)
        if digest(file)!=digest(target):
            raise ValueError(f'Copy mismatch, preserved {target}')
    print('Local Drive mirror checked. Confirm remote sync in Google Drive.')

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('story',type=Path)
    parser.add_argument('--silent-test',action='store_true')
    parser.add_argument('--height',choices=[360,720,1080],type=int,default=720)
    parser.add_argument('--build-only',action='store_true')
    parser.add_argument('--open',action='store_true')
    parser.add_argument('--drive',type=Path)
    args=parser.parse_args()
    jobs=json.loads(args.story.read_text())
    assert jobs
    for j in jobs:
        validate(j)
    fingerprint=[digest(args.story),args.silent_test,args.height,BLENDER]+[digest(BASE/f) for f in ('studio.py','scene.py','motion.py')]
    if not args.silent_test:
        fingerprint.extend(digest(model_path(m)) for m in ('kokoro-v1.0.onnx','voices-v1.0.bin'))
    out=BASE/'output'/hashlib.sha256(str(fingerprint).encode()).hexdigest()[:12]
    out.mkdir(exist_ok=True,parents=True)
    print('Output',out,flush=True)
    clips=[]
    for i,j in enumerate(jobs,1):
        d=out/f'{i:03d}'
        d.mkdir(exist_ok=True)
        j.update(height=args.height,hold=j.get('hold',max(1,j['seconds']-j['move']-2.5)))
        blend=d/'shot.blend'
        if not (d/'built').exists():
            sound(j,d,args.silent_test)
            (d/'job.json').write_text(json.dumps(j))
            run(BLENDER,'-b','--factory-startup','--python-exit-code','1','-P',BASE/'scene.py','--',d)
            if not blend.exists():
                raise RuntimeError('Missing Blender output')
            (d/'built').touch()
        if args.open and i==1:
            subprocess.Popen([BLENDER,str(blend)])
        if args.build_only:
            continue
        clip=d/'shot.mp4'
        clips.append(clip)
        if (d/'verified').exists() and clip.exists():
            verify(clip,j['seconds'],args.height)
            continue
        run(BLENDER,'-b',blend,'-t','4','--python-expr','import bpy; bpy.context.scene.render.use_overwrite=False','-a')
        run('ffmpeg','-loglevel','error','-y','-framerate',24,'-start_number',1,'-i',d/'frame_%04d.png','-i',d/'speech.wav','-c:v','libx264','-crf',17,'-pix_fmt','yuv420p','-c:a','aac','-ar',48000,clip)
        verify(clip,j['seconds'],args.height)
        (d/'verified').touch()
    if args.build_only:
        return
    (out/'clips.txt').write_text(''.join(f'file {p.parent.name}/shot.mp4\nduration {job["seconds"]}\n' for p,job in zip(clips,jobs)))
    final=out/('silent-test.mp4' if args.silent_test else 'film.mp4')
    # Join PCM before AAC encoding so encoder delay never accumulates at cuts.
    with wave.open(str(out/'dialogue.wav'),'wb') as track:
        track.setparams((1,2,RATE,0,'NONE',''))
        for clip in clips:
            with wave.open(str(clip.parent/'speech.wav'),'rb') as source:
                track.writeframes(source.readframes(source.getnframes()))
    run('ffmpeg','-loglevel','error','-y','-f','concat','-i',out/'clips.txt','-i',out/'dialogue.wav',
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar',48000,'-movflags','+faststart',final)
    report=verify(final,sum(j['seconds'] for j in jobs),args.height)
    (out/'report.json').write_text(json.dumps(report,indent=2))
    print('Verified',final)
    if args.drive:
        upload(args.drive,[final,out/'report.json'])
if __name__=='__main__':
    main()
