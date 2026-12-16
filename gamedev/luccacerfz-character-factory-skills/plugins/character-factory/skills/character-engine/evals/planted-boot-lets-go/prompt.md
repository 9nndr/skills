---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

In the footman's walk -> hit and walk -> death transitions the landing boot slides 16-21 cm in Unity. The pin holds the
boot up to holdMax: it does off = Vector3.ClampMagnitude(off, holdMax) and right after lets go if off.magnitude >
holdMax. In the frames the boot is on the ground when it slides. Do I raise holdMax?
