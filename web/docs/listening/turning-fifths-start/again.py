import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
s={**C.BASE,**C.PRESET["Turning fifths"]}
def env(y,a,b,w=0.02):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
def show(label,x,t):
    e=env(x,t,t+1.0)
    print("%-44s first 60 ms %5.1f | 0.1-0.6 min %5.1f mean %5.1f spread %3.1f | 0.6-1.0 %5.1f"%(label,e[:3].mean(),e[5:30].min(),e[5:30].mean(),e[5:30].std(),e[30:50].mean()))
ch=(57,64,69,72)
ev=[(0.2,3.2,n,85) for n in ch]+[(6.2,9.2,n,85) for n in ch]+[(12.2,15.2,n,85) for n in (53,60,65,69)]
x=C.render(P.script(s,ev,16,"prelimit"),"stock")
show("first chord, fresh instrument",x,0.2); show("same chord after a 3 s rest",x,6.2); show("F chord after a 3 s rest",x,12.2)
# a chord at 4 s into the instrument's life, silence before it
ev2=[(4.2,7.2,n,85) for n in ch]
y=C.render(P.script(s,ev2,8,"prelimit"),"stock"); show("first chord at 4.2 s, silence before",y,4.2)
