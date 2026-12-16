---
parent-skill: localization
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix Localization

## Recipe: Add Localized String

1. At the top of the PHP file add
`use Bitrix\Main\Localization\Loc; Loc::loadMessages(__FILE__);`, then output the
text with `Loc::getMessage('VENDOR_MODULE_HELLO')`.
   - Verify: The code compiles and getMessage returns a value once the lang file exists.
2. Create `lang/ru/<file>.php` and `lang/en/<file>.php` next to the source file,
each returning `$MESS['VENDOR_MODULE_HELLO'] = '...';` for that language.
   - Verify: Each language directory has a message file with the same code.
3. For dynamic text, write `$MESS['VENDOR_MODULE_FOUND'] = 'Found #COUNT# items';`
and call `Loc::getMessage('VENDOR_MODULE_FOUND', ['#COUNT#' => $count]);`.
   - Verify: The placeholder is replaced by the value in the rendered output.
