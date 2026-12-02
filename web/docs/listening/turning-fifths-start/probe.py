import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
FS=C.FS
def held(): return [(0.2, 11.5, n, 85) for n in (57, 64, 69, 72)], 13.5
def script(setup, ev, end, what, every=None):
    L=[["make",FS,C.code_of(setup)],["record",what,None]]
    if every: L.append(["every",every[0]]+every[1])
    msgs=[(a,1,(0x90,n,v)) for a,b,n,v in ev]+[(b,0,(0x80,n,0)) for a,b,n,v in ev]
    for t,_,m in sorted(msgs,key=lambda e:(e[0],e[1])): L+=[["to",round(t,4)],["midi",*m]]
    L+=[["to",end],["record",what]]
    return L
def env(x, win=0.01):
    n=int(win*FS); m=len(x)//n
    s=x[:m*n].reshape(m,n,2)
    return np.sqrt((s**2).mean(axis=(1,2))), np.abs(s).max(axis=(1,2))
if __name__=="__main__":
    name=sys.argv[1] if len(sys.argv)>1 else "Turning fifths"
    setup={**C.BASE,**C.PRESET[name]}
    ev,end=held()
    for what in ("prelimit","heard"):
        x,out=C.readings(script(setup,ev,end,what,(0.02,["stage","limiter"])),"stock")
        r,p=env(x)
        print(what, "peak", np.abs(x).max().round(3))
        for t in [0.2,0.21,0.22,0.23,0.25,0.3,0.35,0.4,0.5,0.6,0.7,0.8,1.0,1.2,1.5,2,3,5,8,11]:
            i=int(t/0.01); print("  %5.2f rms %6.1f dB peak %.3f"%(t,20*np.log10(r[i]+1e-12),p[i]))
        if what=="heard":
            lines=out.splitlines()
            for l in lines[:120]: print(l)
