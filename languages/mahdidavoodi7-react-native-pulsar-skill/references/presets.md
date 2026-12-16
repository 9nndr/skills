# Pulsar preset catalog

151 core presets plus the OS-native system presets, all verified present in `react-native-pulsar@1.7.0`.
Every one is called as `Presets.<name>()` — zero args, synchronous, worklet-safe.

Prefer `scripts/find_preset.py` for lookup; this file is for browsing when you want to compare options
within a category or when the search terms aren't landing.

## How to choose

Pulsar tags every preset on four axes. Translating a user's plain-language request into these axes is
usually faster than keyword-searching:

| Axis | Values | What it controls |
|---|---|---|
| **Intensity** | Gentle → Substantial → Bold | Amplitude. How strongly it's felt. |
| **Sharpness** | Soft → Flexible → Rigid | Frequency. Round and cushioned vs. crisp and mechanical. |
| **Shape** | Peak, Impulses, Solid, Bumps, Saw, Pattern, Ramp | The amplitude envelope. |
| **Duration** | Impulse (<100ms), Short (100–250), Extended (250–600), Long (600+) | How long it lasts. |

**Intensity** — `Gentle` for feedback that shouldn't interrupt (hover, background sync, passive nudges).
`Substantial` is the default for ordinary UI: buttons, toggles, form confirmations. `Bold` commands
attention, so it belongs to critical alerts, errors, destructive confirmations and game impacts. Spend it
sparingly; if every interaction is Bold, the user stops distinguishing them.

**Sharpness** — `Soft` for calm, ambient, wellness contexts. `Flexible` for general UI. `Rigid` for
anything that should feel precise and mechanical: keyboards, dials, picker wheels, PIN entry. Note that
sharpness is the *least* portable axis — see the Android caveat in `pattern-design.md`.

**Shape** — `Peak` is a single rise and fall (one button press). `Impulses` are discrete pulses separated
by silence (clicks, ticks, counted sequences). `Solid` is sustained constant amplitude (recording,
hold-to-confirm). `Bumps` are multiple peaks (multi-step feedback, rewards). `Saw` rises sharply then
drops (ratchets, reel spins). `Pattern` is a structured repeating rhythm (branded signatures, ringtones).
`Ramp` builds or decays linearly (sliders, swipe-to-dismiss, countdowns).

**Duration** — budget against the interaction. A tap that takes 600ms to finish reporting feels broken;
a level-up that finishes in 80ms feels cheap.

Distribution across the 151: Intensity — Gentle 17, Substantial 55, Bold 79. Sharpness — Soft 29,
Flexible 83, Rigid 39. Shape — Peak 21, Impulses 54, Solid 4, Bumps 34, Saw 13, Pattern 16, Ramp 11.
Duration — Impulse 21, Short 33, Extended 50, Long 47.

## Presets by use case

### Buttons and taps

The most-used group. Match the preset's weight to the button's importance — if the ghost button and the primary CTA feel the same, the haptic is telling the user nothing about hierarchy.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `strike()` | 80 | Substantial/Flexible/Peak/Impulse | A confident, decisive strike that delivers a clear and satisfying response for the main call-to-action. |
| `push()` | 90 | Gentle/Flexible/Peak/Impulse | A quieter click that supports without competing, ideal for secondary actions. |
| `peck()` | 28 | Gentle/Flexible/Peak/Impulse | An ultra-short, precise tap, perfect for small icon buttons. |
| `wisp()` | 60 | Gentle/Flexible/Peak/Impulse | A barely-there touch, best for ghost or outline buttons that should feel subtle and unobtrusive. |
| `flick()` | 80 | Gentle/Flexible/Peak/Impulse | A light, quick tap with minimal presence, ideal for chips, tags, and filters. |
| `thud()` | 160 | Substantial/Flexible/Peak/Short | A soft, warm acknowledgement, ideal for opening a menu or drawer. |
| `typewriter()` | 200 | Bold/Flexible/Peak/Short | The nostalgic thud of a vintage typewriter, perfect for retro keyboard or analog-feel experiences. |
| `keyboardMechanical()` | 55 | Gentle/Flexible/Impulses/Impulse | The satisfying two-stage snap of a mechanical key, great for precision typing or keyboard simulations. |
| `keyboardMembrane()` | 140 | Gentle/Soft/Impulses/Short | A soft, muffled press, best for simulating the quiet feel of a membrane keyboard. |
| `chip()` | 0 | Substantial/Rigid/Impulses/Impulse | Sharp, authoritative, and precise, suited for confirmations that demand clarity and definition. |
| `plunk()` | 0 | Substantial/Soft/Impulses/Impulse | Understated but present, suitable for subdued feedback that still has noticeable weight. |
| `thump()` | 0 | Bold/Flexible/Impulses/Impulse | Confident and present without being harsh, useful for bold feedback that avoids aggression. |
| `boulder()` | 0 | Bold/Soft/Impulses/Impulse | Deep and weighty without sharpness, great for heavy object impacts or grounded confirmation feedback. |

