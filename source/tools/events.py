"""Offline synthesis of two short nonmusical interface sounds. No samples."""
from pathlib import Path
from math import exp, pi, sin
from random import Random
import struct
import wave

root = Path(__file__).resolve().parents[1]/'session'
rate = 24000
for name, duration, direction in [('welcome', .32, 1), ('leave', .21, -1)]:
    rng = Random(403)
    samples = []
    for i in range(round(duration*rate)):
        t = i/rate
        # A damped glass tap with a sliding resonance and a soft felt attack.
        envelope = (1-exp(-900*t))*exp(-6*t/duration)*(1-t/duration)
        phase = 2*pi*((950-240*direction)*t+direction*1600*t*t)
        tap = sin(phase)+.28*sin(2.71*phase)+.12*rng.uniform(-1,1)*exp(-95*t)
        samples.append(round(6400*envelope*tap))
    with wave.open(str(root/(name+'.wav')), 'wb') as output:
        output.setparams((1,2,rate,0,'NONE','not compressed'))
        output.writeframes(struct.pack(f'<{len(samples)}h',*samples))
