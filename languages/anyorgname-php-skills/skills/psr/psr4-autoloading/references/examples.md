---
parent-skill: psr4-autoloading
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Resolve a class to its file under PSR-4

_A package maps a vendor prefix to a base directory and lays out classes accordingly._

## GOOD

```php version=8.1
// Prefix "Acme\Blog\" is mapped to base dir "src/".
// File: src/Model/Post.php
namespace Acme\Blog\Model;

final class Post {}
// Acme\Blog\Model\Post -> src/Model/Post.php  (prefix stripped, separators -> slashes)
```

## Edge Cases

### Sub-namespace deeper than the prefix

_When: A class lives several segments below the mapped prefix_

```php version=8.1
// File: src/Http/Controller/PostController.php
namespace Acme\Blog\Http\Controller;

final class PostController {}
```

## BAD

```php version=8.1
// Prefix "Acme\Blog\" mapped to "src/", but the file is misplaced/miscased.
// File: src/model/post.php   (lowercase dir and file)
namespace Acme\Blog\Model;

final class Post {}
// Loader looks for src/Model/Post.php and fails on a case-sensitive filesystem.
```

## WHY

PSR-4 strips the mapped prefix `Acme\Blog\` and turns the remaining separators into
directory separators, so `Acme\Blog\Model\Post` must live at `src/Model/Post.php`
with matching case. The wrong layout uses lowercase `model/post.php`, which resolves
on macOS but throws class-not-found on Linux.