### Selection, toggles and pickers

These want short and crisp. A picker wheel or segmented control fires often, so anything over ~100ms starts to feel laggy and drains battery.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `ping()` | 35 | Substantial/Rigid/Impulses/Impulse | A precise, definitive click, ideal for list selections or any interaction where clarity of choice matters. |
| `snap()` | 90 | Substantial/Flexible/Impulses/Impulse | A firm snap that conveys a locked-in selection, perfect for toggles, switches, or confirming a choice. |
| `latch()` | 230 | Substantial/Flexible/Bumps/Short | The clear feel of something switching off, communicates deactivation or opting out. |
| `lock()` | 220 | Substantial/Flexible/Bumps/Short | The satisfying click of locking into place, ideal for locking, latching, or secure-confirmation interactions. |
| `clasp()` | 220 | Bold/Rigid/Impulses/Short | The satisfying snap of acquiring a target, ideal for lock-on, cursor snap-to, or radar acquisition. |
| `murmur()` | 80 | Substantial/Soft/Impulses/Impulse | Two soft, quiet taps, ideal for subtle double-step interactions or unobtrusive confirmations. |
| `catPaw()` | 75 | Substantial/Soft/Impulses/Impulse | A calm, warm pair of taps, ideal for gentle confirmations or soft paired acknowledgements. |

### Confirmation and success

