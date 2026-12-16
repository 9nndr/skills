---
parent-skill: iblock-elements
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/iblock-elements/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Bitrix Iblock Elements

## Recipe: Create Element D7

1. Include iblock, then resolve the element entity for the iblock — a generated
`Element<CODE>Table` or `\Bitrix\Iblock\Elements\ElementTable` compiled for the
iblock id.
   - Verify: The entity class corresponds to the target iblock and is loaded after includeModule.
2. Create the object, set fields (`$el->setName($name); $el->setIblockId($id);
$el->setActive('Y');`) and set property values through the object's
`PropertyValues` collection with validated data.
   - Verify: Required fields and properties are set from validated values before saving.
3. Call `$result = $el->save();` and branch on `$result->isSuccess()`, reading
`$result->getErrorMessages()` on failure instead of assuming success.
   - Verify: Save success is checked and errors are surfaced, not swallowed.

## Recipe: Read List D7

1. Include the module with
`if (!\Bitrix\Main\Loader::includeModule('iblock')) { return; }` before
referencing any element class.
   - Verify: Element classes are only reached when the iblock module is present.
2. Read the request value through the kernel Request and cast it, e.g.
`$sectionId = (int) $request->getQuery('section');`, rejecting non-positive ids.
   - Verify: The value is an int bound to a fixed filter key, never a user-chosen key.
3. Call `ElementTable::getList(['select' => ['ID', 'NAME'], 'filter' =>
['=ACTIVE' => 'Y', '=IBLOCK_SECTION_ID' => $sectionId], 'limit' => 20]);` and
iterate the typed result.
   - Verify: Only rendered fields are selected, ACTIVE is enforced, and paging is bounded.
