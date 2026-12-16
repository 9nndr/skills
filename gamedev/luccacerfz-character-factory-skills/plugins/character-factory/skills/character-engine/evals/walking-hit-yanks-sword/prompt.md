---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---

When the footman is hit while walking, Unity plays the full hit: he stops and is carried 18.8 cm toward the attacker,
with 7 frames of latency. I want him to keep walking and only the torso to react. I made an upper layer from the Spine,
but on its 1st frame the sword jumps from 43° to 93° on screen and stays frozen through the hit-stop. How do I get it
right?
