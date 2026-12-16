---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

I swapped a 1-unit card for 3 copies of the footman in an existing game. A game test that passed now fails: it takes
SpawnFreeUnits(...)[0] and expects that unit to attack a flyer placed 0.8 m from the spawn point. The game already had
several red tests before. Can I loosen this test's tolerance?
