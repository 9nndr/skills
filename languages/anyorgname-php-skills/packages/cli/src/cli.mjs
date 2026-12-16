import {
  listSkills,
  loadAllAtoms,
  atomsForSkill,
  paths,
  readYaml,
} from '@php-skills/core';
import fs from 'node:fs';
import {
  compileAll,
  compilePack,
  compileSkill,
  buildAtomIndex,
} from '@php-skills/compiler';
import {
  mergeGraph,
  writeRelations,
  exportGraph,
  validateGraph,
  graphPath,
  graphDeps,
  graphAlternatives,
  graphOrphans,
} from '@php-skills/graph';
import { validateAtoms } from '@php-skills/validator';
import { validateAll, validateSkillPaths } from '@php-skills/validator';
import { scoreAll, scoreSkills } from '@php-skills/scorer';
import { runAll, runSkills } from '@php-skills/eval';
import {
  listRecipes,
  loadRecipe,
  validateRecipes,
  compileRecipes,
  resolveRecipe,
  writeRecipeGraphFragment,
} from '@php-skills/recipes';
import {
  mergeContracts,
  indexContracts,
  validateContracts,
  contractCoverageWarnings,
} from '@php-skills/contracts';
import {
  resolve as resolveProfile,
  loadProfile,
  validateProfile,
  formatHuman,
  validateManifest,
  runResolverEval,
} from '@php-skills/resolver';
import { listPlugins, loadPlugin, validatePlugin, compilePlugin, scaffoldPlugin } from '@php-skills/plugin-sdk';
import {
  planFromRecipe,
  planFromGoal,
  validatePlan,
  writePlanTemplates,
  runPlan,
  runExecutionEval,
} from '@php-skills/executor';
import { rollup as telemetryRollup, healthReport, factoryLearn } from '@php-skills/telemetry';
import {
  computeImpact,
  runFactory,
  findGaps,
  gapSummary,
  computeMetrics,
  runFactoryEval,
} from '@php-skills/factory';
import { listReleases } from '@php-skills/codegen';
import { goldenStatus } from './golden.mjs';
import { initSkill } from './scaffold.mjs';

function parseArgs(argv) {
  const positional = [];
  const flags = {};
  for (const arg of argv) {
    if (arg.startsWith('--')) {
      const [k, v] = arg.slice(2).split('=');
      flags[k] = v === undefined ? true : v;
    } else positional.push(arg);
  }
  return { positional, flags };
}

const ok = (msg) => console.log(`\x1b[32m✓\x1b[0m ${msg}`);
const bad = (msg) => console.log(`\x1b[31m✗\x1b[0m ${msg}`);
const info = (msg) => console.log(msg);

function printIssues(list, kind) {
  for (const e of list) console.log(`  [${e.code}] ${e.message}`);
  if (list.length) console.log(`${list.length} ${kind}`);
}

export async function main(argv) {
  const [cmd, sub, ...rest] = argv;
  const { positional, flags } = parseArgs([sub, ...rest].filter((x) => x !== undefined));

  switch (cmd) {
    case 'compile':
      return cmdCompile(flags);
    case 'atoms':
      return cmdAtoms(sub, flags);
    case 'graph':
      return cmdGraph(sub, positional, flags);
    case 'validate':
      return cmdValidate(flags);
    case 'score':
      return cmdScore(flags);
    case 'eval':
      return cmdEval(flags);
    case 'golden':
      return cmdGolden(sub);
    case 'recipes':
      return cmdRecipes(sub, positional, flags);
    case 'contracts':
      return cmdContracts(sub);
    case 'resolve':
      return cmdResolve(sub, flags);
    case 'profile':
      return cmdProfile(sub, flags);
    case 'plugin':
      return cmdPlugin(sub, positional, flags);
    case 'run':
      return cmdRun(sub, flags);
    case 'telemetry':
      return cmdTelemetry(sub, flags);
    case 'factory':
      return cmdFactory(sub, flags);
    case 'init':
      return cmdInit(sub || positional[0]);
    case 'build':
      return cmdBuild();
    case 'help':
    case undefined:
    case '--help':
      return usage();
    default:
      bad(`unknown command: ${cmd}`);
      usage();
      return 1;
  }
}

