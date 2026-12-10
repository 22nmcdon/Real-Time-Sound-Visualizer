import numpy as np, sys
FS=48000
names="C C# D D# E F F# G G# A A# B".split()
def nm(k): return names[k%12]+str(k//12-1)
def hz(k): return 440*2**((k-69)/12)
mic=sys.argv[1]; v=int(sys.argv[2]); a=float(sys.argv[3]) if len(sys.argv)>3 else 0.02; b=float(sys.argv[4]) if len(sys.argv)>4 else 0.12
k0=int(sys.argv[5]) if len(sys.argv)>5 else 21; k1=int(sys.argv[6]) if len(sys.argv)>6 else 108
print(f"partials dB (re total), window {a}-{b}s, {mic} v{v}; then measured f1 cents vs ET, B est")
for k in range(k0,k1+1):
    x=np.fromfile(f"keys/{mic}_{k}_{v}.f32",dtype=np.float32).reshape(-1,2).mean(1)
    s=x[int((0.1+a)*FS):int((0.1+b)*FS)]; N=1<<18
    S=np.abs(np.fft.rfft(s*np.hanning(len(s)),N)); f=np.fft.rfftfreq(N,1/FS)
    tot=10*np.log10((S**2).sum())
    f0=hz(k); out=[]; fr=[]
    for n in range(1,9):
        c=n*f0*np.sqrt(1+0.001*n*n) if k>80 else n*f0
        lo,hi=c*0.94,c*1.08
        if hi>FS/2: out.append(np.nan); fr.append(np.nan); continue
        m=(f>lo)&(f<hi); i=np.argmax(S*m); out.append(20*np.log10(S[i])-tot); fr.append(f[i])
    c1=1200*np.log2(fr[0]/f0)
    Best=np.nan
    if not np.isnan(fr[3]): r=fr[3]/(4*fr[0]); Best=(r*r-1)/(16-r*r)
    print(f"{nm(k):4s} "+" ".join(f"{o-out[0] if n>0 else o:6.1f}" for n,o in enumerate(out))+f"   f1 {c1:+6.1f}c  B~{Best:.1e}")
