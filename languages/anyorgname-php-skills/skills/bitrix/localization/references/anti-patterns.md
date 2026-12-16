---
parent-skill: localization
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Bitrix Localization

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Concatenating translated fragments | Word order and grammar differ per language, so gluing fragments produces broken translations. | Use one message with placeholders (`Found #COUNT# items`) and pass values via the<br>parameters array so translators control the whole sentence. |
| Reusing generic, unprefixed message codes | Generic codes collide when message sets merge, so an unrelated phrase can silently override yours. | Prefix codes with the module/component namespace and keep them unique<br>(`VENDOR_CATALOG_TITLE`), so no two files clash. |
| Hard-coding display text in templates | Inline literals cannot be translated per language and bypass the message-code catalog. | Replace the literal with a `Loc::getMessage('CODE')` call and add the phrase to<br>each language's lang file. |
