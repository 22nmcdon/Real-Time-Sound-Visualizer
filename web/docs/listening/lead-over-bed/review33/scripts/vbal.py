import numpy as np, sys
from scipy.signal import butter, sosfiltfilt
FS=48000
names="C C# D D# E F F# G G# A A# B".split()
def nm(k): return names[k%12]+str(k//12-1)
def hz(k): return 440*2**((k-69)/12)
v=int(sys.argv[1]); k0,k1=int(sys.argv[2]),int(sys.argv[3]); a,b=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0.02,0.12)
N=1<<18; f=np.fft.rfftfreq(N,1/FS)
print(f"voice (raw bridge force) partials re p1, v{v}, {a}-{b}s; p1 dB; contact ms; peak hammer N; trim dB; decay p1 dB/s (0.3-1.5s)")
for k in range(k0,k1+1):
    d=np.fromfile(f"vd/{k}_{v}.f32",dtype=np.float32).reshape(-1,3); y=d[:,0].astype(float); F=d[:,1]; g=d[0,2]
    on=np.argmax(np.abs(y)>0)
    s=y[on+int(a*FS):on+int(b*FS)]; S=np.abs(np.fft.rfft(s*np.hanning(len(s)),N))
    f0=hz(k); L=[]
    for n in range(1,10):
        c=n*f0*np.sqrt(1+0.004*n*n) if k>72 else n*f0*np.sqrt(1+0.0006*n*n)
        if c*1.1>FS/2: L.append(np.nan); continue
        m=(f>c*0.95)&(f<c*1.06); L.append(20*np.log10(S[np.argmax(S*m)]+1e-30))
    L=np.array(L); con=(F>0).sum()/FS*1000
    bb=sosfiltfilt(butter(2,[f0/1.1,f0*1.1],btype='band',fs=FS,output='sos'),y)
    e=np.sqrt(np.convolve(bb**2,np.ones(960)/960,'same')); t1,t2=on+int(0.3*FS),on+int(1.5*FS)
    sl=np.polyfit(np.arange(t1,t2)/FS,20*np.log10(e[t1:t2]+1e-30),1)[0]
    print(f"{nm(k):4s} p1 {L[0]:6.1f} | "+" ".join(f"{x-L[0]:6.1f}" for x in L[1:])+f" | con {con:4.2f} Fpk {F.max():6.1f} trim {20*np.log10(g):5.1f} p1dec {sl:6.1f}")
# Note: for keys 73-80 the B guess of 0.004 misses partials above about 5; read those with the model's B (Rigaud's law) instead.
