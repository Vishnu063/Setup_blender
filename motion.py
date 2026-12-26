"""Distances in scene units, time in seconds."""
import math

def gait(t, stop, action):
    if not stop or action == "idle":
        return 0., [(s*.13,0.) for s in (-1,1)], 0., 0.
    run = action == "run"
    steps = max(2, round(stop*(3 if run else 2)))
    phase = min(t/stop,1)*steps
    index = min(int(phase),steps-1)
    u = phase-index
    stride = .76 if run else .58
    # Ease the root into the first and out of the final contact.
    x = phase*stride
    if index==0:
        x += stride*(u-1)*u*(1-u)
    if index==steps-1:
        x += stride*u*u*(1-u)
    feet = []
    for i in range(2):
        # Fixed world targets during stance, with an arcing swing.
        def plant(k):
            if k<0:
                return -.12
            if k>=steps:
                return steps*stride+.12
            return (k+.5)*stride
        if i==index%2:
            feet.append((plant(index),0.))
        else:
            a,b=plant(index-1),plant(index+1)
            feet.append((a+(b-a)*u*u*(3-2*u),(.19 if run else .105)*math.sin(math.pi*u)**2))
    fade=min(1,phase,steps-phase)
    return x, feet, math.sin(math.pi*u)**2*.042*fade, math.cos(math.pi*phase)*fade

def joint(a,b,length):
    dx,dz=b[0]-a[0],b[1]-a[1]
    d=max(1e-8,math.hypot(dx,dz))
    bend=math.sqrt(max(0,length**2-(d/2)**2))
    return ((a[0]+b[0])/2-dz/d*bend,(a[1]+b[1])/2+dx/d*bend)

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
