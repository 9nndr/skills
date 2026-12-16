import { currentVersions } from './registry.mjs';

export const COMPILER_VERSION = '1.0.0';

/**
 * Generated-file header (§9.5 / §9.2.5.4). The compile stamp is intentionally
 * timestamp-free so output is deterministic (required for the E013 drift gate).
 */
export function generatedHeader(skill) {
  const v = currentVersions();
  return [
    `<!-- generated: do not edit — source: knowledge/atoms/${skill}/ -->`,
    `<!-- schema: atomVersion=${v.atomVersion} skillVersion=${v.skillVersion} graphVersion=${v.graphVersion} -->`,
    `<!-- compile: @php-skills/compiler v${COMPILER_VERSION} (deterministic build) -->`,
  ].join('\n');
}

function cell(value) {
  return String(value ?? '')
    .replace(/\|/g, '\\|')
    .replace(/\r?\n/g, '<br>')
    .trim();
}

/** Build a GitHub-flavored markdown table. `rows` is an array of arrays. */
export function mdTable(headers, rows) {
  const head = `| ${headers.map(cell).join(' | ')} |`;
  const sep = `| ${headers.map(() => '---').join(' | ')} |`;
  const body = rows.map((r) => `| ${r.map(cell).join(' | ')} |`).join('\n');
  return [head, sep, body].join('\n');
}

/** Normalize a multi-line string to a trimmed block for markdown output. */
export function block(text) {
  return String(text ?? '').replace(/\s+$/g, '').trim();
}
