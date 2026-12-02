import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
ev,end=P.held(); end=13.5
s={**C.BASE,**C.PRESET["Turning fifths"]}
x=C.render(P.script(s,ev,end,"prelimit"),"stock")
m=np.fromfile("/tmp/claude-0/blind-mem1-d.f32",dtype=np.float32).reshape(-1,2).astype(float)
# the study's gain, and the encoder's delay found by correlation
g=10**((-20-C.loud(x,0.2,11.5))/20); pk=np.abs(x*g).max(); g*= (0.89/pk if pk>0.89 else 1)
y=x*g
best=max(range(0,3000),key=lambda l: np.dot(y[9600:30000,0],m[9600+l:30000+l,0]))
print("gain %.1f dB, peak after gain %.3f (cap engaged: %s), encoder delay %d samples"%(20*np.log10(g),pk,pk>0.89,best))
mm=m[best:best+len(y)]
for a,b in [(0.18,0.2),(0.2,0.26),(0.26,0.8),(0.8,2),(5,8)]:
    i0,i1=int(a*FS),int(b*FS); e=mm[i0:i1]-y[i0:i1]
    print("%.2f-%.2f  coding error %6.1f dB under the clip there, error level %6.1f dB"%(a,b,10*np.log10((y[i0:i1]**2).mean()/(e**2).mean()+1e-20) if (y[i0:i1]**2).mean()>0 else float('nan'),10*np.log10((e**2).mean()+1e-20)))
