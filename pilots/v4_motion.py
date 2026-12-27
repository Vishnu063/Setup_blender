"""Shot-local foot support schedule for Pip. Units are Blender scene metres."""
import math
PIP_STEPS={
 'L':[(250,263,274),(285,303,309),(312,322,327),(332,341,344),(355,361,364),(369,378,381),(409,419,430)],
 'R':[(268,279,286),(303,313,318),(321,331,335),(341,350,351),(350,359,365),(361,370,374),(418,427,440)],
}
def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def shortest(a,b,t):
    return a+((b-a+math.pi)%(2*math.pi)-math.pi)*t
def foot_at(frame,steps,anchor,initial,lift=.21):
    """Fixed world anchor in stance, smooth position and swing height between steps."""
    old=initial
    for start,end,mid in steps:
        dest=anchor(mid)
        if frame<start:return old,True
        if frame<=end:
            u=(frame-start)/(end-start)
            q=ease(u)
            return (old[0]+(dest[0]-old[0])*q,old[1]+(dest[1]-old[1])*q,
                    old[2]+(dest[2]-old[2])*q+lift*math.sin(math.pi*u)**2,
                    shortest(old[3],dest[3],q)),u==0 or u==1
        old=dest
    return old,True
