import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
# A quiet lone sine (no limiting needed) struck at 0.2 s and again at 4.2 s after make: heard against prelimit.
setup=dict(C.BASE, amp=20)
for on in (0.2,):
    ev=[(on,on+1.5,69,80),(on+4,on+5.5,69,80)]; end=on+6
    pre=C.render(P.script(setup,ev,end,"prelimit"),"stock"); hd=C.render(P.script(setup,ev,end,"heard"),"stock")
    lat=288
    print("pre peak %.3f (threshold -3 dB = 0.708)"%np.abs(pre).max())
    for t in (0.2,0.25,0.3,0.4,0.6,0.8,1.0,1.3,4.2,4.3,4.6,5.0):
        i=int(t*FS); n=int(0.02*FS)
        a=pre[i:i+n]; b=hd[i+lat:i+lat+n]
        print("  %.2f s  reduction %.2f dB"%(t,10*np.log10((b**2).mean()/(a**2).mean())))
