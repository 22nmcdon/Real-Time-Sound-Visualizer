import numpy as np, sys
from scipy.signal import butter, sosfiltfilt
FS=48000
names="C C# D D# E F F# G G# A A# B".split()
def nm(k): return names[k%12]+str(k//12-1)
def hz(k): return 440*2**((k-69)/12)
v=int(sys.argv[1])
print("voice: p1 band slope dB/s early(0.05-0.4) late(1.2-2.0); whole voice early/late")
for k in range(21,109):
    y=np.fromfile(f"vd/{k}_{v}.f32",dtype=np.float32).reshape(-1,3)[:,0].astype(float)
    on=np.argmax(np.abs(y)>0); f0=hz(k)
    def sl(sig,a,b):
        n=int(max(0.01,4/f0)*FS); e=np.sqrt(np.convolve(sig**2,np.ones(n)/n,'same'))
        i,j=on+int(a*FS),on+int(b*FS); return np.polyfit(np.arange(i,j)/FS,20*np.log10(e[i:j]+1e-30),1)[0]
    bb=sosfiltfilt(butter(2,[f0/1.1,min(f0*1.1,23000)],btype='band',fs=FS,output='sos'),y)
    print(f"{nm(k):4s} p1 {sl(bb,0.05,0.4):7.1f} {sl(bb,1.2,2.0):7.1f}   all {sl(y,0.05,0.4):7.1f} {sl(y,1.2,2.0):7.1f}")
