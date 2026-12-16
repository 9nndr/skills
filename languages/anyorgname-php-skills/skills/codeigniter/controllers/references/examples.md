---
parent-skill: controllers
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A thin controller action returning JSON

_A CodeIgniter 4 API action fetches a record and returns JSON with a correct status code._

## GOOD

```php version=8.1
namespace App\Controllers;

class Widgets extends BaseController
{
    public function show($id = null)
    {
        $widget = model(WidgetModel::class)->find($id);
        if ($widget === null) {
            return $this->response->setStatusCode(404)->setJSON(['error' => 'not found']);
        }
        return $this->response->setJSON($widget);
    }
}
```

## Edge Cases

### HTML view instead of JSON

_When: The action renders a page rather than an API payload_

```php version=8.1
return view('widgets/show', ['widget' => $widget]);
```

## BAD

```php version=8.1
public function show($id = null)
{
    // Echoes output and hard-codes a 200 even when the row is missing
    $row = $this->db->query("SELECT * FROM widgets WHERE id = $id")->getRow();
    echo json_encode($row);
}
```

## WHY

The good version stays thin (model does the query), returns the response object so
CodeIgniter can set a 404, and never echoes. The wrong version interpolates input
into raw SQL, echoes bytes early, and always returns 200.
