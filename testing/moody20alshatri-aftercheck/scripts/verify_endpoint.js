#!/usr/bin/env node
/**
 * verify_endpoint.js
 *
 * Sends a single dummy request to a LOCAL backend endpoint and reports a
 * traced pass/fail result. Used by the aftercheck skill
 * to actually *verify* an affected endpoint instead of just listing it.
 *
 * SAFETY GUARDRAIL: refuses to send requests to any host other than
 * localhost/127.0.0.1/0.0.0.0 unless --allow-remote is passed explicitly.
 * This exists so an agent can never accidentally fire a "dummy test
 * request" (especially POST/PUT/DELETE) at a staging or production URL.
 *
 * Usage:
 *   node verify_endpoint.js --url http://localhost:5000/api/orders \
 *       --method POST \
 *       --data '{"productId": "TEST_DUMMY_1", "qty": 1}' \
 *       --expect-status 200
 *
 *   node verify_endpoint.js --url http://localhost:5000/api/orders/999 \
 *       --method GET \
 *       --expect-status 404   # e.g. verifying "not found" still behaves correctly
 *
 * Prints a JSON trace: { request, response|error, expectation, pass }
 * Exit code is 0 if pass, 1 if fail — so it can be chained in scripts.
 */

const { URL } = require("url");

function parseArgs() {
  const args = process.argv.slice(2);
  const out = { method: "GET" };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--url") out.url = args[++i];
    else if (a === "--method") out.method = args[++i].toUpperCase();
    else if (a === "--data") out.data = args[++i];
    else if (a === "--header") (out.headers = out.headers || []).push(args[++i]);
    else if (a === "--expect-status") out.expectStatus = parseInt(args[++i], 10);
    else if (a === "--timeout-ms") out.timeoutMs = parseInt(args[++i], 10);
    else if (a === "--allow-remote") out.allowRemote = true;
  }
  return out;
}

const LOCAL_HOSTS = new Set(["localhost", "127.0.0.1", "0.0.0.0", "::1"]);

function assertLocalOrExplicitlyAllowed(urlStr, allowRemote) {
  const u = new URL(urlStr);
  if (LOCAL_HOSTS.has(u.hostname)) return;
  if (allowRemote) {
    console.error(`⚠️  WARNING: sending a test request to a NON-LOCAL host (${u.hostname}) because --allow-remote was passed explicitly.`);
    return;
  }
  console.error(
    `❌ Refusing to send a test request to non-local host "${u.hostname}".\n` +
    `This script only targets localhost/127.0.0.1 by default to avoid accidentally hitting a real staging/production environment with dummy data.\n` +
    `If you are certain this is safe, re-run with --allow-remote.`
  );
  process.exit(2);
}

async function main() {
  const opts = parseArgs();
  if (!opts.url) {
    console.error("Missing --url");
    process.exit(2);
  }
  assertLocalOrExplicitlyAllowed(opts.url, opts.allowRemote);

  const headers = { "Content-Type": "application/json" };
  for (const h of opts.headers || []) {
    const idx = h.indexOf(":");
    if (idx > -1) headers[h.slice(0, idx).trim()] = h.slice(idx + 1).trim();
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), opts.timeoutMs || 8000);

  const trace = {
    request: {
      url: opts.url,
      method: opts.method,
      headers,
      body: opts.data ? JSON.parse(opts.data) : undefined,
    },
    expectation: opts.expectStatus != null ? { status: opts.expectStatus } : null,
  };

  const startedAt = Date.now();
  try {
    const res = await fetch(opts.url, {
      method: opts.method,
      headers,
      body: opts.data && opts.method !== "GET" ? opts.data : undefined,
      signal: controller.signal,
    });
    clearTimeout(timeout);
    const durationMs = Date.now() - startedAt;

    let bodyText = await res.text();
    let bodyParsed = bodyText;
    try { bodyParsed = JSON.parse(bodyText); } catch (_) { /* leave as text */ }
    if (typeof bodyParsed === "string" && bodyParsed.length > 2000) {
      bodyParsed = bodyParsed.slice(0, 2000) + "... [truncated]";
    }

    trace.response = { status: res.status, durationMs, body: bodyParsed };

    const pass = opts.expectStatus == null || res.status === opts.expectStatus;
    trace.pass = pass;

    console.log(JSON.stringify(trace, null, 2));
    process.exit(pass ? 0 : 1);
  } catch (err) {
    clearTimeout(timeout);
    trace.error = err.name === "AbortError" ? "Request timed out" : String(err.message || err);
    trace.pass = false;
    console.log(JSON.stringify(trace, null, 2));
    process.exit(1);
  }
}

main();
