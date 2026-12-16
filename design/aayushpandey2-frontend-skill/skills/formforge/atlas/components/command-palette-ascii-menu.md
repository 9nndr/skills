---
id: FF-TECH-0046
schema_version: 1
kind: technique
title: "Command palette ASCII menu"
summary: "A slash-command dialog frames search and active results with crisp terminal punctuation."
category: components
entry_type: component
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Frequent keyboard users need fast command lookup."
- "Commands have short, disambiguated names."
avoid_when:
- "A shortcut would capture text input globally."
- "Result order depends on briefly animated decorations."
parameters:
- 'Fixed: Each action keeps a unique label and stable ID.'
- 'Variable: Use one phosphor hue, ASCII brackets and tabular shortcut badges.'
- 'Fallback: Expose the same commands in ordinary navigation when scripting is unavailable.'
responsive: "390px: use a full-width dialog and wrap help below command labels. 1440px: use a bounded centered dialog with shortcut badges in an aligned end column."
purposes: [OPERATE, EXPLORE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://ui.shadcn.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0071
---

# Command palette ASCII menu

## Mechanism

```html
<button type="button" id="open-command">/ Commands</button>
<dialog id="command" aria-labelledby="command-title">
  <h2 id="command-title">Commands</h2>
  <form action="/records" method="get">
    <label>Search records <input type="search" name="q" autofocus></label>
    <button>Search</button>
  </form>
  <form method="dialog"><button>Close</button></form>
</dialog>
<script>
document.querySelector('#open-command').onclick = () => document.querySelector('#command').showModal();
</script>
<style>#command { background: #0B0F0C; color: #33FF66; }</style>
```

## Verify

Keep labels visible and let Escape close the dialog.

## Sources

[FF-SRC-0071](../../observatory/sources/operations/shadcn-ui.md)
