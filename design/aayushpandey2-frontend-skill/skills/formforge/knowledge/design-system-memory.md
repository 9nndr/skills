# Design system memory

On turn 1, read the project’s DESIGN.md or inspect its existing CSS and primitives. Use the portable Stitch DESIGN.md format for a new authorized record. Record accepted tokens, role names, state treatments and exceptions beside implementation paths. Reconcile the record with the running product after changes.

Use this Stitch DESIGN.md as a starting point. Substitute the project’s accepted values and keep the CSS roles below synchronized.

```md
---
name: Reading desk
colors:
  primary: "#1551BD"
  neutral: "#F8F6EF"
  on-neutral: "#232826"
typography:
  h1: {fontFamily: "Source Serif 4", fontSize: 2rem}
  body-md: {fontFamily: "Source Sans 3", fontSize: 1rem}
  label-md: {fontFamily: "IBM Plex Mono", fontSize: 0.875rem}
rounded: {sm: 0.3rem}
spacing: {sm: 0.5rem, md: 1rem}
---
## Overview
Keep the reading column calm and reserve blue for actions and focus.
## Colors
Use on-neutral for text on neutral. Keep focus visible around controls.
## Typography
Use the serif for headings and the mono face for comparable data.
```

```css
:root {
  --surface: #F8F6EF; --text: #232826;
  --focus: #1551BD; --divider: #63766E;
  --space-1: .5rem; --space-2: 1rem; --radius-control: .3rem;
  --font-heading: "Source Serif 4", Georgia, serif;
  --font-body: "Source Sans 3", system-ui, sans-serif;
  --font-data: "IBM Plex Mono", ui-monospace, monospace;
}
button { min-block-size: 44px; border-radius: var(--radius-control); }
:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
```

| Rank | Case | Pass | Fail |
| --- | --- | --- | --- |
| P0 | Theme contrast and focus | Text and the focus ring are visible on the adjacent surface | A control or label disappears |
| P1 | Fallback type | Heading and number roles fit offline and at 200% zoom | Units or labels clip |
| P2 | Shared primitive | A local variant uses the shared state and token | It duplicates selection state or literals |
| P3 | Optical alignment | Icons and unit labels align at actual size | The baseline drifts across variants |

Inspect token definitions and runtime usage before adding a dependency. Keep project decisions, ownership and recorded verification in [project decisions](project-decisions.md).

[Stitch DESIGN.md specification](https://github.com/google-labs-code/design.md) · [Design Tokens Community Group](https://www.w3.org/community/design-tokens/) · [Open Props](https://open-props.style/)
