import os, sys, subprocess, math
from PIL import Image
import imageio_ffmpeg
import lib as L
import scenes as S
from story import SCENES, SUBS

FPS = L.FPS
W, H = L.W, L.H
FF = imageio_ffmpeg.get_ffmpeg_exe()
OUT = "/workspace/video/out"
os.makedirs(OUT, exist_ok=True)

def subs_for(n, t):
    res = []
    for sn, a, b, txt in SUBS:
        if sn == n and a <= t <= b + 0.4:
            res.append((a, txt))
    return res

def render_frame(n, t, dur):
    img = S.SCENE_FN[n](t, dur)
    d = L.Draw(img)
    for a, txt in subs_for(n, t):
        L.subtitle(d, txt, a, t)
    return img.convert("RGB")

def render_scene(n, start, dur, title, energy):
    path = f"{OUT}/scene_{n:02d}.mp4"
    frames = int(round(dur * FPS))
    wr = imageio_ffmpeg.write_frames(path, (W, H), fps=FPS, codec="libx264",
                                     bitrate=None, quality=None,
                                     output_params=["-crf", "22", "-preset", "fast", "-pix_fmt", "yuv420p"])
    wr.send(None)
    for f in range(frames):
        t = f / FPS
        wr.send(render_frame(n, t, dur).tobytes())
    wr.close()
    print(f"scene {n} [{title}] done: {frames} frames", flush=True)
    return path

def concat(parts, out_path):
    lst = f"{OUT}/list.txt"
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out_path],
                   check=True, capture_output=True)

def main():
    only = [int(x) for x in sys.argv[1:]] or None
    parts = []
    for n, start, dur, title, energy in SCENES:
        if only and n not in only: continue
        parts.append(render_scene(n, start, dur, title, energy))
    if not only:
        concat(parts, f"{OUT}/video_silent.mp4")
        print("concat done", flush=True)

if __name__ == "__main__":
    main()
