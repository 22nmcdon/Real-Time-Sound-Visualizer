import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
def first_table(out, on):
    for b in out.split("at ")[1:]:
        lines=b.strip().splitlines(); t=float(lines[0])
        if t<=on: continue
        if any(l.startswith("table") and l.split()[2]!="-" for l in lines): return t
    return None
def lvl(x,a,b): return 10*np.log10((x[int(a*FS):int(b*FS)]**2).mean()+1e-20)
def onset_report(name, over={}, what="prelimit"):
    ev=[(0.2,3.2,n,85) for n in (57,64,69,72)]; end=3.2
    setup={**C.BASE,**C.PRESET[name],**over}
    x,out=C.readings(P.script(setup,ev,end,what,(1/240,["table"])),"stock")
    ft=first_table(out,0.2)
    dry=C.render(P.script({**setup,"oscScan":0,"bScan":0},ev,end,what),"stock")
    if ft is None: return "%-26s no table"%name
    pre=lvl(x,0.2,ft); post=lvl(x,ft+0.02,ft+0.5); late=lvl(x,2.2,3.0)
    dpre=lvl(dry,0.2,ft); dpost=lvl(dry,ft+0.02,ft+0.5)
    return "%-26s table +%3.0f ms | before it %6.1f, 0.5 s after %6.1f, late %6.1f dB | step at the table %+5.1f dB (Scan-0 null %+5.1f)"%(
        name,(ft-0.2)*1000,pre,post,late,post-pre,dpost-dpre)
if __name__=="__main__":
    for n in C.PRESET: print(onset_report(n))