function cmdCompile(flags) {
  let results;
  if (flags.all) results = compileAll();
  else if (flags.pack) results = compilePack(flags.pack);
  else if (flags.skill) results = [compileSkill(flags.skill)];
  else {
    bad('compile requires --all, --pack=<pack>, or --skill=<pack>/<name>');
    return 1;
  }
  const changed = results.filter((r) => r.written.length);
  // Rebuild the shared atom index only on full/pack builds (avoids races on --skill).
  if (flags.all || flags.pack) {
    const n = buildAtomIndex();
    ok(`compiled ${results.length} skill(s); ${changed.length} changed; ${n} atoms indexed`);
  } else {
    ok(`compiled ${results.length} skill(s); ${changed.length} changed`);
  }
  return 0;
}

function cmdAtoms(sub, flags) {
  if (sub === 'validate') {
    const errors = validateAtoms();
    if (errors.length) {
      printIssues(errors, 'atom errors');
      bad('atoms validate FAILED');
      return 1;
    }
    ok(`atoms validate: ${loadAllAtoms().length} atoms OK`);
    return 0;
  }
  if (sub === 'index') {
    const n = buildAtomIndex();
    ok(`indexed ${n} atoms`);
    return 0;
  }
  if (sub === 'list') {
    const atoms = atomsForSkill(flags.skill);
    for (const a of atoms) info(`${a.type.padEnd(20)} ${a.id}`);
    return 0;
  }
  bad('atoms subcommand: validate | index | list --skill=');
  return 1;
}

function cmdGraph(sub, positional, flags) {
  switch (sub) {
    case 'merge': {
      const { edges, errors } = mergeGraph();
      if (errors.length) {
        printIssues(errors.map((m) => ({ code: 'E017', message: m })), 'merge errors');
        return 1;
      }
      writeRelations(edges);
      ok(`merged ${edges.length} edges -> graph/relations.yaml`);
      return 0;
    }
    case 'export': {
      const r = exportGraph();
      ok(`exported ${r.nodes} nodes, ${r.edges} edges`);
      return 0;
    }
    case 'validate': {
      const { errors } = validateGraph();
      if (errors.length) {
        printIssues(errors, 'graph errors');
        bad('graph validate FAILED');
        return 1;
      }
      ok('graph validate OK');
      return 0;
    }
    case 'path': {
      const p = graphPath(positional[1], positional[2]);
      info(p ? p.join('  ->  ') : 'no path');
      return p ? 0 : 1;
    }
    case 'deps': {
      const deps = graphDeps(positional[1], {
        depth: flags.depth ? Number(flags.depth) : 3,
        type: flags.type || 'depends-on',
      });
      for (const d of deps) info(`${'  '.repeat(d.depth)}${d.skill}`);
      return 0;
    }
    case 'alternatives': {
      for (const e of graphAlternatives(positional[1])) info(`${e.to} — ${e.reason}`);
      return 0;
    }
    case 'orphans': {
      const orphans = graphOrphans(flags.pack || null);
      if (orphans.length) {
        for (const o of orphans) info(o);
        bad(`${orphans.length} orphan skill(s)`);
        return 1;
      }
      ok('no orphans');
      return 0;
    }
    default:
      bad('graph subcommand: merge | export | validate | path | deps | alternatives | orphans');
      return 1;
  }
}

function cmdValidate(flags) {
  const { errors, warnings } =
    flags.skill ? validateSkillPaths([flags.skill]) : validateAll();
  for (const w of warnings) console.log(`  \x1b[33m[${w.code}]\x1b[0m ${w.message}`);
  if (errors.length) {
    printIssues(errors, 'errors');
    bad('validate FAILED');
    return 1;
  }
  ok(`validate OK (${warnings.length} warning(s))`);
  return 0;
}

