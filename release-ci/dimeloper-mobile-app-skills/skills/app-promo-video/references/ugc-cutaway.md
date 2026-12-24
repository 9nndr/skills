# UGC-style ads: the cutaway pattern

A UGC ad is a person talking about the app as if they use it, a parent
showing the app on their phone. It works because it does not look like an
ad. The production problem is narrow, and this file exists so it is not
argued again every time.

## The constraint

**A generative model cannot render legible app UI inside a held phone.** Ask
for a person holding a phone that shows your app and you get a plausible
impression of an app: invented labels, warped text, controls that do not
exist. At reading size it is obviously wrong, in exactly the way that makes a
product look fake. Iterating on the prompt does not fix it. Anything that has
to be legible must be filmed, composited or cut to.

## The pattern

Cut to the product instead of compositing it into the shot.

```
[1] hook      person, phone in hand, screen NOT readable
              (angled away, low in frame, or under a thumb)
     |  hard cut, one frame
     v
[2] payload   full-bleed real capture at the device's native size
     |  hard cut
     v
[3] payoff    back to the person for the closing line
```

The phone in hand does the authenticity work; the cutaway does the product
work. Neither has to do the other's job, so nothing needs tracking.

Rules that carry over unchanged:

- The payload is a **real full-device capture** at its native size.
- **Hard cuts, not dissolves.** Crossfading a person into a UI is ghosted UI
  with extra steps.
- UGC is watched muted, so **burn in captions**, inside the safe zone. They
  are the element most likely to collide with the platform's own caption
  block.

## Sourcing the person

Filmed, licensed stock or generated. A generated actor is acceptable here
because no UI is legible in their shot. Two cautions that are not production
details:

- Disclose synthetic people where the platform or the law requires it.
- Never present a generated person as a real, named customer, and never stage
  a testimonial about an outcome the product has not produced.

## Where UGC cannot go

Not an App Store preview, which has to read as the app itself, and not the
Play preview either. UGC is a social format: vertical or square.

## Rejected for now: corner-pin compositing

Warping the real capture onto the phone screen in the actor's hand, with the
four corners tracked per frame. It needs a near-locked-off shot. Real hand
movement, which a natural UGC hook is full of, needs per-frame tracking, and
the failure is a screen that swims inside the bezel, which reads worse than a
cutaway.

Worth revisiting for a shot that genuinely needs the face and the app in frame
together, a reaction to something on screen. Build it as its own recipe, not
as a mode of this one.
