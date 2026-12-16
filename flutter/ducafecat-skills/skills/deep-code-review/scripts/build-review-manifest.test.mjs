import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  symlinkSync,
  writeFileSync,
} from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

const scriptPath = fileURLToPath(
  new URL('./build-review-manifest.mjs', import.meta.url),
)

function git(repository, args) {
  const result = spawnSync('git', args, {
    cwd: repository,
    encoding: 'utf8',
  })
  assert.equal(result.status, 0, result.stderr)
  return result.stdout.trim()
}

function write(repository, path, content) {
  const absolutePath = join(repository, path)
  mkdirSync(dirname(absolutePath), { recursive: true })
  writeFileSync(absolutePath, content)
}

function createRepository(t) {
  const repository = mkdtempSync(join(tmpdir(), 'code-review-fixture-'))
  t.after(() => rmSync(repository, { force: true, recursive: true }))
  git(repository, ['init', '--quiet'])
  git(repository, ['config', 'user.email', 'review@example.com'])
  git(repository, ['config', 'user.name', 'Review Test'])
  write(repository, 'base.txt', 'base\n')
  git(repository, ['add', 'base.txt'])
  git(repository, ['commit', '--quiet', '-m', 'base'])
  return repository
}

function runHelper(t, repository, args = []) {
  const result = spawnSync(process.execPath, [scriptPath, ...args], {
    cwd: repository,
    encoding: 'utf8',
  })
  assert.equal(result.status, 0, result.stderr)
  assert.equal(result.stderr, '')
  const manifestPath = result.stdout.trim()
  assert.match(manifestPath, /manifest\.json$/)
  assert.equal(result.stdout, `${manifestPath}\n`)
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'))
  t.after(() => rmSync(manifest.tempDirectory, { force: true, recursive: true }))
  return manifest
}

function layer(manifest, kind) {
  return manifest.layers.find((entry) => entry.kind === kind)
}

test('clean worktree creates an empty manifest', (t) => {
  const repository = createRepository(t)
  const manifest = runHelper(t, repository)

  assert.equal(manifest.version, 2)
  assert.equal(manifest.mode, 'working-tree')
  assert.equal(manifest.textFileCount, 0)
  assert.equal(manifest.changedLines, 0)
  assert.equal(manifest.sizeEligibleForLightReview, true)
  assert.deepEqual(manifest.standardSources, [])
  assert.deepEqual(manifest.aiReviewRules, [])
  assert.equal(manifest.aiReviewRulesPath, null)
})