function cmdScore(flags) {
  const scored = flags.skill ? scoreSkills([flags.skill]) : scoreAll();
  for (const s of scored.sort((a, b) => a.skill.localeCompare(b.skill)))
    info(`${String(s.skillQuality).padStart(3)} / 100  ${s.skill}`);
  ok(`scored ${scored.length} skill(s)`);
  return 0;
}

function cmdEval(flags) {
  const results = flags.skill ? runSkills([flags.skill]) : runAll();
  let failed = 0;
  for (const r of results) {
    if (r.error) {
      bad(`${r.skill}: ${r.error}`);
      failed++;
      continue;
    }
    const line = `${r.passed}/${r.total} pass, activation ${(r.precision * 100).toFixed(0)}%  ${r.skill}`;
    if (r.passed === r.total) ok(line);
    else {
      bad(line);
      failed++;
      for (const s of r.scenarios.filter((x) => !x.pass))
        console.log(`    FAIL: "${s.prompt}" — ${s.checks.filter((c) => !c.ok).map((c) => c.name).join(', ')}`);
    }
  }
  if (failed) {
    bad(`eval FAILED (${failed} skill(s))`);
    return 1;
  }
  ok(`eval OK (${results.length} skill(s))`);
  return 0;
}

function cmdGolden(sub) {
  if (sub && sub !== 'status') {
    bad('golden subcommand: status');
    return 1;
  }
  const { complete, total, min, rows } = goldenStatus();
  info(`\nGolden Skills — Phase 1 exit gate (>= ${min} / 100, all dims >= 90%, eval green)\n`);
  for (const r of rows) {
    const mark = r.pass ? '\x1b[32m✓\x1b[0m' : '\x1b[31m✗\x1b[0m';
    info(
      `${mark} ${String(r.score).padStart(3)}/100  eval ${r.evalPassed.padEnd(6)} ${r.dimsOk ? 'dims✓' : 'dims✗'}  ${r.skill}`,
    );
  }
  info('');
  if (complete === total) {
    ok(`golden status: ${complete}/${total} complete — PHASE 1 EXIT GATE MET`);
    return 0;
  }
  bad(`golden status: ${complete}/${total} complete`);
  return 1;
}

function cmdRecipes(sub, positional, flags) {
  switch (sub) {
    case 'list':
      for (const id of listRecipes()) info(id);
      return 0;
    case 'info': {
      const r = loadRecipe(positional[1]);
      if (!r) { bad(`recipe ${positional[1]} not found`); return 1; }
      info(JSON.stringify({ id: r.id, title: r.title, status: r.status, skills: (r.skills?.required || []).map((s) => s.path) }, null, 2));
      return 0;
    }
    case 'validate': {
      const errors = validateRecipes();
      if (errors.length) { printIssues(errors, 'recipe errors'); bad('recipes validate FAILED'); return 1; }
      ok(`recipes validate OK (${listRecipes().length} recipes)`);
      return 0;
    }
    case 'compile': {
      writeRecipeGraphFragment();
      const written = compileRecipes();
      ok(`recipes compiled (${written.length} RECIPE.md changed); graph fragment written`);
      return 0;
    }
    case 'resolve': {
      const r = resolveRecipe(positional[1]);
      info(`skills: ${r.skills.join(', ')}`);
      info(`load-order: ${r.loadOrder.join(' -> ')}`);
      return 0;
    }
    default:
      bad('recipes subcommand: list | info | validate | compile | resolve');
      return 1;
  }
}

function cmdContracts(sub) {
  switch (sub) {
    case 'merge': {
      const n = mergeContracts();
      ok(`merged ${n} contract(s)`);
      return 0;
    }
    case 'index': {
      const n = indexContracts();
      ok(`indexed ${n} slot(s)`);
      return 0;
    }
    case 'validate': {
      const errors = validateContracts();
      if (errors.length) { printIssues(errors, 'contract errors'); bad('contracts validate FAILED'); return 1; }
      ok('contracts validate OK');
      return 0;
    }
    default:
      bad('contracts subcommand: merge | index | validate');
      return 1;
  }
}

