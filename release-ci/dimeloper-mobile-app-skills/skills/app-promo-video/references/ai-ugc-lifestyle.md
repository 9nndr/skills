# AI UGC, lifestyle cut: b-roll, voiceover, real app inserts

The recipe behind the first approved AI UGC ad for BabyTrack+ ("one family
day", December 2026). Use it for any app whose user has a recognisable day:
parents, cooks, runners, freelancers, students. Read `ugc-cutaway.md` first
for why a generated phone never shows UI.

**What it is:** 30 to 35 s, 9:16, one person's or family's day in 7 to 9 short
shots, a first-person voiceover running over them, and the real app shown as
phone-shaped inserts at the two moments the script names it.

**What it is not:** a talking head. A lip-synced AI avatar was tried first and
rejected next to a real UGC reference as obviously fake. Nobody's lips move in
this cut, and that is what makes it read as real. The format was approved on
realism; whether it performs better than other ads is not known yet.

## 0. Brief, before spending a credit

- **One problem, one fix, one next action.** BabyTrack+: trying to remember
  when she last ate; log it in two taps and it is on both phones; logging is
  free.
- **Claims check.** Every line of the script is something the current build
  does, shown by a real capture. Name the free tier exactly as the paywall
  does.
- **A reference.** Watch one real UGC video the owner likes and write down
  what makes it feel real (handheld, available light, mess, nobody looking at
  the lens). The prompts copy those qualities, not its content.
- **Budget.** Generation is paid per run. Price the whole cut before the first
  run (one character sheet, a still and a clip per shot, the voice, one
  reshoot) and get each run approved with its cost.

## 1. Cast: one character sheet

Generate one sheet with each person as a neutral front portrait on a plain
background in everyday clothes. Crop the portraits into one reference image
and pass it with **every** still. That one file keeps faces the same across
shots.

## 2. Shots: still first, then motion

Write a shot table: id, time of day, place, action, the line spoken over it,
and where the phone is (always facing away, in a pocket or face down).

1. **A still per shot** from an image model with the reference. Prompt for a
   phone-camera photo: available light, slight grain, a lived-in room, no
   posing. Look at each at full size before animating: hands, faces, any text.
2. **A clip per still** from an image-to-video model, 9:16, about 5 s. Ask for
   one small action and a handheld drift. Cover-crop the masters to
   1080 x 1920; never letterbox an upscale.
3. **One test shot end to end first**, and get the owner's yes before the rest.

## 3. Voice

- A script of 7 or 8 short spoken lines, first person, contractions, one
  concrete detail ("coffee while it's hot"). End on the brand name spelled the
  way it is said ("BabyTrack Plus") and the free tier.
- Generated takes come back with long, uneven pauses. Cap them
  (`silenceremove`), get word timings (a Whisper-style aligner), then put back
  measured pauses at chosen cut points and shift the timings to match.

## 4. Edit: one schedule, many openings

- One table of body shots (source clip, in and out, zoom, centre) and one of
  opening variants, built by the same script. Shots of 1.2 to 4 s; a 1.35x
  punch-in is a second shot for free.
- App inserts: a phone-shaped window over a blurred, darkened frame of the
  shot either side. Start on the whole screen, push in once to the row being
  talked about, then hold for reading. Insert after the line that names the
  action and after the line that names the result.
- Subtitles from the paced word timings, one line at a time, in a dark pill.
  Sign-off over the last shot with a disclosure line under it, for example
  "AI-generated people and scenes. Real app screens with sample data."
- Grade every clip the same and add a little temporal grain.
- Mix the voice, a music bed ducked under it, each shot's own generated audio
  as quiet room tone, and one or two effects that match something on screen.
  Never an effect that suggests a feature the app lacks, such as a
  notification ping. Normalise to about -14 LUFS.

## 5. The opening: iterate it on purpose

The first 1.5 s does most of the work. Build three openings, render them side
by side, and let the owner pick. What was learned:

- **A question as text** ("When did she last eat?") beat a POV caption and a
  timestamp.
- **The shot under it shows the problem, not the fix.** A calm face read as
  solved; two parents awake and unsure carried the line. Expect to generate a
  new still and clip for the opening.
- Keep the losing openings rendered: they are the next hook test.

## 6. QA and delivery

- Run the gate in `qa.md`. Keep the file under the platform's upload budget.
- Dead air: if the music fades into silence while the picture is still up,
  shorten the cut rather than fight the fade.
- Before posting: the platform's AI-content label on, a preview in the app to
  check its buttons do not cover the hook or the sign-off, and the music
  licence confirmed before any paid use.
