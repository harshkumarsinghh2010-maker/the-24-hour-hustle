# The 24-Hour Hustle

An original 2D stickman/cartoon explainer. Exactly **8:00**, 17 scenes, 1280x720, with an original synthesized soundtrack and baked-in subtitles.

## Files
- `the_24_hour_hustle.mp4` — the finished video (video + music + subtitles)
- `soundtrack.mp3` — the full 8:00 music bed on its own
- `story.py` — scene timing table (sums to 480.0s) and all narration/subtitle lines
- `lib.py` — 2D cartoon drawing toolkit (stickman rig, props, FX, chapter cards)
- `scenes.py` — the 17 animated scenes with sub-beats, camera punches and gags
- `render.py` — frame renderer / ffmpeg pipeline
- `audio.py` — procedural soundtrack generator

## Rebuild
```bash
pip install pillow numpy matplotlib imageio-ffmpeg
python3 audio.py && python3 render.py && python3 - <<'EOF'
from render import concat
from story import SCENES
concat([f"out/scene_{n:02d}.mp4" for n,_,_,_,_ in SCENES], "out/video_silent.mp4")
EOF
ffmpeg -i out/video_silent.mp4 -i out/soundtrack.wav -c:v copy -c:a aac out/the_24_hour_hustle.mp4
```
