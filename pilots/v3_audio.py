"""Generate guide narration or real Kokoro speech, with exact per-line cue windows."""
import argparse,json,subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
from pace_plan import FPS,END,LINES,time
p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--guide',action='store_true',help='Explicitly select temporary Flite scratch speech')
p.add_argument('--model',type=Path)
p.add_argument('--voices',type=Path)
args=p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
if not args.guide:
    if not args.model or not args.voices: p.error('Kokoro needs --model and --voices or explicitly choose --guide')
    from kokoro_onnx import Kokoro
    model=Kokoro(str(args.model),str(args.voices))
R=48000
rng=np.random.default_rng(7)
def resample(buf,rate):
    buf=buf.astype(float)
    if buf.ndim>1:buf=buf.mean(axis=1)
    g=gcd(rate,R)
    return resample_poly(buf,R//g,rate//g)
def timestamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
def atempo(v,speed,stem):
    raw=stem.with_suffix('.raw.wav')
    wavfile.write(raw,R,np.int16(np.clip(v,-1,1)*30000))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'atempo={speed:.6f}',str(stem)],check=True)
    raw.unlink()
    return wavfile.read(stem)[1].astype(float)/32768
def synth(hero,role,txt,stem):
    if args.guide:
        voice='rms' if role=='narrator' else 'slt'
        words=stem.with_suffix('.txt')
        words.write_text(txt)
        subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'flite=textfile={words}:voice={voice}','-ar',str(R),str(stem)],check=True)
        words.unlink()
        rate,buf=wavfile.read(stem)
    else:
        voice='am_michael' if role=='narrator' else ('af_heart' if hero=='Nori' else 'am_fenrir')
        buf,rate=model.create(txt,voice=voice,speed=1.05,lang='en-us')
    v=resample(buf,rate)
    return v/max(1e-9,np.max(np.abs(v)))
def mix(at,v):
    i=max(0,round(at*R));n=max(0,min(len(v),len(audio)-i))
    if n: audio[i:i+n]+=v[:n]
def fx(t,d,hz,vol,noise=0):
    u=np.arange(round(d*R))/R
    mix(time(hero,t),vol*(np.sin(2*np.pi*hz*u)+noise*rng.standard_normal(len(u)))*np.minimum(1,u*500)*np.exp(-6*u/d))
for hero,lines in LINES.items():
    audio=rng.normal(size=END*R//FPS)*.0019
    caps=[];cues=[];delivery=[]
    for index,(at,stop,txt,role) in enumerate(lines):
        stem=args.output/f'{hero}-{index}.wav'
        v=synth(hero,role,txt,stem)
        # Fit dialogue in its planned window without pitching it up. Reject unnatural compression.
        speed=max(1,len(v)/R/(stop-at-.04))
        if speed>1.25:raise ValueError(f'{hero} line {index} needs shorter wording: {speed:.2f}x')
        if speed>1.002:v=atempo(v,speed,stem)
        if at+len(v)/R>stop:raise ValueError('Slot overflow')
        wavfile.write(stem,R,np.int16(v*28000))
        end=at+len(v)/R
        mix(at,.68*v)
        caps.append(f'{index+1}\n{timestamp(at)} --> {timestamp(end)}\n{txt}\n\n')
        delivery.append({'text':txt,'role':role,'start':at,'end':end,'tempo':round(speed,3)})
        if role=='character':
            # Waveform-driven openness only. No phoneme recognition is claimed.
            w=R//FPS
            threshold=max(.024,np.max(np.abs(v))*.06)
            first=round(at*FPS)+1
            cues.append([first-1,0])
            for j in range(0,len(v),w):
                rms=np.sqrt(np.mean(v[j:j+w]**2))
                cues.append([first+j//w,round(float(np.clip((rms-threshold)*3.1,0,1)),3)])
            cues.append([first+(len(v)+w-1)//w,0])
    if hero=='Pip':
        for h in [1310,2660,3410]:fx(.21,1.35,h,.09)
        fx(3.98,.18,412,.1,.38)
        for t in [8.91,16.49,17.43]:
            fx(t,.4,181,.1,.75)
            for i in range(22):fx(t+rng.uniform(0,.46),rng.uniform(.14,.62),rng.uniform(1300,5100),.021,.13)
        for t in [13.6,13.98,14.34,14.72,15.24,15.64,16.19]:fx(t,.18,125,.17,.18)
    else:
        for t in [3.41,3.71,6.13,17.45,17.7,18.02]:fx(t,.22,250,.11,.38)
        for t in [6.39,6.99,7.59]:fx(t,.22,809,.048)
        for t in [18.12,18.41,19.03]:fx(t,.37,92,.3,.14);fx(t,.16,192,.19,.04)
        for t in np.arange(0,20,1.8):fx(t,1.8,64,.027,.004)
    (args.output/f'{hero}.srt').write_text(''.join(caps))
    (args.output/f'{hero}.json').write_text(json.dumps({'source':'flite-guide' if args.guide else 'kokoro-onnx','lines':delivery,'mouth':cues},indent=2))
    wavfile.write(args.output/f'{hero}.wav',R,np.int16(np.tanh(audio)*30000))
    print(hero,delivery)
