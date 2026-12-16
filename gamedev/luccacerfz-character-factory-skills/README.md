# Character Factory — Claude Code skills

Seven Claude Code skills that run a game-character pipeline end to end: an artist describes a character, and
Claude takes it from a one-page brief to a rigged, animated, measured prefab inside Unity. The look is a chunky
collectible miniature: about three heads tall, oversized hands and props, hand-painted, readable at 64 px on a
phone. All the work happens live in Blender, through MCP, so
every stage can be watched and filmed.

Seven characters went through the pipeline with these skills:

- a dwarf with a two-handed hammer;
- an ice ogre;
- a sword-and-shield paladin;
- a necromancer who summons skeletons;
- an unarmed mining automaton;
- a wolf, the first quadruped;
- a short mage whose light-and-lightning area spell pins a pack of skeletons from below
  ([how she was prompted](examples/centelha/PROMPT.md)).

The skills grew out of what broke along the way. Each rule comes with the number that proved it.

*Português: veja [abaixo](#português).*

## Install

```bash
claude plugin marketplace add luccacerfz/character-factory-skills
claude plugin install character-factory@character-factory-skills
```

Or copy `plugins/character-factory/skills/*` into your project's `.claude/skills/`.

## The skills

| Skill | Stage | Exit gate (a number, not an impression) |
|---|---|---|
| `character-factory` | Orchestrator: stage order, operating rules, which skill comes next | each stage passes only with its gate measured |
| `character-design` | One-page brief, design rules that fit animation, T-pose concept and multi-view 3D model in Tripo, props as separate objects | real T-pose, empty hands, a left/right marker; model gates `overhead`, `corridor`, `wrap` and `cuff` |
| `character-rig` | Import into live Blender, game mesh, landmarks measured on the mesh, Rigify, weights by region, props on their own bones, pose test | no stretched edges in the pose test; close-ups of shoulders, wrists and hips |
| `character-clips` | Base pose, attack, idle, walk, hit and death, plus specials: spells, projectiles, summons, spawn from the ground, quadruped gaits. Includes the 12 principles of animation checked at game size (64 px). | no mesh-to-mesh penetration (6 mm probe); nothing under the floor; loops close within 2 mm; all clips start on the same pose |
| `character-review` | Evidence pack: 6 fixed cameras, full-rate windows, 64 px silhouettes, weapon arcs, travel and contact tables. Three independent, read-only critic agents grade it: principles, body mechanics, tech art. | weighted score ≥ 9.5 with no blocker, or the artist's approval |
| `character-engine` | FBX export with a contract manifest, automatic Unity import (materials, events, Animator, LODs, additive FX), transitions that stop on the right foot | FBX round trip ≤ 0.05 cm; import `ok=True`; foot-slide table per transition |
| `character-show` | Several characters together: summoner and summons, a training dummy that topples, rounds with health, duels and battles. Game rules are simulated in Blender and mirrored in Unity. | planted foot ≤ 0.1 cm per frame in curves; the script of events matches in both engines |

## Latest techniques in the skills

- **A quadruped (UIVO, a wolf):** its own rig and pose test, four-paw gaits (run and sprint), a dash bite, and four
  planted paws in Unity.
- **Living eyes on a single textured mesh (CENTELHA):** Tripo gives no eyeball, so each eye gets one leaf bone with its
  pivot 4.7 cm behind the painted surface. A blink is a vertical scale of that bone, and the eyes lead the head by 2–3
  frames.
- **An area spell that pins a pack from below:** generic `fx.py` extensions:
  - lightning between fixed points on the floor and the targets' knees;
  - `arc_min`, so short arcs keep their width on screen;
  - crystals that grow around each target.
- **An area spell that falls from the sky (CENTELHA):** three beats tied to existing poses (the call, a spear on the
  strike frame, a rain of impacts) and a strike that is the fastest move in the clip (4.8 m/s at contact). Two casts in
  Unity, a cage only on the units that were caught, and watchdogs for every interruption: the caster killed, the
  caster hit, the target killed by someone else.
- **Cartoon crystals instead of scans:** procedural flat-faceted crystals (268 triangles per cage vs 1,600 from Tripo)
  and cartoon glass in Unity. The glass shader multiplies the background, then adds colour + fresnel, so nothing needs
  sorting.
- **A lying body that floats after the springs:** secondary motion lifted a thigh 41–51 mm off the floor. The fix
  re-settles the trunk after the springs (`floor_resettle`).
- **One idea, magnified (GRANIZO v3):** one design idea, "he IS the glacier", pushed through the model, every clip and
  the VFX.
- **Game feel on a test bench:** hit-stop, camera shake, a 1:1 game-size view and a lab with buttons, including a "Death
  Ray".
- **A split-screen 60 fps reel:** every character runs on one schedule, with one layer and one render texture per
  panel (`CFSplitReel`).
- **What texture resolution buys (never 8K):** a 4K Tripo albedo in this style holds ≤ 2K of information (shrink to 2K
  and back: PSNR 49 dB, 68 % of the texels are flat colour), and the Unity importer caps every map at 2K anyway. The
  "detail" of a collectible mini is chunky modelled shape + shading painted into the albedo + the shader's rim.
- **A paint pass for the albedo, rig-safe:** bake fine and broad AO, an object-space normal and curvature from the 2 M
  HD mesh onto the game mesh's UV, then paint light into the colour in linear space (wrapped key, cavity lines, edge
  highlights, cool saturated shadows). The formula and the defaults are in `character-design` §3c.
