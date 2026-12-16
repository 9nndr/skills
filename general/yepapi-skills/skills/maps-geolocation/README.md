# Maps & Geolocation Skill

> Add interactive maps, store locators, geocoding, and marker clusters to your app with Mapbox or Leaflet

## Install

```bash
npx skills add YepAPI/skills --skill maps-geolocation
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to integrate interactive maps using Mapbox GL JS (`react-map-gl`) or Leaflet (`react-leaflet`) with proper React patterns. It covers geocoding addresses to coordinates, building store locator features with Haversine distance calculations, clustering markers with `supercluster` for large datasets, displaying routes via the Mapbox Directions API, browser geolocation with permission-denied fallbacks, and lazy-loading map components with `ssr: false` since maps are heavy client-side widgets.

## Key Features

- **Mapbox and Leaflet Setup** — `react-map-gl` for rich Mapbox maps or `react-leaflet` as a free alternative with no API key required for basic tiles
- **Store Locator Pattern** — Geocode the user's location, query nearby stores using Haversine distance or PostGIS, and display results on the map with markers
- **Marker Clustering** — `supercluster` or Mapbox built-in clustering for datasets with 100+ markers so the map stays fast and readable
- **Browser Geolocation** — `navigator.geolocation.getCurrentPosition()` with graceful fallback to manual address entry when the user denies permission
- **Route Display** — Mapbox Directions API for driving and walking routes rendered as GeoJSON LineString layers on the map

## Use Cases

- Building a delivery tracking page that shows order location and estimated arrival on a live map
- Creating a store finder that locates the nearest shops based on the user's address or GPS
- Displaying real estate listings on an interactive map with clustered pins and detail popups
- Showing event locations on a map with directions, nearby transit, and venue info

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
