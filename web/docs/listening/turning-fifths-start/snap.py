import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
C.RENDER["patch"]=os.path.join(C.BUILD,"render_patch")
FS=C.FS
s={**C.BASE,**C.PRESET["Turning fifths"]}
def env(y,a,b,w=0.05):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
ch=(57,64,69,72)
for lead in (0.2,4.2):
    ev=[(lead,lead+3,n,85) for n in ch]; L=P.script(s,ev,lead+3.2,"prelimit")
    print("lead",lead,"idle == stock:",C.raw_bytes(L,"stock")==C.raw_bytes(L,"patch"))
    for label,r,e in [("stock","stock",None),("follow 0.1","patch",{"PATCH_FOLLOW":0.1}),("snap 0.5","patch",{"PATCH_SNAP":0.5}),("snap 0.25","patch",{"PATCH_SNAP":0.25})]:
        x=C.render(L,r,e); print("  %-11s"%label," ".join("%3.0f"%v for v in env(x,lead,lead+2)))
