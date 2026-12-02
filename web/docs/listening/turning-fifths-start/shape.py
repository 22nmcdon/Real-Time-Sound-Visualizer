import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
C.RENDER["patch"]=os.path.join(C.BUILD,"render_patch")
FS=C.FS
s={**C.BASE,**C.PRESET["Turning fifths"]}
def env(y,a,b,w=0.05):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
ch=(57,64,69,72); lead=4.2
ev=[(lead,lead+3,n,85) for n in ch]
for label,over,r,e in [("stock",{},"stock",None),("follow 0.03",{},"patch",{"PATCH_FOLLOW":0.03}),("strike 0",{"scanStrike":0},"stock",None),
                       ("picture 0",{"pictureAmount":0},"stock",None),("pic0+follow.03",{"pictureAmount":0},"patch",{"PATCH_FOLLOW":0.03}),("scan 0",{"oscScan":0},"stock",None)]:
    x=C.render(P.script({**s,**over},ev,lead+3.2,"prelimit"),r,e)
    print("%-16s"%label," ".join("%3.0f"%v for v in env(x,lead,lead+3)))
