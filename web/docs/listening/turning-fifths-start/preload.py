import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
tf={**C.BASE,**C.PRESET["Turning fifths"]}
def env(y,a,b,w=0.05):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
for gap in (0.1,0.3,1.0):
    L=[["make",FS,C.code_of(C.BASE)],["record","prelimit",None],["to",3.0],["setup",C.code_of(tf)],["every",1/240,"table"]]
    on=3.0+gap
    L+=[["to",on]]+[["midi",0x90,n,85] for n in (57,64,69,72)]+[["to",on+2]]+[["record","prelimit"]]
    x,out=C.readings(L,"stock")
    ft=None
    for b in out.split("at ")[1:]:
        ls=b.strip().splitlines(); t=float(ls[0])
        a=[l for l in ls if l.startswith("table A")][0].split()
        if t>=3.0 and ft is None and a[2]=="-": ft=("no table from",t)
        if ft and ft[0]=="no table from" and a[2]!="-": ft=ft+("until",t); break
    print("preset loaded at 3.0, chord at %.1f:"%on, ft, "|", " ".join("%3.0f"%v for v in env(x,on,on+1.2)))