- **Tripo's Agentic Canvas, measured on a full character:** retopology + bake + Smart UV in one 35-credit node, a
  T-pose template that redraws an approved concept, and the list of what the chat Agent gets wrong (parameters it
  silently changes, `#` read as a node reference, a rig it could not plan).
- **Props, export and the Agent as a manual (Canvas, second round):** GPT Image 2.5 is hidden below the fold of the
  model list, a prop costs 90 credits end to end, a non-native export arrives as `tripo_convert_<id>.glb`, and a
  texture made from a text prompt re-invents an approved character — `character-design` §3b-2.
- **Rigging a Canvas model without touching the artist's open scene:** a second Blender on its own bridge port, hidden
  leg chains under a floor-length skirt, a hanging prop on a bone whose pivot is the hook it hangs from, and why a
  "dark" colour class pinned a chin crease to the chest — `character-rig` §4g.
- **Body in underwear, clothes as separate objects:** the house rule after a fused floor-length skirt could not move
  on its own — one image → HD → retopology chain per garment, dressed and skinned on the body's rig by one stage
  (box or ring fit, weights transferred and folded, spring chains for the loose cloth), shipped as worn props with
  their own LOD1; plus a painted-miniature shader in Unity driven by the manifest, and a healer's training round
  (heal the ally first, then attack the dummy). See `character-design` §3d, `character-rig` §4h,
  `character-clips` §2i, `character-engine` §2j.
- **A cast the engine draws, and a healer's squad round:** a projectile baked at 30 fps is loose blobs at the game
  camera — a ribbon from the hand to the target on every screen frame, a burst where it lands, a heal bubble that
  jumps to the second ally; frame counts read off a reference-video sheet, additive light that vanishes on a bright
  floor, an offset that accumulates on bones no clip moves, and a heal rule that is data (one cast, two allies, then
  the attack). See `character-engine` §2k, `character-show` §9e.
- **A footman judged against a game reference video, and a 3-unit squad:** the video is a ruler, never a generator's
  input; a matched camera (pitch from the ellipse of round bases, FOV calibrated on body px) and side-by-side strips per
  beat; a stop rule of "every beat at the reference's level AND the score"; aim keys fitted to world headings so a
  wind-up does not lie along the view ray; every exit simulated before export; stops generated from the gait's phases;
  squad slots on the reach ring, turn rates capped by the root speed they cause, and a gate window that is one stride of
  YOUR unit, not the reference's. See `character-clips` §7e, `character-review` §6, `character-show` §12,
  `character-engine` §2m.
