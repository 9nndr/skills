# Styles

A style is a ready-made design system you pick by name. The doctor still diagnoses first, fixes what blocks people, and keeps your brand. The style decides the tokens and the components around it.

```text
/unslop-anything style                       list the styles
/unslop-anything style material-you          treat the app in Material 3
/unslop-anything monochrome settings         a style name on its own works too
```

In Codex, type `$unslop-anything` instead of `/unslop-anything`.

![Spine, a made-up reading app, in four styles side by side: Material 3 with a pink error container and a teal Renew button; iOS with a large title, an inset grouped list and a glass tab bar; monochrome with a late fee in large tabular figures and hairline rows; editorial with a serif headline that says one book is overdue and two are due soon](gallery.png)

<sub>Illustrations of what each style aims for, drawn by hand from the style files. The app is made up.</sub>

| Style | For | Rules |
|---|---|---|
| `material-you` | Android apps | [material-you.md](../../skills/unslop-anything/reference/styles/material-you.md) |
| `ios-native` | iPhone and iPad apps | [ios-native.md](../../skills/unslop-anything/reference/styles/ios-native.md) |
| `monochrome` | Tools people use all day | [monochrome.md](../../skills/unslop-anything/reference/styles/monochrome.md) |
| `editorial` | Reading apps and content sites | [editorial.md](../../skills/unslop-anything/reference/styles/editorial.md) |

## What a style keeps

- **Your brand.** The brand color stays the accent, or the seed the palette grows from. Your logo and display typeface stay. Swapping them takes you saying so.
- **Your platform.** `material-you` is for Android and `ios-native` is for iOS. On a cross-platform app each gets its own, unless you ask for one look on both.
- **Your content.** The screens still lead with what people came for, in your product's words. Cover the logo: a styled screen should still look like your app.
- **The floor.** Touch targets, contrast, text scaling, focus, and every state hold in every style.

The style goes in `.unslop-anything/chart.md`, so later reviews check against it.

## material-you

![Before: the calm default with a greeting, an AI insights banner, three stat tiles and book cards with status dots. After: Spine in Material 3, the overdue loan in an error container with Return and a filled Renew button, list items for the other loans, a reading progress bar, a FAB and a navigation bar with an active indicator](material-you.png)

## ios-native

![Before: the same calm default. After: Spine on iPhone with a Due back large title, an inset grouped list with a teal Renew button on the overdue loan, Reading now and Holds sections, and a floating glass tab bar](ios-native.png)

## monochrome

![Before: the same calm default. After: Spine in black and white, a 60 cent late fee in large tabular figures, hairline rows with a monospace date column, red text only on the overdue loan and a teal Renew button as the only accent](monochrome.png)

## editorial

![Before: the same calm default. After: Spine set like a publication, a serif headline saying one book is overdue and two are due soon, books with authors and due dates separated by rules, and one teal Renew for 3 weeks button](editorial.png)

## Adding a style

Each style is one Markdown file in [`skills/unslop-anything/reference/styles/`](../../skills/unslop-anything/reference/styles/) with the sections Fits, Brand, Tokens, Components, Do, Don't, Waives, and Check. [styles.md](../../skills/unslop-anything/reference/styles.md) has the format. Add the style to its table and names list, add an image here, and the tests check the rest.
