import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
NOTES=(57,64,69,72)
def hz(n): return 440*2**((n-69)/12)
def offfund(seg):
    w=np.hanning(len(seg)); p=sum(np.abs(np.fft.rfft(seg[:,c]*w))**2 for c in range(2)); fr=np.fft.rfftfreq(len(seg),1/FS)
    on=np.zeros_like(p,bool)
    for n in NOTES: on|=np.abs(fr-hz(n))<15
    cen=(fr*p).sum()/p.sum()
    return 10*np.log10(p[~on].sum()/p.sum()+1e-15), cen
ev,end=P.held()
base={**C.BASE,**C.PRESET["Turning fifths"]}
variants={"shipped":{}, "scan0":{"oscScan":0}, "pic0":{"pictureAmount":0}, "both0":{"oscScan":0,"pictureAmount":0}}
for name,over in variants.items():
    x=C.render(P.script({**base,**over},ev,end,"prelimit"),"stock")
    row=[]
    for t in (0.2,0.25,0.3,0.35,0.4,0.5,0.6,0.8,1.0,1.5,2,3,5,8,11):
        seg=x[int(t*FS):int((t+0.05)*FS)]
        o,c=offfund(seg); r=10*np.log10((seg**2).mean())
        row.append("%.2f:%5.1f/%5.1f/%4.0f"%(t,r,o,c))
    print(name,"peak %.3f"%np.abs(x).max()); print("  "+"\n  ".join(row))