function cmdResolve(sub, flags) {
  if (sub === 'check') {
    const profile = loadProfile(flags.profile);
    const manifest = resolveProfile(profile);
    if (manifest.errors.length) { for (const e of manifest.errors) bad(`[${e.code}] ${e.message}`); return 1; }
    ok('resolve check OK');
    return 0;
  }
  if (sub === 'eval') return cmdResolveEval();
  if (!flags.profile) { bad('resolve requires --profile=<path>'); return 1; }
  const profile = loadProfile(flags.profile);
  const perr = validateProfile(profile);
  if (perr.length) { for (const e of perr) bad(`profile: ${e}`); return 1; }
  const manifest = resolveProfile(profile);
  const merr = validateManifest(manifest);
  if (merr.length) { for (const e of merr) bad(`manifest: ${e}`); return 1; }
  if (flags.format === 'json') info(JSON.stringify(manifest, null, 2));
  else info(formatHuman(manifest));
  return 0;
}

function cmdResolveEval() {
  const results = runResolverEval();
  let failed = 0;
  for (const r of results) {
    if (r.passed === r.total) ok(`${r.passed}/${r.total} ${r.file}`);
    else { bad(`${r.passed}/${r.total} ${r.file}`); failed++; }
  }
  if (failed) { bad('resolver eval FAILED'); return 1; }
  ok(`resolver eval OK (${results.length} file(s))`);
  return 0;
}

function cmdProfile(sub, flags) {
  if (sub === 'validate') {
    const profile = loadProfile(flags.profile || '.php-skills/profile.yaml');
    const errors = validateProfile(profile);
    if (errors.length) { for (const e of errors) bad(`profile: ${e}`); return 1; }
    ok('profile valid');
    return 0;
  }
  bad('profile subcommand: validate [--profile=<path>]');
  return 1;
}

function cmdPlugin(sub, positional, flags) {
  switch (sub) {
    case 'list':
      for (const p of listPlugins()) {
        const m = loadPlugin(p);
        info(`${m.id}  packs=[${(m.packs || []).join(', ')}]  v${m.version}`);
      }
      return 0;
    case 'validate': {
      const { errors } = validatePlugin(positional[1] || '.');
      if (errors.length) { printIssues(errors, 'plugin errors'); bad('plugin validate FAILED'); return 1; }
      ok('plugin validate OK');
      return 0;
    }
    case 'compile': {
      const target = flags.plugin || positional[1];
      if (!target) { bad('plugin compile requires <dir> or --plugin=<dir>'); return 1; }
      const v = validatePlugin(target);
      if (v.errors.length) { printIssues(v.errors, 'plugin errors'); return 1; }
      const r = compilePlugin(target);
      ok(`plugin ${r.plugin} compiled packs [${r.packs.join(', ')}] (${r.results.length} skills)`);
      return 0;
    }
    case 'init': {
      const r = scaffoldPlugin(positional[1] || flags.id);
      ok(`scaffolded plugin ${r.id} at ${r.root}`);
      return 0;
    }
    default:
      bad('plugin subcommand: list | validate | compile | init');
      return 1;
  }
}

