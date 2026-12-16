---
parent-skill: vite
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/vite/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Load Vite bundles through the @vite directive

_A Laravel Blade layout must load the app CSS and JS bundle in both development (HMR) and production (hashed manifest)._

## GOOD

```blade version=8.x
{{-- vite.config.js declares:
     laravel({ input: ['resources/css/app.css', 'resources/js/app.js'], refresh: true }) --}}
<head>
    @vite(['resources/css/app.css', 'resources/js/app.js'])
</head>
```

## Edge Cases

### Per-page entry point

_When: A single page needs its own bundle in addition to the shared app entry_

```blade version=8.x
@vite(['resources/js/app.js', 'resources/js/dashboard.js'])
```

### Static asset URL outside an entry point

_When: A raw image or font under resources/ must be referenced with the current hash_

```php version=8.x
<img src="{{ Vite::asset('resources/images/logo.png') }}" alt="Logo">
```

## BAD

```blade version=8.x
{{-- Hardcoded, unhashed tag: breaks HMR in dev and cache-busting in production --}}
<head>
    <link rel="stylesheet" href="/build/assets/app.css">
    <script src="/build/assets/app.js"></script>
</head>
```

## WHY

The @vite directive resolves dev-server URLs during `npm run dev` and manifest-hashed
URLs after `npm run build`, so one template works in both modes. A hardcoded tag cannot
switch to the dev server and points at a filename whose hash changes every build, so it
404s after the next production build.
