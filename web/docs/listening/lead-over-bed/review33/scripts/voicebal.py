import numpy as np, sys
FS=48000
names="C C# D D# E F F# G G# A A# B".split()
def nm(k): return names[k%12]+str(k//12-1)
def hz(k): return 440*2**((k-69)/12)
mic=sys.argv[1]; v=int(sys.argv[2]); k0,k1=int(sys.argv[3]),int(sys.argv[4])
N=1<<18; f=np.fft.rfftfreq(N,1/FS)
print("per key: [partial n level re p1] measured | path H(n f)-H(f1) | voice = measured - path")
for k in range(k0,k1+1):
    h=np.fromfile(f"imp/p_{k}.f32",dtype=np.float32).reshape(-1,2).mean(1)[int(0.1*FS)-10:]
    H=np.abs(np.fft.rfft(h,N))
    x=np.fromfile(f"keys/{mic}_{k}_{v}.f32",dtype=np.float32).reshape(-1,2).mean(1)
    s=x[int(0.12*FS):int(0.22*FS)]; S=np.abs(np.fft.rfft(s*np.hanning(len(s)),N))
    f0=hz(k); meas=[];path=[]
    for n in range(1,6):
        c=n*f0*np.sqrt(1+0.004*n*n) if k>72 else n*f0*np.sqrt(1+0.0008*n*n)
        if c*1.1>FS/2: meas.append(np.nan); path.append(np.nan); continue
        m=(f>c*0.95)&(f<c*1.06); i=np.argmax(S*m); meas.append(20*np.log10(S[i])); path.append(20*np.log10(H[i]))
    meas=np.array(meas)-meas[0]; path=np.array(path)-path[0]; vo=meas-path
    print(f"{nm(k):4s} meas "+" ".join(f"{x:6.1f}" for x in meas[1:])+" | path "+" ".join(f"{x:6.1f}" for x in path[1:])+" | voice "+" ".join(f"{x:6.1f}" for x in vo[1:]))
