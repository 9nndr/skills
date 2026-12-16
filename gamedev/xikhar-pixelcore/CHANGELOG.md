# Changelog

What changed for someone who uses the skill, newest version first. Versions are the `metadata.version` of
`skills/pixelcore/SKILL.md`.

## 0.2.0

A release of fixes. 0.1.0 was used cold for a still, a loop, a small game and a character sheet, and what went
wrong in those builds was fixed: in the engine, in the scripts and in what the guidance tells a builder to do. No
script flag of 0.1.0 was removed or renamed; what changed is defaults, what the tools print, and how the engine
draws by default. "Upgrading from 0.1.0" below lists the changes of that kind that are known; a default or a printed
line not named there may have moved too.

### Light and shadow

- **Shadows follow the height of what casts them.** Every casting form used to throw the same length, so a tall
  mass and a 2 px bar threw one shadow, and a high key threw long ones. `keyLight()` now sets the throw from the
  key's elevation (a high key throws short) and each form throws as far as its own body runs along the light. New
  controls: `keyLight({ caster, throw })`, `sun.cast.casterThrow`.
- **A thin roof can shade what is under it.** A material with `cast: 'cover'` (`OCC_COVER`) shades everything within
  the cast length however thin the roof is.
- **A door or window painted on a casting body no longer leaves a lit hole in its shadow.**
- **One thin thing above a large form no longer puts the whole form in shade.** The cast length is counted from
  the surface that receives the shadow.
- **Short shadows have clean edges**: all umbra near the caster, soft only where the soft band is a whole px wide.
  `sun.cast.spread: 0` makes every edge crisp.
- **Lamp pools keep their colour.** The first frame's palette now holds what the key, each lamp and both together
  make of every material (`blockoutScene` returns it as `B.colors`), so a pool no longer breaks into rings of
  another hue. The palette recipe of `references/light.md` §14 was rewritten to match.
- **Lamps are lamps, not white discs.** A lamp's own glow now defaults to the 90 to 130 the guidance always asked
  for: a lit hanger's glass 110 (was 200), a bulb string 120 (was 170), a plan shape of role `light` 110 (was 220),
  the starter's lamp 110 with no bloom halo (was 230).
- **A lit window on a wall gets a soft pool.** The first pages make a plan lamp that sits on a pane or an opening a
  soft light, where a plain point light drew hard bands.
- **A sky is painted, not one fill**: a sky box of a plan is seven banded tones on its own layer.
- **No bright strip at the end of a level.** The rim light no longer treats the world's end as an open edge.
- **Reflections in a thin strip of water.** A reflection's swell no longer grows with its `stretch`, which tore
  banded reflections apart; `createReflection`'s `stretch` is documented.
- **A brief's `fill` means what it says.** `fill.near 0.2` used to become a near-black ambient without a word. The
  mapping is written where the brief is filled in, the default fill is 0.4 / 0.5 (was 0.2 / 0.3), and a plan with a
  near-black fill gets a `PLAN:` line.
- **Said out loud on the console, once:** a dither wide enough to stipple every lamp pool, and relief bumps too
  gentle to turn any normal (a face that will stay flat).

### Figures and motion

- **Small marks on a figure stop shimmering.** Body-plan figures now ride in whole px, so a buckle or a badge keeps
  one shape through a walk and a breath (the old ride: `smooth: true` on a biped or a quadruped,
  `gait: { smooth: true }` on a plan).
- **Front and back views are drawn, not squeezed.** Feet have a width across, a snout goes behind the head from
  behind and under the eye line from the front, eyes stay inside the head.
- **Crossing legs stay two legs**: the far limb of a thin pair is two tone steps down by default.
- **The contact shadow stays on the floor** instead of climbing the wall behind a figure.
- **More control over a body plan**: per-leg targets, a staggered stance, a bowed or S-shaped neck, one `scale`
  for the whole plan, a documented draw order for added parts.
- **A model sheet is checked view by view.** One rig drawn in four cells now reports a box per cell, and the figure
  check reads three more rules: the front shows both eyes and both legs and the back no face (`view-drawn`), thin
  limb pairs are told apart (`limb-split`), the body rides in whole px (`whole-px`).
