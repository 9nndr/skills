---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

I changed the footman's run carry: the sword flat at shoulder height, pointing to the side. In Blender the run looks
great, but in Unity every exit from the run (to idle, attack, hit, death) spins the sword almost a full turn: idle ->
run sweeps 315° in 6 frames. The engine holds the weapon on the fist (gripLock). Do I lengthen the blends?
