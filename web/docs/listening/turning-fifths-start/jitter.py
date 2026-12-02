import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
ev,end=P.held(); end=8
s={**C.BASE,**C.PRESET["Turning fifths"]}
x=C.render(P.script(s,ev,end,"prelimit"),"stock"); d=C.render(P.script({**s,"oscScan":0},ev,end,"prelimit"),"stock")
def env(y,a,b,w=0.02):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2)))
for a,b in [(0.27,0.77),(0.77,1.5),(1.5,3),(5,7.5)]:
    e=env(x,a,b); f=env(d,a,b)
    # swing of the 20 ms level, and its frame-to-frame step
    print("%.2f-%.2f  today: 20ms level spread %4.1f dB, mean step %4.1f dB | Scan-0 null: spread %4.1f, step %4.1f"%(a,b,e.std(),np.abs(np.diff(e)).mean(),f.std(),np.abs(np.diff(f)).mean()))
print("20 ms levels, today, 0.20-0.80:"," ".join("%.0f"%v for v in env(x,0.2,0.8)))
print("20 ms levels, today, 5.00-5.60:"," ".join("%.0f"%v for v in env(x,5,5.6)))