- **A face lost under a cap is reported** instead of passing.
- **A resting four-legged body is seen to breathe**: a held 2 px lift of its back, where 1 px was invisible at 1×.
- **Smoke is a column, clouds are clouds.** Smoke and steam are one connected, tapering mass at every frame size;
  a `wisp` cloud is a tapered shape of staggered rows, where it was ruled bars.
- **Turning parts turn evenly and keep their edges.** `loopAngles()` gives a step count with an even cadence, and
  `turnArt` redraws the outline of each turned step. A steady turn with uneven holds says so once on the console.
- **`createWarp` fails loudly** on an axis and a pin that cannot work together, where it did the wrong thing in
  silence.
- **The game hero is not stuck, not cut and not jittering.** A level made from a plan turns a one-tile step into
  a slope, the body keeps 4 px from a closed world end (`END_MARGIN`, or `createTilemap({ inset })`), a body held
  against a wall stands idle, and the camera lands exactly on its clamp.

### Starting a project

- **A first page per deliverable.** 0.1.0 had one starter for everything: a game demo to take apart.
  `new-project.mjs --kind <still | loop | film | game | character | ui>` now copies a small page that runs at once
  on a template plan: the plan as a first lit frame, a loop with the plan's movers, a level with collision from
  the same plan and a hero that walks it, a model sheet under an even light, a UI over a backdrop. Without
  `--kind` you get the grey starter as before.
- **Reading fits the time for it.** `scripts/ref.mjs --route <kind>` prints what one deliverable reads, step by
  step, with sizes (9 to 66 KB a route), and `ref.mjs <file> <§>` prints one section. The Start table of
  `SKILL.md` names sections where 0.1.0 mostly named whole reference files, and says for each deliverable what it
  skips.
- **`DECISIONS.md` is read by its first words**: the Deliverable line starts with the kind, the Anchor line with
  `none` or a name.
- **The plan warns before the frame does.** `refkit.mjs plan` and `plan-check` print `PLAN:` lines for what a valid
  plan will still get wrong (planes that are slivers, a near-black fill, a figure under its size floor, what the
  first view of a scrolling scene holds). `plan --template --kind game` gives a level brief.
- **The grey starter passes every look item a round measures on it**, `shot.mjs --strict` and `rigid.mjs`: a dimmer
  lamp with more warm steps, a three-tone bank along the foot of the frame, coursed ground. It is still a grey
  blockout: `look.mjs` fails it on its flat bands, and it has no sky for the `sky-built` item.

### The look round and the hand-over (`round.mjs`)

- **Handing over is tied to the verdict.** `round.mjs --handover` is the one way to hand over. Before the capture
  mark it answers `HAND OVER REFUSED` with what is open (`--early "why"` goes through and records the reason); from
  the mark on it prints `HAND OVER: OK` and the first line of the notes. While a clock runs, a capture says first
  whether it is a `SAFETY COPY` or the `FINAL CAPTURE`: `record` (not with `--check` or `--dry-estimate`),
  `build-single`, and `shot` when `--out` lies under `out/`, `deliver/` or `dist/`.
- **The round knows what is being made.** `--kind`, or the first word of the Deliverable line, picks the look list
  and what is not judged: a still is not asked for motion, a game not for a seam, a character sheet gets no scene
  warnings.
- **No anchor is picked behind your back.** With none named there is none (0.1.0 chose a gallery picture and filled
  the numbers with comparisons against it). `--anchor auto` asks for the old pick; a gallery mood key (`--key`) is
  shown and never judged.
- **The verdict follows the frame.** A look list per deliverable stays open until each item is measured ok or
  ticked (`--look`, `--tick`); `NOT DONE` names what is open; once the build phase is over (`--complete`) the `DO`
  line is the first open item, whole.
- **New measured warnings**: a large mass in one light value, a lit side flat at the clamp, planes that are
  slivers, lamp pools the palette breaks, a named thing mostly in its own shadow, movers too faint to see, lone px
  over 1 %; for a game, what the first view holds and whether the hero walks the level with one direction held.
- **The clock is honest**: it never adopts another project's clock, a failed run uses no round number, and
  `--complete` ends the build phase at once (`--complete --undo` takes it back).
