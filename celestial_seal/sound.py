"""Synthesize the three-second Celestial Seal cue using only the standard library."""

import array
import math
from pathlib import Path
import random
import sys
import wave

RATE = 48000


def render():
    rng = random.Random(160)
    mix = [0.0] * (3 * RATE)

    def tone(start, duration, hz, level, decay, attack=0.003, sweep=0, speed=16):
        first = round(start * RATE)
        for i in range(min(round(duration * RATE), len(mix) - first)):
            t = i / RATE
            cycles = hz * t + sweep * (1 - math.exp(-speed * t)) / speed
            env = min(1, t / attack, (duration - t) * 35) * math.exp(-decay * t)
            mix[first + i] += level * env * math.sin(math.tau * cycles)

    def noise(start, duration, level, low, high, attack, decay, rise=0):
        first = round(start * RATE)
        fast = slow = 0
        for i in range(min(round(duration * RATE), len(mix) - first)):
            t = i / RATE
            sample = rng.uniform(-1, 1)
            fast += (sample - fast) * (1 - math.exp(-math.tau * (high + rise * t) / RATE))
            slow += (fast - slow) * (1 - math.exp(-math.tau * low / RATE))
            env = min(1, t / attack, (duration - t) * 160) * math.exp(-decay * t)
            mix[first + i] += level * env * (fast - slow)

    # A bronze resonance and a quieter beating partial sustain the suspended jade.
    for hz, gain, decay in [
        (110, 0.13, 1.1),
        (111, 0.08, 1.3),
        (220, 0.065, 1.4),
        (331, 0.047, 1.7),
        (568, 0.031, 2.1),
        (896, 0.023, 3),
    ]:
        tone(0.01, 1.65, hz, gain, decay, 0.035)
        tone(0.55, 1.13, hz * 0.75, gain * 0.83, decay, 0.12)
    tone(0.55, 1.04, 55, 0.14, 0.45, 0.22)
    noise(0.04, 1.46, 0.14, 90, 550, 0.56, 0.75)
    for i in range(7):
        tone(0.07 + i * 0.07, 0.32, 880 + 110 * (i % 3), 0.018, 13, 0.012)

    # A short rising rush cuts off at contact. The low transient falls in pitch.
    noise(1.30, 0.30, 0.57, 300, 700, 0.29, 0, 13900)
    tone(1.31, 0.29, 112, 0.11, 0, 0.23, 385, 5)
    tone(1.60, 1.32, 43, 0.87, 4.1, 0.001, 114, 33)
    tone(1.60, 0.73, 84, 0.41, 7, 0.001, 160, 48)
    tone(1.60, 0.39, 157, 0.23, 12, 0.001, 210, 56)
    noise(1.60, 0.10, 0.85, 550, 16000, 0.0005, 60)
    noise(1.60, 1.18, 1.25, 25, 405, 0.003, 3.8)
    tone(1.60, 1.33, 328, 0.12, 3.7, 0.002)
    tone(1.60, 1.03, 664, 0.055, 4.8, 0.003)

    # The two breaks start nine animation frames apart.
    for start, gain in [(1.60, 1), (1.75, 0.84)]:
        noise(start, 0.34, 0.68 * gain, 160, 4600, 0.002, 14)
        tone(start, 0.52, 67, 0.29 * gain, 8, 0.003, 53, 26)
        for _ in range(31):
            at = start + rng.random() ** 2 * 0.33
            noise(at, 0.06, rng.uniform(0.12, 0.43) * gain, 500, 9000, 0.001, 65)
            tone(at, 0.11, rng.uniform(155, 580), rng.uniform(0.04, 0.16) * gain, 38)
    for _ in range(40):
        at = rng.uniform(2.22, 2.86)
        noise(at, 0.075, 0.11, 600, 6900, 0.002, 52)
    for i, hz in enumerate([1320, 990, 1650, 1100]):
        tone(2.24 + 0.12 * i, 0.35, hz, 0.023, 8, 0.008)

    # Short, dark reflections give the impact space without extending the loop.
    dry = mix[:]
    for delay, level in [(0.047, 0.14), (0.093, 0.09), (0.157, 0.054), (0.213, 0.029)]:
        offset = round(delay * RATE)
        for i in range(offset, len(mix)):
            mix[i] += dry[i - offset] * level
    samples = array.array(
        "h",
        (
            round(28400 * math.tanh(v * 1.14) * min(1, (len(mix) - 1 - i) / 3400))
            for i, v in enumerate(mix)
        ),
    )
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(Path(__file__).with_name("celestial-seal.wav")), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        out.writeframes(samples.tobytes())


if __name__ == "__main__":
    render()
