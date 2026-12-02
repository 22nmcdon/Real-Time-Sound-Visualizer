import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
name=sys.argv[1] if len(sys.argv)>1 else "Turning fifths"
ev,end=P.held(); end=11.5
setup={**C.BASE,**C.PRESET[name]}
L=P.script(setup,ev,end,"prelimit",(1/60,["table"]))
x,out=C.readings(L,"stock")
T=[];V=[]
for b in out.split("at ")[1:]:
    lines=b.strip().splitlines(); t=float(lines[0])
    a=[l for l in lines if l.startswith("table A")][0].split()
    if a[2]=="-": continue
    v=np.array([float(z) for z in a[3:]])
    T.append(t);V.append(v)
T=np.array(T);V=np.array(V)
print("first table at",T[0], "n",len(T), "len",V.shape)
H=np.fft.rfft(V,axis=1)
def stat(t0,t1):
    m=(T>=t0)&(T<t1)
    v=V[m]; h=H[m]
    d=np.sqrt(((v[1:]-v[:-1])**2).mean(1))/np.sqrt((v**2).mean(1)[1:])
    rms=np.sqrt((v**2).mean(1))
    fund=np.abs(h[:,1])/len(V[0])*2
    ph=np.angle(h[:,1])
    dph=np.abs(np.angle(np.exp(1j*(ph[1:]-ph[:-1]))))
    hfrac=1-(np.abs(h[:,1])**2/ (np.abs(h[:,1:])**2).sum(1))
    print("%5.2f-%5.2f frame-to-frame change %.2f  rms %.2f  fund %.2f  fund-phase step %.2f rad  power off fund %.2f"%(t0,t1,d.mean(),rms.mean(),fund.mean(),dph.mean(),hfrac.mean()))
for a,b in [(0.25,0.35),(0.35,0.5),(0.5,0.75),(0.75,1),(1,1.5),(1.5,2),(2,3),(3,5),(5,8),(8,11.4)]: stat(a,b)
np.save("/tmp/claude-0/tf_tables.npy",np.c_[T,V])
