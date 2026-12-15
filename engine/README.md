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

## Real photos (default since 12.14.26)
Reels use real, freely licensed photos for the story beats, and cartoon diagrams only for what a photo can't show
(DNA, molecules, mechanisms, numbers). `photo_helpers.py` has kenburns() (slow pan/zoom, cover-fit to 1080x1920),
blurred_bg(), framed_print() + place() (a photo "print" with border and shadow, good for small or old photos),
sepia(), shade() (darkens top/bottom bands so captions stay readable), ring() + label_tag() (circle a subject),
and credit() (small on-screen credit under the pill). `photo_tortoise.py` is the worked example.

Sources and licences
- Allowed: public domain, CC0, CC BY, CC BY-SA (BY-SA only when nothing PD/CC0/BY fits). Never news or press photos,
  stock watermarks, or anything "all rights reserved". No photos of identifiable children as the main subject.
- Wikimedia Commons: search with the API (commons.wikimedia.org/w/api.php; if search says "too busy", browse a
  category with generator=categorymembers). Get extmetadata (LicenseShortName, Artist, DateTimeOriginal).
  Download from upload.wikimedia.org ONLY in standard thumbnail sizes (500, 960, 1280 or 1920 px wide:
  .../commons/thumb/<a>/<ab>/<File>/1280px-<File>), or the original if it is already under ~2000 px.
  Send a User-Agent like "NerdBurpsReels/1.0 (https://github.com/nerdburps/nerdburpsreels)", fetch one file at a
  time with 5+ seconds between files, and get at most 6 per reel. On HTTP 429, wait 60 s and retry once; then
  skip that photo. thumb.wikimedia.org is blocked here.
- NASA (images-api.nasa.gov, images-assets.nasa.gov): public domain, no rate problems. Great for space/Earth.
- Save photos in engine/photos/<MM.DD.YY>/ with a credits.json (file -> commons title, author, date, licence,
  url, onscreen credit). Show the credit on screen while each photo is up, list all photo credits on the end card
  and in every caption/description.
- If fewer than 2 usable photos can be fetched, make the reel in the cartoon style as before. Never fail the run.
