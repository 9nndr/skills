---
id: FF-STUDY-0024
schema_version: 1
kind: study
title: NASA Eyes and independent time and viewpoint
summary: Keep simulation time, viewpoint, selection and narrative destinations separately controlled so one exploratory action has a clear consequence.
category: expressive
status: active
purposes:
- LEARN
- EXPLORE
ambition:
- EXPRESSIVE
source_url: https://science.nasa.gov/eyes/
relations:
  INSPIRED_BY:
  - FF-SRC-0028
  COMPLEMENTS:
  - FF-TECH-0084
---

# NASA Eyes and independent time and viewpoint

NASA describes navigable time and links to specific mission event states.

## Transfer

Treat time, camera and object selection as independent input groups.

```html
<fieldset><legend>Time</legend><label>Elapsed mission time <input type="range" min="0" max="120" value="61"></label></fieldset>
<fieldset><legend>Viewpoint</legend>
  <label>Camera <select><option>Orbit</option><option>Surface</option></select></label>
  <button type="button">Reset camera</button>
</fieldset>
```

Live desktop simulation and scoped time and camera inputs. Object selection, touch and scientific accuracy outside the exercised scope.

[FF-SRC-0028](../../sources/motion-space/nasa-overview.md) · [FF-TECH-0084](../../../atlas/product/spatial-canvas-node-studio.md)
