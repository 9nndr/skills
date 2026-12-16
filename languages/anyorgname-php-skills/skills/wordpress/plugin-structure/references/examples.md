---
parent-skill: plugin-structure
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A correct plugin main file with header, guard, and lifecycle hooks

_Scaffolding a distributable plugin — the main file needs a header, a direct-access
guard, namespaced/autoloaded code, deferred boot, and lifecycle hooks._

## GOOD

```php version=8.1
<?php
/**
 * Plugin Name: Acme Reviews
 * Version:     1.0.0
 * Requires PHP: 7.4
 * Text Domain: acme-reviews
 */

namespace Acme\Reviews;

defined('ABSPATH') || exit;                 // block direct access

require __DIR__ . '/vendor/autoload.php';   // PSR-4 autoloading

register_activation_hook(__FILE__, [Installer::class, 'activate']);   // create schema, flush rewrites
register_deactivation_hook(__FILE__, [Installer::class, 'deactivate']); // reversible teardown only

add_action('plugins_loaded', static function (): void {
    (new Plugin())->boot();                 // real work runs after WP is loaded
});
```

## Edge Cases

### Remove all data on uninstall

_When: The plugin stores options or a custom table that must be removed on deletion_

```php version=8.1
<?php
// uninstall.php — runs standalone, plugin code is NOT loaded
defined('WP_UNINSTALL_PLUGIN') || exit;

delete_option('acme_reviews_settings');
// drop custom tables / clear scheduled events here too
```

## BAD

```php version=8.1
<?php
/* Plugin Name: Acme Reviews */

// no ABSPATH guard — file is runnable directly over HTTP
function init() {}                           // unprefixed global — redeclaration clash

$rows = $GLOBALS['wpdb']->get_results('...'); // work at file scope, before WP is ready
register_activation_hook(__FILE__, 'drop_everything'); // deletes user data on deactivate elsewhere
```

## WHY

The good main file guards direct access, namespaces and autoloads its code, defers
boot to `plugins_loaded`, and separates reversible deactivation from permanent
uninstall. The wrong version is directly runnable, declares a colliding global
`init()`, queries at file scope before WordPress is loaded, and blurs the
deactivate/uninstall boundary.
