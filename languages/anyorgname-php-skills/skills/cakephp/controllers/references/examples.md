---
parent-skill: controllers
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A thin, safe action vs a fat one reading superglobals

_An add action that creates an Article from submitted form data._

## GOOD

```php version=8.1
public function add()
{
    $article = $this->Articles->newEmptyEntity();
    if ($this->request->is('post')) {
        $article = $this->Articles->patchEntity($article, $this->request->getData());
        if ($this->Articles->save($article)) {
            $this->Flash->success('Saved.');
            return $this->redirect(['action' => 'index']);
        }
        $this->Flash->error('Please fix the errors.');
    }
    $this->set(compact('article'));
}
```

## BAD

```php version=8.1
public function add()
{
    // Reads superglobals, skips validation and accessibility, echoes + exits.
    $article = $this->Articles->newEmptyEntity();
    $article->title = $_POST['title'];
    $article->is_published = $_POST['is_published'];
    $this->Articles->saveOrFail($article);
    echo 'ok';
    exit;
}
```

## WHY

The good action reads input via the request object, marshals it through
`patchEntity()` (so validation and field accessibility apply), and returns a redirect
response. The wrong action reads superglobals, sets fields directly (bypassing
accessibility and enabling mass assignment), and echoes then exits, skipping the
response pipeline and making the action untestable.
