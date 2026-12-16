---
parent-skill: hooks-filters
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A correct filter that transforms and returns a value

_Modify a value WordPress passes through a filter — always return the value, keep
its type, escape dynamic data, and set accepted_args when extra context is needed._

## GOOD

```php version=8.1
add_filter('the_content', 'acme_append_note');
function acme_append_note(string $content): string {
    if (!is_singular() || !in_the_loop()) {
        return $content;                       // return the value unchanged
    }
    $note = apply_filters('acme_note_text', __('Thanks for reading!', 'acme'));
    return $content . '<p>' . esc_html($note) . '</p>'; // escape, then return
}

// needs the $post_id too → accepted_args = 2
add_filter('excerpt_length', 'acme_len', 10, 2);
function acme_len(int $length, ?int $post_id = null): int { return 30; }
```

## Edge Cases

### Define your own overridable value

_When: You want other code to be able to change a value in your plugin_

```php version=8.1
// second arg is the default returned when no callback is attached
$limit = apply_filters('acme_max_items', 20, $context);
```

## BAD

```php version=8.1
add_filter('the_content', 'acme_bad');
function acme_bad($content) {
    echo '<p>Note</p>';        // echoes early instead of returning → wrong place
    $content .= $_GET['msg'];  // unescaped request data → stored/reflected XSS
    // no return → the whole post content becomes null
}
```

## WHY

The good filter returns the value on every path, keeps its string type, escapes
dynamic output, and raises accepted_args when it needs the extra argument. The
wrong version echoes instead of returning, injects unescaped request input (an XSS
hole), and returns nothing, which blanks the post content.
