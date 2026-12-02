import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
chords=[[57,60,64],[53,57,60],[55,60,64],[55,59,62]]*2
ev=[(0.2+i*1.4,0.2+(i+1)*1.4-0.1,n,80) for i,ch in enumerate(chords) for n in ch]; end=0.2+8*1.4+2
s={**C.BASE,**C.PRESET["Turning fifths"]}
x=C.render(P.script(s,ev,end,"prelimit"),"stock"); d=C.render(P.script({**s,"oscScan":0},ev,end,"prelimit"),"stock")
def env(y,a,b,w=0.02):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
for i in range(8):
    t=0.2+i*1.4
    e=env(x,t,t+1.3); f=env(d,t,t+1.3)
    print("chord %d at %.1f: today first 60 ms %5.1f, 0.1-0.6 s min %5.1f mean %5.1f, 0.8-1.3 %5.1f | Scan-0: %5.1f %5.1f %5.1f"%(
        i+1,t,e[:3].mean(),e[5:30].min(),e[5:30].mean(),e[40:65].mean(),f[:3].mean(),f[5:30].mean(),f[40:65].mean()))
