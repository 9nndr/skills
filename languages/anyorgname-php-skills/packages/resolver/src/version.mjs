/** Parse a version-ish string to [major, minor]. "7.4.33" -> [7,4], "10.x" -> [10,0]. */
export function parseVersion(v) {
  if (v === undefined || v === null) return null;
  const m = String(v).match(/(\d+)(?:\.(\d+|x))?/);
  if (!m) return null;
  const major = Number(m[1]);
  const minor = m[2] === undefined || m[2] === 'x' ? 0 : Number(m[2]);
  return [major, minor];
}

/** Compare two [major,minor] tuples: -1, 0, 1. */
export function cmp(a, b) {
  if (!a || !b) return 0;
  if (a[0] !== b[0]) return a[0] < b[0] ? -1 : 1;
  if (a[1] !== b[1]) return a[1] < b[1] ? -1 : 1;
  return 0;
}

export function gte(a, b) {
  return cmp(a, b) >= 0;
}

/** Minimum version from a constraint like ">=8.1", "^8.2", "8.1". */
export function minFromConstraint(c) {
  return parseVersion(c);
}

export function fmt(v) {
  return v ? `${v[0]}.${v[1]}` : 'unknown';
}
