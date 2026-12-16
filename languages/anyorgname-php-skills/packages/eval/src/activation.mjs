import { listSkills, loadSkillMeta, atomsForSkill, loadAllAtoms } from '@php-skills/core';

const STOP = new Set([
  'the', 'a', 'an', 'to', 'in', 'on', 'of', 'for', 'and', 'or', 'with', 'my', 'this', 'that',
  'is', 'are', 'how', 'do', 'i', 'we', 'use', 'using', 'when', 'if', 'it', 'at', 'by', 'as',
  'по', 'на', 'в', 'и', 'для', 'это', 'как', 'мой', 'наш',
]);

/** Tokenize into lowercase word set (Latin + Cyrillic), dropping stopwords. */
export function tokenize(text) {
  const tokens = String(text || '')
    .toLowerCase()
    .split(/[^a-z0-9Ѐ-ӿ]+/)
    .filter((t) => t.length >= 2 && !STOP.has(t));
  return new Set(tokens);
}

/**
 * Build an activation index: skill -> { keywords:Set, name, tier }.
 * Keywords come from tags, title, name, and trigger-atom rules.
 */
export function buildIndex(allAtoms = null) {
  const atoms = allAtoms || loadAllAtoms();
  const index = new Map();
  for (const skill of listSkills()) {
    const meta = loadSkillMeta(skill);
    if (!meta) continue;
    const triggers = atomsForSkill(skill, atoms).filter((a) => a.type === 'trigger');
    const text = [
      meta.name.replace(/-/g, ' '),
      meta.title,
      meta.summary || '',
      (meta.tags || []).join(' '),
      triggers.map((t) => t.rule).join(' '),
    ].join(' ');
    index.set(skill, {
      keywords: tokenize(text),
      nameTokens: tokenize(meta.name.replace(/-/g, ' ')),
      tier: meta.tier,
    });
  }
  return index;
}

/** Score how strongly a prompt activates a skill (overlap + name boost). */
export function scoreSkill(promptTokens, entry) {
  let score = 0;
  for (const t of promptTokens) {
    if (entry.keywords.has(t)) score += 1;
    if (entry.nameTokens.has(t)) score += 1; // name-token matches count double
  }
  return score;
}

/** Rank skills for a prompt. Returns [{skill, score}] descending. */
export function rank(prompt, index) {
  const pt = tokenize(prompt);
  const ranked = [];
  for (const [skill, entry] of index) ranked.push({ skill, score: scoreSkill(pt, entry) });
  ranked.sort((a, b) => b.score - a.score || a.skill.localeCompare(b.skill));
  return ranked;
}

export const ACTIVATION_THRESHOLD = 2;

/** Does `skill` activate for `prompt` (top-ranked and above threshold)? */
export function activates(prompt, skill, index) {
  const ranked = rank(prompt, index);
  const top = ranked[0];
  const self = ranked.find((r) => r.skill === skill);
  if (!self || self.score < ACTIVATION_THRESHOLD) return false;
  return top.skill === skill || top.score === self.score;
}
