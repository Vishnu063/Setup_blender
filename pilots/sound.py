"""Temporary dialogue and procedural foley. Pass a folder of matching WAV stems for Kokoro."""
from pathlib import Path
import sys, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
voices=Path(sys.argv[2]) if len(sys.argv)>2 else None
R=48000
rng=np.random.default_rng(429)
def put(t,v):
    i=int(t*R)
    audio[i:i+len(v)]+=v[:len(audio)-i]
def fx(t,d,hz,vol,noise=0,drop=0):
    u=np.arange(int(R*d))/R
    wave=(np.sin(2*np.pi*(hz*u-drop*u**2/2))+noise*rng.standard_normal(len(u)))
    put(t,vol*wave*np.exp(-6*u/d)*np.minimum(1,600*u))
def say(at,txt,voice='rms'):
    path=(voices or root)/(hero+str(at)+'.wav')
    if not voices:
        subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',f'flite=text={txt}:voice={voice}','-ar','48000',str(path)],check=True)
    rate,v=wavfile.read(path)
    v=v.astype(float)
    if v.ndim>1:v=v.mean(1)
    g=gcd(rate,R)
    v=resample_poly(v,R//g,rate//g)
    if at+len(v)/R>20:raise ValueError('Speech exceeds shot')
    put(at,.69*v/max(abs(v)))
    print(path,at,round(at+len(v)/R,2))
def sub(a,z,txt):
    def stamp(t):return f'00:00:{t:06.3f}'.replace('.',',')
    caps.append(f'{len(caps)+1}\n{stamp(a)} --> {stamp(z)}\n{txt}\n\n')
for hero in ['Pip','Nori']:
    audio=rng.normal(size=20*R)*.0019;caps=[]
    if hero=='Pip':
        say(.46,'You heard the bell. Four seconds before you touched it.')
        say(6.12,'Hello?', 'slt')
        say(9.16,'Then you heard glass break.')
        say(11.3,'But the clock was still in one piece.')
        say(17.88,'This time you listened.')
        for line in [(.46,1.84,'You heard the bell'),(1.85,3.99,'four seconds early.'),(9.16,10.99,'Then you heard glass break.'),(11.3,13.66,'But the clock was still in one piece.'),(17.88,19.83,'This time you listened.')]:sub(*line)
        for h in [1310,2660,3410]:fx(.21,2,h,.092)
        fx(3.98,.18,412,.1,.38)
        for t in [8.91,16.49,17.43]:
            fx(t,.4,181,.1,.75)
            for i in range(34):fx(t+rng.uniform(0,.46),rng.uniform(.14,.62),rng.uniform(1300,5100),.023,.13,1400)
        for t in [13.6,13.98,14.34,14.72,15.24,15.64,16.19]:fx(t,.25,125,.17,.18,460)
    else:
        say(.23,'Every house had to keep one light burning.')
        say(5.9,'When a light went out a house vanished from the map.')
        say(10.45,'That is my brother’s street.'.replace('’s','s'),'slt')
        say(13.72,'One fuse. Two homes.')
        for line in [(.23,1.17,'every house'),(1.18,2.03,'had to keep'),(2.04,3.25,'one light burning'),(5.9,7.29,'when a light went out'),(7.3,8.23,'a house vanished'),(8.24,9.45,'from the map'),(10.45,11.18,"that’s my"),(11.19,12.52,"brother’s street"),(13.72,14.66,'one fuse'),(14.73,15.86,'two homes')]:sub(*line)
        for t in [3.41,3.71,6.13,17.45,17.7,18.02]:
            fx(t,.25,250,.11,.38,650)
        for t in [6.39,6.99,7.59]:fx(t,.25,809,.048)
        for t in [18.12,18.41,19.03]:
            fx(t,.49,92,.3,.14,94);fx(t,.22,192,.19,.04)
        for t in np.arange(0,20,1.8):fx(t,2.4,64,.027,.004,4)
    audio=np.tanh(audio)
    (root/(hero+'.srt')).write_text(''.join(caps))
    wavfile.write(root/(hero+'.wav'),R,(audio*30000).astype('int16'))
