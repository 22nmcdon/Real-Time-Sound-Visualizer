# Toy: hammer (mass M, felt F=K*c^p) striking an infinite string of impedance Z (Hall's
# reflection-free case). Force pulse -> partial levels of a harmonic string sampled at k*f0
# with striking-position factor sin(k*pi*beta). Reports share of energy above 2 kHz.
import math, cmath
def pulse(M,K,p,v,Z,dt=1e-7):
    x=0.0; xv=v; y=0.0; F=[]; t=0
    while True:
        c=x-y
        f=K*c**p if c>0 else 0.0
        if t>10 and f==0.0 and xv<=(f/(2*Z))+1e-12 and c<=0: break
        xv-= f/M*dt; x+=xv*dt; y+= f/(2*Z)*dt; F.append(f); t+=1
        if t>2e6: break
    return F,dt
def share(F,dt,f0,beta=1/8,fmax=10000,fc=2000):
    Eh=0;Et=0
    for k in range(1,int(fmax/f0)+1):
        w=2*math.pi*k*f0
        # DFT of the pulse at w (coarse sum, decimated for speed)
        s=0j; step=20
        for i in range(0,len(F),step): s+=F[i]*cmath.exp(-1j*w*i*dt)
        a=abs(s)*abs(math.sin(k*math.pi*beta))
        Et+=a*a
        if k*f0>=fc: Eh+=a*a
    return 10*math.log10(Eh/Et), len(F)*dt
M=2.97e-3; Z=2.26; f0=261.6
print("C4 toy, M=%.2f g, Z=%.2f kg/s, beta=1/8"%(M*1e3,Z))
for p,K in [(2.5,4.5e9)]:
  for v in [1.0,2.5,5.0]:
    for kf in [0.25,0.5,1,2,4]:
        F,dt=pulse(M,K*kf,p,v,Z); s,tc=share(F,dt,f0)
        print(f"p={p} K={K*kf:.2e} v={v} m/s  contact {tc*1e3:.2f} ms  share>2kHz {s:6.1f} dB")
