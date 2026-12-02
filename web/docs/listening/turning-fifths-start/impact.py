import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
C.RENDER["patch"]=os.path.join(C.BUILD,"render_patch")
FS=C.FS
LEAD=4.2
def env(y,a,b,w=0.02):
    n=int(w*FS); seg=y[int(a*FS):int(b*FS)]; m=len(seg)//n
    return 10*np.log10((seg[:m*n].reshape(m,n,2)**2).mean((1,2))+1e-20)
def bands(x,t0,t1):
    seg=x[int(t0*FS):int(t1*FS)]; n=8192; acc=0
    for i in range(0,max(1,len(seg)-n),n//2):
        w=np.hanning(n); acc=acc+sum(np.abs(np.fft.rfft(seg[i:i+n,c]*w))**2 for c in range(2))
    fr=np.fft.rfftfreq(n,1/FS); e=100*2**(np.arange(0,21)/3)
    return np.array([acc[(fr>=a)&(fr<b)].sum() for a,b in zip(e[:-1],e[1:])])
def colour(a,b,t0,t1):
    A,B=bands(a,t0,t1),bands(b,t0,t1); A,B=A/A.sum(),B/B.sum(); return C.db(np.abs(A-B).sum()/2)
def one(name, penv={"PATCH_FOLLOW":0.1}):
    ev=[(LEAD,LEAD+3,n,85) for n in (57,64,69,72)]
    L=P.script({**C.BASE,**C.PRESET[name]},ev,LEAD+3.5,"prelimit")
    a=C.render(L,"stock"); b=C.render(L,"patch",penv)
    ea,eb=env(a,LEAD,LEAD+3),env(b,LEAD,LEAD+3)
    i0,i1=int((LEAD+1.5)*FS),int((LEAD+3)*FS)
    late_loud=10*np.log10((b[i0:i1]**2).mean()/(a[i0:i1]**2).mean())
    return dict(name=name, spread=[round(ea[3:30].std(),1),round(eb[3:30].std(),1)], dip=[round(ea[3:30].min()-ea[50:150].mean(),1),round(eb[3:30].min()-eb[50:150].mean(),1)],
                late_loud=round(late_loud,1), late_colour=round(colour(a,b,LEAD+1.5,LEAD+3),1), early_colour=round(colour(a,b,LEAD,LEAD+0.6),1))
if __name__=="__main__":
    import functools; ENV={"PATCH_SNAP":sys.argv[1]} if len(sys.argv)>1 else {"PATCH_FOLLOW":0.1}
    with Pool(4) as p: rows=p.map(functools.partial(one,penv=ENV),[n for n in C.PRESET])
    for r in rows: print("%-26s 20ms spread 0.06-0.6 s %4.1f -> %4.1f dB | deepest dip under held level %5.1f -> %5.1f dB | held 1.5-3 s: level %+4.1f dB, colour %5.1f dB; first 0.6 s colour %5.1f dB"%(
        r["name"],*r["spread"],*r["dip"],r["late_loud"],r["late_colour"],r["early_colour"]))
    json.dump(rows,open("impact-%s.json"%("snap" if len(sys.argv)>1 else "follow"),"w"),indent=1)