function cmdRun(sub, flags) {
  if (sub === 'plan') {
    let plan;
    if (flags.recipe) plan = planFromRecipe(flags.recipe);
    else if (flags.goal && flags.slots) {
      const r = planFromGoal(flags.goal, String(flags.slots).split(','));
      plan = r.plan;
      info(`composed skills: ${r.composition.order.join(' -> ')}`);
      if (r.composition.unresolved.length) info(`unresolved slots: ${r.composition.unresolved.join(', ')}`);
    } else {
      bad('run plan requires --recipe=<id> OR --goal=<text> --slots=<slot,slot>');
      return 1;
    }
    const { errors, warnings } = validatePlan(plan);
    for (const w of warnings) console.log(`  \x1b[33m[${w.code}]\x1b[0m ${w.message}`);
    if (errors.length) { printIssues(errors, 'plan errors'); return 1; }
    if (flags.save) { writePlanTemplates(); ok('plan templates written to execution/plans/recipes/'); }
    const steps = plan.phases.reduce((n, p) => n + p.steps.length, 0);
    ok(`plan ${plan.id} valid — ${plan.phases.length} phases, ${steps} steps`);
    return 0;
  }
  if (sub === 'start') {
    if (!flags.recipe) { bad('run start (fixture mode) requires --recipe=<id>'); return 1; }
    const plan = planFromRecipe(flags.recipe);
    const state = runPlan(plan, { approvalMode: flags.approval || 'phase-gate' });
    info(`run ${state['run-id']}: ${state.status} — ${state.summary.passed}/${state.summary.steps} steps, ${state.summary.parallelLanes} parallel lane(s)`);
    return state.status === 'done' ? 0 : 1;
  }
  if (sub === 'eval') {
    const r = runExecutionEval();
    for (const s of r.scenarios) (s.ok ? ok : bad)(`${s.id}: ${s.detail}`);
    const pct = (r.rate * 100).toFixed(0);
    if (r.rate >= 0.85) { ok(`execution eval ${r.passed}/${r.total} (${pct}%)`); return 0; }
    bad(`execution eval ${r.passed}/${r.total} (${pct}%) < 85%`);
    return 1;
  }
  bad('run subcommand: plan | start | eval');
  return 1;
}

function cmdTelemetry(sub, flags) {
  if (sub === 'rollup') { const s = telemetryRollup(); ok(`rolled up ${Object.keys(s).length} skills`); return 0; }
  if (sub === 'health') { info(healthReport()); return 0; }
  if (sub === 'report') { const s = telemetryRollup(); info(healthReport(s)); return 0; }
  bad('telemetry subcommand: rollup | health | report');
  return 1;
}

function cmdFactory(sub, flags) {
  switch (sub) {
    case 'learn': {
      const actions = factoryLearn();
      for (const a of actions) info(`${a.type.padEnd(26)} ${a.skill || a.recipe || ''} — ${a.reason}`);
      ok(`factory learn: ${actions.length} action(s) → telemetry/health/actions.json`);
      return 0;
    }
    case 'watch': {
      const wf = `${paths.factory}/watchers.yaml`;
      const w = fs.existsSync(wf) ? readYaml(wf) : null;
      for (const x of w?.watchers || []) info(`${x.id.padEnd(28)} ${x.type}  ${x.url || x.repo || ''}`);
      info(`\nmode: ${w?.mode || 'manual'} (auto-loop is enabled in production; §30)`);
      return 0;
    }
    case 'impact': {
      if (!flags.release) { bad('factory impact requires --release=<id>'); return 1; }
      const i = computeImpact(flags.release);
      info(`Release: ${i.release}`);
      info(`Skills affected: ${i.summary['skills-total']}`);
      info(`  L3 auto:  ${i.summary['l3-auto']} skills — ${i.l3.map((s) => s.skill).join(', ')}`);
      info(`  L2 draft: ${i.summary['l2-draft']} skills — ${i.l2.map((s) => s.skill).join(', ')}`);
      info(`  L1 skip:  ${i.summary['l1-skip']} skills`);
      if (i.compat) info(`Compat update: ${i.compat}`);
      return 0;
    }
    case 'run': {
      if (!flags.release) { bad('factory run requires --release=<id> [--apply]'); return 1; }
      const r = runFactory(flags.release, { apply: !!flags.apply });
      info(`Run ${r.release}: manifest.status=${r.manifest.status}, ${r.results.length} work orders, ${r.failed} failed`);
      info(`PR bundle: ${r.prBundle}`);
      if (r.failed) { for (const f of r.results.filter((x) => x.status === 'failed')) bad(`${f.skill}: ${f.detail}`); return 1; }
      ok(`factory run ${flags.apply ? 'APPLIED' : '(dry-run)'} — verify passed`);
      return 0;
    }
    case 'status': {
      info(`releases: ${listReleases().join(', ')}`);
      return 0;
    }
    case 'metrics': {
      const m = computeMetrics();
      info(JSON.stringify(m, null, 2));
      return 0;
    }
    case 'gaps': {
      const sum = gapSummary();
      const gaps = findGaps(flags.pack || null);
      info(`Roadmap coverage: ${sum.have}/${sum.total} skills published`);
      for (const row of sum.rows) info(`  ${row.pack.padEnd(14)} ${row.published}/${row.roadmap}`);
      info(`\nGaps${flags.pack ? ` (${flags.pack})` : ''}: ${gaps.length}`);
      if (flags.list) for (const g of gaps) info(`  ${g.skill}  (calibration: ${g.calibrationGolden})`);
      return 0;
    }
    case 'eval': {
      const r = runFactoryEval();
      for (const s of r.scenarios) (s.ok ? ok : bad)(`${s.id}: ${s.detail}`);
      const pct = (r.rate * 100).toFixed(0);
      if (r.rate >= 0.9) { ok(`factory e2e eval ${r.passed}/${r.total} (${pct}%)`); return 0; }
      bad(`factory e2e eval ${r.passed}/${r.total} (${pct}%) < 90%`);
      return 1;
    }
    default:
      bad('factory subcommand: watch | impact | run | status | metrics | gaps | eval | learn');
      return 1;
  }
}

