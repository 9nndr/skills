---
name: atlas-fga
description: Add fine-grained / relationship-based authorization (ReBAC, Zanzibar-style) to an app with Atlas (atlasauth.net) FGA — the OpenFGA-compatible surface. Write an authorization model, write relationship tuples, and run check / batch-check / list-objects / expand. Use the @atlasauth/fga-js, atlas-fga-go, or atlas-fga (Python) client, or the stock @openfga/sdk pointed at /v1/openfga. Use when the user needs per-object permissions, "can user X do Y to resource Z", sharing/roles on documents, or OpenFGA against Atlas.
---

# Atlas FGA — fine-grained authorization

Atlas's FGA engine is **OpenFGA-shaped**: the same model DSL/JSON, the same `user` / `relation` / `object` tuple vocabulary, and the same operations. Two surfaces:
- **Native `/v1/fga`** (recommended) — full feature set incl. `list-objects`, `read`, `expand`; Atlas response envelopes. Use `@atlasauth/fga-js` / `atlas-fga-go` / `atlas-fga` (Python).
- **OpenFGA wire-compatible mirror `/v1/openfga`** — point the stock `@openfga/sdk` here (apiUrl `https://api.atlasauth.net/v1/openfga`, `ApiToken` = your `sk_…`). Covers check / write / stores / models only.

All calls authenticate with the instance **secret key** `sk_…` (server-side only). Base URL defaults to `https://api.atlasauth.net`.

## 1. Client (`@atlasauth/fga-js`)
```ts
import { AtlasFga } from '@atlasauth/fga-js';
const fga = new AtlasFga({
  secretKey: process.env.ATLAS_SECRET_KEY!,
  storeId: process.env.ATLAS_FGA_STORE_ID!,     // default store for every call
});
```
Env config also works: `ATLAS_SECRET_KEY`, `ATLAS_FGA_STORE_ID`, `ATLAS_FGA_MODEL_ID`, `ATLAS_FGA_URL`. `new AtlasFga()` with no args works when those are set.

## 2. Create a store + authorization model
```ts
const store = await fga.stores.create('my-app');   // POST /v1/fga/stores
const model = await fga.models.create(store.id, {
  schema_version: '1.1',
  type_definitions: [
    { type: 'user' },
    {
      type: 'doc',
      relations: { viewer: { this: {} }, editor: { this: {} } },
      metadata: { relations: {
        viewer: { directly_related_user_types: [{ type: 'user' }] },
        editor: { directly_related_user_types: [{ type: 'user' }] },
      } },
    },
  ],
});
// pin the store + model so every call uses them
const fgaPinned = new AtlasFga({ storeId: store.id, authorizationModelId: model.id });
```

## 3. Write relationship tuples
```ts
await fga.writeTuples([
  { user: 'user:alice', relation: 'viewer', object: 'doc:readme' },
  { user: 'user:bob',   relation: 'editor', object: 'doc:readme' },
]);
// delete: fga.deleteTuples([...]); or fga.write({ writes, deletes });
```

## 4. Ask access questions
```ts
const { allowed } = await fga.check({ user: 'user:alice', relation: 'viewer', object: 'doc:readme' }); // true
const { objects } = await fga.listObjects({ user: 'user:alice', relation: 'viewer', type: 'doc' });   // ['doc:readme']
await fga.batchCheck({ checks: [ /* ... */ ] });
await fga.expand({ object: 'doc:readme', relation: 'viewer' });
await fga.read({ user: 'user:alice' });   // list tuples (paged: { data, has_more })
```

## Operation → route map
| Method | Route |
| --- | --- |
| `check` | `POST /v1/fga/stores/:store/check` |
| `batchCheck` | `POST /v1/fga/stores/:store/batch-check` |
| `write` / `writeTuples` / `deleteTuples` | `POST /v1/fga/stores/:store/write` |
| `read` | `POST /v1/fga/stores/:store/read` |
| `listObjects` | `POST /v1/fga/stores/:store/list-objects` |
| `expand` | `POST /v1/fga/stores/:store/expand` |
| `stores.list/create/get/delete` | `/v1/fga/stores` |
| `models.list/create/get` | `/v1/fga/stores/:store/authorization-models` |

## Other languages
- **Go** — `go get github.com/Atlas-Authorization/atlas-fga-go`; `atlasfga.New("sk_live_...", atlasfga.WithStore("store_123"))`.
- **Python** — `pip install atlas-fga`; `from atlas_fga import AtlasFga` → `AtlasFga(secret_key="sk_live_...", store_id="store_123")`.

## Errors
Non-2xx throws `AtlasFgaError` carrying the `{ errors: [...] }` envelope with a stable `code` (e.g. `store_id_not_found`). Pattern: run `check()` on every protected read/write and 403 on `allowed === false`.