test('collects staged, unstaged and untracked layers', (t) => {
  const repository = createRepository(t)
  write(repository, 'staged.txt', 'staged\n')
  git(repository, ['add', 'staged.txt'])
  write(repository, 'base.txt', 'base\nunstaged\n')
  write(repository, 'untracked.txt', 'untracked\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['base.txt', 'staged.txt', 'untracked.txt'])
  assert.deepEqual(layer(manifest, 'staged').paths, ['staged.txt'])
  assert.deepEqual(layer(manifest, 'unstaged').paths, ['base.txt'])
  assert.deepEqual(layer(manifest, 'untracked').paths, ['untracked.txt'])
  assert.equal(manifest.changedLines, 3)
})

test('fixed-point mode includes committed and working-tree changes', (t) => {
  const repository = createRepository(t)
  const base = git(repository, ['rev-parse', 'HEAD'])
  write(repository, 'committed.txt', 'committed\n')
  git(repository, ['add', 'committed.txt'])
  git(repository, ['commit', '--quiet', '-m', 'committed'])
  write(repository, 'base.txt', 'base\nworking tree\n')

  const manifest = runHelper(t, repository, ['--base', base])

  assert.equal(manifest.mode, 'fixed-point')
  assert.equal(manifest.baseCommit, base)
  assert.equal(manifest.commits.length, 1)
  assert.deepEqual(layer(manifest, 'committed').paths, ['committed.txt'])
  assert.deepEqual(layer(manifest, 'unstaged').paths, ['base.txt'])
})

test('filters ignored and tracked-but-ignored paths', (t) => {
  const repository = createRepository(t)
  write(repository, 'ignored.txt', 'tracked\n')
  git(repository, ['add', 'ignored.txt'])
  git(repository, ['commit', '--quiet', '-m', 'tracked ignored candidate'])
  write(repository, '.gitignore', 'ignored.txt\nignored-new.txt\n')
  git(repository, ['add', '.gitignore'])
  write(repository, 'ignored.txt', 'changed but ignored\n')
  write(repository, 'ignored-new.txt', 'untracked and ignored\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['.gitignore'])
  assert.deepEqual(layer(manifest, 'unstaged').paths, [])
  assert.deepEqual(layer(manifest, 'untracked').paths, [])
})

test('excludes documentation from review', (t) => {
  const repository = createRepository(t)
  write(repository, 'docs/guide.md', '# guide\n')
  write(repository, 'readme.md', 'readme\n')
  write(repository, '.docs/note.md', 'note\n')
  write(repository, 'docs/data.json', '{"ok":true}\n')
  write(repository, 'src/App.java', 'class App {}\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['src/App.java'])
  assert.equal(manifest.textFileCount, 1)
})

test('documentation-only changes produce an empty text manifest', (t) => {
  const repository = createRepository(t)
  write(repository, 'docs/技术说明.md', '# doc\n')

  const manifest = runHelper(t, repository)

  assert.equal(manifest.textFileCount, 0)
  assert.deepEqual(manifest.textFiles, [])
})

test('records binary files and preserves special text paths', (t) => {
  const repository = createRepository(t)
  const specialPath = 'space name\nfile.txt'
  write(repository, specialPath, 'text\n')
  writeFileSync(join(repository, 'binary.bin'), Buffer.from([1, 0, 2]))

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, [specialPath])
  assert.deepEqual(manifest.binaryFiles, ['binary.bin'])
  assert.equal(manifest.textFileCount, 1)
})

test('reviews an untracked symlink without reading its target', (t) => {
  const repository = createRepository(t)
  const externalDirectory = mkdtempSync(join(tmpdir(), 'code-review-secret-'))
  t.after(() => rmSync(externalDirectory, { force: true, recursive: true }))
  const target = join(externalDirectory, 'secret.txt')
  writeFileSync(target, 'must-not-enter-patch\n')
  symlinkSync(target, join(repository, 'external-link'))

  const manifest = runHelper(t, repository)
  const patch = readFileSync(layer(manifest, 'untracked').patchPath, 'utf8')

  assert.deepEqual(manifest.textFiles, ['external-link'])
  assert.doesNotMatch(patch, /must-not-enter-patch/)
  assert.match(patch, /code-review-secret-/)
})

test('keeps a rename as one logical text file', (t) => {
  const repository = createRepository(t)
  git(repository, ['mv', 'base.txt', 'renamed.txt'])

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['renamed.txt'])
  assert.equal(manifest.textFileCount, 1)
  assert.deepEqual(layer(manifest, 'staged').paths, ['base.txt', 'renamed.txt'])
})

test('does not leak the ignored side of a rename', (t) => {
  const repository = createRepository(t)
  write(repository, 'other.txt', 'other\n')
  git(repository, ['add', 'other.txt'])
  write(repository, '.gitignore', 'ignored-name.txt\n')
  git(repository, ['add', '.gitignore'])
  git(repository, ['commit', '--quiet', '-m', 'ignore rename destination'])
  git(repository, ['mv', '-f', 'base.txt', 'ignored-name.txt'])
  git(repository, ['mv', 'other.txt', 'other-renamed.txt'])

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['base.txt', 'other-renamed.txt'])
  assert.equal(manifest.textFileCount, 2)
  assert.deepEqual(
    layer(manifest, 'staged').paths,
    ['other.txt', 'other-renamed.txt', 'base.txt'],
  )
  const patch = readFileSync(layer(manifest, 'staged').patchPath, 'utf8')
  assert.doesNotMatch(patch, /^\+\+\+ b\/ignored-name\.txt$/m)
  assert.match(patch, /^rename from other\.txt$/m)
  assert.match(patch, /^rename to other-renamed\.txt$/m)
})

