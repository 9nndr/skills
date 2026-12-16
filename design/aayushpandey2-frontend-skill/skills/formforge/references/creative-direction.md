# Creative direction

Identify the audience, action and artifact. Choose a visual signature that clarifies one of them. Check the signature at narrow width, in the settled state and with representative data.

| Steering verb | Implementation |
| --- | --- |
| Shape | Map the UX flow, hierarchy and states before writing code. |
| Bolder | Raise lead type or give the focal artifact another track. Drop a competing accent. |
| Quieter | Lower surface chroma and remove secondary shadows. Keep focus contrast. |
| Distill | Remove duplicate labels and put optional context in a named disclosure. |
| Clarify | Give controls a verb and object. Place units and caveats beside measurements. |
| Typeset | Set role-specific measure, weight and line height. Test fallback wraps and numerals. |
| Delight | Add one interruptible response to a meaningful event and an instant reduced-motion cue. |
| Harden | Exercise empty, loading, error, long-text and narrow-viewport states. Keep recovery in scope. |
| Onboard | Make first-run emptiness actionable. Reveal optional instruction as the user progresses. |
| Extract | Move repeated inline values into `:root` tokens and reusable primitives. |
| Polish | Align baselines and exercise focus, hover and active states. |

## Challenger tastes

For PERSUADE and EXPERIENCE, compare two contrasting [tastes](fonts-and-type-systems.md) with the first plausible default. Use the same content and primary action in each option. Choose the version that best fits audience, behavior and hierarchy. Apply the winner’s full palette, type roles and material treatments. Honor pinned brief choices during both comparisons.

## Design dials

Score `DESIGN_VARIANCE` (composition), `MOTION_INTENSITY` (duration and travel), and `VISUAL_DENSITY` (layout gap) from 1 to 10. Match incumbent tokens for PRESERVE. Use restraint for operating surfaces and tune density to the task.

| Purpose | Variance | Motion | Density |
| --- | ---: | ---: | ---: |
| OPERATE | 3 | 2 | 8 |
| INFORM | 4 | 2 | 6 |
| LEARN | 5 | 3 | 5 |
| PERSUADE | 6 | 4 | 3 |
| EXPLORE | 6 | 5 | 6 |
| EXPERIENCE | 8 | 7 | 4 |

```css
/* Bands: 1–2 preserve, 3–4 restrained, 5–7 expressive, 8–10 experimental. */
:root { --surface: #F7F4EA; --ink: #192821; }
[data-band="preserve"] { --lead: 1fr; --duration: 0ms; --row-gap: 1rem; }
[data-band="restrained"] { --lead: 1.2fr 1fr; --duration: 140ms; --row-gap: .75rem; }
[data-band="expressive"] { --lead: 1.8fr 1fr; --duration: 240ms; --row-gap: .5rem; }
[data-band="experimental"] { --lead: 3fr 2fr 1fr; --duration: 400ms; --row-gap: .375rem; }
.layout { display: grid; gap: var(--row-gap); background: var(--surface); color: var(--ink); }
@media (min-width: 48rem) { .layout { grid-template-columns: var(--lead); } }
@media (prefers-reduced-motion: no-preference) {
  .layout button { transition: opacity var(--duration) ease-out; }
}
```

Keep 44px control targets as density rises. Above density 7, use 1px dividers and spacing to group related rows. At higher variance, keep a shared alignment edge.

[Rauno Freiberg](https://rauno.me/) · [Emil Kowalski](https://emilkowal.ski/) · [Impeccable](https://github.com/pbakaus/impeccable)
