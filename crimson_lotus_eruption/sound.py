"""Synthesize the lotus ignition, intake, three releases and fading cinders."""
from array import array
from math import exp, pi, sin, tanh
from pathlib import Path
from random import Random
import sys
import wave

RATE = 48000
LENGTH = 3 * RATE


def render():
    rng = Random(504)
    mix = [0.] * LENGTH

    def voice(at, length, gain, attack, decay, hz, end, noise=False):
        start = round(at * RATE)
        count = min(round(length * RATE), LENGTH - start)
        phase = low = body = 0.
        for i in range(count):
            t = i / RATE
            freq = end + (hz - end) * (1 - i / count) ** (1 if end > hz else 7)
            phase += 2 * pi * freq / RATE
            if noise:
                low += (rng.uniform(-1, 1) - low) * (1 - exp(-2 * pi * freq / RATE))
                body += (low - body) * .011
                sample = low - body * .88
            else:
                sample = sin(phase)
            env = min(1, t / attack, (count - i) / (RATE * .045)) * exp(-decay * max(0, t - attack))
            mix[start + i] += sample * gain * env

    voice(.035, .35, .33, .008, 12, 5500, 290, True)
    for i, f in enumerate([440, 659, 880, 1320]):
        voice(.045 + .055*i, .7, .047, .016, 5, f*1.014, f)
    voice(.12, 1.36, .33, .96, 3, 230, 3200, True)
    voice(.39, 1.09, .105, .86, 3, 64, 108)
    voice(.93, .56, .065, .42, 9, 210, 437)
    voice(1.16, .325, .23, .025, 6, 165, 54)
    for i, at in enumerate([1.5, 1.65, 1.8]):
        power = [.52, .73, 1.][i]
        voice(at - .046, .32, .8*power, .047, 14, 11000, 880, True)
        voice(at, .84, .62*power, .003, 5, 196-16*i, 55-6*i)
        voice(at, .65, .21*power, .006, 7, 290, 101-9*i)
        voice(at, 1.1, 1.85*power, .024, 3.4, 850, 110, True)
        voice(at+.015, .86, .073*power, .13, 5, 660+110*i, 654+110*i)
    voice(1.81, 1.15, .71, .115, 3.5, 3800, 260, True)
    for _ in range(124):
        at = rng.uniform(.1, 1.14) if rng.random()<.19 else rng.uniform(1.65, 2.91)
        voice(at, rng.uniform(.016, .083), rng.uniform(.045,.29), .0006, 96, rng.uniform(3500,13500), 420, True)
    dry = mix[:]
    for delay, gain in [(.041, .16), (.097, .10), (.173, .064)]:
        n = round(delay * RATE)
        for i in range(n,LENGTH):
            mix[i] += dry[i-n] * gain
    pcm = array('h', (round(29900*tanh(1.27*v)*min(1,(LENGTH-i-1)/5400)) for i,v in enumerate(mix)))
    if sys.byteorder != 'little':
        pcm.byteswap()
    with wave.open(str(Path(__file__).with_name('crimson-lotus-eruption.wav')), 'wb') as out:
        out.setparams((1,2,RATE,0,'NONE','NONE'))
        out.writeframes(pcm.tobytes())


if __name__ == '__main__':
    render()