test('discovers only applicable tracked standards', (t) => {
  const repository = createRepository(t)
  const externalDirectory = mkdtempSync(join(tmpdir(), 'code-review-rules-'))
  t.after(() => rmSync(externalDirectory, { force: true, recursive: true }))
  const externalRules = join(externalDirectory, 'AGENTS.md')
  writeFileSync(externalRules, 'external rules must not load\n')
  write(repository, 'AGENTS.md', 'root rules\n')
  write(repository, 'src/AGENTS.md', 'src rules\n')
  write(repository, 'ignored/AGENTS.md', 'ignored tracked rules\n')
  write(repository, 'other/CONTRIBUTING.md', 'other rules\n')
  mkdirSync(join(repository, 'linked'), { recursive: true })
  symlinkSync(externalRules, join(repository, 'linked/AGENTS.md'))
  git(repository, [
    'add',
    'AGENTS.md',
    'src/AGENTS.md',
    'ignored/AGENTS.md',
    'linked/AGENTS.md',
    'other/CONTRIBUTING.md',
  ])
  git(repository, ['commit', '--quiet', '-m', 'standards'])
  write(repository, '.gitignore', 'ignored/AGENTS.md\n')
  git(repository, ['add', '.gitignore'])
  write(repository, 'src/changed.txt', 'changed\n')
  write(repository, 'ignored/changed.txt', 'ignored subtree change\n')
  write(repository, 'linked/changed.txt', 'linked subtree change\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.standardSources, ['AGENTS.md', 'src/AGENTS.md'])
})

test('computes the exact light-review size boundaries', (t) => {
  const repository = createRepository(t)
  const lines = (count) =>
    Array.from({ length: count }, (_, index) => `line ${index + 1}`).join('\n') + '\n'
  write(repository, 'first.txt', lines(25))
  write(repository, 'second.txt', lines(25))

  const eligible = runHelper(t, repository)
  assert.equal(eligible.textFileCount, 2)
  assert.equal(eligible.changedLines, 50)
  assert.equal(eligible.sizeEligibleForLightReview, true)

  write(repository, 'third.txt', 'line 51\n')
  const ineligible = runHelper(t, repository)
  assert.equal(ineligible.textFileCount, 3)
  assert.equal(ineligible.changedLines, 51)
  assert.equal(ineligible.sizeEligibleForLightReview, false)
})

test('rejects invalid refs without writing a manifest path', (t) => {
  const repository = createRepository(t)
  const result = spawnSync(
    process.execPath,
    [scriptPath, '--base', 'missing-review-ref'],
    { cwd: repository, encoding: 'utf8' },
  )

  assert.notEqual(result.status, 0)
  assert.equal(result.stdout, '')
  assert.match(result.stderr, /missing-review-ref|Needed a single revision/)
})

test('plain text change only enables reviewer.md', (t) => {
  const repository = createRepository(t)
  write(repository, 'note.txt', 'hello\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.aiReviewRules, ['reviewer.md'])
  assert.match(manifest.aiReviewRulesPath, /ai-review-rules\.md$/)
  const bundled = readFileSync(manifest.aiReviewRulesPath, 'utf8')
  assert.match(bundled, /规则文件：reviewer\.md/)
  assert.doesNotMatch(bundled, /规则文件：security\.md/)
})

test('routes AI review rules from paths and patch content', (t) => {
  const repository = createRepository(t)
  write(repository, 'Dockerfile', 'FROM node:20\n')
  write(repository, 'src/auth.ts', 'export const password = "x"\n')
  write(repository, 'src/commands/sync.ts', 'export function sync() {}\n')
  write(
    repository,
    'src/db.ts',
    'for await (const row of rows) { await db.findOne(row.id) }\n',
  )

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.aiReviewRules, [
    'reviewer.md',
    'security.md',
    'architect.md',
    'runtime_performance.md',
    'devops.md',
    'product_contract.md',
    'testing.md',
  ])
  const bundled = readFileSync(manifest.aiReviewRulesPath, 'utf8')
  for (const name of manifest.aiReviewRules) {
    assert.match(bundled, new RegExp(`规则文件：${name}`))
  }
})

test('enables security.md from eval call without auth paths', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/util.ts', "eval('x')\n")

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.aiReviewRules, ['reviewer.md', 'security.md', 'testing.md'])
})

test('untracked binary detection respects .gitattributes binary attribute', (t) => {
  const repository = createRepository(t)
  write(repository, '.gitattributes', '*.asset binary\n')
  write(repository, 'plain-text.asset', 'this is text but declared binary\n')

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, ['.gitattributes'])
  assert.deepEqual(manifest.binaryFiles, ['plain-text.asset'])
  assert.equal(manifest.addedLines, 1)
})

test('untracked binary detection scans beyond the first 8000 bytes', (t) => {
  const repository = createRepository(t)
  writeFileSync(
    join(repository, 'late-nul.bin'),
    Buffer.concat([Buffer.alloc(9_000, 0x61), Buffer.from([0]), Buffer.from('tail')]),
  )

  const manifest = runHelper(t, repository)

  assert.deepEqual(manifest.textFiles, [])
  assert.deepEqual(manifest.binaryFiles, ['late-nul.bin'])
})

test('git textconv and external diff commands are never executed', (t) => {
  const repository = createRepository(t)
  const externalDirectory = mkdtempSync(join(tmpdir(), 'code-review-textconv-'))
  t.after(() => rmSync(externalDirectory, { force: true, recursive: true }))
  const marker = join(externalDirectory, 'invoked.txt')
  const textconv = join(externalDirectory, 'textconv.sh')
  writeFileSync(textconv, `#!/bin/sh\nprintf 'invoked\\n' >> '${marker}'\ncat "$1"\n`)
  chmodSync(textconv, 0o755)
  git(repository, ['config', 'diff.reviewtext.textconv', textconv])
  git(repository, ['config', 'diff.external', textconv])
  write(repository, '.gitattributes', '*.src diff=reviewtext\n')
  write(repository, 'tracked.src', 'before\n')
  git(repository, ['add', '.gitattributes', 'tracked.src'])
  git(repository, ['commit', '--quiet', '-m', 'textconv fixture'])
  write(repository, 'tracked.src', 'after\n')
  write(repository, 'untracked.src', 'new content\n')

  const textconvProbe = spawnSync('git', ['diff', '--textconv', '--', 'tracked.src'], { cwd: repository })
  assert.equal(existsSync(marker), true, 'fixture must prove textconv is executable')
  rmSync(marker, { force: true })
  const externalDiffProbe = spawnSync('git', ['diff', '--ext-diff', '--', 'tracked.src'], { cwd: repository })
  assert.equal(existsSync(marker), true, 'fixture must prove external diff is executable')
  rmSync(marker, { force: true })

  const manifest = runHelper(t, repository)
  const patch = [
    readFileSync(layer(manifest, 'unstaged').patchPath, 'utf8'),
    readFileSync(layer(manifest, 'untracked').patchPath, 'utf8'),
  ].join('\n')

  assert.match(patch, /after/)
  assert.match(patch, /new content/)
  assert.equal(existsSync(marker), false)
})

