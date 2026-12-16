import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const helper = fileURLToPath(new URL('check_env.sh', import.meta.url));
const example = fileURLToPath(new URL('../examples/mobile-release.json', import.meta.url));
const resolved = JSON.parse(readFileSync(new URL('../examples/eas-config.ios.json', import.meta.url)));
const dir = mkdtempSync(join(tmpdir(), 'mobile-release-test-'));
after(() => rmSync(dir, { recursive: true, force: true }));

function run(platform, config, options = {}) {
  return spawnSync('bash', [helper, platform, 'production', options.target ?? example, ...(config ? ['--stdin'] : [])], {
    input: config && JSON.stringify(config),
    encoding: 'utf8',
    env: { ...process.env, EXPO_PUBLIC_API_URL: 'test-value-do-not-print', ...options.env },
  });
}

test('validates both store platforms', () => {
  for (const platform of ['ios', 'android']) {
    const result = run(platform, resolved);
    assert.equal(result.status, 0, result.stderr);
    assert.match(result.stdout, /PASS/);
    assert.doesNotMatch(result.stdout, /test-value-do-not-print/);
  }
});

test('rejects a mismatched iOS identifier alongside a missing local variable', () => {
  const config = structuredClone(resolved);
  config.appConfig.ios.bundleIdentifier += '.preview';
  const result = run('ios', config, { env: { EXPO_PUBLIC_API_URL: ' ' } });
  assert.equal(result.status, 1);
  assert.match(result.stderr, /FAIL ios\.bundleIdentifier/);
  assert.match(result.stderr, /Missing required shell variable EXPO_PUBLIC_API_URL/);
  assert.doesNotMatch(result.stderr, /com\.example|preview/);
});

test('rejects non-store profiles and explicit APK builds', () => {
  const config = structuredClone(resolved);
  Object.assign(config.buildProfile, { distribution: 'internal', buildType: 'apk' });
  const result = run('android', config);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /distribution other than store/);
  assert.match(result.stderr, /requests an APK/);
});

test('checks optional local native version when requested', () => {
  const target = JSON.parse(readFileSync(example));
  target.profiles.production.android.buildVersion = 25;
  const targetPath = join(dir, 'target.json');
  writeFileSync(targetPath, JSON.stringify(target));
  const result = run('android', resolved, { target: targetPath });
  assert.equal(result.status, 1);
  assert.match(result.stderr, /android\.versionCode differs/);
  target.profiles.production.android.buildVersion = '25';
  writeFileSync(targetPath, JSON.stringify(target));
  assert.equal(run('android', resolved, { target: targetPath }).status, 2);
});

test('calls EAS for the selected profile and suppresses raw CLI output', () => {
  writeFileSync(join(dir, 'eas'), `#!/usr/bin/env bash
if [[ "$*" != "config --platform=ios --profile=production --json --non-interactive" ]]; then
  exit 9
fi
printf '%s\\n' 'test-value-do-not-print' >&2
printf '%s\\n' "$TEST_EAS_JSON"
exit "$TEST_EAS_STATUS"
`, { mode: 0o755 });

  const env = { PATH: `${dir}:${process.env.PATH}`, TEST_EAS_JSON: JSON.stringify(resolved), TEST_EAS_STATUS: '0' };
  const pass = run('ios', undefined, { env });
  assert.equal(pass.status, 0, pass.stderr);
  assert.match(pass.stdout, /PASS/);
  assert.equal(pass.stderr, '');

  const fail = run('ios', undefined, { env: { ...env, TEST_EAS_STATUS: '1' } });
  assert.equal(fail.status, 2);
  assert.match(fail.stderr, /EAS config failed/);
  assert.doesNotMatch(fail.stdout + fail.stderr, /test-value-do-not-print|com\.example/);
});
