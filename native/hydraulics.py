"""Run after bank.py. Advance the original rain RNG sequence to reproduce the construction sound."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
root=Path(__file__).resolve().parent
rng=np.random.default_rng(9012)
sr=22050
def rain(n):
    t=np.arange(round(sr*8.5))/sr
    def layer(lo,hi):
        x=sosfilt(butter(3,[lo,hi],fs=sr,btype='band',output='sos'),rng.normal(size=len(t)))
        return x/x.std()
    def gust(period):
        return np.interp(t,np.arange(0,11,period),rng.uniform(.82,1.16,len(np.arange(0,11,period))))
    x=(.44*layer(125,550)*gust(1.1)+.64*layer(480,1950)*gust(.55)+.47*layer(1800,5200)*gust(.25)+.16*layer(4800,8300))*gust(1.55)
    # Fine patter on soft ground interspersed with larger, resonant drops.
    for rate,low,high,length,level in [(165,1350,4800,.023,1.8),(18,470,1680,.055,2.15),(2,260,830,.094,2.45)]:
        u=np.arange(round(length*sr))/sr
        for a in rng.integers(0,len(x)-len(u),int(rate*8.5)):
            f=rng.uniform(low,high)
            amp=level*rng.uniform(.28,1.15)
            env=(1-np.exp(-u*3500))*np.exp(-u*5/length)
            burst=rng.normal(size=len(u))
            x[a:a+len(u)]+=amp*env*(np.sin(2*np.pi*f*u*(1+.08*u/length))+.48*(burst+np.roll(burst,1)))
    x=np.tanh(.21*x)
    x*=3860/x.std()
    fade=np.sin(np.clip(np.minimum(t,8.5-t)/.45,0,1)*np.pi/2)
for n in range(3):rain(n)
bank=np.fromfile(root/'loops.pcm','<i2').reshape(6,-1)
t=np.arange(2*sr)/sr
def bed(lo,hi):
    f=np.fft.rfftfreq(len(t),1/sr)
    x=np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)))*np.exp(-((f-(hi+lo)/2)/((hi-lo)*.53))**4))
    return x/x.std()
phase=2*np.pi*56*t+.5*np.sin(2*np.pi*1.5*t)
x=.38*bed(55,260)+.14*bed(250,480)+.24*np.sin(phase)+.22*np.sin(2*phase)+.13*np.sin(3*phase)
for delay,amp in [(.06,1),(.62,.78),(1.39,.88)]:
    u=(t-delay)%2
    h=(1-np.exp(-u*70))*np.exp(-u*12)
    x+=amp*h*(1.06*bed(110,380)+1.33*np.sin(2*np.pi*(113*u-26*u*u))+.42*np.sin(2*np.pi*243*u))
    v=(u-.09)%2
    x+=amp*.32*bed(290,1050)*np.exp(-v*5.9)*(1-np.exp(-v*25))
    v=(u-.032)%2
    x+=amp*.58*bed(300,1380)*np.exp(-v*37)*(1-np.exp(-v*400))
x-=x.mean()
bank[4]=np.int16(np.tanh(x/x.std()*.25)*23400)
bank.tofile(root/'loops.pcm')
