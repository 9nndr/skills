---
name: clean-nodejs
description: Use when writing, editing, or reviewing JavaScript or TypeScript that runs on Node.js (servers, CLIs, scripts, packages) - covers built-ins over dependencies, modules, async and streams, process and configuration handling, and the slop patterns common in generated Node.js code
---

# Clean Node.js

Read `anti-slop:writing-clean-code` first. For TypeScript, also read `anti-slop:clean-typescript`. This skill covers the runtime. The `engines` field in `package.json` decides which built-ins are available, so check it before using one.

## Use the platform

Modern Node.js ships most of what generated code installs a package for.

| Instead of adding | Use |
|---|---|
| `axios`, `node-fetch` | global `fetch` |
| `uuid` | `crypto.randomUUID()` |
| `lodash.clonedeep` | `structuredClone()` |
| `dotenv` | `node --env-file=.env` |
| `yargs`, `minimist` for a small CLI | `util.parseArgs()` |
| `jest`, `mocha` in a new package | `node:test` and `node:assert/strict` |
| a `sleep` helper | `setTimeout` from `node:timers/promises` |
| a hand-rolled timeout | `AbortSignal.timeout(milliseconds)` |
| `rimraf`, `mkdirp` | `fs.rm` and `fs.mkdir` with `{ recursive: true }` |

If the repository already depends on one of these packages, keep using it. Do not add a second way to do the same thing.

## Modules

- Follow the `type` field in `package.json`. New packages use ES modules.
- Do not mix `require` and `import` in one package.
- Import built-ins with the `node:` prefix: `node:fs/promises`, `node:path`.
- All imports are at the top of the file. No `require` inside a function.
- Importing a module does not start a server, open a connection, or read the environment. The entry point does that.

## Async

- `async`/`await` throughout. No callback APIs where a promise version exists, and no `.then` chains mixed into `await` code.
- No synchronous `fs` or `child_process` calls on a path that serves requests. They are fine in a CLI or a startup step.
- Connect streams with `pipeline` from `node:stream/promises`, which propagates errors and closes both ends. `.pipe()` does neither.
- Every outbound request has a timeout.
- Do not load a whole file or response into memory when it can be large. Stream it.

## Errors and the process

- Throw `Error` objects, never strings or plain objects. Wrap with `new Error(message, { cause })`.
- In a web framework, let errors reach the framework's error handler. A `try/catch` in every route that answers 500 is the same code written many times.
- No `process.on("uncaughtException")` or `unhandledRejection` handler that logs and keeps running. The process state is unknown: log and exit.
- `process.exit` belongs to the entry point. Library code throws.
- A server shuts down on `SIGTERM`: stop accepting, finish in-flight work, close connections.

## Configuration

- Read `process.env` in one module at startup. Validate it there and fail with a message naming the missing variable.
- The rest of the code imports the validated configuration. No `process.env.API_URL || "http://localhost:3000"` scattered through the code.
- No secrets, hostnames, or absolute paths in source.

## Plain JavaScript

- `const` by default, `let` when reassigned, never `var`.
- `===` and `!==`.
- Destructure parameters so the call site names its arguments once a function takes more than three.
- Add JSDoc types only if the repository type-checks them with `checkJs`. Unchecked type comments drift.

## Dependencies

- Adding a dependency is a decision for the user. Say what it is for and what built-in you ruled out.
- Never edit the lockfile by hand. Use the package manager the lockfile belongs to.

## Example

Slop:

```js
const axios = require("axios");
const { v4: uuidv4 } = require("uuid");

async function saveReport(data) {
  const fs = require("fs");
  const id = uuidv4();
  fs.writeFileSync(`/tmp/reports/${id}.json`, JSON.stringify(data));
  await axios
    .post(process.env.API_URL || "http://localhost:3000/reports", data)
    .catch((e) => console.log(e));
  return id;
}
```

Clean:

```js
import { randomUUID } from "node:crypto";
import { writeFile } from "node:fs/promises";
import path from "node:path";

import { config } from "./config.js";

export async function saveReport(report) {
  const reportId = randomUUID();
  await writeFile(path.join(config.reportDirectory, `${reportId}.json`), JSON.stringify(report));
  const response = await fetch(config.reportApiUrl, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(report),
    signal: AbortSignal.timeout(config.requestTimeoutMilliseconds),
  });
  if (!response.ok) {
    throw new Error(`Report upload failed with HTTP ${response.status}`);
  }
  return reportId;
}
```

Two dependencies became built-ins, the import moved to the top, the blocking write became async, the path and URL came from configuration, the request got a timeout, and a failed upload is no longer reported as success.
