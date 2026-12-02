import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
name=sys.argv[1] if len(sys.argv)>1 else "Turning fifths"
over=eval(sys.argv[2]) if len(sys.argv)>2 else {}
ev,end=P.held(); end=1.2
setup={**C.BASE,**C.PRESET[name],**over}
L=P.script(setup,ev,end,"prelimit",(0.005,["table","scan"]))
x,out=C.readings(L,"stock")
blocks=out.split("at ")[1:]
n=int(0.005*FS)
for b in blocks:
    lines=b.strip().splitlines(); t=float(lines[0])
    if t<0.19 or t>0.7: continue
    i=int(t*FS); seg=x[i-n:i]
    r=10*np.log10((seg**2).mean()+1e-20)
    tab=[l for l in lines if l.startswith("table")]
    sc=[l[:90] for l in lines if l.startswith("scan")]
    print("%.3f %6.1f dB | %s | %s"%(t,r," ".join(z[:40] for z in tab),sc[0] if sc else ""))
