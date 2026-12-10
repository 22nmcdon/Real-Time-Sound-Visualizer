import numpy as np, sys, json
from scipy.signal import butter, sosfiltfilt, sosfilt
FS=48000
def load(mic,k,v):
    x=np.fromfile(f"keys/{mic}_{k}_{v}.f32",dtype=np.float32).reshape(-1,2).astype(float); return x
def hz(k): return 440*2**((k-69)/12)
def db(x): return 20*np.log10(np.maximum(x,1e-12))
def env(m, w=0.005):
    n=int(w*FS); e=np.sqrt(np.convolve(m*m,np.ones(n)/n,'same')); return e
def band(m, lo, hi):
    lo=max(lo,10); hi=min(hi,FS*0.45)
    sos=butter(4,[lo,hi],btype='band',fs=FS,output='sos'); return sosfiltfilt(sos,m)
def measure(mic,k,v):
    x=load(mic,k,v); m=x.mean(1); on=int(0.1*FS); off=int(2.1*FS)
    peak=np.abs(m).max()
    e=env(m,0.002)
    thr=e.max()*10**(-30/20); onset=(np.argmax(e>thr)-on)/FS*1000
    f0=hz(k)
    seg=m[on:on+int(0.3*FS)]
    rms300=np.sqrt(np.mean(seg**2))
    body=m[on+int(0.3*FS):on+int(1.0*FS)]; rmsbody=np.sqrt(np.mean(body**2))
    s=m[on:on+int(0.1*FS)]*np.hanning(int(0.1*FS)); S=np.abs(np.fft.rfft(s,8192*2)); fr=np.fft.rfftfreq(16384,1/FS)
    cent=(S**2*fr).sum()/(S**2).sum()
    hi2k=10*np.log10((S[fr>2000]**2).sum()/(S**2).sum())
    fb=band(m,f0/1.12,f0*1.12); fe=env(fb,0.02)
    t1,t2=on+int(0.3*FS),on+int(1.8*FS)
    tt=np.arange(t1,t2)/FS; y=db(fe[t1:t2]); slope=np.polyfit(tt,y,1)[0]
    ye=db(env(m,0.02)[t1:t2]); slopeall=np.polyfit(tt,ye,1)[0]
    r1,r2=off+int(0.03*FS),off+int(0.25*FS); tr=np.arange(r1,r2)/FS
    ya=db(env(m,0.01)[r1:r2]); rel=np.polyfit(tr,ya,1)[0]
    level_before=db(env(m,0.02)[off-int(0.02*FS)]); level_after=db(env(m,0.02)[off+int(0.3*FS)])
    if 0.7*f0>30:
        lo=sosfiltfilt(butter(4,min(0.7*f0,2000),fs=FS,output='sos'),m)[on:on+int(0.06*FS)]
        thump=10*np.log10(np.mean(lo**2)/np.mean(m[on:on+int(0.06*FS)]**2))
    else: thump=np.nan
    return dict(k=k,v=v,peak=db(peak),onset=onset,l300=db(rms300),body=db(rmsbody),cent=cent,hi2k=hi2k,
                f0slope=slope,slope=slopeall,rel=rel,drop300=level_before-level_after,thump=thump)
mic=sys.argv[1]
R=[measure(mic,k,v) for v in (40,80,115) for k in range(21,109)]
json.dump(R,open(f"meas_{mic}.json","w"))
names="C C# D D# E F F# G G# A A# B".split()
def nm(k): return names[k%12]+str(k//12-1)
for v in (40,80,115):
    print("vel",v)
    print("key   peak  l300  body  cent  hi2k  f0dB/s  dB/s  rel dB/s  drop300 thump onset_ms")
    for r in R:
        if r['v']!=v: continue
        print(f"{nm(r['k']):4s} {r['peak']:6.1f} {r['l300']:6.1f} {r['body']:6.1f} {r['cent']:6.0f} {r['hi2k']:6.1f} {r['f0slope']:7.1f} {r['slope']:6.1f} {r['rel']:7.1f} {r['drop300']:6.1f} {r['thump']:6.1f} {r['onset']:5.1f}")