function cmdInit(skill) {
  if (!skill) {
    bad('init requires <pack>/<name>');
    return 1;
  }
  const r = initSkill(skill);
  ok(`scaffolded ${r.skill} at ${r.dir}`);
  return 0;
}

function cmdBuild() {
  info('▶ atoms validate');
  const ae = validateAtoms();
  if (ae.length) { printIssues(ae, 'atom errors'); return 1; }
  ok('atoms OK');

  info('▶ contracts merge + index');
  mergeContracts();
  indexContracts();
  ok('contracts merged');

  info('▶ recipes compile (graph fragment + RECIPE.md)');
  writeRecipeGraphFragment();
  compileRecipes();
  ok('recipes compiled');

  info('▶ graph merge + validate + export');
  const { edges, errors: me } = mergeGraph();
  if (me.length) { printIssues(me.map((m) => ({ code: 'E017', message: m })), 'merge errors'); return 1; }
  writeRelations(edges);
  const gv = validateGraph();
  if (gv.errors.length) { printIssues(gv.errors, 'graph errors'); return 1; }
  exportGraph();
  ok(`graph OK (${edges.length} edges)`);

  info('▶ recipes + contracts validate');
  const re = validateRecipes();
  if (re.length) { printIssues(re, 'recipe errors'); return 1; }
  const ce = validateContracts();
  if (ce.length) { printIssues(ce, 'contract errors'); return 1; }
  ok(`recipes (${listRecipes().length}) + contracts OK`);

  info('▶ compile');
  compileAll();
  buildAtomIndex();
  ok('compiled');

  info('▶ score');
  scoreAll();
  ok('scored');

  info('▶ compile (inject quality + contract) ');
  compileAll();
  ok('recompiled');

  info('▶ validate');
  const { errors, warnings } = validateAll();
  const allWarnings = [...warnings, ...contractCoverageWarnings()];
  for (const w of allWarnings) console.log(`  \x1b[33m[${w.code}]\x1b[0m ${w.message}`);
  if (errors.length) { printIssues(errors, 'errors'); return 1; }
  ok(`validate OK (${allWarnings.length} warnings)`);

  info('▶ eval');
  const results = runAll();
  const failed = results.filter((r) => r.error || r.passed !== r.total);
  if (failed.length) {
    for (const r of failed) bad(`${r.skill}: ${r.error || `${r.passed}/${r.total}`}`);
    return 1;
  }
  ok(`eval OK (${results.length} skills)`);

  info('▶ resolver eval');
  const rez = runResolverEval();
  const rezFail = rez.filter((r) => r.passed !== r.total);
  if (rezFail.length) { for (const r of rezFail) bad(`${r.file}: ${r.passed}/${r.total}`); return 1; }
  ok(`resolver eval OK`);

  info('▶ plugin validate (first-party)');
  for (const p of listPlugins()) {
    const v = validatePlugin(p);
    if (v.errors.length) { printIssues(v.errors, 'plugin errors'); return 1; }
  }
  ok(`plugins OK (${listPlugins().length})`);

  info('▶ execution plan templates + eval');
  writePlanTemplates();
  const xr = runExecutionEval();
  if (xr.rate < 0.85) {
    for (const s of xr.scenarios.filter((x) => !x.ok)) bad(`${s.id}: ${s.detail}`);
    bad(`execution eval ${xr.passed}/${xr.total} (${(xr.rate * 100).toFixed(0)}%) < 85%`);
    return 1;
  }
  ok(`execution eval ${xr.passed}/${xr.total} (${(xr.rate * 100).toFixed(0)}%)`);

  info('▶ telemetry rollup + health + learn');
  telemetryRollup();
  factoryLearn();
  ok('telemetry rolled up; actions.json written');

  info('▶ factory e2e eval + metrics');
  const fr = runFactoryEval();
  if (fr.rate < 0.9) {
    for (const s of fr.scenarios.filter((x) => !x.ok)) bad(`${s.id}: ${s.detail}`);
    bad(`factory e2e eval ${fr.passed}/${fr.total} (${(fr.rate * 100).toFixed(0)}%) < 90%`);
    return 1;
  }
  computeMetrics();
  ok(`factory e2e eval ${fr.passed}/${fr.total} (${(fr.rate * 100).toFixed(0)}%); metrics written`);

  return cmdGolden('status');
}

