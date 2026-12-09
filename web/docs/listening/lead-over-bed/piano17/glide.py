import math
def pd(p,w):
    # one-pole lowpass H = (1-p)/(1 - p e^{-jw}); phase delay in samples at w
    ang = math.atan2(p*math.sin(w), 1 - p*math.cos(w))  # angle of denominator negated -> phase of H = -ang
    return ang / w
def f0(D, p, fs, guess):
    # solve w*(D + pd(p,w)) = 2*pi
    w = 2*math.pi*guess/fs
    for _ in range(200):
        F = w*(D+pd(p,w)) - 2*math.pi
        h=1e-7; dF = ((w+h)*(D+pd(p,w+h)) - (w-h)*(D+pd(p,w-h)))/(2*h)
        w -= F/dF
    return w*fs/(2*math.pi)
def erb(f): return 24.7*(4.37*f/1000+1)
fs=48000
notes=[("A4",440.0),("C6",1046.5),("C7",2093.0),("A7",3520.0),("C8",4186.0)]
print("fs=%d; loop tuned so that f0 is exact with the open filter; then the pole moves"%fs)
print("note  f0   L(samples)  p_open->p_damp  pd_open pd_damp  shift(cents)  0.1ERB(cents)")
for name,f in notes:
    for po,pdm in [(0.05,0.2),(0.05,0.5),(0.05,0.8),(0.2,0.5),(0.2,0.9)]:
        w=2*math.pi*f/fs
        D = 2*math.pi/w - pd(po,w)
        fn = f0(D,pdm,fs,f*0.9)
        c = 1200*math.log2(fn/f)
        thr = 1200*math.log2((f+0.1*erb(f))/f)
        print(f"{name:3s} {f:7.1f} {fs/f:6.1f}  {po:.2f}->{pdm:.2f}  {pd(po,w):5.2f} {pd(pdm,w):6.2f}  {c:8.1f}  {thr:5.1f}")
# cutoff equivalents
for p in [0.05,0.2,0.5,0.8,0.9]:
    # -3 dB frequency of (1-p)/(1-p z^-1)
    # |H|^2 = (1-p)^2/(1 -2p cos w + p^2) = 1/2
    c = (1 + p*p - 2*(1-p)**2)/(2*p)
    print("p=%.2f  -3dB at %.0f Hz (fs=48k), dc phase delay %.2f samples"%(p, math.acos(max(-1,min(1,c)))*fs/(2*math.pi) if abs(c)<=1 else float('nan'), p/(1-p)))
print()
print("Delay-compensated: D re-set so partial 1 stays exact; residual shift of partial k (cents), harmonic string")
for name,f in [("C6",1046.5),("C7",2093.0),("C8",4186.0)]:
    for po,pdm in [(0.05,0.5),(0.05,0.8)]:
        w1=2*math.pi*f/fs
        D0 = 2*math.pi/w1 - pd(po,w1)
        D1 = 2*math.pi/w1 - pd(pdm,w1)
        out=[]
        for k in [2,3,4,6]:
            if k*f >= fs/2: break
            # partial k before: solve w(D0+pd(po,w))=2pi k ; after: w(D1+pd(pdm,w))=2pi k
            def solve(D,p):
                w=k*w1
                for _ in range(100):
                    F=w*(D+pd(p,w))-2*math.pi*k; h=1e-7
                    dF=((w+h)*(D+pd(p,w+h))-(w-h)*(D+pd(p,w-h)))/(2*h); w-=F/dF
                return w
            a=solve(D0,po); b=solve(D1,pdm)
            out.append("k=%d %+.1f"%(k,1200*math.log2(b/a)))
        print(name, f"{po}->{pdm}", "; ".join(out))
# damped oscillator frequency shift
for f,t60 in [(2093,0.05),(2093,0.2),(4186,0.05),(440,0.1)]:
    z=6.91/(t60*2*math.pi*f)
    print("f=%d T60=%.2f zeta=%.4f shift=%.3f cents"%(f,t60,z,1200*math.log2(math.sqrt(1-z*z))))
