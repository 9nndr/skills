# Sending Live Activity pushes from a server

The Expo push service sends ordinary notifications. ActivityKit pushes
(start, update, end) go straight to APNs, authenticated with a token-based
`.p8` key from your Apple developer account. This sender has no
dependencies beyond `fetch` and WebCrypto, so it runs on Deno (a Supabase
Edge Function, say), Node 20+ or Bun. Store the key, key id and team id as
server secrets, never in the repo.

```ts
// Send ActivityKit pushes straight to APNs. Runs on Deno, Node 20+ or Bun (fetch + WebCrypto).
// Secrets from the environment: APNS_KEY_P8 (the .p8 file's text), APNS_KEY_ID, APNS_TEAM_ID.

const BUNDLE_ID = 'com.example.myapp';
const TOPIC = `${BUNDLE_ID}.push-type.liveactivity`;
const HOSTS = { production: 'https://api.push.apple.com', sandbox: 'https://api.sandbox.push.apple.com' } as const;

export type Env = keyof typeof HOSTS;
export type Aps = Record<string, unknown>;

/** One request per token. Returns the tokens APNs no longer accepts, so the caller deletes them. */
export async function sendLiveActivity(
  tokens: { token: string; env: Env }[],
  aps: Aps,
  key: { p8: string; keyId: string; teamId: string },
): Promise<{ sent: number; failed: string[]; gone: string[] }> {
  const jwt = await providerToken(key.p8, key.keyId, key.teamId);
  const out = { sent: 0, failed: [] as string[], gone: [] as string[] };
  await Promise.all(tokens.map(async ({ token, env }) => {
    const res = await fetch(`${HOSTS[env]}/3/device/${token}`, {
      method: 'POST',
      headers: {
        authorization: `bearer ${jwt}`,
        'apns-topic': TOPIC,
        'apns-push-type': 'liveactivity',
        'apns-priority': '10',
        'content-type': 'application/json',
      },
      body: JSON.stringify({ aps }),
    });
    if (res.ok) { out.sent += 1; return; }
    const reason = ((await res.json().catch(() => ({}))) as { reason?: string }).reason ?? `http_${res.status}`;
    out.failed.push(reason);
    if (res.status === 410 || reason === 'BadDeviceToken' || reason === 'Unregistered') out.gone.push(token);
  }));
  return out;
}

const STALE_AFTER_START_S = 7 * 3600 + 50 * 60;

/** Push-to-start (iOS 17.2+). Keys match the Swift ActivityAttributes type exactly. */
export function startPayload(recordId: string, title: string, startedAt: number, now = Math.floor(Date.now() / 1000)): Aps {
  return {
    timestamp: now,
    event: 'start',
    'attributes-type': 'TimerActivityAttributes',
    attributes: { recordId, title },
    'content-state': { startedAt, staleAt: now + STALE_AFTER_START_S },
    'stale-date': now + STALE_AFTER_START_S,
    alert: { title, body: 'Started' },   // a push-to-start must carry an alert
  };
}

export function endPayload(startedAt: number, endedAt: number | null, now = Math.floor(Date.now() / 1000)): Aps {
  return {
    timestamp: now,
    event: 'end',
    'content-state': endedAt == null ? { startedAt } : { startedAt, endedAt },
    'dismissal-date': endedAt == null ? now : now + 120,
  };
}

// APNs provider token: ES256, reused for 50 minutes. Apple refuses tokens older than an hour
// and throttles refreshing more often than every 20 minutes.
let cached: { jwt: string; at: number } | null = null;

export async function providerToken(p8: string, keyId: string, teamId: string): Promise<string> {
  const now = Math.floor(Date.now() / 1000);
  if (cached && now - cached.at < 50 * 60) return cached.jwt;
  const der = Uint8Array.from(atob(p8.replace(/-----(BEGIN|END) PRIVATE KEY-----/g, '').replace(/\s+/g, '')), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey('pkcs8', der, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const input = `${b64url(JSON.stringify({ alg: 'ES256', kid: keyId }))}.${b64url(JSON.stringify({ iss: teamId, iat: now }))}`;
  // WebCrypto returns the raw r||s signature that JWS wants, not DER.
  const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(input));
  cached = { jwt: `${input}.${b64url(new Uint8Array(sig))}`, at: now };
  return cached.jwt;
}

function b64url(input: string | Uint8Array): string {
  const bytes = typeof input === 'string' ? new TextEncoder().encode(input) : input;
  let bin = '';
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
```

The JWT half of this file was checked by signing with a generated P-256 key
and verifying the signature. Use the sandbox host for development builds and
production for TestFlight and App Store builds, and store which one each token
came from.

## Who gets a push-to-start

- Every other member who has registered a push-to-start token and has **not**
  reported an activity token for this record. Pending starts count as
  reported: do not send a second start while one is pending.
- The record's author only after a short grace (BabyTrack+ waits 8 s), and
  only if their phone still has not reported a token for it. That covers a
  record created on the Watch or by Siri, which reaches the phone in the
  background, where iOS will not start an activity.
- A record reopened after being ended goes to every member again, filtered
  the same way.

## The renewal pass

Run it on a schedule (every 5 minutes; in Postgres, `pg_cron` calling the
function works):

1. Load the activity tokens created in the last 9 hours, grouped by user and
   record, for records that are still going.
2. For each group, take the newest stale moment (`staleAt` as the phone
   reported it, else the token's first upload plus 7 h 50 min). If it is more
   than 20 minutes away, or more than 10 minutes past (iOS has ended it and a
   new start would only stack), skip it.
3. Push-start a fresh activity for that user and record. If no push-to-start
   token exists (iOS below 17.2), skip it and leave the renewal to the app.
4. Send `end` with `dismissal-date: now` to the group's old tokens and delete
   them, whatever APNs answered, so a phone is renewed once per activity.

The renewed activity reports a new token with a later stale moment, so the
next pass skips it. Keep the decisions (who to start, what is due) in pure
functions with unit tests, and the network calls in a thin layer around them.
