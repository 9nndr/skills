import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const [platform, profile, configPath, input, ...extra] = process.argv.slice(2);
const labels = {
  ios: { identifier: 'ios.bundleIdentifier', buildVersion: 'ios.buildNumber' },
  android: { identifier: 'android.package', buildVersion: 'android.versionCode' },
};

if (
  !Object.hasOwn(labels, platform) || !profile || !/^[\w.-]+$/.test(profile) ||
  !configPath || (input !== undefined && input !== '--stdin') || extra.length
) {
  console.error('Usage: check_env.sh <ios|android> <build-profile> <release-config.json> [--stdin]');
  process.exit(2);
}

function stop(message) {
  console.error(`ERROR ${message}`);
  process.exit(2);
}

function parseJson(source, message) {
  try {
    return JSON.parse(source());
  } catch {
    stop(message);
  }
}

function isObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function isText(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

const config = parseJson(
  () => readFileSync(configPath, 'utf8'),
  'Could not read the release config as JSON.',
);
const target = config?.profiles?.[profile]?.[platform];
if (!isObject(target) || !isText(target.identifier)) {
  stop('Add an identifier under the selected profile and platform in the release config.');
}

const textFields = ['identifier', 'version', 'projectId', 'environment', 'channel'];
const allowedFields = [...textFields, 'buildVersion', 'requiredLocalEnv'];
if (Object.keys(target).some(field => !allowedFields.includes(field))) {
  stop('The selected target has an unknown field. See examples/mobile-release.json.');
}
if (textFields.some(field => Object.hasOwn(target, field) && !isText(target[field]))) {
  stop('Expected identifier, version, projectId, environment, and channel must be nonempty strings.');
}
if (
  Object.hasOwn(target, 'buildVersion') &&
  !(platform === 'ios' ? isText(target.buildVersion) : Number.isInteger(target.buildVersion) && target.buildVersion > 0)
) {
  stop('Expected buildVersion must be a nonempty string on iOS or a positive integer on Android.');
}

const requiredLocalEnv = Object.hasOwn(target, 'requiredLocalEnv') ? target.requiredLocalEnv : [];
if (!Array.isArray(requiredLocalEnv) || requiredLocalEnv.some(name => (
  typeof name !== 'string' || !/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)
))) {
  stop('requiredLocalEnv must be an array of environment variable names.');
}

const resolved = input === '--stdin'
  ? parseJson(() => readFileSync(0, 'utf8'), 'Could not read resolved EAS JSON from stdin.')
  : parseJson(() => {
    const result = spawnSync('eas', [
      'config', `--platform=${platform}`, `--profile=${profile}`, '--json', '--non-interactive',
    ], { encoding: 'utf8', timeout: 60000, maxBuffer: 4 * 1024 * 1024 });

    if (result.error?.code === 'ENOENT') {
      stop('EAS CLI is missing from PATH.');
    }
    if (result.error || result.status !== 0) {
      stop('EAS config failed. Check Expo authentication, connectivity, and the app config privately.');
    }

    return result.stdout;
  }, 'EAS config did not return valid JSON. Check the app config privately.');

const { appConfig, buildProfile } = resolved ?? {};
if (!isObject(appConfig) || !isObject(buildProfile)) {
  stop('Expected the appConfig and buildProfile objects from eas config --json.');
}

const appPlatform = appConfig[platform];
const identifier = platform === 'ios' ? appPlatform?.bundleIdentifier : appPlatform?.package;
const buildVersion = platform === 'ios' ? appPlatform?.buildNumber : appPlatform?.versionCode;
const failures = [];

if (identifier !== target.identifier) {
  failures.push(`${labels[platform].identifier} differs from the expected identifier.`);
}
if ((buildProfile.distribution ?? 'store') !== 'store') {
  failures.push('The build profile uses a distribution other than store.');
}
if (buildProfile.developmentClient === true) {
  failures.push('The build profile enables the development client.');
}
if (platform === 'ios' && buildProfile.simulator === true) {
  failures.push('The iOS build profile targets a simulator.');
}
if (platform === 'android' && buildProfile.buildType === 'apk') {
  failures.push('The Android build profile requests an APK. Select an app bundle profile.');
}

const comparisons = [
  ['version', appConfig.version, `${platform} app version`],
  ['projectId', appConfig.extra?.eas?.projectId, 'extra.eas.projectId'],
  ['environment', buildProfile.environment, 'EAS build environment'],
  ['channel', buildProfile.channel, 'EAS Update channel'],
];
for (const [key, actual, label] of comparisons) {
  if (Object.hasOwn(target, key) && actual !== target[key]) {
    failures.push(`${label} differs from the release config.`);
  }
}
if (Object.hasOwn(target, 'buildVersion') && buildVersion !== target.buildVersion) {
  failures.push(`${labels[platform].buildVersion} differs from the expected local build version.`);
}
for (const name of new Set(requiredLocalEnv)) {
  if (!isText(process.env[name])) {
    failures.push(`Missing required shell variable ${name}.`);
  }
}

if (failures.length > 0) {
  for (const failure of failures) console.error(`FAIL ${failure}`);
  process.exitCode = 1;
} else {
  console.log(`PASS ${platform} / ${profile} resolved config matches the release target.`);
  console.log('Verify the final binary and store destination before uploading.');
}
