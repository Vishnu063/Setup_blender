"""Mouth cues from real speech. Native Flite segment timing for guide; Rhubarb for Kokoro.
No synthesis fallback when the project requests Kokoro.
"""
import argparse,ctypes as C,ctypes.util,json,subprocess,tempfile,re
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
import numpy as np
from math import gcd
# Values: closed, consonant, medium, wide, round, pucker, labiodental, tongue, rest.
PHONE_GROUPS={
'A':{'p','b','m'}, 'C':{'eh','ae','ah','ax','ay','ey','er'}, 'D':{'aa','aw','ay','ae'},
'E':{'oh','ao','ow','oy'}, 'F':{'uw','uh','w'}, 'G':{'f','v'}, 'H':{'l','th','dh'},
'X':{'pau','sil','h#','sp','spn'}
}
def phone_shape(phone):
    phone=phone.lower().rstrip('012')
    for group in ('X','A','G','H','F','E','D','C'):
        if phone in PHONE_GROUPS[group]:return group
    return 'B'
def validate(cues,duration):
    if not cues:raise ValueError('Empty mouth cue list')
    last=0
    for cue in cues:
        a,z,c=cue['start'],cue['end'],cue['value']
        if c not in set('ABCDEFGHX') or z<=a or a<last-.025 or z>duration+.08:raise ValueError(f'Bad cue {cue}')
        if a>last+.12:raise ValueError(f'Uncovered speech interval {last}–{a}')
        last=z
    if last<duration-.12:raise ValueError('Cues do not cover the recording')
    return cues
def flite_segments(text,out,voice='slt'):
    lib=C.CDLL(ctypes.util.find_library('flite'),mode=C.RTLD_GLOBAL)
    def api(l,n,ret,*args):
        fn=getattr(l,n);fn.restype=ret;fn.argtypes=list(args);return fn
    P,S=C.c_void_p,C.c_char_p
    api(lib,'flite_init',C.c_int)()
    vl=C.CDLL(ctypes.util.find_library('flite_cmu_us_'+voice),mode=C.RTLD_GLOBAL)
    v=api(vl,'register_cmu_us_'+voice,P,S)(None)
    utt=api(lib,'flite_synth_text',P,S,P)(text.encode(),v)
    if not utt:raise RuntimeError('Flite could not synthesize transcript')
    rel=api(lib,'utt_relation',P,P,S)(utt,b'Segment')
    it=api(lib,'relation_head',P,P)(rel)
    nxt=api(lib,'item_next',P,P);feat=api(lib,'item_feat_string',S,P,S);flt=api(lib,'item_feat_float',C.c_float,P,S)
    cues=[];start=0.
    while it:
        end=float(flt(it,b'end'));phone=feat(it,b'name').decode()
        if end>start:cues.append({'start':start,'end':end,'value':phone_shape(phone),'phoneme':phone})
        start=end;it=nxt(it)
    wave=api(lib,'utt_wave',P,P)(utt)
    if api(lib,'cst_wave_save_riff',C.c_int,P,S)(wave,str(out).encode())!=0:raise RuntimeError('Flite could not write guide')
    api(lib,'delete_utterance',None,P)(utt)
    return cues
def load_wave(path):
    rate,v=wavfile.read(path);v=v.astype(float)
    if v.ndim>1:v=v.mean(axis=1)
    return rate,v
def guide_cues(text,stem,tempo,work):
    if abs(tempo-1)>.002:raise ValueError('Guide changed tempo: use an audio aligner instead')
    native=work/'flite.wav';cues=flite_segments(text,native)
    a,u=load_wave(native);b,v=load_wave(stem)
    g=gcd(a,b);u=resample_poly(u,b//g,a//g)
    n=min(len(u),len(v));correlation=float(np.corrcoef(u[:n],v[:n])[0,1])
    if not np.isfinite(correlation) or correlation<.98 or abs(len(u)-len(v))>b*.04:
        raise ValueError(f'Guide audio does not match timed synthesis: correlation={correlation:.3f}')
    dur=len(v)/b
    cues[-1]['end']=dur
    return validate(cues,dur),correlation
def rhubarb_cues(executable,text,stem,work):
    transcript=work/'dialogue.txt';transcript.write_text(text)
    out=work/'mouth.json'
    subprocess.run([str(executable),'-f','json','--dialogFile',str(transcript),'-o',str(out),str(stem)],check=True)
    rate,v=load_wave(stem)
    return validate(json.loads(out.read_text())['mouthCues'],len(v)/rate)
def pocketsphinx_cues(text,stem):
    """Two-pass acoustic forced alignment to the normalized English transcript.
    Phones are timestamped by the acoustic decoder. Requires PocketSphinx 5.x
    with the bundled US English model; verify locally before final approval.
    """
    from pocketsphinx import Decoder
    rate,v=load_wave(stem);g=gcd(rate,16000)
    pcm=resample_poly(v,16000//g,rate//g)
    pcm=np.asarray(np.clip(pcm,-32768,32767),dtype='<i2').tobytes()
    transcript=' '.join(re.findall(r"[a-z]+(?:'[a-z]+)?",text.lower()))
    decoder=Decoder(samprate=16000,frate=100)
    decoder.set_align_text(transcript)
    decoder.start_utt();decoder.process_raw(pcm,full_utt=True);decoder.end_utt()
    decoder.set_alignment()
    decoder.start_utt();decoder.process_raw(pcm,full_utt=True);decoder.end_utt()
    alignment=decoder.get_alignment()
    if not alignment:raise ValueError('No acoustic phone alignment')
    duration=len(v)/rate
    cues=[];last=0.
    for phone in alignment.phones():
        a=phone.start/100;z=min(duration,(phone.start+phone.duration)/100)
        if z<=a:continue
        if a-last>.02:cues.append({'start':last,'end':a,'value':'X'})
        cues.append({'start':a,'end':z,'value':phone_shape(phone.name),'phoneme':phone.name})
        last=z
    if last<duration:cues.append({'start':last,'end':duration,'value':'X'})
    return validate(cues,duration)

def main():
    p=argparse.ArgumentParser();p.add_argument('audio_dir',type=Path);g=p.add_mutually_exclusive_group();g.add_argument('--rhubarb',type=Path);g.add_argument('--pocketsphinx',action='store_true')
    args=p.parse_args()
    for hero in ('Pip','Nori'):
        d=json.loads((args.audio_dir/f'{hero}.json').read_text())
        lines=[(i,x) for i,x in enumerate(d['lines']) if x['role']=='character']
        result=[]
        for i,line in lines:
            stem=args.audio_dir/f'{hero}-{i}.wav'
            with tempfile.TemporaryDirectory() as tmp:
                work=Path(tmp)
                if d['source']=='flite-guide' and not args.rhubarb and not args.pocketsphinx:
                    cues,corr=guide_cues(line['text'],stem,line['tempo'],work)
                    engine='flite-segment-timing';print(hero,'same-waveform correlation',corr)
                elif args.rhubarb:
                    cues=rhubarb_cues(args.rhubarb,line['text'],stem,work);engine='rhubarb-audio-alignment'
                else:
                    cues=pocketsphinx_cues(line['text'],stem);engine='pocketsphinx-phoneme-alignment'
                for c in cues:
                    result.append(dict(c,start=c['start']+line['start'],end=c['end']+line['start']))
        (args.audio_dir/f'{hero}-visemes.json').write_text(json.dumps({'voice':d['source'],'alignment':engine,'cues':result},indent=2))
        print(hero,engine,len(result),'cues')
if __name__=='__main__':main()
