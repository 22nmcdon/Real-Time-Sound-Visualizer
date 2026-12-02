import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, probe as P
FS=C.FS
ev,end=P.held(); end=13.5
setup={**C.BASE,**C.PRESET["Turning fifths"]}
L=P.script(setup,ev,end,"prelimit")
today=C.render(L,"stock"); nothing=C.render(L,"proto",{"PROTO_MEM":"nothing"}); swing=C.render(L,"proto",{"PROTO_MEM":"swing"})
def d(a,b,t0,t1,lag=0):
    i0,i1=int(t0*FS),int(t1*FS); x=a[i0:i1]; y=b[i0+lag:i1+lag]
    return 10*np.log10(((x-y)**2).mean()/(x**2).mean())
for t0,t1 in [(0.2,0.7),(0.7,1.5),(1.5,2.5),(2.5,4),(4,8),(8,11.5)]:
    print("%4.1f-%4.1f swing vs nothing %6.1f dB   today vs nothing (31-sample lag out) %6.1f dB"%(t0,t1,d(nothing,swing,t0,t1),d(nothing,today,t0,t1,31)))
for nm,x in (("today",today),("nothing",nothing),("swing",swing)):
    def l(a,b): return 10*np.log10((x[int(a*FS):int(b*FS)]**2).mean())
    print(nm,"onset 0.2-0.26 %.1f | 0.3-0.8 %.1f | 1-3 %.1f | 3-6 %.1f | 6-11.5 %.1f | whole %.1f"%(l(.2,.26),l(.3,.8),l(1,3),l(3,6),l(6,11.5),l(.2,11.5)))
