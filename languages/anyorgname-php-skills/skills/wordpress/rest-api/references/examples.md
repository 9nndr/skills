---
parent-skill: rest-api
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A secured REST route with permission_callback and validated args

_A plugin exposes a route that updates a book's rating and must authorize the caller and validate input._

## GOOD

```php version=8.1
add_action('rest_api_init', function (): void {
    register_rest_route('acme/v1', '/books/(?P<id>\d+)/rating', [
        'methods'             => WP_REST_Server::EDITABLE,
        'callback'            => 'acme_update_rating',
        'permission_callback' => function (WP_REST_Request $req) {
            return current_user_can('edit_post', (int) $req['id']);
        },
        'args' => [
            'id'     => ['required' => true, 'type' => 'integer'],
            'rating' => [
                'required'          => true,
                'type'              => 'integer',
                'sanitize_callback' => 'absint',
                'validate_callback' => fn($v) => $v >= 1 && $v <= 5,
            ],
        ],
    ]);
});

function acme_update_rating(WP_REST_Request $request)
{
    $id     = (int) $request->get_param('id');
    $rating = (int) $request->get_param('rating');
    update_post_meta($id, 'rating', $rating);
    return new WP_REST_Response(['id' => $id, 'rating' => $rating], 200);
}
```

## Edge Cases

### Public read-only route

_When: The data is public and the route only reads_

```php version=8.1
register_rest_route('acme/v1', '/books', [
    'methods'             => WP_REST_Server::READABLE,
    'callback'            => 'acme_list_books',
    'permission_callback' => '__return_true', // deliberate public read
]);
```

## BAD

```php version=8.1
register_rest_route('acme/v1', '/books/rating', [
    'methods'             => 'POST',
    'callback'            => function () {
        $rating = $_POST['rating'];                 // raw superglobal, unsanitized
        update_post_meta((int) $_POST['id'], 'rating', $rating);
        echo 'ok';                                  // echo corrupts the JSON body
    },
    'permission_callback' => '__return_true',       // anonymous write — anyone can call it
]);
```

## WHY

The good route sets a real permission_callback that checks edit_post on the
target, declares every argument with type, sanitize, and validate, reads input
via the request object, and returns a WP_REST_Response. The wrong route is an
unauthenticated write that reads raw superglobals and echoes output, breaking
both security and the response format.
