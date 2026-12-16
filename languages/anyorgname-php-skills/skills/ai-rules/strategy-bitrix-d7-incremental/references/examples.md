---
parent-skill: strategy-bitrix-d7-incremental
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-bitrix-d7-incremental/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Migrate one entity behind a seam, not the whole portal

_A legacy Bitrix portal reads news items with CIBlockElement. The task is to move
news access to the D7 ORM without disrupting the rest of the site._

## GOOD

```php version=8.2
// Incremental: legacy access hidden behind a seam; a D7 implementation is added
// beside it, and only the news consumer is cut over. Everything else stays legacy.
interface NewsRepository { public function latest(int $limit): array; }

final class D7NewsRepository implements NewsRepository
{
    public function latest(int $limit): array
    {
        \Bitrix\Main\Loader::includeModule('iblock');
        return \Bitrix\Iblock\ElementTable::getList([
            'select' => ['ID', 'NAME'],
            'order' => ['ID' => 'DESC'],
            'limit' => $limit,
        ])->fetchAll();
    }
}
```

## BAD

```php version=8.2
// Big-bang: rip out every legacy call across the portal in one change and mix
// legacy and D7 in the same function — nothing left to fall back on if it breaks.
function get_everything() {
    $news = CIBlockElement::GetList([], ['IBLOCK_ID' => 1]); // legacy
    $users = \Bitrix\Main\UserTable::getList()->fetchAll();   // D7, same function
    // ...hundreds more call sites rewritten at once, no seam, no rollback...
}
```

## WHY

The incremental version hides legacy behind a NewsRepository seam, adds a D7
implementation, and migrates only the news consumer, so a problem is isolated and
reversible. The big-bang version rewrites everything at once and mixes legacy and
D7 in one function, so any regression is impossible to isolate and there is no path
back — exactly the failure mode this strategy prevents.
