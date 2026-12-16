# Stimulus, Symfony UX, Turbo

After AssetMapper or Encore is set up, build interactivity with Stimulus, Turbo,
and the Symfony UX component set. Works with either build system.

## Stimulus

Stimulus is the recommended way to attach JavaScript behavior to HTML. It is
provided by StimulusBundle. Controllers live in `assets/controllers/` and are
registered through `assets/controllers.json`. Attach them in HTML with
`data-controller` attributes and the `stimulus_controller()` Twig helper.

See the StimulusBundle documentation for controller syntax:
https://symfony.com/bundles/StimulusBundle/current/index.html

## Symfony UX

Symfony UX is a set of pre-built Stimulus controllers and bundles (charts, lazy
images, autocomplete, React/Vue integration, etc.). Browse and install from:
https://ux.symfony.com

UX bundles integrate with AssetMapper out of the box. UX React/Vue exist but for
real framework apps prefer their native tooling (see the Do-not-use rule in
SKILL.md about the separate SPA).

## Turbo

Turbo (`symfony/ux-turbo`) accelerates navigation and form submissions without
writing JavaScript. It is installed by default in new `symfony new --webapp`
projects alongside Stimulus.

## Switching build systems (only if explicitly asked)

New webapp projects use AssetMapper. To switch to Encore (do this only on
confirmation; it changes the whole build system):

```terminal
composer remove symfony/ux-turbo symfony/asset-mapper symfony/stimulus-bundle
composer require symfony/webpack-encore-bundle symfony/ux-turbo symfony/stimulus-bundle
npm install
npm run dev
```

Default rule: PRESERVE the existing build choice. Do not run the above unless the
user explicitly asks to switch.

## Passing data from Twig to JavaScript

Use `data-*` attributes; read them in JS. No size limit; escape with `html`.

```html+twig
<div class="js-user-rating"
    data-is-authenticated="{{ app.user ? 'true' : 'false' }}"
    data-user="{{ app.user|serialize(format = 'json')|e('html') }}">
</div>
```

```javascript
const el = document.querySelector('.js-user-rating');
const isAuthenticated = el.dataset.isAuthenticated;       // dash-style -> camelCase
const user = JSON.parse(el.dataset.user);
```

In Stimulus controllers, prefer Stimulus values/targets over manual querying.

## Done / stop

Stop when the controller is registered, attached via `data-controller`, and runs
in the browser. Do not refactor unrelated front-end code.
