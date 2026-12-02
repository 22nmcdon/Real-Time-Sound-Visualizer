import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
def tables(out):
    T=[];V=[]
    for b in out.split("at ")[1:]:
        lines=b.strip().splitlines(); t=float(lines[0])
        a=[l for l in lines if l.startswith("table A")][0].split()
        if a[2]=="-": continue
        T.append(t);V.append([float(z) for z in a[3:]])
    return np.array(T),np.array(V)
def phstep(T,V,t0,t1):
    m=(T>=t0)&(T<t1); h=np.fft.rfft(V[m],axis=1)[:,1]
    if len(h)<2: return float('nan')
    return float(np.abs(np.angle(h[1:]/h[:-1])).mean())
def rough(x,t0,t1):
    """envelope modulation 20-120 Hz against the envelope's mean, dB: flutter"""
    seg=x[int(t0*FS):int(t1*FS)].mean(1)
    e=np.abs(seg); n=48; e=e[:len(e)//n*n].reshape(-1,n).mean(1)   # 1 kHz envelope
    E=np.abs(np.fft.rfft(e-e.mean()))**2; f=np.fft.rfftfreq(len(e),1/1000)
    return 10*np.log10(E[(f>=20)&(f<=120)].sum()/ (len(e)*e.mean())**2 +1e-20)
def lvl(x,t0,t1): return 10*np.log10((x[int(t0*FS):int(t1*FS)]**2).mean())
def run(name,over,ev,end,label):
    setup={**C.BASE,**C.PRESET[name],**over}
    x,out=C.readings(P.script(setup,ev,end,"prelimit",(1/60,["table"])),"stock")
    T,V=tables(out)
    on=ev[0][0]
    first=T[0]-on if len(T) else float('nan')
    print("%-38s first table +%3.0f ms | phase step/frame %.2f early %.2f late | flutter %5.1f early %5.1f late | level onset %5.1f early %5.1f late %5.1f"%(
        label,first*1000,phstep(T,V,on,on+0.8),phstep(T,V,5,8),rough(x,on+0.05,on+0.85),rough(x,5,5.8),lvl(x,on,on+0.05),lvl(x,on+0.1,on+0.8),lvl(x,5,8)))
    return x
if __name__=="__main__":
    ev,end=P.held(); end=8.2
    for label,name,over in [
        ("Turning fifths","Turning fifths",{}),
        ("  Strike 0","Turning fifths",{"scanStrike":0}),
        ("  Picture 0","Turning fifths",{"pictureAmount":0}),
        ("  Strike 0, Picture 0","Turning fifths",{"scanStrike":0,"pictureAmount":0}),
        ("  Scan 0 (null: no table)","Turning fifths",{"oscScan":0}),
        ("Tidal glass","Tidal glass",{}),
        ("Harmonic tone","Harmonic tone",{}),
        ("Slow pad","Slow pad",{}),
        ("A sine with Scan 60 Pic 50","Harmonic tone",{}),
    ]: run(name,over,ev,end,label)
