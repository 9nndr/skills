# Firebase Cloud Functions Backend Template

TypeScript Functions backend paired with the KMP client. Callables validated by zod, wrapped in a single `withCallable` middleware that normalizes every error into an `HttpsError` with a stable business code the client's `ErrorParser` can match.

## Scaffold

```
functions/
  package.json
  tsconfig.json
  deploy.sh              # secret pre-flight + firebase deploy
  src/
    index.ts             # export * from every feature file
    common.ts            # db, nowMs(), generateCorrelationId()
    logger.ts            # structured log wrapper
    secrets.ts           # all defineSecret() declarations
    schemas/             # one zod schema per callable
    middleware/
      withCallable.ts
      rateLimit.ts
    <feature>.ts         # callables per feature
```

**`package.json`** (versions: `<<VERIFY_LATEST>>` each — npm registry is source of truth):
```json
{
  "name": "functions",
  "engines": { "node": "<<VERIFY_LATEST>>" },
  "main": "lib/index.js",
  "scripts": {
    "build": "tsc",
    "serve": "npm run build && firebase emulators:start --only functions",
    "deploy": "./deploy.sh",
    "deploy:raw": "firebase deploy --only functions",
    "logs": "firebase functions:log",
    "test": "vitest run"
  },
  "dependencies": {
    "firebase-admin": "<<VERIFY_LATEST>>",
    "firebase-functions": "<<VERIFY_LATEST>>",
    "zod": "<<VERIFY_LATEST>>"
  },
  "devDependencies": {
    "typescript": "<<VERIFY_LATEST>>",
    "vitest": "<<VERIFY_LATEST>>",
    "firebase-functions-test": "<<VERIFY_LATEST>>"
  },
  "private": true
}
```

**`tsconfig.json`**: `module`/`moduleResolution: "nodenext"`, `strict: true`, `noImplicitReturns`, `noUnusedLocals`, `outDir: "lib"`, `include: ["src"]`, `exclude: ["src/**/*.test.ts"]`.

**`deploy.sh`**: before `firebase deploy --only functions`, loop over every `defineSecret` name and verify it exists in Secret Manager (`gcloud secrets describe`); abort with instructions if missing. Support `./deploy.sh <functionName>` for single-function deploys.

## withCallable wrapper

One wrapper for every callable: zod validation, per-uid rate limit, error normalization, correlationId.

```ts
// src/middleware/withCallable.ts
import { onCall, CallableRequest, CallableOptions, HttpsError } from "firebase-functions/v2/https";
import type { ZodType } from "zod";
import { generateCorrelationId } from "../common";
import { log } from "../logger";
import { rateLimit, RateLimitOptions } from "./rateLimit";

export interface WithCallableOpts<TReq = unknown> extends CallableOptions {
  name?: string;                       // logical name for structured logs
  schema?: ZodType<TReq>;              // zod schema for request.data
  rateLimit?: Omit<RateLimitOptions, "key"> & { key?: string };
}

type Handler<TReq, TRes> = (
  request: CallableRequest<TReq>,
  ctx: { correlationId: string }
) => Promise<TRes>;

export function withCallable<TReq = any, TRes = any>(
  opts: WithCallableOpts<TReq>,
  handler: Handler<TReq, TRes>
) {
  const { name, schema, rateLimit: rl, ...rest } = opts;
  return onCall<TReq, Promise<TRes>>(rest, async (request) => {
    const correlationId = generateCorrelationId();
    try {
      if (rl && request.auth?.uid) {
        await rateLimit(request.auth.uid, { ...rl, key: rl.key ?? name ?? "anon" });
      }
      if (schema) {
        const parsed = schema.safeParse(request.data);
        if (!parsed.success) {
          const issue = parsed.error.issues[0];
          const path = issue?.path?.join(".") ?? "data";
          throw new HttpsError("invalid-argument",
            `INVALID_${path.toUpperCase()}: ${issue?.message ?? "validation_failed"}`);
        }
        (request as { data: TReq }).data = parsed.data;
      }
      return await handler(request, { correlationId });
    } catch (err) {
      if (err instanceof HttpsError) {
        log.warn("callable.httpsError", { name, correlationId, uid: request.auth?.uid, code: err.code, message: err.message });
        throw err; // stable business codes pass through untouched
      }
      // Optional: map third-party SDK errors (Stripe etc.) to HttpsError here.
      const message = err instanceof Error ? err.message : String(err);
      log.error("callable.unhandled", { name, correlationId, uid: request.auth?.uid, message });
      throw new HttpsError("internal", "INTERNAL_ERROR", { correlationId });
    }
  });
}
```

**Rate limiter** (`middleware/rateLimit.ts`): Firestore token bucket, doc `rateLimits/{uid}_{key}`, atomic via `runTransaction`, throws `HttpsError("resource-exhausted", "RATE_LIMIT_<KEY>")` when empty. Cost: 1 read + 1 write per call — fine for booking/payment callables, do NOT use on chat/per-message endpoints.

## Usage: schema-per-callable convention

Every callable gets exactly one zod schema in `src/schemas/<feature>.ts`:

```ts
// src/schemas/booking.ts
export const approveBookingSchema = z.object({ bookingId: z.string().min(1) });

// src/booking.ts
export const approveBooking = withCallable(
  { name: "approveBooking", schema: approveBookingSchema,
    rateLimit: { capacity: 5, refillPerSec: 0.1 } },
  async (req, { correlationId }) => {
    const uid = req.auth?.uid;
    if (!uid) throw new HttpsError("unauthenticated", "Must be signed in");

    const snap = await db.collection("bookings").doc(req.data.bookingId).get();
    if (!snap.exists) throw new HttpsError("not-found", "BOOKING_NOT_FOUND");
    if (snap.data()!.ownerId !== uid) throw new HttpsError("permission-denied", "NOT_A_PARTICIPANT");
    if (snap.data()!.status === "approved") throw new HttpsError("failed-precondition", "ALREADY_APPROVED");
    // ...transactional write...
    return { ok: true };
  }
);
```

**Business codes are the API contract.** `BOOKING_NOT_FOUND`, `ALREADY_APPROVED`, `NOT_A_PARTICIPANT` — SCREAMING_SNAKE, placed in the HttpsError *message*, matched by the client's `<Domain>ErrorMapper` (see `templates/error-handling.kt.md`). Never change one without updating the client mapper.

## Callable vs direct Firestore

| Operation | Path |
| --- | --- |
| Reads, list screens, live subscriptions | Direct Firestore snapshot listeners from the KMP client (gitlive). Cheap, realtime, offline-cached. |
| Writes owned by a single user with simple rules | Direct Firestore write + security rules. |
| Writes enforcing cross-user invariants (approve someone else's booking, state machines) | **Callable.** Rules can't express multi-doc invariants safely. |
| Anything touching money, quotas, or secrets | **Callable** (or provider webhook handled in Functions). Client never computes prices or mutates privileged state. |

## Testing

- `firebase emulators:start --only functions,firestore` + a seed script for local flows.
- vitest for unit tests (schemas, pure logic) and `.int.test.ts` files against the emulator; exclude test files from `tsconfig` so they don't deploy.
