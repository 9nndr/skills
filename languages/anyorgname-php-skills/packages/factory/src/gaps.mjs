import { paths, readYaml, listSkills } from '@php-skills/core';

/** Roadmap (§19) vs published skills → unpublished gaps with calibration Golden. */
export function findGaps(pack = null) {
  const roadmap = readYaml(paths.factoryRoadmap);
  const published = new Set(listSkills());
  const gaps = [];
  for (const [p, def] of Object.entries(roadmap.packs || {})) {
    if (pack && p !== pack) continue;
    for (const name of def.skills || []) {
      const skill = `${p}/${name}`;
      if (!published.has(skill)) gaps.push({ skill, pack: p, calibrationGolden: def.calibrationGolden });
    }
  }
  return gaps.sort((a, b) => a.skill.localeCompare(b.skill));
}

/** Roadmap coverage summary per pack. */
export function gapSummary() {
  const roadmap = readYaml(paths.factoryRoadmap);
  const published = new Set(listSkills());
  const rows = [];
  let total = 0;
  let have = 0;
  for (const [p, def] of Object.entries(roadmap.packs || {})) {
    const want = def.skills.length;
    const got = def.skills.filter((n) => published.has(`${p}/${n}`)).length;
    total += want;
    have += got;
    rows.push({ pack: p, published: got, roadmap: want });
  }
  return { rows: rows.sort((a, b) => a.pack.localeCompare(b.pack)), total, have };
}
