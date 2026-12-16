# Apple app previews — full specification

Source: Apple's app-preview specification page and app-previews marketing page on
developer.apple.com, both fetched **2026-08-05**:

- `https://developer.apple.com/help/app-store-connect/reference/app-preview-specifications/`
- `https://developer.apple.com/app-store/app-previews/`

Everything in the "Technical spec" and "Content rules" sections below is `[verified]` from those two
pages. Re-check before a release — Apple revises these with new hardware.

---

## Technical spec

| Property | Requirement |
| :--- | :--- |
| Count | Up to **3 app previews** per localization |
| Duration | **15 s minimum, 30 s maximum** |
| Poster frame | Default at **5 s**; selectable in App Store Connect |
| File size | **500 MB** max |
| Orientation | Portrait or landscape (macOS and tvOS previews are landscape only) |
| H.264 | Target bit rate **10–12 Mbps**, progressive, up to **High Profile Level 4.0**, **max 30 fps**, extensions `.mov`, `.m4v`, `.mp4` |
| ProRes 422 | **HQ only**, VBR ~220 Mbps, progressive, no external references, max 30 fps, `.mov` |
| Audio | Stereo. H.264 → 256 kbps AAC. ProRes → PCM or 256 kbps AAC. Sample rate 44.1 kHz or 48 kHz. All tracks enabled. Either one track with 2-channel stereo (ch1 = L, ch2 = R) or two tracks of 1-channel stereo |

Whether an audio track is **mandatory** is not stated on the spec page `[unverified]`. The page
specifies what audio must look like *if present*. Previews autoplay muted, so silent previews are
common; if an upload is rejected on audio grounds, attach a conforming silent stereo AAC track (see
`ffmpeg-video.md`).

---

## Upload resolutions

**These are not the screenshot resolutions.** They are considerably smaller, and mixing them up is
the most common preview rejection.

| Device class | Portrait | Landscape |
| :--- | :--- | :--- |
| iPhone 6.9" / 6.5" / 6.3" / 6.1" | **886 × 1920** | 1920 × 886 |
| iPhone 5.5" and 4" | 1080 × 1920 | 1920 × 1080 |
| iPhone 4.7" | 750 × 1334 | 1334 × 750 |
| iPad 13" / 11" / 10.5" | **1200 × 1600** | 1600 × 1200 |
| iPad 9.7" | 900 × 1200 | 1200 × 900 |
| Mac | — | 1920 × 1080 |
| Apple TV | — | 1920 × 1080 |
| Vision Pro | — | 3840 × 2160 |

**886 × 1920 is an unusual aspect** — ≈ 0.4615, i.e. 1 : 2.167. A 1320 × 2868 simulator capture is
1 : 2.173. The delta is under 0.3 %, so a centre **crop** is imperceptible and preferable to
letterbox bars `[unverified — this is arithmetic, not an Apple statement]`.

For iPad: a 2064 × 2752 capture is 1 : 1.333 and the 1200 × 1600 target is also 1 : 1.333 — a
straight scale, no crop or pad needed.

---

## Content rules

Verbatim and paraphrased from `https://developer.apple.com/app-store/app-previews/` `[verified]`:

**Must**

- Demonstrate the app "using footage **captured on device**".
- **"App previews must show only content within the app itself."**

**Must not**

- **"Don't film people interacting with a device, such as an over-the-shoulder angle or fingers
  tapping the screen."**
- No objectionable content.
- No unlicensed music, film clips, or trademarks.
- No seasonal or timely references that date the video ("new for spring").
- No specific prices — they vary by region.

**Allowed**

- Native UI resolution — do not zoom the footage.
- Graphic elements such as touch hotspots to indicate interaction.
- UI and gameplay sound effects; optional high-quality voiceover; a **single** musical score.
- On-screen text for context. **Previews autoplay muted by default** — the video must communicate
  with the sound off.

**Poster frame**

Apple picks 5 s by default. It is what viewers see when autoplay is off, so choose it deliberately.
**Changing the poster frame after approval requires resubmission** `[verified]`.

---

## Capture routes

### QuickTime from a physical device — Apple's own named route

Apple's page says, verbatim: *"Capture app footage from the device using QuickTime Player on macOS
simply by connecting your device to a Mac. You can also use iMovie or Final Cut Pro X to edit your
previews."* `[verified]`

Mechanics `[unverified]` — Apple gives no step-by-step:

1. Connect the iPhone or iPad to the Mac by cable and trust the computer.
2. QuickTime Player → File → New Movie Recording.
3. Click the ▼ next to the record button; select the device as Camera (and Microphone if you want
   device audio).
4. Record, then save the `.mov`. The result is at the device's native resolution.

### Simulator

```bash
xcrun simctl io booted recordVideo --codec h264 --mask ignored --force preview.mov
```

`--codec` defaults to **hevc** `[snippet]` — always pass `--codec h264` explicitly.

Apple's requirement is footage "captured on device" `[verified]`. Apple does **not** explicitly ban
the simulator `[verified — by absence]`, but a simulator recording lacks real-device rendering
artefacts and may be questioned `[unverified]`. Practical stance: iterate on the simulator, submit
real-device footage.

---

## Before you upload

Run through this list. Every item corresponds to a real rejection class:

- [ ] Duration is between 15 and 30 s
- [ ] Resolution matches the **preview** table exactly, not the screenshot table
- [ ] Codec is H.264 High Profile ≤ Level 4.0, or ProRes 422 HQ
- [ ] Pixel format is `yuv420p` — no alpha
- [ ] Frame rate ≤ 30, constant
- [ ] File under 500 MB
- [ ] No more than 3 previews for this localization
- [ ] Footage is app content only — no hands, no hardware, no external clips
- [ ] Works muted
- [ ] No prices, no seasonal references, no unlicensed audio
- [ ] Poster frame chosen deliberately
