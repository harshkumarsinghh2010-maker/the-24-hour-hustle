import asyncio, os, subprocess, wave
import numpy as np
import edge_tts
from story import SUBS

SR = 44100
TOTAL = 480.0
VOICE = "en-US-ChristopherNeural"
TMP = "/workspace/video/tts"
os.makedirs(TMP, exist_ok=True)
FF = "/home/appuser/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2"

def dur_of(path):
    r = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    for l in r.stderr.splitlines():
        if "Duration" in l:
            h, m, s = l.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0

def decode(path):
    r = subprocess.run([FF, "-v", "quiet", "-i", path, "-f", "f32le", "-acodec", "pcm_f32le",
                        "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()

async def tts(text, path):
    for attempt in range(3):
        try:
            c = edge_tts.Communicate(text, VOICE, rate="+10%")
            await c.save(path)
            if os.path.getsize(path) > 1000:
                return True
        except Exception as e:
            await asyncio.sleep(2 * (attempt + 1))
    return False

async def gen_all():
    jobs = []
    for i, (sn, a, b, txt) in enumerate(SUBS):
        jobs.append(tts(txt, f"{TMP}/line_{i:02d}.mp3"))
        if len(jobs) % 8 == 0:
            await asyncio.gather(*jobs)
            jobs = []
    if jobs:
        await asyncio.gather(*jobs)

asyncio.run(gen_all())

from story import SCENES
scene_start = {n: st for n, st, dur, title, en in SCENES}

# gaps available before next line starts
N = int(TOTAL * SR)
narr = np.zeros(N, dtype=np.float32)
env = np.zeros(N, dtype=np.float32)
problems = []
for i, (sn, a, b, txt) in enumerate(SUBS):
    mp3 = f"{TMP}/line_{i:02d}.mp3"
    if not os.path.exists(mp3) or os.path.getsize(mp3) < 1000:
        problems.append((i, txt)); continue
    # available time until next line (or scene end + small pad)
    if i + 1 < len(SUBS) and SUBS[i + 1][0] == sn:
        gap = SUBS[i + 1][1] - a
    else:
        gap = b - a + 0.6
    a = scene_start[sn] + a
    gap = min(gap, 7.5)
    d = decode(mp3)
    dur = len(d) / SR
    if dur > gap:
        tempo = min(1.45, dur / (gap - 0.15))
        tmp_w = f"{TMP}/line_{i:02d}_x.wav"
        subprocess.run([FF, "-y", "-v", "quiet", "-i", mp3, "-filter:a",
                        f"atempo={tempo:.4f}", "-ac", "1", "-ar", str(SR), tmp_w], check=True)
        d = decode(tmp_w)
    d = np.clip(d * 1.4, -0.95, 0.95)
    # fade edges 30ms
    f = int(0.03 * SR)
    if len(d) > 2 * f:
        d[:f] *= np.linspace(0, 1, f); d[-f:] *= np.linspace(1, 0, f)
    i0 = int(a * SR)
    i1 = min(N, i0 + len(d))
    if i0 >= N:
        problems.append((i, txt)); continue
    narr[i0:i1] += d[:i1 - i0]
    env[i0:i1] = 1.0

if problems:
    print("FAILED LINES:", problems)

# smooth envelope
k = np.hanning(int(0.5 * SR)); k /= k.sum()
env = np.convolve(np.pad(env, len(k) // 2, mode="edge"), k, "valid")[:N]

import wave
with wave.open("/workspace/video/out/narration.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(narr, -1, 1) * 32767).astype(np.int16).tobytes())
with wave.open("/workspace/video/out/voice_env.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((env * 32767).astype(np.int16).tobytes())
print("narration track done. active speech seconds:", int(env.sum() / SR))
