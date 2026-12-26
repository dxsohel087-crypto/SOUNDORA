import math
import random
import wave
from array import array

RATE = 44100
DURATION = 12.0
random.seed(23)
out = array("h")
for i in range(int(RATE * DURATION)):
    t = i / RATE
    pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 0.22 * t)
    sample = 0.13 * math.sin(2 * math.pi * 48 * t) * pulse
    sample += 0.055 * math.sin(2 * math.pi * 73 * t) * pulse
    sample += 0.035 * math.sin(2 * math.pi * (110 + 3 * math.sin(2 * math.pi * 0.08 * t)) * t)
    for at, strength in [(3.7, 0.85), (5.1, 1.0), (7.2, 0.72), (9.3, 0.9)]:
        x = t - at
        if 0 <= x < 0.65:
            env = math.exp(-x * 7.5)
            sample += strength * (0.12 * random.uniform(-1, 1) * env + 0.45 * math.sin(2 * math.pi * (62 - 28 * x) * x) * env)
    for at in (3.25, 6.75):
        x = t - at
        if 0 <= x < 0.55:
            sample += 0.09 * random.uniform(-1, 1) * (x / 0.55) ** 1.7
    fade = min(1.0, t / 0.4, (DURATION - t) / 0.4)
    sample *= max(0.0, fade)
    sample = max(-0.88, min(0.88, sample))
    value = int(sample * 32767)
    out.append(value)
    out.append(value)

with wave.open("output/cinematic_audio.wav", "wb") as wav:
    wav.setnchannels(2)
    wav.setsampwidth(2)
    wav.setframerate(RATE)
    wav.writeframes(out.tobytes())
print("Audio soundtrack created.")