- **A region in intended shade is no longer "off"**: regions are compared with the lit tone the plan predicts.

### Capture and checks

- **`shot.mjs --strict`** is the one command for "no console or GL errors": exit 3 on a console error, an
  exception, a failed request or a GL error. Every run prints the four counts.
- **A game is shot while it plays**: in a game project `shot` and `round` step 60 ticks first (`--step 0` for the
  load frame); a UI project keeps its UI in the shot.
- **One figure verdict.** `shot --at` asks the page for the exact-mask figure check, where it used to cut the box
  in thirds and could contradict the round.
- **The MP4 keeps its colours.** The automatic upscale is even wherever an even factor fits (480×270 goes ×4, not
  ×3; a frame over 960 px on its longer side stays at ×1), an odd factor prints a warning, and
  `record.mjs --pix-fmt yuv444p` keeps full colour per px.
- **Motion is measured.** `record.mjs --check` and `--motion` report the cadence of held steps, movers too faint
  to see and small marks that change shape in place, and say `movers UNVERIFIED` for what no box names.
- **The seam check names a wrong length.** `record.mjs --check` on a clip that is not a whole number of the loops
  the page states (`loop` in the scene's `inspect()`) prints a `--check LOOP LENGTH` line. The guidance writes the
  check with the loop page's own length (`--seconds 8`), and a round reads the newest seam verdict wherever the
  guidance has it written: `out/`, `shots/`, `clips/`, `deliver/` or `dist/`.
- **`look.mjs` stops failing a subject for being itself.** How dark a scene is and how many hue families it has
  are notes, not failures; the last line names every metric outside its band.
- **The repeated-object check** was reworked for one-tone silhouettes, uneven frame sizes and paved ground, where
  it fired on flat ground and banded skies and missed rows of look-alike heaps.
- **`rigid.mjs`** on a page with no plane behind the play plane says `NO BACKGROUND` instead of `FAIL`.
- **`harness.mjs --strict`** also fails on GL errors. **`node-run.mjs --hold right --trace <n>`** walks a game
  with one direction held and shows where the hero stops.
- **`references/checks.md` §1.1 "Not seen"** lists, measure by measure, what each check passes without having
  looked.

### Upgrading from 0.1.0

Install the skill again the way you installed it, or replace the installed `pixelcore` folder by hand. The scripts
run from the skill, so they change at once. A project made with 0.1.0 holds its own copy of the engine and keeps
drawing as it did until you replace its `engine/` folder with `assets/engine/` of this version; with the old
engine in a project the new scripts still work, but a round cannot read the page's light and leaves parts of its
lamp check unread.

Scripts, changed defaults:

| what | 0.1.0 | 0.2.0 | to get the old behaviour |
|---|---|---|---|
| `round.mjs`, no anchor named | picked the closest gallery render | no anchor | `--anchor auto` |
| `round.mjs --key <gallery name>` | judged against it | shown, never judged | none |
| `round.mjs`, `shot.mjs` in a game project | tick 0 | 60 ticks first | `--step 0` |
| `round.mjs`, `shot.mjs` in a UI project | UI left out | UI kept | `--no-hud` |
| `round.mjs`, a round soon after the last | any note let it run | a note of three words or more; a fourth round in a row under a minute apart is refused (exit 2) | `--force` |
| `round.mjs --clock`, no clock in reach | read the last clock started on the machine | exit 2 | start a clock in the folder |
| `round.mjs --complete` | only marked the log | ends the build phase; exit 2 before any round | `--complete --undo` |
| `record.mjs` automatic MP4 upscale | 480×270: ×3 | even where one fits: ×4 | `--upscale 3` |
| `look.mjs` generic bands | hue floor 2.1 bits; dark share, true black, hue and saturated-hot px could fail | hue floor 1.5 bits; the four are notes and do not change the exit code | none |
| `rigid.mjs`, nothing behind the play plane | `FAIL`, exit 1 | `NO BACKGROUND`, exit 0 | none |
| `harness.mjs --strict` | console errors, failed requests | also GL errors | none |
| `refkit.mjs plan-check`, two motion rows for one shape and op | passed | exit 1: keep one row | none |
| `refkit.mjs plan --blockout` or `--sheet`, a scene wider than the frame | the centre of the scene | the plan's first view | `--cam <x>` |
| `rigid.mjs --json`, nothing behind the play plane | `pass: false` | `pass: null` | none |
| `round.mjs`, where a seam verdict is read | `out/`, `shots/` | also `clips/`, `deliver/`, `dist/` | none |
| a brief with no `fill` | 0.2 / 0.3 | 0.4 / 0.5 | write the fill |
| a brief shape of role `light` with no `emis` | 220 | 110 | write `emis` |

Scripts, output you may parse:

- `round.mjs`: the first line is `round N — kind: <kind> (<source>) — <clock> — <verdict>`; warnings that hold
  nothing back end in `[advice]`; the NEXT block gains READ and LIST lines and loses its `OPEN: n warning(s)`
  clause; `round.json` gains `open`, `look`, `advice`, `kindFrom`, `shares` and `planNotes`; `shots/LOG.md` gains
  lines that start `TICK`, `UNTICK`, `HANDOVER`, `HANDOVER EARLY` and `COMPLETE UNDONE`; each round writes more
  views (`prelut`, `material`, `normal`, `sun`, `shadow`); a fresh project shows several open look items and
  warnings that 0.1.0 never printed.
- `round.mjs` on a 0.1.0 project: a `DECISIONS.md` whose Deliverable line does not open with the kind is read by
  its wording, as a guess, and an untouched one reads as a still with no anchor. Put the kind first on the
  Deliverable line, or pass `--kind`.
- `look.mjs`: the last line still starts `look: PASS` or `look: FAIL`; the rest of it is worded differently.
- `shot.mjs`: every run prints its error counts; `--at` with `--box` writes one more file per box.
- `record.mjs`: new `CADENCE`, `movers`, `WARNING: reads-at-1x` and `--check LOOP LENGTH` lines, and a note on GIF
  delays at 30 fps. None changes the exit code. No `STILL MASS` line on a character sheet or a cropped clip. The
  facts file gains `look` and `unverified`.
- `rigid.mjs --json`: `pass` is `null` on `NO BACKGROUND`.
- Every script that opens a page passes Chrome's own `WebGL: …` warning lines on to stderr.
- `new-project.mjs` prints another list of next steps. The grey starter has a new fore layer and sets no
  `env.frame`.
- `refkit.mjs plan` and `plan-check`: extra `PLAN:` lines.

Engine, changed defaults (they apply once a project takes the new engine):

- **Cast shadows of forms are shorter and follow height.** `keyLight()` now also writes `sun.cast.casterDist` and
  `casterThrow`, so merging its patch replaces a `casterDist` you set before the merge: pass `keyLight({ caster })`
  or set it after. A thin roof that must shade what is under it needs `cast: 'cover'`. A thin upright that is not
  in line with the light can throw less than it did; an environment that sets `casterDist` itself and no
  `casterThrow` keeps the 0.1.0 sweep.
- **Lamps are dimmer**: a lit hanger's glass 110 (was 200), a bulb string 120 (was 170). Pass `emissive` to keep
  the old glow.
- **Figures**: body plans ride in whole px and breathe in held steps (for the old ride: `smooth: true` on
  `createBiped` or `createQuadruped`, `gait: { smooth: true }` on `createPlan`, where a top-level `smooth` is not
  read); the far limb of a thin pair is two steps down; the contact shadow is the lower half only
  (`shadow: 'full'`). The feet of a pair stand staggered at rest (`gait.stagger: 0` puts them side by side), feet
  are wider from the front and the back, and a plan with a snout has one more part, `snoutB`. `faceMask` cells are
  1 for skin and 2 for a line (they were all 1).
  `figureCheck` can fail where it passed, with lines that start `view-drawn:`, `limb-split:` or `whole-px:`.
- **Platformer**: the body stops 4 px inside a closed world end (`END_MARGIN: 0` for the old stop) and reports
  `idle` while held against a wall.
- **`createWarp` throws** on an unknown axis or pin and on a pin across the axis.
- **`turnArt`** draws different px at every angle that is not a quarter turn (`{ clean: false }` for the old px).
- **Smoke, steam and `wisp` clouds** have new shapes. `createJet` with the smoke or the steam preset draws stepped
  puffs (`puff: false` for the soft points of 0.1.0); `createPuffs` raises a `rate` too low to keep the column
  connected (`apart: true` keeps separate puffs). `wisp` has no way back.
- **Rim light**: a mass at the world's end loses the bright rim it had there.
- **`blockoutScene`**: a sky box is seven banded tones; build the palette from `B.colors` (a page that still builds
  it from `plan.palette.colors` alone sees the sky snap to fewer tones). Shapes marked `figure: true` never cast.
- **New console warnings**, each printed once: `[renderer] dither: …`, `[formRelief] bumps …`,
  `[painted] createPart …`, `[painted] createWarp.stretchTo …`. A check that fails on any console warning will
  see them.

### Known limits

What each measure passes without having looked is listed in `references/checks.md` §1.1. The limits most likely to
be met, and the ones found while this release was checked:

- **Lone px.** The round's `lone-px` item is open above 1 % of the frame. Six of the nine engine renders in the
  skill's own gallery read 1.4 to 2.0 % isolated px in `look.mjs` (the other three 0.8 to 1.0 %), so a frame can
  fail the item while looking like the gallery. A measured item cannot be ticked: before the capture mark the
  hand-over then needs `--early "why"`.
- **Lamp pools.** A pool cut into a few wide bands of its surface's own hue is not named by any check. Only a plan
  lamp placed on a pane or an opening is softened by the first pages; `createLamp` and `addLight` stay plain point
  lights unless given `soft: true`. On a first page, a lit pane on a casting wall can show a small stair-stepped
  dark wedge on the lit wall beside it; no check names it and its cause was not traced.
- **Shadows.** A mass taller than the cast cap throws only the cap (`keyLight({ caster })` raises it). A thin
  upright's shadow line is a half-tone band a few px wide (`sun.cast.spread: 0` gives a clean line).
- **Figures.** A strip of face under a cap or hair with a dark brow band still passes as a face that reads. The
  face check reads value, not hue.
- **Motion.** One px that travels 2 px passes its whole box. A hand-built mover with no box is measured by nothing
  (`movers UNVERIFIED`). With a moving camera no mover is measured. A turned edge is still a stair of whole px.
- **Seam.** A recording made without `--check` judges the seam by the size of its steps, so an exact loop with a
  part that turns in held steps can read `SEAM CHECK`, and a round then holds a seam item open. Run
  `record.mjs … --check` after it: the newest verdict is the one a round reads. `--check LOOP LENGTH` is printed
  only for a page that states its loop length.
- **Repetition.** Only px-for-px copies are found, not scaled or mirrored ones.
- **Method.** No check reads the light of the whole frame, and nothing checks that the test strip was made. A
  `DECISIONS.md` left as the template reads as a still. The grey starter cannot pass the `sky-built` look item (it
  has no sky layer). The round's first line and its STATUS line cut the first open item at a fixed length, in the
  middle of a word; the `DO` line and `--look` carry it whole. `look.mjs` names planes `bg1`, `bg2` where the
  round and the plan say `mid`, `far`.
- **From the fix records, not checked again for this release:** the untouched grey starter fails `lamp-ramps` at
  `--step 130`; a standing person's default breath is 1 px (the four-legged body's is 2); a GIF at 30 fps holds its
  frames 3 and 4 hundredths of a second in turn, which `record` says while `CADENCE` can still say OK.
- **Not tried:** replacing the `engine/` folder of a real 0.1.0 project with this engine (the 0.1.0 starter page
  alone was run on it: it loads and steps with no error).
- **Tested on** one machine: macOS, Node.js 26, headless Chrome 158, ffmpeg 9. Node.js 22, the oldest version the
  README names, was not tried.

## 0.1.0

The first public version: the skill as one folder with `SKILL.md` and 16 reference files, an engine of 146 plain
ES modules (WebGL2 and Web Audio, no dependencies), one grey starter project, Node scripts to plan from a picture
or a brief, serve, capture, record, run look rounds and check the result, and a labelled gallery.