Scale with stakes: a background sync that worked wants `bloom`; a submitted payment wants something the user will notice. Around 400ms is the researched sweet spot for a reward-response moment.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `dewdrop()` | 210 | Substantial/Flexible/Bumps/Short | A quiet confirmation of success, ideal for operations that completed without needing attention. |
| `bloom()` | 300 | Gentle/Flexible/Bumps/Extended | A quiet confirmation of completion, ideal for subtle task completions or non-intrusive positive reinforcement. |
| `stamp()` | 205 | Substantial/Soft/Impulses/Short | Calm and decisive, communicates acceptance without drama, suited for dialog confirmations. |
| `propel()` | 300 | Bold/Flexible/Bumps/Extended | A confident forward push communicating that a form or action has been decisively submitted. |
| `metronome()` | 280 | Substantial/Flexible/Impulses/Extended | Balanced and unemotional, ideal for neutral confirmations, pagination steps, or generic two-step feedback. |
| `cadence()` | 199 | Bold/Rigid/Impulses/Short | A natural two-beat rhythm with a subtle textural shift, suitable for double-tap confirmations. |
| `rebound()` | 80 | Bold/Rigid/Impulses/Impulse | A strong opening that softens on the second hit, ideal for double-tap confirmations. |
| `castanets()` | 199 | Bold/Rigid/Impulses/Short | A crisp, decisive pair of sharp taps, ideal for double-confirmation or back-to-back interaction feedback. |
| `gavel()` | 201 | Bold/Flexible/Impulses/Short | Two weighty, deliberate taps, suited for decisive double-step actions or bold acknowledgement feedback. |
| `herald()` | 208 | Substantial/Rigid/Impulses/Short | Two gentle knocks building to a decisive third, ideal for staged confirmations with a clear conclusion. |
| `ignition()` | 173 | Bold/Flexible/Impulses/Short | Three beats that sharpen with each hit, ideal for staged confirmations or escalating emphasis. |
| `breakingWave()` | 202 | Substantial/Flexible/Impulses/Short | Two measured steps leading into a stronger landing, ideal for escalating confirmations or staged actions. |
| `rivet()` | 150 | Bold/Rigid/Impulses/Short | Three sharp, assertive beats, suited for triple-step confirmations or high-confidence feedback. |
| `ratchet()` | 398 | Bold/Rigid/Impulses/Extended | A firm, assertive triple beat, suited for strong confirmations or emphatic acknowledgements. |
| `stoneSkip()` | 181 | Bold/Flexible/Impulses/Short | Three firm taps with a softening finish, suited for decisive but composed triple confirmations. |
| `piston()` | 73 | Bold/Flexible/Impulses/Impulse | Two forceful, immediate strikes, ideal for commanding double-confirmations or high-energy paired actions. |
| `bassDrop()` | 71 | Bold/Soft/Impulses/Impulse | Two grounded thumps with a tonal descent, suited for distinct double-confirmation feedback. |
| `firecracker()` | 75 | Bold/Rigid/Impulses/Impulse | Two maximum-force strikes demanding immediate response, suited for urgent double-confirmations or critical alerts. |
| `hoofBeat()` | 201 | Bold/Soft/Impulses/Short | Two warm, grounded taps, ideal for mellow double confirmations or soft paired feedback. |
| `canter()` | 173 | Bold/Soft/Impulses/Short | A three-beat rhythm with natural variation, suited for multi-step feedback where each step has character. |
| `patter()` | 179 | Substantial/Soft/Impulses/Short | Three mild, unforced taps, ideal for low-key acknowledgements or non-urgent triple feedback. |
| `fingerDrum()` | 231 | Substantial/Flexible/Impulses/Extended | Three casual, even taps, ideal for low-key acknowledgements or non-urgent rhythm patterns. |
| `stomp()` | 150 | Bold/Soft/Impulses/Short | Three deep, grounded beats, suitable for unhurried triple confirmations or calm rhythmic emphasis. |
| `warDrum()` | 398 | Bold/Soft/Impulses/Extended | Three steady drum-like beats, ideal for grounded triple confirmations or structured repetitive feedback. |
| `stampede()` | 750 | Bold/Soft/Impulses/Long | Four deep, measured thumps, suited for grounded step-by-step confirmation feedback. |
| `bongo()` | 451 | Substantial/Flexible/Impulses/Extended | Two balanced bursts of three, suited for structured multi-step or paired sequence feedback. |
| `syncopate()` | 399 | Bold/Rigid/Impulses/Extended | A lively three-beat rhythm with mixed texture, ideal for multi-step confirmations or animated feedback. |
| `exhale()` | 1200 | Substantial/Flexible/Ramp/Long | Tension releasing into calm, ideal for completing a stressful task or resolving an error. |
| `dissolve()` | 1200 | Gentle/Soft/Ramp/Long | A gentle, soothing fade, ideal for calm relief after a mild challenge or successful low-stakes action. |
| `chirp()` | 360 | Gentle/Flexible/Saw/Extended | Light-hearted and cheerful, ideal for positive micro-interactions or small wins. |

### Errors, rejection and warnings