test('security rule routes SQL injection patterns outside auth-named paths', (t) => {
  const repository = createRepository(t)
  write(
    repository,
    'src/services/search.ts',
    'export async function search(input) { return db.query("SELECT * FROM users WHERE name = \'" + input + "\'") }\n',
  )

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('security.md'))
  assert.ok(manifest.aiReviewRuleReasons.security.length > 0)
})

test('security rule routes SSRF and user-controlled URL request patterns', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/proxy.ts', 'export async function proxy(req) { return fetch(new URL(req.query.url)) }\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('security.md'))
})

test('security rule routes file-system path handling outside security-named paths', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/download.ts', 'return readFileSync(path.resolve(root, req.params.file))\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('security.md'))
})

test('performance rule routes awaited network calls inside loops', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/batch.ts', 'for (const user of users) { await fetchProfile(user.id) }\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('runtime_performance.md'))
})

test('product contract rule routes business service and lifecycle changes', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/services/order-service.ts', 'order.status = "completed"\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('product_contract.md'))
})

test('DevOps rule routes Flutter and Rust dependency lockfiles', (t) => {
  const repository = createRepository(t)
  write(repository, 'pubspec.lock', 'packages:\n  flutter:\n    version: "3.0.0"\n')
  write(repository, 'Cargo.lock', 'version = 4\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('devops.md'))
})

test('testing rule routes source code and test-file changes', (t) => {
  const repository = createRepository(t)
  write(repository, 'lib/app.dart', 'void main() {}\n')

  const manifest = runHelper(t, repository)

  assert.ok(manifest.aiReviewRules.includes('testing.md'))
  assert.ok(manifest.aiReviewRuleReasons.testing.length > 0)
})

test('manifest exposes per-layer patch coverage statistics', (t) => {
  const repository = createRepository(t)
  write(repository, 'src/app.ts', 'export const ready = true\n')

  const manifest = runHelper(t, repository)
  const untracked = layer(manifest, 'untracked')

  assert.equal(untracked.diffFileCount, 1)
  assert.equal(untracked.hunkCount, 1)
  assert.ok(untracked.patchBytes > 0)
})

test('supports explicit repository path when helper runs outside the repository', (t) => {
  const repository = createRepository(t)
  const outside = mkdtempSync(join(tmpdir(), 'code-review-outside-'))
  t.after(() => rmSync(outside, { force: true, recursive: true }))
  write(repository, 'src/app.ts', 'export const ok = true\n')
  const result = spawnSync(
    process.execPath,
    [scriptPath, '--repo', repository],
    { cwd: outside, encoding: 'utf8' },
  )

  assert.equal(result.status, 0, result.stderr)
  const manifestPath = result.stdout.trim()
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'))
  t.after(() => rmSync(manifest.tempDirectory, { force: true, recursive: true }))
  assert.equal(manifest.repositoryRoot, repository)
  assert.deepEqual(manifest.textFiles, ['src/app.ts'])
})

test('concurrent untracked diffs preserve order and all file contents across batches', (t) => {
  const repository = createRepository(t)
  const paths = Array.from({ length: 11 }, (_, index) => `src/file ${String(index).padStart(2, '0')}.js`)
  for (const [index, path] of paths.entries()) {
    write(repository, path, `export const value = ${index};\n`)
  }
  const manifest = runHelper(t, repository)
  const untracked = layer(manifest, 'untracked')
  const patch = readFileSync(untracked.patchPath, 'utf8')
  assert.deepEqual(untracked.paths, paths)
  assert.equal(manifest.addedLines, paths.length)
  let previousPosition = -1
  for (const [index, path] of paths.entries()) {
    const position = patch.indexOf(`diff --git a/${path} b/${path}`)
    assert.ok(position > previousPosition, `patch order for ${path}`)
    previousPosition = position
    assert.ok(patch.includes(`+export const value = ${index};\n`))
  }
})
