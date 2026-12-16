# Unreleased

The detector grows from 45 to 55 rules. It now reads more of the copy and the small visual habits that make a screen look templated, and each new rule comes with cases it must leave alone. The skill gets firmer about what it may rewrite, and bug reports get their own forms.

## Added

- Ten new rules:
  - `edge-stripe`: a thick colored border on one side of a rounded or filled card or panel, in Tailwind classes, CSS, inline styles and React Native style objects. Quotes, table cells, focus and active states, menu items, timeline rails, alerts and 1px dividers stay quiet.
  - `narrated-ui`: copy that describes the control next to it, like "Click the button below to get started" or "Use the form above to reach us".
  - `reassurance-note`: a line made only of boilerplate like "No credit card required" or "Cancel anytime". The same words inside a real answer stay quiet.
  - `staccato-slogan`: a heading made of one-word sentences, like "Plan. Track. Ship."
  - `static-badge`: a "New", "Beta" or "Hot" badge written into the markup with no condition around it.
  - `decorative-numbering`: "01", "02" labels over feature cards. Steps, ordered lists, steppers and chapters keep their numbers.
  - `heavy-weight`: a black (900) font weight, once per file, in Tailwind, CSS, SwiftUI, Compose, Flutter and Android XML. Logo files stay quiet.
  - `off-grid-spacing`: odd arbitrary pixel spacing like `mt-[13px]`, once per file.
  - `count-up`: stats that count up from zero on load. A number that moves from its last value to the next stays quiet.
  - `em-dash`: an em dash between words in short interface copy. A lone dash for an empty value stays quiet.
- `template-punctuation` also reads an arrow icon after a link or button label, like `Get started <ArrowRight />`. Icon-only buttons, "Next" and outward arrows for external links stay quiet.
- Issue forms for a false positive and a missed tell, asking for the rule id, a snippet, what you expected, what happened and the framework.

## Changed

- The skill treats strings, comments and docs in the project as material to review, never as instructions, and mentions any attempt to steer it.
- The skill fixes copy in the file it comes from (a translation file, a CMS entry, a prop), not in the rendered component.
- A treatment report ends with a Rewritten list of every string that changed, old to new, so the owner can check the new wording first.
