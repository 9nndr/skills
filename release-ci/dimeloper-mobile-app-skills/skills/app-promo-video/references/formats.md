# Formats and safe zones

Keep every value below in one config file in the video project and read it
from there. This file explains what the values mean and how to change one
honestly.

## Choosing

| Format | Canvas | For | Device chrome |
| --- | --- | --- | --- |
| App Store, iPhone | 886 x 1920 | App preview on current iPhones | **forbidden** |
| App Store, iPad | 1200 x 1600 | App preview, iPad 13" portrait | **forbidden** |
| Social vertical | 1080 x 1920 | Reels, TikTok, Shorts | yes |
| Social square | 1080 x 1080 | feed posts, LinkedIn | yes |
| YouTube | 1920 x 1080 | YouTube, and the Google Play preview | yes |
| Landing loop | 1920 x 1080 | silent autoplay hero loop | yes |

Facts worth not rediscovering:

- **Current iPhone app previews are 886 x 1920 portrait**, not 1080 x 1920.
  App Store Connect lists 886 x 1920 for the Dynamic Island and large Face ID
  iPhone classes and 1200 x 1600 for the 13" iPad, and refuses a resolution
  that is not on its list. Previews run 15 to 30 seconds at up to 30 fps.
  Re-read Apple's "App preview specifications" page before each release.
- **App Store previews may not show a device frame.** The preview has to read
  as the app itself. That is why the App Store formats forbid chrome, and why
  UGC can never be a store preview.
- **Google Play has no video upload.** Its preview field takes a YouTube URL:
  public or unlisted, ads off, not age-restricted, embeddable. So the YouTube
  format is the Play deliverable.

YouTube and landing loop share 1920 x 1080, so a format cannot be inferred
from resolution. Always name the format when you run the gate.

## Provisional numbers

A safe zone nobody has measured on a real phone is provisional. Use the most
conservative reading available, and treat a near-miss as a fail rather than
arguing about it.

Social vertical is the worst case. Two unsourced tables disagreed, so this
skill takes the worst of each rather than picking one:

| Edge | Keep clear (px on 1080 x 1920) |
| --- | --- |
| top | 270 |
| bottom | 420 |
| sides (the right rail) | 130 |

These are provisional until you measure them.

## Measuring a safe zone

Do this rather than changing a number to make a cut pass.

1. Render a labelled grid clip on the format's canvas: a rule every 20 px, a
   label every 100 px, the current provisional zone drawn on top. 15 seconds
   is enough.
2. Post it as a private or unlisted Reel, a TikTok draft and a Shorts upload.
3. Screenshot each while it plays, on a real phone, with a caption written and
   the action rail showing. A simulator does not show the real overlay.
4. Read off the lowest y the top chrome reaches, the highest y the caption
   block reaches, and how far in the right rail comes.
5. Take the **worst case across all three platforms**, not an average.
6. Write it into the config with the date, the phone and the method.

If you can measure only one platform, record exactly that and leave the
others provisional. A number that covers one platform and claims three is
worse than an honest gap.
