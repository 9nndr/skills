---
name: images-video-webview
description: Media — one network-image widget built on cached_network_image (and flutter_avif for AVIF), native video with video_player + chewie, embedded YouTube/Dailymotion/Facebook/Instagram players in webview_flutter, letting only one video play, pausing on background, safe HTML for embeds, and checking whether a social post may be embedded. Use when showing images or videos, changing a player or embed, or fixing playback, sound, sizing or memory issues.
---

# Images, video and WebViews

## Look first

Find the shared image widget and the shared video player widget; extend them rather than adding
new ones.

## Images (cached_network_image, flutter_avif)

- One shared image widget: `AvifImage.network` for `.avif` URLs, `CachedNetworkImage` otherwise,
  with a plain placeholder box and a themed error icon.
- Pass the display size so big photos aren't decoded at full resolution.

## Video

| Source | Player |
|---|---|
| Direct file / HLS | `video_player` + `chewie` |
| YouTube, Dailymotion, Facebook, Instagram | `webview_flutter` page containing the provider's iframe |

- **Only one video plays at a time:** a small registry every player reports to; starting one
  pauses the others.
- Pause on app background (`AppLifecycleListener`) and resume only what was playing.
- Autoplay starts **muted**, with a visible unmute button.

## Embeds in WebViews

- Build the page as an HTML string, `loadHtmlString(html, baseUrl: embedUrl)`.
- Escape every value placed into the HTML/CSS (URLs especially).
- Landscape providers: a centered 16:9 iframe over a blurred poster, not stuck to the top.
- `setBackgroundColor` often runs in `initState`, where `Theme.of` isn't allowed — use a colour
  identical in both themes.
- Some posts can't be embedded (private/removed). Ask the provider's oEmbed endpoint through the
  data layer (never from the widget), cache the answer per post, and show an "open in the app"
  card when embedding isn't allowed.

## Floating players

A mini player drawn above every route keeps playing while hidden (e.g. behind a menu), so it never
reloads; it is paused when a full-screen video takes over.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
