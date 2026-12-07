"""Three-second stereo cue. Regenerate with Python and NumPy."""
from pathlib import Path
import json
import wave
import numpy as np

HERE = Path(__file__).resolve().parent
timing = json.loads((HERE.parent / 'effects.json').read_text())['effects']['astral_orrery']['timing']
rate = 48000
rng = np.random.default_rng(194)
mix = np.zeros((rate * timing['end'], 2))


def voice(start, length, level, hz=0, decay=3, attack=.003, pan=0, sweep=0, noise=0):
    first = round(start * rate)
    bus = mix[first:first + round(length * rate)]
    t = np.arange(len(bus)) / rate
    env = np.minimum(1, t / attack) * np.exp(-decay*t) * np.clip((len(bus)/rate-t)/.04, 0, 1)
    if noise:
        raw = rng.normal(size=len(t)+noise-1)
        signal = np.convolve(raw, np.ones(noise)/np.sqrt(noise), 'valid')
    else:
        signal = np.sin(2*np.pi*(hz*t + sweep*(1-np.exp(-14*t))/14))
    bus += (signal*env*level)[:,None]*np.sqrt([(1-pan)/2,(1+pan)/2])


def bell(start, hz, amp, pan=0):
    for ratio, gain, decay in [(1,1,3.1),(1.003,.26,3.5),(2.01,.37,5),(2.76,.21,5.6),(4.15,.15,8),(5.39,.06,13)]:
        voice(start,1.55,amp*gain,hz*ratio,decay,pan=pan)


# Paper, rising points of light and the sound of the rotating brass.
for j in range(4):
    voice(.025+j*.055,.16,.036,noise=3,attack=.023,decay=18,pan=-.55)
for i,hz in enumerate([587.33,880,1174.66,1318.5,1760,2349.32]):
    bell(.12+i*.185,hz,.068,np.sin(i*2)*.57)
for hz in [146.83,220,293.66,440.3]:
    voice(.25,1.21,.046,hz,.25,.64)
for i in range(15):
    start=.38+i*.087-.00125*i*i
    voice(start,.065,.033,1350+i*19,65,pan=np.cos(8*start)*.45,noise=2)
    voice(start,.081,.036,610+i*12,38,pan=np.sin(7*start)*.4)
# A single hard latch and an inharmonic bell leave space before the descent.
lock,release,contact=[timing[n] for n in ('lock','release','contact')]
voice(lock,.063,.19,noise=4,decay=65,attack=.0007)
voice(lock,.13,.24,172,31,sweep=240)
bell(lock,783.99,.23)
voice(release,.19,.14,noise=7,attack=.069,decay=4)
voice(release,.16,.15,196,7,sweep=1950)
voice(contact,.92,.46,52,5,sweep=121)
voice(contact,.29,.16,noise=31,decay=13)
voice(contact,.17,.12,noise=2,decay=20)
for f in [293.66,440,587.33,1174.66]:
    voice(contact,.99,.105,f,3.5,.013)
for i in range(30):
    bell(2.13+rng.random()*.63,rng.choice([1174.66,1568,1760,2349,2637]),.021,rng.uniform(-.8,.8))
mix[-4800:] *= np.linspace(1,0,4800)[:,None]
mix = np.tanh(1.65*mix)
with wave.open(str(HERE/'astral-orrery.wav'),'wb') as out:
    out.setparams((2,2,rate,0,'NONE','NONE'))
    out.writeframes(np.rint(mix*29000/np.max(abs(mix))).astype('<i2').tobytes())
