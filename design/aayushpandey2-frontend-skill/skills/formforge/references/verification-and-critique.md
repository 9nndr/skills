# Verification and critique

Record task scope, state, viewport and check result. Use PASS, FAIL, UNVERIFIED or NOT_APPLICABLE with evidence or the reason. Inspect actual outcomes before comparing screenshots. Fix blocked actions, lost data and inaccessible states first.

## Severity and batches

| Rank | Issue | Example |
| --- | --- | --- |
| P0 | Blocking accessibility or broken layout | Keyboard trap, obscured submit action, or clipped primary content |
| P1 | Functionality or hierarchy | Incorrect queue count, missing recovery, or unclear primary action |
| P2 | Consistency or token drift | Duplicate state colors or divergent component spacing |
| P3 | Optical polish | Misaligned icon, uneven letter spacing, or one-pixel seam |

Rank audit and critique findings P0 through P3. Record the file, viewport, state, evidence and proposed correction. For authorized implementation, fix all P0/P1 issues in one batch. Re-inspect the affected journeys at 390px and 1440px, then handle remaining in-scope P2/P3 work. Apply Brief Wins to pinned aesthetic choices and keep accessibility checks active.

| Gate | Execute and record |
| --- | --- |
| G01 Requirements | Compare each requested deliverable and format with the diff and run the repository validator. |
| G02 Functionality | Activate the changed controls by pointer and keyboard. Exercise success, empty, error and retry paths. |
| G03 Accessibility | Run the heading probe, tab the flow, measure foreground/background and check reduced motion and forced colors. |
| G04 Responsiveness | Run the overflow probe at narrow and wide widths and with long labels and 200% zoom. |
| G05 Security | Review changed URL, storage and output boundaries. Reject active markup in bundled SVG. |
| G06 Regression | Repeat the previous baseline flow and use relevant project tests for changed callers. |
| G07 Design fidelity | Compare representative states at actual size and apply the 12-item checklist. |
| G08 Evidence | Attach command output, screenshots or observations and mark unsupported claims UNVERIFIED. |

Run these Python commands from the Formforge repository. For other projects, give the linter a target HTML or CSS path and run the project’s own tests. A standalone skill installation can lack the checkout. Mark missing checks UNVERIFIED.

```sh
python3 scripts/validate.py --check
python3 scripts/validate.py --lint-ui skills/formforge/laboratory/
git diff --check
```

```javascript
// Run in the browser console after opening the affected state.
[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter((h, i, a) => i && +h.tagName[1] - +a[i-1].tagName[1] > 1);
document.documentElement.scrollWidth > document.documentElement.clientWidth;
[...document.querySelectorAll('img')].filter(img => img.complete && !img.naturalWidth);
getComputedStyle(document.querySelector('main')).getPropertyValue('--surface').trim();
```

The Python scanner emits UI001–UI008 for typography, gradients, headings, viewport sizing, focus, motion, label spacing and card or inline-style sprawl. Use a file or directory path. Treat its results as static clues and confirm functional behavior in a browser.

```css
:root { --focus: #1657B8; --surface: #FAF9F6; --ink: #111111; }
button:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
@media (forced-colors: active) { button:focus-visible { outline-color: Highlight; } }
```

## 12-item Anti-Slop Checklist

| Flag when | Correction |
| --- | --- |
| Inter is the default for every surface | Use the type roles specified by the brief or design system. |
| A purple-to-blue gradient appears without a brief or token role | Use the product accent or assign the gradient a concrete material role. |
| One card shell encloses another | Group inner items with spacing or dividers. |
| Every heading starts with an icon tile | Keep icons that carry navigation, recognition or status. |
| Gray text is placed on a colored fill without a verified token pair | Check the rendered foreground against the darkest and lightest applicable fill. |
| A heading descends by more than one level | Set levels by hierarchy and style size independently. |
| Async or data UI lacks an empty or error state | Exercise both states. Name the failure and provide a recovery action. |
| An icon or label visibly misses its optical axis at actual size | Compare its baseline or visual center and adjust by ±1px where needed. |
| Comparable or changing numbers shift the column | Apply `font-variant-numeric: tabular-nums` and check the chosen font. |
| Display copy uses straight quotation marks | Use curly quotes in prose and preserve literal characters in code and inputs. |
| Display copy uses three periods for an ellipsis | Use the ellipsis character (`…`). |
| A sticky header covers an anchor target | Set `scroll-margin-top` to clear the header and verify target focus. |

[Impeccable audit](https://github.com/pbakaus/impeccable/blob/main/skill/reference/audit.md) · [Vercel Web Interface Guidelines](https://vercel.com/design/guidelines) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