Severity should be legible by touch alone. `wobble` for a field that needs fixing, `buzz` for a refused action, `alarm` for something genuinely urgent. Using `alarm` for a form typo burns the signal.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `wobble()` | 180 | Substantial/Rigid/Peak/Ramp/Short | A gentle correction without alarm, ideal for minor validation errors or soft negative feedback. |
| `buzz()` | 350 | Bold/Rigid/Ramp/Extended | An unmistakable hard rejection, suited for critical errors, access denied, or blocked actions. |
| `glitch()` | 220 | Bold/Rigid/Pattern/Short | The haptic feel of a system glitching, ideal for data corruption, errors, or intentional glitch aesthetics. |
| `alarm()` | 1130 | Bold/Rigid/Pattern/Extended | Relentless and urgent, best for critical errors or emergencies that require immediate attention. |
| `clamor()` | 430 | Bold/Flexible/Saw/Extended | Impossible to ignore, suited for critical warnings, emergency alerts, or safety-critical states. |
| `pummel()` | 450 | Bold/Rigid/Saw/Extended | Escalating rage that peaks at full force, suited for blocked actions, critical failures, or frustrated moments. |
| `batter()` 🤬 | 380 | Bold/Flexible/Saw/Extended | An unrestrained explosion of rage, suited for catastrophic errors or total loss of control. |
| `stagger()` 😵 | 320 | Substantial/Flexible/Saw/Extended | Woozy and disorienting, ideal for confusion, error overload, or hit-stun effects. |
| `flinch()` | 280 | Bold/Flexible/Bumps/Extended | A shock to the senses, ideal for unexpected alerts or startling reveals. |
| `throb()` | 230 | Substantial/Flexible/Impulses/Short | An accelerated heartbeat that signals something is wrong, ideal for pre-danger tension or warning states. |
| `blip()` | 200 | Gentle/Flexible/Peak/Short | A composed, subtle heads-up, ideal for non-critical warnings that should not interrupt the user. |
| `rustle()` | 290 | Substantial/Flexible/Bumps/Extended | A gentle heads-up that does not demand immediate action, ideal for mild warnings. |
| `feather()` | 180 | Substantial/Flexible/Ramp/Short | A gentle, non-disruptive nudge, ideal for low-priority reminders. |
| `peal()` | 438 | Bold/Flexible/Bumps/Extended | Firm and measured, conveys that something needs attention soon without triggering panic. |
| `pound()` | 265 | Bold/Rigid/Bumps/Extended | Impossible to ignore, ideal for critical alerts or notifications that cannot wait. |
| `knell()` | 550 | Bold/Flexible/Bumps/Extended | A commanding last-chance signal, ideal for final reminders or deadline-critical alerts. |
| `lament()` | 2450 | Bold/Flexible/Pattern/Long | The sinking finality of defeat, captures the deflating feeling of a game-over moment. |
| `dirge()` | 2600 | Substantial/Soft/Pattern/Long | Heavy and fading like a dying heartache, best for conveying grief, loss, or deep sorrow. |

### Notifications and alerts

Differentiate by relationship, not just intensity: a message from a person (`lilt`) should feel different from a system status update (`lighthouse`).

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `nudge()` | 180 | Substantial/Flexible/Bumps/Short | A polite, unobtrusive double tap that announces a notification without being intrusive. |
| `plink()` | 215 | Substantial/Flexible/Bumps/Short | A neutral heads-up suited as a baseline for informational notifications. |
| `chime()` | 380 | Substantial/Flexible/Bumps/Extended | A warm, friendly double-tap, ideal for incoming messages or chat notifications. |
| `lilt()` | 360 | Substantial/Flexible/Bumps/Extended | Warm and personal, ideal for direct messages or social notifications from people you know. |
| `poke()` | 280 | Substantial/Flexible/Bumps/Extended | Someone specifically called your name, ideal for mentions, tags, or direct-attention notifications. |
| `rap()` | 120 | Substantial/Flexible/Bumps/Short | A clean double-knock that announces an alert quietly, ideal for non-urgent in-app notifications. |
| `knock()` | 760 | Substantial/Soft/Bumps/Long | A polite knock announcing arrival, ideal for gentle attention requests or non-urgent presence alerts. |
| `summon()` | 500 | Bold/Flexible/Bumps/Extended | A commanding signal that refuses to be ignored, ideal for incoming calls or urgent attention-demand moments. |
| `hammer()` | 1050 | Bold/Soft/Saw/Long | The insistent urgency of a fist on a door, ideal for forceful alerts or escalating persistent notifications. |
| `dogBark()` | 500 | Bold/Soft/Bumps/Extended | Two forceful low bursts like a sharp bark, ideal for alert sounds or short punchy notification moments. |
| `swell()` | 425 | Substantial/Flexible/Bumps/Extended | A patient nudge that quietly escalates, ideal for reminders that build attention without anxiety. |
| `drone()` | 1780 | Gentle/Flexible/Pattern/Long | Flat and going nowhere, communicates idle waiting, disengagement, or nothing happening. |
| `lighthouse()` | 1050 | Substantial/Flexible/Pattern/Long | Steady and bias-free, suitable for neutral status updates or steady-state notifications. |
| `rain()` | 950 | Gentle/Flexible/Pattern/Long | Soft and unpredictable, ideal for ambient atmospheric effects or organic ambient notifications. |

