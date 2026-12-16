---
parent-skill: psr12-coding-style
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Format a class file to PSR-12

_Writing the header and a small class in conformant PSR-12 style._

## GOOD

```php version=8.1
<?php

declare(strict_types=1);

namespace Acme\Blog;

use Acme\Blog\Model\Post;
use Psr\Log\LoggerInterface;

final class PostPublisher
{
    public function __construct(private LoggerInterface $logger)
    {
    }

    public function publish(Post $post): void
    {
        if ($post->isDraft()) {
            $this->logger->info('publishing');
        }
    }
}
```

## Edge Cases

### Grouped conditional wrapping

_When: A control expression spans multiple lines_

```php version=8.1
if (
    $post->isDraft()
    && $post->hasContent()
) {
    $post->publish();
}
```

## BAD

```php version=8.1
<?php
namespace Acme\Blog;
use Acme\Blog\Model\Post; use Psr\Log\LoggerInterface;
class PostPublisher {
    function publish(Post $post) {
        if($post->isDraft()){
            $this->logger->info('publishing');
        }
    }
}
```

## WHY

The good file declares strict types, keeps one import per `use` line, opens the class
brace on its own line but the control-structure brace on the keyword line, and declares
visibility. The wrong file omits `declare(strict_types=1)`, packs two imports on one
line, drops visibility, and mis-braces the class, all of which the PSR-12 checker flags.
