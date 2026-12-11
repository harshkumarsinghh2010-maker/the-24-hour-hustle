import numpy as np, wave
from story import SCENES

SR = 44100
TOTAL = 480.0
BPM = 100
BEAT = 60.0 / BPM

def env(n, a=0.01, d=0.1, s=0.6, r=0.05, dur=0.5):
    t = np.linspace(0, dur, int(SR * dur), False)
    e = np.minimum(t / a, 1) * np.minimum((dur - t) / max(r, 1e-4), 1) ** 0.5
    e[t > dur - r] *= np.linspace(1, 0, np.sum(t > dur - r))
    return e[:n] if n else e

def note(freq, dur, vol=0.2, shape="tri"):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    if shape == "tri":
        w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * freq * t))
    elif shape == "saw":
        w = 2 * ((freq * t) % 1) - 1
    elif shape == "soft":
        w = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t) + 0.15 * np.sin(2 * np.pi * freq * 3 * t)
    else:
        w = np.sin(2 * np.pi * freq * t)
    e = np.exp(-t * 3.5) * 0.9 + 0.1
    return w * e * vol

def kick(dur=0.14, vol=0.9):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    f = 140 * np.exp(-t * 22) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) * vol

def hat(dur=0.05, vol=0.16):
    n = int(SR * dur)
    return np.random.default_rng(7).standard_normal(n) * np.exp(-np.linspace(0, dur, n) * 90) * vol

def boom(dur=0.9, vol=0.8):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    f = 90 * np.exp(-t * 6) + 38
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)
    return w * vol

def ding(dur=0.5, vol=0.3):
    n = int(SR * dur)
    t = np.linspace(0, dur, n, False)
    w = np.sin(2 * np.pi * 1320 * t) * 0.6 + np.sin(2 * np.pi * 1980 * t) * 0.4
    return w * np.exp(-t * 7) * vol

def cash(dur=0.8, vol=0.4):
    out = np.zeros(int(SR * dur))
    for i, f in enumerate([523, 659, 784, 1047]):
        s = note(f, 0.5, vol * 0.7, "soft")
        out[i * int(0.09 * SR): i * int(0.09 * SR) + len(s)] += s[:len(out) - i * int(0.09 * SR)]
    return out

# place samples
def place(buf, s, at):
    i = int(at * SR)
    j = min(len(buf), i + len(s))
    if i < len(buf):
        buf[i:j] += s[:j - i]

# energy curve per second
energies = np.zeros(int(TOTAL))
for n, start, dur, title, energy in SCENES:
    energies[int(start):int(start + dur)] = energy
# smooth
k = np.hanning(9); k /= k.sum()
pad = np.pad(energies, 4, mode="edge")
energies = np.convolve(pad, k, "valid")

N = int(TOTAL * SR)
ener = np.zeros(N)
soft = np.zeros(N)

rng = np.random.default_rng(42)
CH = [(261.63, 329.63, 392.0), (196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63)]
prog = [0, 1, 2, 3, 0, 1, 3, 2]
bar = BEAT * 4
nbars = int(TOTAL / bar)

for b in range(nbars):
    t0 = b * bar
    ch = CH[prog[b % len(prog)]]
    # soft pad layer (always)
    for f in ch:
        place(soft, note(f / 2, bar * 1.05, 0.05, "soft"), t0)
    # energetic layer
    for beat in range(4):
        tb = t0 + beat * BEAT
        place(ener, kick(), tb)
        place(ener, hat(), tb + BEAT / 2)
        place(ener, hat(0.03, 0.1), tb + BEAT / 4)
        bass = ch[0] / 2 * (1 if beat % 2 == 0 else 1.5)
        place(ener, note(bass, BEAT * 0.9, 0.16, "tri"), tb)
    for beat in range(0, 4, 2):
        for f in ch[1:]:
            place(ener, note(f, BEAT * 1.6, 0.05, "saw"), t0 + beat * BEAT)

e_s = np.interp(np.linspace(0, TOTAL, N), np.arange(TOTAL + 1), np.append(energies, energies[-1]))
mix = soft * (1 - e_s) * 1.5 + ener * e_s

# SFX at chapter cards & key moments
for at in [112.0, 140.0, 224.0, 364.0]:
    place(mix, boom(0.9, 0.5), at - 0.05)
for at in [80.5, 388.5]:   # +$12 ping, +$47 cash
    place(mix, cash(), at)
place(mix, cash(0.8, 0.5), 364.0)
place(mix, ding(0.6, 0.35), 196.0)   # 2% battery alarm-ish
place(mix, ding(0.5, 0.25), 354.5)   # screen lights up

# fades
fi = int(1.0 * SR); fo = int(2.0 * SR)
mix[:fi] *= np.linspace(0, 1, fi)
mix[-fo:] *= np.linspace(1, 0, fo)
peak = np.max(np.abs(mix))
mix = mix / peak * 0.72

data = (mix * 32767).astype(np.int16)
with wave.open("/workspace/video/out/soundtrack.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data.tobytes())
print("soundtrack written:", TOTAL, "s, peak", round(float(peak), 3))