### Celebration and reward

The one place where Long duration earns its keep. These interrupt on purpose — reserve them for moments the user will actually savour, and never fire two in a row.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `fanfare()` | 580 | Bold/Rigid/Bumps/Extended | A short burst of triumph, ideal for achievement unlocked, rank-ups, or moments that deserve a cheer. |
| `flourish()` | 917 | Bold/Rigid/Peak/Long | Triumphant and expansive, ideal for achievement unlocked or major task completions. |
| `triumph()` | 1100 | Bold/Flexible/Saw/Long | Pure triumph, conveys the overwhelming joy of a major win or achievement. |
| `trumpet()` | 460 | Bold/Flexible/Saw/Extended | A joyful flourish that peaks in triumph, ideal for celebrations or milestone completions. |
| `applause()` | 1564 | Substantial/Flexible/Solid/Long | A growing wave of appreciation, ideal for celebratory moments or social approval. |
| `fizz()` | 500 | Substantial/Rigid/Saw/Extended | Bubbling with joy, ideal for success celebrations or upbeat positive feedback. |
| `surge()` 😄 | 330 | Bold/Rigid/Saw/Extended | An irrepressible swell of delight, ideal for reaction moments or expressions of pure joy. |
| `march()` | 900 | Substantial/Soft/Bumps/Long | Like an encouraging pat on the back, ideal for motivational confirmations or achievement feedback. |
| `ramp()` | 650 | Bold/Rigid/Bumps/Long | The joy of growing stronger, ideal for level-up moments or rank promotion celebrations. |
| `ascent()` | 2400 | Bold/Flexible/Pattern/Long | The rush of leveling up, evoking the classic RPG reward of growth and progression. |
| `coinDrop()` | 675 | Bold/Rigid/Saw/Extended | A playful cascade of coins, ideal for reward moments, payment confirmations, or in-app purchases. |
| `unfurl()` | 1180 | Bold/Flexible/Pattern/Long | The unmistakable thrill of discovery, evoking the iconic joy of opening a treasure chest. |
| `sonar()` | 2000 | Bold/Rigid/Pattern/Long | The eureka moment, ideal for conveying the satisfying rush of finding what you were looking for. |
| `balloonPop()` | 1700 | Substantial/Flexible/Bumps/Long | Mounting suspense that bursts into release, perfect for countdowns or suspenseful reveals. |
| `combinationLock()` | 980 | Bold/Rigid/Saw/Long | The ritual of cracking a code, ideal for combination inputs or multi-step secure unlocking. |

### Transitions, dismissal and closure

Falling or decaying envelopes. The arc does the work: something ending should feel like it's ending.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `fadeOut()` | 506 | Substantial/Flexible/Impulses/Extended | A graceful drift toward silence, ideal for dismissals or transitions that should feel calm and natural. |
| `wane()` 🙄 | 450 | Gentle/Flexible/Ramp/Extended | A lazy, dismissive fade, fitting for sarcastic or indifferent UI moments. |
| `afterglow()` | 150 | Bold/Soft/Impulses/Short | A three-beat phrase that dissolves gently, ideal for soft endings or gradually quieting feedback. |
| `aftershock()` | 500 | Substantial/Flexible/Impulses/Extended | A firm opening that settles calmly, ideal for transitions needing a strong start and a gentle finish. |
| `bellToll()` | 399 | Bold/Flexible/Impulses/Extended | Three notes that soften as they land, suited for closing interactions or softening after a strong start. |
| `zipper()` | 460 | Gentle/Flexible/Solid/Extended | The familiar drag and snap of a zipper closing, ideal for closure interactions or drawer animations. |
| `powerDown()` | 1800 | Bold/Flexible/Ramp/Long | A steady deceleration to silence, communicates shutdown, power-off, or deactivation. |
| `vortex()` | 1400 | Substantial/Flexible/Peak/Long | An irresistible pull into the unknown, ideal for drain animations or dramatic disappearing transitions. |
| `cascade()` | 1863 | Substantial/Flexible/Impulses/Long | A long sequence that unwinds from intensity to calm, ideal for complex multi-phase transitions or step-by-step completions. |
| `pendulum()` | 2400 | Substantial/Flexible/Bumps/Long | A rhythmic swing that gradually settles, ideal for winding-down moments or calm settling effects. |
| `waterfall()` | 309 | Bold/Flexible/Impulses/Extended | A rush of energy that spills and softens, ideal for clearing actions or flowing state transitions. |