- **Taking a character into a game that already exists:** check the card is in today's catalog, swap in place (paths,
  GUIDs, state names), find every row coupled to the card id, edit fields instead of rebuilding rows, run a unit-count
  change through the game's balance simulator and give the variants to the user, fix tests written for one unit instead
  of loosening them, and validate with and without the change on the same clone. See `character-engine` §2n.
- **The paint pass as code:** the three scripts behind `character-design` §3c (bake the sculpt's occlusion / curvature
  onto the game UV, paint the light into the albedo, A/B it under a fixed rig) ship in
  `plugins/character-factory/skills/character-design/scripts/`.

## Read this before using them

- **Written in Portuguese, translated here.** The skills were written in pt-BR while the pipeline was being built.
  This repo holds the English translation, with the same numbers, file names and code.
- **They drive a private toolchain that is not in this repo:**
  - Python tools: `factory/cf/*.py` and `factory/blender/*.py`;
  - shell scripts: `clip.sh`, `contacts.sh` and others;
  - the Unity C# namespace `CharacterFactory.*`.

  Read the skills as a playbook: stage order, gates with numbers, and lessons with the measurement behind them. Use
  them as a template for your own pipeline. Where a skill names a script, the paragraph around it says what the
  script measures and why.
- **External tools:**
  - Blender 4.5 with an MCP add-on;
  - Unity 6 with MCP for Unity;
  - Tripo, in the browser;
  - an image/video API for the per-character reference videos.

  Keys stay in a local `.env`. The skills tell Claude never to send personal data to outside services.

## Example: the prompts behind a character

[`examples/centelha/PROMPT.md`](examples/centelha/PROMPT.md) has the exact prompts that built CENTELHA: one `/loop`
request ("don't stop until the score is >= 9.5", with the round state in a JSON file), the five follow-ups sent during
the loop and what each one became in the skills, the critic scores per round (7.62 → 8.69), and the approval that
ended it. It ends with a template to reuse.

## Ideas worth stealing

- **Gates are numbers.** "The foot doesn't slide" becomes "planted foot ≤ 0.1 cm per frame", and "it reads" becomes
  "the body moves ≥ 2 px at 64 px". Most of the first character's rework came from a problem that stage 1 or 3 would
  have shown in seconds.
- **Critics see only evidence.** They never see the code. They are told to look first and then measure, and the
  image wins over the README. In the first rounds, the critics caught 7 or 8 wrong claims in the README each time.
- **Judge at game size.** The unit is about 64 px on screen, so 1 px is roughly 2 cm. A motion smaller than 2 px
  does not exist for the player.
- **No character names in the code.** Everything that differs between characters is data: landmarks, the clip
  recipe (`clip.json`) and the export manifest. The second character went from the brief to Unity in one session
  without touching the importer.

## License

MIT.

---

## Português

Sete skills do Claude Code que levam um personagem de jogo do brief de uma página até o prefab animado e medido
dentro da Unity. O estilo é o de uma miniatura atarracada de colecionador: umas três cabeças de altura, mãos e acessórios grandes,
pintura à mão, legível a 64 px no celular. Tudo acontece ao vivo no Blender, via MCP.

- **Instalação:** use os comandos da seção *Install* acima.
- **O que você precisa saber:**
  - as skills estão em inglês (foram escritas em português enquanto a esteira era construída);
  - elas comandam ferramentas que não estão neste repositório (`factory/cf`, `factory/blender` e o C# da Unity).

  Leia as skills como um manual: a ordem dos estágios, os portões com número e as lições com a medida que as provou.
- **Exemplo de prompt:** [`examples/centelha/PROMPT.md`](examples/centelha/PROMPT.md) traz os prompts exatos (em
  pt-BR, com tradução) que criaram a CENTELHA, do `/loop` inicial até a aprovação.
