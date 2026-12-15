"""Regenerate six two-second periodic mono loops. Optional NumPy for sound design only."""
import numpy as np
from pathlib import Path
rate=22050
N=rate*2
t=np.arange(N)*2*np.pi/rate
s=np.sin
rng=np.random.default_rng(90)
def band(lo,hi):
    f=np.fft.rfftfreq(N,1/rate)
    x=np.fft.irfft(np.fft.rfft(rng.normal(size=N))*np.exp(-((f-(hi+lo)/2)/((hi-lo)*.52))**4))
    return x/x.std()
def hit(freq,decay):
    a=(t*freq/(2*np.pi))%1
    return np.exp(-a*decay)*(1-np.exp(-a*150))
def motor(f):
    phase=f*t+.32*s(2*t)+.23*s(3.5*t)
    return sum(s(phase*k+.55*k*k)/(k**.73) for k in range(1,11))
idle=.54*motor(49)+.28*motor(73.5)+.24*band(70,330)+.09*band(480,1330)*(.75+.24*s(12*t))
drive=.57*motor(83)+.36*motor(124.5)+.27*band(120,560)+.14*band(650,2400)*(.57+hit(17,5))+.09*s(497*t+s(4*t))
robot=(.6*band(52,200)+.4*motor(100))*hit(3,10)+.18*band(440,2200)*hit(3,17)+.09*s(405*t+31*s(3*t))*hit(3,2)+.04*band(150,580)
hover=.3*band(80,425)+.18*band(400,1350)+.25*s(142*t+1.7*s(3*t))+.15*s(212*t)+.12*s(283*t)
build=.26*band(80,500)+(.52*band(650,3500)+.28*band(2700,5800))*hit(7,6)+.18*s(359*t+18*s(2*t))+.2*motor(91)
factory=.32*motor(62)+.21*band(100,420)+.12*band(350,1700)+.34*hit(2,9)*band(100,1450)+.08*s(332*t+6*s(2*t))
out=[]
for a in [idle,drive,robot,hover,build,factory]:
    a-=a.mean()
    out.append(np.int16(np.tanh(a/a.std()*.28)*28000))
Path(__file__).with_name('loops.pcm').write_bytes(np.array(out,dtype='<i2').tobytes())