### Ongoing activity, progress and ambient

Long, low-intensity, non-demanding. Fire once when the state begins rather than repeatedly — these are status, not events.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `pulse()` | 2000 | Gentle/Flexible/Bumps/Long | A gentle, steady pulse that quietly signals ongoing activity without demanding attention. |
| `wave()` | 2800 | Substantial/Soft/Bumps/Long | Gentle and uninterrupting, communicates ongoing activity without breaking the user's focus. |
| `sway()` | 1900 | Substantial/Soft/Bumps/Long | Reassuring and rhythmic, ideal for calming or encouraging feedback. |
| `breath()` | 3200 | Substantial/Soft/Bumps/Long | Slow, calming in-and-out rhythm, ideal for breathing exercises. |
| `heartbeat()` | 1000 | Substantial/Soft/Pattern/Long | The familiar lub-dub of life and tension, perfect for health apps or anxious waiting moments. |
| `spin()` | 1808 | Substantial/Flexible/Saw/Long | A crisp, mechanical rhythm communicating repeating progress, great for looping or spinner states. |
| `radar()` | 2520 | Substantial/Flexible/Pattern/Long | The focused sweep of active scanning, ideal for network requests or polling states. |
| `sweep()` | 2100 | Substantial/Rigid/Pattern/Long | The rhythmic pulse of active searching, ideal for search operations or background polling states. |
| `tickTock()` | 1200 | Bold/Flexible/Pattern/Long | The steady pulse of time, ideal for timing feedback, countdowns, or metronome-style interactions. |
| `hail()` | 430 | Gentle/Rigid/Solid/Extended | An unpredictable, relentless barrage, ideal for weather events or disorienting overload feedback. |
| `woodpecker()` | 460 | Bold/Rigid/Solid/Extended | Mechanical and relentless, ideal for repetitive automated sequences where precision is key. |
| `charge()` | 2046 | Bold/Rigid/Pattern/Long | The electric buildup of a countdown, perfect for race starts or any go moment. |

### Gestures, drag and physical manipulation

Consider `useRealtimeComposer` instead when the feedback should track a live value. These fixed patterns suit discrete moments within a gesture — the snap at the end of a drag, the click of a detent.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `coil()` | 650 | Substantial/Flexible/Peak/Long | Rising tension that releases into certainty, ideal for long-press activation or charge-complete feedback. |
| `crescendo()` | 601 | Substantial/Rigid/Impulses/Long | A rising build that peaks with energy, ideal for charge-up moments or building anticipation. |
| `buildup()` | 309 | Bold/Flexible/Impulses/Extended | An energizing crescendo of rising intensity, ideal for charging actions or building anticipation. |
| `zipper()` | 460 | Gentle/Flexible/Solid/Extended | The familiar drag and snap of a zipper closing, ideal for closure interactions or drawer animations. |
| `guitarStrum()` | 1400 | Bold/Flexible/Ramp/Long | A rich, resonant strike that lingers, ideal for musical interactions or warm confirmation moments. |
| `tidalSurge()` | 455 | Bold/Flexible/Impulses/Extended | Two waves of escalating intensity, suited for compound actions or impactful paired confirmations. |
| `tideSwell()` | 727 | Substantial/Flexible/Impulses/Long | A long wave-like arc that rises and falls, ideal for extended ambient effects or fluid UI transitions. |

### Games and physical simulation