function usage() {
  info(`php-skills — knowledge-core CLI (Phase 1)

Commands:
  compile [--all|--pack=<p>|--skill=<p>/<n>]   Atoms -> SKILL.md + references
  atoms validate                               Validate atoms (E014/E027)
  atoms index                                  Rebuild knowledge/index.json
  atoms list --skill=<p>/<n>                   List atoms for a skill
  graph merge|export|validate                  Build & check the Skill Graph
  graph path <from> <to>                       Knowledge path between skills
  graph deps <skill> [--depth=N] [--type=T]    Dependency chain
  graph alternatives <skill>                   Alternative skills
  graph orphans [--pack=<p>]                   Skills with no edges
  validate [--all|--skill=<p>/<n>]             Validate skills (E001–E045 subset)
  score [--all|--skill=<p>/<n>]                Skill Quality (10 dimensions)
  eval [--all|--skill=<p>/<n>]                 Activation + decision eval
  golden status                                Phase 1 exit gate (10/10 >= 95)
  recipes list|info|validate|compile|resolve   Solution Recipes (§5.5)
  contracts merge|index|validate               Skill Contracts (§5.6)
  resolve --profile=<path> [--format=json]     Compatibility Resolver (§34)
  resolve check --profile=<path>               Fail on invalid stack
  resolve eval                                 Resolver eval scenarios
  profile validate [--profile=<path>]          Validate an environment profile
  plugin list|validate|compile|init [<dir>]    Plugin API (§31)
  run plan --recipe=<id> [--save]              Build Execution Plan (§35)
  run plan --goal=<t> --slots=<a,b>            Auto-compose plan from contract slots
  run start --recipe=<id>                      Simulate plan on fixture
  run eval                                     Execution plan e2e eval
  telemetry rollup|health|report               Skill health (§32)
  factory impact --release=<id>                Blast radius of a release (§30.5)
  factory run --release=<id> [--apply]         Orchestrate work orders (§30.7)
  factory gaps [--pack=<p>] [--list]           Roadmap vs published (§30.9)
  factory metrics                              Factory KPIs (§30.10)
  factory eval                                 Factory e2e eval (mock releases)
  factory learn                                Learning loop → actions.json (§32.8)
  init <pack>/<name>                           Scaffold a new skill
  build                                        Full pipeline end-to-end
`);
  return 0;
}
