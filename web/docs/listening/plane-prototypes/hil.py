"""The Hilbert pair, checked and refitted (30 Nov): Niemitalo's 4+4 phase error at 48 kHz, which chain is
delayed, HIIR's halfband designer reproduced (it gives Niemitalo's squared coefficients at a transition of
about 0.00091), and the six-section design proto.h uses (12 coefficients at 0.0002). Run: python3 hil.py
"""
import numpy as np, math
N1=[0.6923878,0.9360654322959,0.9882295226860,0.9987488452737]
N2=[0.4021921162426,0.8561710882420,0.9722909545651,0.9952884791278]
def chain_resp(cs, w):
    z=np.exp(1j*w); h=np.ones_like(z)
    for a in cs:
        c=a*a
        h*= (c - z**-2)/(1 - c*z**-2)
    return h
def phase_err(c1,c2,fs=48000,delay_first=True):
    f=np.geomspace(5,23900,4000); w=2*np.pi*f/fs
    h1=chain_resp(c1,w); h2=chain_resp(c2,w)
    if delay_first: h1=h1*np.exp(-1j*w)
    else: h2=h2*np.exp(-1j*w)
    d=np.angle(h1/h2,deg=True)
    return f,d
for df in (True,False):
    f,d=phase_err(N1,N2,delay_first=df)
    print(df, d[::400].round(2))
# HIIR designer
def ipowp(x,n): return x**n
def trans(tr):
    k=math.tan((1-tr*2)*math.pi/4); k*=k
    kksqrt=(1-k*k)**0.25; e=0.5*(1-kksqrt)/(1+kksqrt); e2=e*e; e4=e2*e2
    q=e*(1+e4*(2+e4*(15+150*e4)))
    return k,q
def coef(idx,k,q,order):
    c=idx+1
    acc=0;i=0;j=1
    while True:
        t=q**(i*(i+1))*math.sin((i*2+1)*c*math.pi/order)*j; acc+=t; j=-j; i+=1
        if abs(t)<=1e-100: break
    num=acc*q**0.25
    acc=0;i=1;j=-1
    while True:
        t=q**(i*i)*math.cos(i*2*c*math.pi/order)*j; acc+=t; j=-j; i+=1
        if abs(t)<=1e-100: break
    den=acc+0.5
    ww=num/den; wwsq=ww*ww
    x=math.sqrt((1-wwsq*k)*(1-wwsq/k))/(1+wwsq)
    return (1-x)/(1+x)
def design(n,tr):
    k,q=trans(tr); return [coef(i,k,q,2*n+1) for i in range(n)]
sq=sorted([a*a for a in N1+N2]); print("niemitalo squared", np.round(sq,6))
for tr in (0.001,0.002,0.0025,0.003,0.004):
    print(tr, np.round(design(8,tr),6))
def brentq(f,a,b):
    for _ in range(100):
        m=(a+b)/2
        if (f(a)>0)==(f(m)>0): a=m
        else: b=m
    return (a+b)/2
def chains(cs):  # sorted squared coefs -> (delayed chain, plain chain) as 'a' (sqrt) values
    cs=sorted(cs); return [math.sqrt(c) for c in cs[1::2]],[math.sqrt(c) for c in cs[0::2]]
def report(cs,label):
    c1,c2=chains(cs)
    f,d=phase_err(c1,c2)
    err=np.abs(d+90)
    hi=err[f>1000].max()
    ok=f[err<=0.7]; lo=ok.min() if len(ok) else None
    lo1=f[err<=1.0].min()
    # image rejection at 0.7 deg: 20log10(tan(err/2))
    print(label, "ripple above 1k %.3f deg"%hi, "0.7deg from %.1f Hz"%lo, "1deg from %.1f"%lo1, "rej dB at ripple %.1f"%(20*math.log10(math.tan(math.radians(hi)/2))))
    for fq in (10,20,24,30,40,50,80):
        e=np.interp(fq,f,err); print("   %d Hz err %.2f deg, image %.1f dB"%(fq,e,20*math.log10(math.tan(math.radians(e)/2))))
report([a*a for a in N1+N2],"niemitalo 4+4")
tr=brentq(lambda t: design(8,t)[0]-0.161758, 0.0001,0.002); print("tr",tr)
for tr6 in (0.0002,0.0001,0.00005,0.00003):
    report(design(12,tr6),"6+6 tr=%g"%tr6)
print("COEFS6", [repr(c) for c in design(12,0.0002)])
def lowedge(cs,lim):
    c1,c2=chains(cs); f=np.geomspace(0.5,200,3000); w=2*np.pi*f/48000
    h1=chain_resp(c1,w)*np.exp(-1j*w); h2=chain_resp(c2,w); err=np.abs(np.angle(h1/h2,deg=True)+90)
    bad=f[err>lim]; return bad.max()
print("4+4 edge(0.7)", lowedge([a*a for a in N1+N2],0.71), "6+6 edge(0.2)", lowedge(design(12,0.0002),0.21), "6+6 edge(0.7)", lowedge(design(12,0.0002),0.71))