Bold and Long are appropriate here in a way they aren't in ordinary UI — the haptic is part of the content, not feedback about it.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `impact()` | 200 | Bold/Flexible/Peak/Short | The instant punch of impact, perfect for collision events or taking a hit in games. |
| `explosion()` | 1000 | Bold/Soft/Ramp/Long | A catastrophic detonation that echoes into rumble, ideal for game destruction events or dramatic impacts. |
| `anvil()` | 500 | Bold/Soft/Ramp/Extended | The full weight of a massive collision, conveys sheer physical force and momentum. |
| `shockwave()` | 800 | Bold/Flexible/Ramp/Long | The pressure wave of a nearby explosion, ideal for detonations, force fields, or dramatic impacts. |
| `plummet()` | 1050 | Bold/Soft/Peak/Long | The terrifying pause before impact, ideal for drop effects or dramatic collision moments. |
| `thunder()` | 2000 | Bold/Soft/Peak/Long | The raw power of a thunderstorm, ideal for dramatic reveals or moments of overwhelming force. |
| `thunderRoll()` | 670 | Bold/Flexible/Impulses/Long | A dramatic arc of mounting intensity, ideal for thunderstorm effects or climactic UI transitions. |
| `tremor()` | 0 | Bold/Soft/Impulses/Impulse | Pure, heavy rumble with no sharpness, ideal for seismic events or maximum-weight impact simulations. |
| `jolt()` | 0 | Bold/Rigid/Impulses/Impulse | The most intense hit possible, suited for critical alerts or any moment that demands absolute impact. |
| `spark()` | 185 | Bold/Rigid/Peak/Short | The snap of electric ignition, ideal for discharge effects, ignition moments, or quick-fire activation. |
| `trigger()` | 280 | Bold/Flexible/Peak/Extended | The decisive moment of release, ideal for weapon discharge, trigger confirmation, or releasing a charged gesture. |
| `flare()` 🤯 | 380 | Bold/Rigid/Peak/Extended | A mind-blowing jolt, ideal for overwhelming surprise or impossible-to-believe reveals. |
| `passingCar()` | 1100 | Bold/Flexible/Peak/Long | The whoosh of something passing at speed, ideal for vehicle pass-by or motion-blur effects. |
| `engineRev()` | 1800 | Bold/Flexible/Bumps/Long | The thrill of revving to full throttle, ideal for racing games or mechanical acceleration feedback. |
| `flurry()` | 300 | Bold/Rigid/Bumps/Extended | The thrill of a combo streak, ideal for hit combos, chain multipliers, or rapid-fire scoring. |
| `barrage()` | 309 | Bold/Rigid/Impulses/Extended | An overwhelming storm of rapid impacts, suited for maxing out a meter or total sensory overload moments. |
| `pip()` | 100 | Gentle/Rigid/Impulses/Impulse | A light, sparkling burst, ideal for in-game collectibles or power-up feedback. |
| `ripple()` | 420 | Bold/Flexible/Bumps/Extended | A strong hit that radiates outward in softening waves, ideal for touch ripples or impact echo effects. |
| `burst()` 🤧 | 300 | Bold/Flexible/Peak/Extended | The tension-and-release of a sneeze, imitates the involuntary build and explosion. |

### Expressive and character

Pulsar ships a set of emotionally-shaded patterns for reactions, mascots, and playful UI. Seven carry an emoji in their definition.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `flush()` | 380 | Bold/Flexible/Peak/Extended | The involuntary heave of disgust, ideal for aversion reactions or gross-out moments in playful UI contexts. |
| `lope()` 🤠 | 450 | Substantial/Rigid/Pattern/Extended | A galloping bounce with swagger, ideal for adventurous or playful UI moments. |
| `surge()` 😄 | 330 | Bold/Rigid/Saw/Extended | An irrepressible swell of delight, ideal for reaction moments or expressions of pure joy. |
| `wane()` 🙄 | 450 | Gentle/Flexible/Ramp/Extended | A lazy, dismissive fade, fitting for sarcastic or indifferent UI moments. |
| `batter()` 🤬 | 380 | Bold/Flexible/Saw/Extended | An unrestrained explosion of rage, suited for catastrophic errors or total loss of control. |
| `stagger()` 😵 | 320 | Substantial/Flexible/Saw/Extended | Woozy and disorienting, ideal for confusion, error overload, or hit-stun effects. |
| `flare()` 🤯 | 380 | Bold/Rigid/Peak/Extended | A mind-blowing jolt, ideal for overwhelming surprise or impossible-to-believe reveals. |
| `burst()` 🤧 | 300 | Bold/Flexible/Peak/Extended | The tension-and-release of a sneeze, imitates the involuntary build and explosion. |

### Also available

Not slotted into a use case above — mostly rhythmic or textural patterns that fit wherever the character is right.

