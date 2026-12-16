---
parent-skill: vite
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/vite/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laravel Vite

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Committing built assets into version control | Built assets bloat the repo, cause constant merge conflicts on the manifest, and drift from source when someone forgets to rebuild. | Gitignore `public/build` and generate it in CI or on deploy with `npm run build`. |
| Running the Vite dev server in production | The dev server is unminified, unversioned, and binds to a local port, so it is slow, insecure, and unavailable to real users. | Serve the static output of `npm run build` and let the web server deliver the hashed files under `public/build`. |
| Hand-writing script and link tags for bundles | Manual tags cannot resolve the per-build manifest hash or switch to the dev server, so they break on rebuild and in development. | Replace manual tags with `@vite([...])`, letting the directive resolve dev-server and manifest URLs automatically. |
