---
parent-skill: orm
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A parameter-safe, eager-loaded query vs an injectable N+1 one

_List published articles filtered by a user-supplied status, with authors._

## GOOD

```php version=8.1
$articles = $this->fetchTable('Articles')
    ->find()
    ->where(['status' => $status])   // value bound as a parameter
    ->contain(['Authors'])           // eager-load, no N+1
    ->all();

foreach ($articles as $article) {
    echo $article->title, ' by ', $article->author->name;
}
```

## BAD

```php version=8.1
// Interpolates input into SQL (injection) AND lazy-loads authors (N+1).
$articles = $this->fetchTable('Articles')
    ->find()
    ->where("status = '{$status}'")  // SQL injection
    ->all();

foreach ($articles as $article) {
    echo $article->author->name;     // one query per row
}
```

## WHY

The good query passes an array condition so the status is bound as a parameter, and
`contain(['Authors'])` loads authors in a batched query. The wrong query interpolates
the raw input into a SQL string (an injection hole) and lazily loads `author` inside
the loop, firing one extra query per article.