| Preset | ms | Intensity/Sharpness/Shape/Duration | Description |
|---|---|---|---|
| `cameraShutter()` | 150 | Substantial/Rigid/Impulses/Short | The satisfying click of capturing a moment, ideal for photo capture or scan confirmation. |
| `cleave()` | 250 | Bold/Rigid/Impulses/Bumps/Short | Signals an irreversible, high-stakes action for deletes, removes, or anything the user cannot undo. |
| `finale()` | 680 | Bold/Flexible/Bumps/Long | A countdown that closes with emphasis, ideal for timer completions or countdown-finished alerts. |
| `gallop()` | 750 | Bold/Flexible/Impulses/Long | A natural four-beat rhythm, suited for multi-step processes or organic rhythmic feedback. |
## System presets — native OS haptics

Use these when the goal is to match platform convention rather than express a brand. On iOS they map to
`UIFeedbackGenerator`; on Android to `HapticFeedbackConstants` / `VibrationEffect`.

Cross-platform (work on both, mapped to each platform's equivalent):

| Call | iOS mapping |
|---|---|
| `Presets.System.impactLight()` | `UIImpactFeedbackGenerator.light` |
| `Presets.System.impactMedium()` | `UIImpactFeedbackGenerator.medium` |
| `Presets.System.impactHeavy()` | `UIImpactFeedbackGenerator.heavy` |
| `Presets.System.impactSoft()` | `UIImpactFeedbackGenerator.soft` |
| `Presets.System.impactRigid()` | `UIImpactFeedbackGenerator.rigid` |
| `Presets.System.notificationSuccess()` | `UINotificationFeedbackGenerator.success` |
| `Presets.System.notificationWarning()` | `UINotificationFeedbackGenerator.warning` |
| `Presets.System.notificationError()` | `UINotificationFeedbackGenerator.error` |
| `Presets.System.selection()` | `UISelectionFeedbackGenerator.selection` |

`Presets.System.notificationSuccess()` is the correct substitute for the non-existent `Presets.Success`
that appears in Pulsar's own documentation.

Android-only — 37 functions under `Presets.System.Android.*`. Behaviour on iOS is undocumented; guard
with `Platform.OS === 'android'`.

*Composition primitives* (crisp, reliable on API 30+): `primitiveClick()`, `primitiveTick()`,
`primitiveLowTick()`, `primitiveThud()`, `primitiveSpin()`, `primitiveQuickRise()`,
`primitiveQuickFall()`, `primitiveSlowRise()`.

*Predefined effects*: `effectClick()`, `effectDoubleClick()`, `effectHeavyClick()`, `effectTick()`.

*Interaction constants* — the ones worth knowing, because matching them makes an app feel native:
`keyboardTap()`, `keyboardPress()`, `keyboardRelease()`, `virtualKey()`, `virtualKeyRelease()`,
`longPress()`, `clockTick()`, `calendarDate()`, `confirm()`, `release()` (maps to `REJECT`),
`contextClick()`, `textHandleMove()`, `toggleOn()`, `toggleOff()`, `gestureStart()`, `gestureEnd()`,
`dragStart()`, `dragCrossing()`, `edgeSqueeze()`, `edgeRelease()`, `scrollTick()`, `scrollItemFocus()`,
`scrollLimit()`, `segmentTick()`, `segmentFrequentTick()`.

`scrollTick()` and `scrollItemFocus()` are the right primitives for list snapping on Android — they're
tuned by the OS to be cheap enough to fire repeatedly.

## Known documentation discrepancies

Checked against `react-native-pulsar@1.7.0` and the docs site in August 2026.

- **`Presets.Success` does not exist.** It appears in the official `useAdaptiveHaptics` example. Calling
  it resolves to `undefined` and silently plays nothing. Use `Presets.System.notificationSuccess()`.
- **There is no `breathing()`.** Older docs listed 152 presets including it; the shipped one is
  `breath()` and the presets playground now lists 151.
- Nine of the 46 Android system presets in the docs' asset data have no corresponding React Native
  function (they duplicate the cross-platform `Presets.System.*` impact/notification/selection set).
  `assets/presets.json` marks each record with `rnAvailable`, and `find_preset.py` hides the unavailable
  ones.
