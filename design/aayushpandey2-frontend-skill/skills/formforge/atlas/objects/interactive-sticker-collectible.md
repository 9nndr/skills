---
id: FF-TECH-0077
schema_version: 1
kind: technique
title: "Interactive sticker collectible"
summary: "A playful vector sticker moves among named slots with a visible reset and keyboard reorder."
category: objects
entry_type: pattern
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Slots have a meaningful order and can receive a decal."
- "Pointer play can be offered alongside accessible placement controls."
avoid_when:
- "Dragging is the only way to place or undo an item."
- "Positions have lasting consequences without confirmation or undo."
parameters:
- 'Fixed: Sticker identity and destination are described in text.'
- 'Variable: Use bold die-cut art, bounded slots and a short optional settle effect.'
- 'Fallback: Use instant placement and buttons for order, including when motion is reduced.'
responsive: "390px: use a vertical slot list with Move up and Move down buttons. 1440px: show a bounded board and keep the same order controls below it."
purposes: [EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://base-ui.com/
relations:
  USES_ASSET:
  - FF-AST-0015
  INSPIRED_BY:
  - FF-SRC-0070
---

# Interactive sticker collectible

## Mechanism

```html
<form>
  <label>Place star sticker
    <select name="slot" id="slot"><option>Cover</option><option>Spine</option><option>Back</option></select>
  </label>
  <button type="reset">Reset position</button>
  <output for="slot" id="placed">Cover</output>
</form>
<script>
const place = document.querySelector('#slot'), result = document.querySelector('#placed');
place.onchange = () => { result.value = place.value; };
place.form.onreset = () => { result.value = place.options[0].value; };
</script>
<style>#slot { background: #FFFDF5; color: #1A1A2E; }</style>
```

## Verify

Offer direct placement and reset before adding drag.

## Sources

[FF-SRC-0070](../../observatory/sources/operations/base-ui.md) · [FF-AST-0015](../../assets/magnetic-spark-burst/ASSET.md)
