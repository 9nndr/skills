# AssetMapper (recommended)

Runs entirely in PHP. No build step, no Node.js. Uses the browser `importmap`
feature (shimmed for old browsers). Assets are always versioned.

## Install (only if importmap.php does not exist)

```terminal
composer require symfony/asset-mapper symfony/asset symfony/twig-pack
```

With Symfony Flex this creates:
- `assets/app.js` — main JavaScript entry
- `assets/styles/app.css` — main CSS
- `config/packages/asset_mapper.yaml` — defines asset "paths"
- `importmap.php` — importmap config

and updates `templates/base.html.twig` to call `{{ importmap('app') }}` inside
the `javascripts` block.

## Reference assets (images, fonts, files)

Files in `assets/` are exposed and versioned. Reference by their **logical path**
(relative to `assets/`):

```html+twig
<img src="{{ asset('images/duck.png') }}">
```

Output URL is versioned, e.g. `/assets/images/duck-3c16d92m.png`. Change the file
and the hash changes automatically.

Debug what is mapped:

```terminal
php bin/console debug:asset-map
php bin/console debug:asset-map --ext=css
```

## Write your own JavaScript

Native `import` just works. Always include the `.js` extension on relative imports:

```javascript
// assets/app.js
import Duck from './duck.js';
```

## Add a third-party JS package

```terminal
php bin/console importmap:require bootstrap
```

This adds the package (and its dependencies, and any advertised CSS) to
`importmap.php`. Then import it normally:

```javascript
import { Alert } from 'bootstrap';
```

`importmap.php` entry looks like:

```php
return [
    'app' => ['path' => './assets/app.js', 'entrypoint' => true],
    'bootstrap' => ['version' => '5.3.0'],
];
```

Other commands:

```terminal
php bin/console importmap:require highlight.js/lib/core highlight.js/lib/languages/javascript  # specific files / multiple
php bin/console importmap:remove lodash
php bin/console importmap:install      # download vendor files (e.g. on a fresh checkout)
php bin/console importmap:outdated
php bin/console importmap:update
```

After `importmap:remove`, run `importmap:install` to sync `assets/vendor/`, and
delete leftover `import` statements yourself.

`assets/vendor/` is git-ignored; run `importmap:install` to repopulate it.

## Handling CSS

Import CSS from a JavaScript file. The default `assets/app.js` already does:

```javascript
import '../styles/app.css';
```

AssetMapper scans imports and renders a `<link>` tag for each CSS file.

Third-party CSS:

```terminal
php bin/console importmap:require bootstrap/dist/css/bootstrap.min.css
```

```javascript
import 'bootstrap/dist/css/bootstrap.min.css';
```

Inside CSS, reference files with relative `url('../images/duck.png')`; paths are
rewritten to versioned URLs automatically.

## Tailwind / Sass

Do NOT hand-roll a Node pipeline. Use the dedicated bundles:
- Tailwind: `symfonycasts/tailwind-bundle`
- Sass: `symfonycasts/sass-bundle`

These integrate with AssetMapper and minify on `asset-map:compile`. For Symfony's
Tailwind form theme, apply `{% form_theme form 'tailwind_2_layout.html.twig' %}`
in templates (requires Tailwind + the tailwindcss-forms plugin installed).

## Production: compile assets

In `dev`, assets are served dynamically by Symfony. Before deploy, run:

```terminal
php bin/console asset-map:compile
```

This copies mapped files into `public/assets/` for direct web-server serving.

Warning: if you run `asset-map:compile` on your dev machine, asset changes stop
appearing on reload. Fix by deleting the contents of `public/assets/`.

## Done / stop

Stop when the asset/package is referenced and loads in the browser (dev) or when
`asset-map:compile` exits 0 (prod). Do not add Encore. Do not add extra packages.
