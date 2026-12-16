# Webpack Encore (Node-based alternative)

Use ONLY if `webpack.config.js` already exists. Encore wraps Webpack and requires
Node.js. Do NOT introduce Encore into an AssetMapper project — preserve the
existing build choice.

## Install (only if migrating a project that needs Encore)

```terminal
composer require symfony/webpack-encore-bundle
npm install
```

With Flex this enables WebpackEncoreBundle, creates `assets/`, adds
`webpack.config.js`, and git-ignores `node_modules/`.

Note: Webpack Encore 7.0 is ESM-only. `webpack.config.js` uses `import`/`export`,
`package.json` must have `"type": "module"` (or rename to `webpack.config.mjs`),
and `Encore.getWebpackConfig()` returns a Promise that must be awaited.

## webpack.config.js basics

```javascript
import Encore from '@symfony/webpack-encore';

if (!Encore.isRuntimeEnvironmentConfigured()) {
    Encore.configureRuntimeEnvironment(process.env.NODE_ENV || 'dev');
}

Encore
    .setOutputPath('public/build/')
    .setPublicPath('/build')
    .addEntry('app', './assets/app.js')        // each entry -> one JS (+ CSS if imported)
    .enableStimulusBridge('./assets/controllers.json')
    .splitEntryChunks()
    .enableSingleRuntimeChunk()
    .cleanupOutputBeforeBuild()
    .enableSourceMaps(!Encore.isProduction())
    .enableVersioning(Encore.isProduction())
    // .enableSassLoader()
    // .enableTypeScriptLoader()
    // .enableReactPreset()
;

export default await Encore.getWebpackConfig();
```

`addEntry('app', './assets/app.js')` is the key line: Encore follows all `import`
statements and outputs `public/build/app.js` and `app.css`.

Whenever you edit `webpack.config.js`, stop and restart the build.

## Write JS and CSS

Import CSS from your entry JS:

```javascript
// assets/app.js
import './styles/app.css';
```

## Render the assets in Twig

```html+twig
{% block stylesheets %}
    {{ encore_entry_link_tags('app') }}
{% endblock %}

{% block javascripts %}
    {{ encore_entry_script_tags('app') }}
{% endblock %}
```

`'app'` must match the first arg to `addEntry()`. These helpers read
`public/build/entrypoints.json` to find the correct (possibly versioned) filenames.

## Build commands

```terminal
npm run watch        # compile and recompile on change
npm run dev-server   # dev server with hot updates
npm run dev          # compile once
npm run build        # production build (on deploy)
```

These are shortcuts defined in `package.json`.

## Sass / TypeScript / React

Uncomment the relevant `enable*` line in `webpack.config.js` (e.g.
`.enableSassLoader()`, `.enableTypeScriptLoader()`, `.enableReactPreset()`),
install the npm packages it prompts for, then restart the build.

## Done / stop

Stop when `npm run dev` (or `npm run build` for prod) exits 0 and the entry loads
via `encore_entry_*_tags`. Do not add AssetMapper alongside Encore.
