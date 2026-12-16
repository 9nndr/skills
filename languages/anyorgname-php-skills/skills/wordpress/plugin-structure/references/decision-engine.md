---
parent-skill: plugin-structure
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: WordPress Plugin Structure

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Is the code presentation tied to the theme, an always-on platform guardrail,
a distributed feature, or a one-off single-site tweak?

├── Must never be deactivated, no activation UI: → Ship an mu-plugin in `wp-content/mu-plugins` — it auto-loads, cannot be disabled
from the admin, but has no activation/deactivation hooks and no update UI.

├── User-facing feature, shipped or reusable: → Build a normal plugin with a full main-file header, activation/deactivation and
`uninstall.php` hooks, namespaced/autoloaded code, and an ABSPATH guard.

├── One hook, one site, never shipped: → Use a code snippet or a single-file mu-plugin — a full plugin skeleton (readme,
i18n, uninstall, autoloading) is overhead for one hook that never ships.

└── Templates, styles, layout for one theme: → Put it in the theme or a child theme, not a plugin — presentation should change
with the theme, and plugin features must survive a theme switch.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Normal plugin | The code is a distributable or reusable feature, needs activation/deactivation and<br>uninstall lifecycle, and should be togglable from the admin. | It must never be deactivatable (use mu-plugin), or it is presentation that should<br>follow the theme (use a child theme). |
| 2 | Must-use (mu) plugin | You run the platform and need always-on infrastructure (security policy, tenant<br>guards) that admins must not be able to disable. | You need activation hooks, an update mechanism, or an admin toggle — mu-plugins<br>have none of these and auto-load unconditionally. |
| 3 | Child theme | The change is presentation — templates, styles, or layout — that should change<br>together with the active theme. | The behavior must survive a theme switch or is business logic rather than<br>presentation; that belongs in a plugin. |
| 4 | Code snippet | It is a throwaway single-site tweak — one hook, never distributed — and a full<br>plugin skeleton would be pure overhead. | The tweak grows into a feature, needs versioning, or must be reused across sites;<br>promote it to a real plugin then. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Activating the plugin triggers a fatal "Cannot redeclare function" or "Cannot<br>declare class" error clashing with another plugin. | Namespace the code or prefix every function, class, and constant with a unique<br>vendor slug so no symbol collides with another active plugin. | Activation succeeds with no redeclaration fatal and other plugins stay functional. |
| After a user deletes the plugin, its options, custom tables, or scheduled cron<br>events remain in the database as orphaned data. | Add an `uninstall.php` (or register_uninstall_hook callback) that deletes the<br>plugin's options, drops its tables, and clears its scheduled events. | Deleting the plugin removes its options rows, tables, and cron events. |
| The plugin folder is present under wp-content/plugins but WordPress never lists it<br>on the Plugins admin screen. | Ensure the main PHP file has a valid `Plugin Name:` header block and sits in the<br>plugin's top-level folder (or is a single file directly in wp-content/plugins). | The plugin now appears on the Plugins screen and can be activated. |
| A plugin that registers custom post types or rewrite rules returns 404 on its<br>URLs until permalinks are saved by hand. | Register the rewrites first, then call `flush_rewrite_rules()` once inside the<br>activation hook (never on every request), and flush again on deactivation. | The custom URLs resolve immediately after activation without visiting the Permalinks page. |
| Strings are not translated, or `wp_get_current_user()` returns nothing, because<br>the plugin runs work at file scope before WordPress finishes loading. | Move boot logic out of file scope into a callback on `plugins_loaded` or `init`,<br>and load the text domain on `init` before translating strings. | Translations resolve and the current user is populated when the plugin runs. |
