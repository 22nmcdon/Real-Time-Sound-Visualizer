import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
C.RENDER["patch"]=os.path.join(C.BUILD,"render_patch")
FS=C.FS
s={**C.BASE,**C.PRESET["Turning fifths"]}
def env(y,a,b,w=0.02):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
def show(label,x,t):
    e=env(x,t,t+3.0)
    print("%-40s first 60 ms %5.1f | 0.1-0.6 min %5.1f mean %5.1f spread %3.1f | 0.6-1 %5.1f | 1-3 s %5.1f spread %3.1f"%(label,e[:3].mean(),e[5:30].min(),e[5:30].mean(),e[5:30].std(),e[30:50].mean(),e[50:150].mean(),e[50:150].std()))
ch=(57,64,69,72)
for lead in (0.2,4.2):
    ev=[(lead,lead+3,n,85) for n in ch]
    L=P.script(s,ev,lead+3.2,"prelimit")
    st=C.raw_bytes(L,"stock"); idle=C.raw_bytes(L,"patch")
    print("lead %.1f: patched copy idle == stock to the bit:"%lead, st==idle)
    show("  stock",C.render(L,"stock"),lead)
    for f in (0.3,0.1,0.03):
        show("  follow %.2f s"%f,C.render(L,"patch",{"PATCH_FOLLOW":f}),lead)
