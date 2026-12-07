"""Synthesize the rising spell, air rush, stone impact and cooling embers."""
import wave
from pathlib import Path
import numpy as np

rate = 48000
mix = np.zeros((3*rate, 2))
rng = np.random.default_rng(1701)

def layer(start, duration, gain, attack, decay, pan=0, freq=None, band=1, sweep=0):
    bus = mix[round(rate*start):round(rate*(start+duration))]
    t = np.arange(len(bus))/rate
    env = np.minimum(1, t/attack)**2 * np.exp(-decay*np.maximum(0,t-attack))
    env *= np.clip((duration-t)/min(duration*.25,.09),0,1)
    if freq:
        src = np.sin(2*np.pi*(freq*t+sweep*(1-np.exp(-22*t))/22))
    else:
        n = rng.normal(size=len(t)+band)
        sums = n.cumsum()
        src = (sums[band:]-sums[:-band])/np.sqrt(band)
    bus += (src*gain*env)[:,None]*np.sqrt([(1-pan)/2,(1+pan)/2])

for k,hz in enumerate([196,293.66,392,587.33,784]):
    layer(.025+.09*k,1.13,.064,.04,2.7,k*.18-.4,hz)
    layer(.025+.09*k,.55,.016,.005,6,0,hz*2.013)
for p in [-.44,.44]:
    layer(.34,1.35,.14,1.18,7,p,band=350)
    layer(1.14,.56,.20,.49,25,p+.24,band=38)
    layer(1.25,.44,.077,.36,10,p+.3,band=4)
    layer(1.65,.86,.53,.003,6,p,band=100)
    layer(1.65,.23,.45,.001,31,p,band=5)
    layer(1.745,1.24,.14,.14,3.9,p,band=24)
    layer(1.78,1.22,.18,.08,3.8,p,band=460)
layer(1.65,1.26,1,.003,4.6,0,44,sweep=122)
layer(1.651,.43,.35,.002,12,0,91,sweep=250)
for i in range(34):
    t=1.67+.98*rng.random()**1.8
    pan=rng.uniform(-.86,.86)
    v=.22*np.exp(-(t-1.67)*2.6)
    layer(t,.15,v,.001,42,pan,band=int(rng.integers(2,25)))
    layer(t,.21,v*.7,.002,29,pan,rng.uniform(95,540),sweep=89)
for i in range(95):
    t=rng.uniform(.66,2.95)
    layer(t,.036,.04,.0004,155,rng.uniform(-.7,.8),band=2)
mix = np.tanh(mix*1.25)
mix *= np.clip((3-np.arange(len(mix))/rate)/.13,0,1)[:,None]
with wave.open(str(Path(__file__).with_name('meteorfall.wav')),'wb') as f:
    f.setparams((2,2,rate,0,'NONE',''))
    f.writeframes((mix*30000).astype('<i2').tobytes())
