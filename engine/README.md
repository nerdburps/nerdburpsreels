# Nerd Burps reel engine

Python + Pillow + ffmpeg. Draws 1080x1920, 30 fps reels in the Nerd Burps style.

- `nerdburps_render.py`: shared helpers (backgrounds, `caption()` with *highlight* markup, the `pill()` "NERD BURPS" tag, `progress()` bar, the `bee()` mascot, tubes, bubbles) plus the 11.28.26 Bees reel scenes as an example (`python3 nerdburps_render.py video out.mp4`).
- `example_crowds.py`: the 11.29.26 Crowds reel. It shows the per-scene timing pattern: cue times live in `example_crowds_timing.json`, and the scenes cross-fade into each other.

## Workflow
1. Write the scenes for the new story (copy example_crowds.py), with a cue-times JSON.
2. Get the Marcus voiceover MP3, then run `ffmpeg -i vo.mp3 -af silencedetect=noise=-35dB:d=0.22 -f null -` to find the phrase starts. Set the scene durations and cues from those.
3. Render stills at busy moments and look at them, then render the silent video.
4. Mix: `ffmpeg -i silent.mp4 -i vo.mp3 -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11,apad" -c:a aac -b:a 192k -shortest -movflags +faststart MM.DD.YY.Name.mp4`
5. Keep text inside y 260 to 1560 (Instagram's caption and buttons cover the bottom and right edges).
