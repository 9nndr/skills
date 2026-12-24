# Store previews, cover frames and store creative assets

## App Store app previews

An app preview is the app's own screen recording **filling the whole frame**
(886 x 1920 on current iPhones) for its entire length. Text may sit on top as
an overlay. Nothing else:

- no device bezel, no caption band above or below the recording, no side
  margins, no rounded-corner mask, no app-icon end card;
- no UGC or lifestyle footage: the preview has to read as the app.

A cut with no bezel at all was still rejected under Guideline 2.3.4 for
"framing": the capture had been scaled down under a caption band with black
side margins and a closing icon card. App Review reads any layout that
shrinks the capture inside the canvas as framing. A 1320 x 2868 capture scales
to 886 x 1925, so going full-bleed costs only a few rows of crop.

Before uploading, sample one frame per second and check that the recording
reaches all four edges in every tile:

```bash
ffmpeg -v error -i preview.mp4 -vf "fps=1,scale=222:480,tile=11x3:padding=6:color=white" -frames:v 1 sheet.png
```

Effects that blink can look "off" at 1 fps when a sample lands on the dark
phase; resample that stretch at 5 fps before calling it broken.

### Encode it the way App Store Connect wants

Apple's app preview specifications ask for H.264 at a 10 to 12 Mbps target,
up to High Profile Level 4.0, at most 30 fps, and stereo 256 kbps AAC at 44.1
or 48 kHz when there is audio. Deliver with an audio track even when the cut
is silent:

```bash
ffmpeg -i cut.mp4 -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=44100 \
  -map 0:v -map 1:a -shortest \
  -c:v libx264 -profile:v high -level:v 4.0 -pix_fmt yuv420p -r 30 \
  -b:v 11M -minrate 11M -maxrate 11M -bufsize 11M -x264-params nal-hrd=cbr -preset slow \
  -c:a aac -b:a 256k -ar 44100 -ac 2 -movflags +faststart preview-886x1920.mp4
```

Why all of it: a video-only render at level 4.2 and about 1 Mbps uploaded
cleanly, was reported accepted, and then came back failed in processing for
both locales with no reason given. The same picture with a silent stereo
track, High@4.0 and 11 Mbps constant bitrate processed. Which of the three
was decisive was never isolated, so fix all three. Without `-minrate` and
`nal-hrd=cbr`, x264 undershoots to a few Mbps on mostly static footage.

An accepted upload is not a working preview. Read the preview's processing
state back from App Store Connect (in the App Store Connect API, the
`appPreviews` resource's `assetDeliveryState`) and wait for it to complete
before submitting.

## Google Play preview

A YouTube URL in the listing's preview video field: public or unlisted, ads
off, not age-restricted, embeddable. Build it in the YouTube format
(1920 x 1080). Device chrome is allowed.

## Cover frames

Never let a video's cover default to frame 0. Frame 0 of a motion-designed
cut is mid-entrance, and the cover is the frame a profile visitor sees long
after the post has scrolled past. Choose a frame after the opening has
settled, where the product is named and every opening line is on screen, and
check it still reads under the destination's grid crop (a profile grid shows
a vertical video cropped towards the centre). Make the cover time an explicit
argument in whatever schedules the post, with no default.

## App Store creative assets (header and search art)

Lay the product page header and the search results asset out across the
whole canvas, and keep only the message (headline, key screen) inside Apple's
art safe area. The safe area is the part every placement is guaranteed to
show, not the part that shows: on iPhone and iPad nearly the whole card
appears, so art confined to the safe area reads as small art in an empty
frame. Judge it in App Store Connect's device preview on iPhone and iPad
before submitting, not from the file.
