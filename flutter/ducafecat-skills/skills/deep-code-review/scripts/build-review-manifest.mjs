#!/usr/bin/env node

import { execFile, spawnSync } from 'node:child_process'
import { promisify } from 'node:util'
import {
  chmodSync,
  createReadStream,
  lstatSync,
  mkdtempSync,
  readFileSync,
  readlinkSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { basename, dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { devNull, tmpdir } from 'node:os'

const skillDirectory = dirname(dirname(fileURLToPath(import.meta.url)))
const aiRulesDirectory = join(
  skillDirectory,
  'references',
  'ai_review_rules',
)
const AI_REVIEW_RULE_ORDER = [
  'reviewer.md',
  'security.md',
  'architect.md',
  'runtime_performance.md',
  'devops.md',
  'product_contract.md',
  'testing.md',
]

const execFileAsync = promisify(execFile)
const UNTRACKED_DIFF_CONCURRENCY = 4

const TEXT_FILE_MODE = 0o600
const TEMP_DIR_MODE = 0o700

function fail(message) {
  process.stderr.write(`${message}\n`)
  process.exitCode = 1
}

function runGit(cwd, args, options = {}) {
  const result = spawnSync('git', args, {
    cwd,
    encoding: options.encoding ?? null,
    input: options.input,
    maxBuffer: 64 * 1024 * 1024,
  })
  const allowedCodes = options.allowedCodes ?? [0]

  if (result.error) throw result.error
  if (!allowedCodes.includes(result.status)) {
    const stderr = Buffer.isBuffer(result.stderr)
      ? result.stderr.toString('utf8').trim()
      : String(result.stderr ?? '').trim()
    throw new Error(stderr || `git ${args[0]} 执行失败（退出码 ${result.status}）`)
  }

  return result.stdout ?? Buffer.alloc(0)
}

async function runUntrackedDiff(root, path) {
  try {
    const { stdout } = await execFileAsync('git', [
      '--literal-pathspecs', 'diff', '--no-index', '--no-ext-diff',
      '--no-textconv', '--no-color', '--', devNull, path,
    ], { cwd: root, encoding: 'buffer', maxBuffer: 64 * 1024 * 1024 })
    return stdout
  } catch (error) {
    // git diff --no-index uses exit code 1 for a successful nonempty diff.
    if (error.code === 1) return error.stdout
    throw error
  }
}

function parseArgs(argv) {
  const options = { base: null, repo: process.cwd() }
  const seen = new Set()
  for (let index = 0; index < argv.length; index += 1) {
    const option = argv[index]
    const value = argv[index + 1]
    if (!value || value.startsWith('--')) {
      throw new Error(`参数 ${option} 缺少值`)
    }
    if (!['--base', '--repo'].includes(option) || seen.has(option)) {
      throw new Error('用法：build-review-manifest.mjs [--repo <path>] [--base <ref>]')
    }
    seen.add(option)
    if (option === '--base') {
      options.base = value
    } else if (option === '--repo') {
      options.repo = value
    } else {
      throw new Error('用法：build-review-manifest.mjs [--repo <path>] [--base <ref>]')
    }
    index += 1
  }
  return options
}

function splitNull(buffer) {
  const values = buffer.toString('utf8').split('\0')
  if (values.at(-1) === '') values.pop()
  return values
}

function unique(values) {
  return [...new Set(values)]
}

function parseNameStatus(buffer) {
  const fields = splitNull(buffer)
  const records = []

  for (let index = 0; index < fields.length; ) {
    const status = fields[index++]
    if (!status) continue
    if (status.startsWith('R') || status.startsWith('C')) {
      records.push({ status, paths: [fields[index++], fields[index++]] })
    } else {
      records.push({ status, paths: [fields[index++]] })
    }
  }

  return records
}

function parseNumstat(buffer) {
  const fields = splitNull(buffer)
  const records = []

  for (let index = 0; index < fields.length; index += 1) {
    const header = fields[index]
    const firstTab = header.indexOf('\t')
    const secondTab = header.indexOf('\t', firstTab + 1)
    if (firstTab === -1 || secondTab === -1) continue

    const addedRaw = header.slice(0, firstTab)
    const deletedRaw = header.slice(firstTab + 1, secondTab)
    let path = header.slice(secondTab + 1)
    let paths

    if (path === '') {
      const oldPath = fields[++index]
      const newPath = fields[++index]
      paths = [oldPath, newPath]
      path = newPath
    } else {
      paths = [path]
    }

    const binary = addedRaw === '-' || deletedRaw === '-'
    records.push({
      added: binary ? 0 : Number.parseInt(addedRaw, 10),
      binary,
      deleted: binary ? 0 : Number.parseInt(deletedRaw, 10),
      path,
      paths,
    })
  }

  return records
}

function isDocumentationPath(path) {
  const normalized = path.replaceAll('\\', '/').toLowerCase()
  return (
    normalized.endsWith('.md') ||
    normalized === 'docs' ||
    normalized.startsWith('docs/') ||
    normalized === '.docs' ||
    normalized.startsWith('.docs/')
  )
}

function isExcludedPath(path, ignored) {
  return ignored.has(path) || isDocumentationPath(path)
}

function ignoredPaths(root, paths) {
  const candidates = unique(paths)
  if (candidates.length === 0) return new Set()

  const output = runGit(
    root,
    ['check-ignore', '--stdin', '-z', '--no-index'],
    {
      allowedCodes: [0, 1],
      input: Buffer.from(`${candidates.join('\0')}\0`),
    },
  )
  return new Set(splitNull(output))
}

function layerArgs(kind, baseCommit) {
  if (kind === 'committed') return [baseCommit + '...HEAD']
  if (kind === 'staged') return ['--cached']
  return []
}

function collectTrackedLayer(root, kind, baseCommit, tempDirectory) {
  const scopeArgs = layerArgs(kind, baseCommit)
  const nameOutput = runGit(root, [
    '--literal-pathspecs',
    'diff',
    '--no-ext-diff',
    '--no-textconv',
    '--name-status',
    '-z',
    '-M',
    '-C',
    ...scopeArgs,
  ])
  const nameRecords = parseNameStatus(nameOutput)
  const ignored = ignoredPaths(root, nameRecords.flatMap((record) => record.paths))
  const keptRecords = nameRecords.filter(
    (record) => !record.paths.every((path) => isExcludedPath(path, ignored)),
  )
  const partialRenameRecords = keptRecords.filter(
    (record) =>
      record.paths.length === 2 &&
      record.paths.some((path) => isExcludedPath(path, ignored)),
  )
  const completeRecords = keptRecords.filter(
    (record) => !partialRenameRecords.includes(record),
  )
  const sections = [
    {
      detectRenames: true,
      paths: unique(completeRecords.flatMap((record) => record.paths)),
    },
    {
      detectRenames: false,
      paths: unique(partialRenameRecords.flatMap((record) =>
      record.paths.filter((path) => !isExcludedPath(path, ignored)),
      )),
    },
  ].filter((section) => section.paths.length > 0)
  const patchPath = join(tempDirectory, `${kind}.patch`)

  if (sections.length === 0) {
    writeFileSync(patchPath, '', { mode: TEXT_FILE_MODE })
    return {
      addedLines: 0,
      binaryFiles: [],
      deletedLines: 0,
      kind,
      patchPath,
      paths: [],
      textFiles: [],
      textRecords: [],
    }
  }

  const numstat = []
  const patches = []
  for (const section of sections) {
    const diffOptions = [
      '--literal-pathspecs',
      'diff',
      '--no-ext-diff',
      '--no-textconv',
      '--no-color',
      section.detectRenames ? '-M' : '--no-renames',
      ...(section.detectRenames ? ['-C'] : []),
      ...scopeArgs,
    ]
    const sectionNumstat = parseNumstat(runGit(root, [
      ...diffOptions,
      '--numstat',
      '-z',
      '--',
      ...section.paths,
    ]))
    numstat.push(...sectionNumstat)
    const sectionTextPaths = unique(
      sectionNumstat
        .filter((record) => !record.binary)
        .flatMap((record) => record.paths),
    )
    if (sectionTextPaths.length > 0) {
      patches.push(runGit(root, [...diffOptions, '--', ...sectionTextPaths]))
    }
  }
  const textRecords = numstat.filter((record) => !record.binary)
  const binaryRecords = numstat.filter((record) => record.binary)
  const textPaths = unique(textRecords.flatMap((record) => record.paths))

  writeFileSync(patchPath, Buffer.concat(patches), { mode: TEXT_FILE_MODE })
  return {
    addedLines: textRecords.reduce((sum, record) => sum + record.added, 0),
    binaryFiles: binaryRecords.map((record) => record.path),
    deletedLines: textRecords.reduce((sum, record) => sum + record.deleted, 0),
    kind,
    patchPath,
    paths: textPaths,
    textFiles: textRecords.map((record) => record.path),
    textRecords,
  }
}

async function runUntrackedNumstat(root, path) {
  try {
    const { stdout } = await execFileAsync('git', [
      '--literal-pathspecs', 'diff', '--no-index', '--numstat', '-z',
      '--no-ext-diff', '--no-textconv', '--no-color', '--', devNull, path,
    ], { cwd: root, encoding: 'buffer', maxBuffer: 64 * 1024 * 1024 })
    return stdout
  } catch (error) {
    // git diff --no-index uses exit code 1 for a successful nonempty diff.
    if (error.code === 1) return error.stdout
    throw error
  }
}

async function containsNulByte(path) {
  for await (const chunk of createReadStream(path)) {
    if (chunk.includes(0)) return true
  }
  return false
}

async function classifyUntrackedFile(root, path) {
  const absolutePath = resolve(root, path)
  const fileStat = lstatSync(absolutePath)
  if (!fileStat.isFile() && !fileStat.isSymbolicLink()) return null

  const numstat = parseNumstat(await runUntrackedNumstat(root, path))
  const binaryByGit = numstat.some((record) => record.binary)
  const binaryByContent = fileStat.isFile()
    ? await containsNulByte(absolutePath)
    : Buffer.from(readlinkSync(absolutePath)).includes(0)
  const binary = binaryByGit || binaryByContent
  const added = numstat.reduce((sum, record) => sum + record.added, 0)
  return { added, binary, path }
}

async function collectUntrackedLayer(root, tempDirectory) {
  const listed = splitNull(
    runGit(root, ['ls-files', '--others', '--exclude-standard', '-z']),
  )
  const ignored = ignoredPaths(root, listed)
  const candidates = listed.filter((path) => !isExcludedPath(path, ignored))
  const patchPath = join(tempDirectory, 'untracked.patch')
  const patches = []
  const textFiles = []
  const binaryFiles = []
  let addedLines = 0
  const classified = []

  for (let offset = 0; offset < candidates.length; offset += UNTRACKED_DIFF_CONCURRENCY) {
    const results = await Promise.allSettled(
      candidates.slice(offset, offset + UNTRACKED_DIFF_CONCURRENCY)
        .map((path) => classifyUntrackedFile(root, path)),
    )
    // Wait for the entire batch before throwing so cleanup cannot race active Git processes.
    const failure = results.find((result) => result.status === 'rejected')
    if (failure) throw failure.reason
    classified.push(...results.map((result) => result.value).filter(Boolean))
  }

  for (const record of classified) {
    if (record.binary) {
      binaryFiles.push(record.path)
      continue
    }
    textFiles.push(record.path)
    addedLines += record.added
  }

  for (let offset = 0; offset < textFiles.length; offset += UNTRACKED_DIFF_CONCURRENCY) {
    const results = await Promise.allSettled(
      textFiles.slice(offset, offset + UNTRACKED_DIFF_CONCURRENCY)
        .map((path) => runUntrackedDiff(root, path)),
    )
    // Wait for the entire batch before throwing so cleanup cannot race active Git processes.
    const failure = results.find((result) => result.status === 'rejected')
    if (failure) throw failure.reason
    patches.push(...results.map((result) => result.value))
  }

  writeFileSync(patchPath, Buffer.concat(patches), { mode: TEXT_FILE_MODE })
  return {
    addedLines,
    binaryFiles,
    deletedLines: 0,
    kind: 'untracked',
    patchPath,
    paths: textFiles,
    textFiles,
    textRecords: textFiles.map((path) => ({ added: null, deleted: 0, path, paths: [path] })),
  }
}

/** 任一正则命中即视为相关；路由宁可适度多加载规则，不以关键词命中直接产生 finding。 */
function matchesAny(text, patterns) {
  return patterns.some((pattern) => pattern.test(text))
}

function hasMultipleDirectories(textFiles) {
  return (
    new Set(textFiles.map((path) => dirname(path.replaceAll('\\', '/'))))
      .size >= 2
  )
}

function pathMatches(paths, pattern) {
  return paths.some((path) => pattern.test(path.replaceAll('\\', '/')))
}

const SOURCE_CODE_PATH = /\.(?:c|cc|cpp|cs|dart|ex|exs|erl|fs|fsx|go|groovy|graphql|gql|h|hpp|hs|java|js|jsx|kt|kts|lua|m|mm|mjs|cjs|php|pl|py|pyi|r|rb|rs|scala|sh|swift|ts|tsx|vb|vue|svelte|sql)$/i
const TEST_PATH = /(?:^|\/)(?:__tests__|tests?|specs?)(?:\/|$)|(?:^|[._-])(?:test|spec)(?:[._-]|$)/i

function buildRuleRouting(textFiles, layers) {
  const paths = textFiles.map((path) => path.replaceAll('\\', '/'))
  const patch = layers
    .map((layer) => readFileSync(layer.patchPath, 'utf8'))
    .join('\n')
  const haystack = `${paths.join('\n')}\n${patch}`
  const reasons = {
    reviewer: ['所有文本变更均执行通用正确性检查'],
  }
  const selected = new Set(['reviewer.md'])

  const securityPath = pathMatches(paths, /(?:^|\/)(?:auth|authentication|authorization|security|crypto|secrets?|credentials?|permissions?|rbac|acl|sessions?|tokens?)(?:\/|[._-]|$)/i)
  const securityCode = matchesAny(haystack, [
    /\b(?:oauth2?|oidc|jwt|saml|rbac|acl|csrf|cors|password|passwd|credential|secret|api[_-]?key|authorization|bearer|session|cookie|set-cookie|timingsafeequal|createhmac|createcipher|pbkdf2|bcrypt|scrypt)\b/i,
    /\b(?:select|insert\s+into|update\s+\w+\s+set|delete\s+from|union\s+select|drop\s+table)\b/i,
    /\b(?:queryRawUnsafe|\$queryRawUnsafe|executeRawUnsafe|\.raw\s*\(|\.query\s*\(|\.execute\s*\()/i,
    /\b(?:child_process|exec|execsync|execfile|execfilesync|spawn|spawnsync|subprocess|os\.system|shelljs|popen)\b/i,
    /\b(?:innerhtml|dangerouslysetinnerhtml|v-html|\{@html\}|document\.write|res\.redirect|redirect|sendfile|readFile|readFileSync|writeFile|writeFileSync|createReadStream|createWriteStream|multer|upload|download|path\.(?:join|resolve|normalize))\b/i,
    /\b(?:fetch|axios|https?\.request|request\s*\(|new\s+URL\s*\(|yaml\.load|pickle\.load|unserialize|ObjectInputStream)\b/i,
    /\b(?:tenantId|tenant_id|ownerId|owner_id|isOwner|isAdmin|authorize|canAccess|checkPermission|hasPermission|resourceId|resource_id)\b/i,
    /\b(?:eval|new\s+Function)\s*\(/i,
  ])
  if (securityPath || securityCode) {
    selected.add('security.md')
    reasons.security = [
      ...(securityPath ? ['变更路径涉及认证、授权、凭证或安全模块'] : []),
      ...(securityCode ? ['变更内容涉及敏感数据、解释器边界或安全敏感操作'] : []),
    ]
  }

  const architectPath = pathMatches(paths, /(?:^|\/)(?:shared|core|common|domain|packages|internal|platform|infrastructure)(?:\/|$)/i)
  const architectCode = matchesAny(haystack, [
    /\b(?:export\s+(?:default\s+)?(?:class|function|const|interface|type)|module\.exports|exports\.)/i,
    /\b(?:from|import)\s+['"][^'"]+['"]/i,
    /\b(?:interface|abstract\s+class|extends|implements)\s+/i,
  ])
  if (hasMultipleDirectories(paths) || architectPath || architectCode) {
    selected.add('architect.md')
    reasons.architect = [
      ...(hasMultipleDirectories(paths) ? ['变更跨越多个目录'] : []),
      ...(architectPath ? ['变更涉及共享、核心或基础模块'] : []),
      ...(architectCode ? ['变更涉及模块导出、依赖或抽象边界'] : []),
    ]
  }

  const performancePath = pathMatches(paths, /(?:^|\/)[^/]*(?:cache|mongo|redis|postgres|mysql|prisma|mongoose|database|repository|queue|worker|aggregate|pagination|cursor)[^/]*(?:\/|$)/i)
  const performanceCode = matchesAny(haystack, [
    /\bfor\s+await\b|\.map\s*\(\s*async\b|\.forEach\s*\(\s*async\b/i,
    /\bfor\s*\([^)]*\)\s*\{[\s\S]{0,1600}?\bawait\b/i,
    /\b(?:aggregate|findOne|findMany|findUnique|findFirst|queryRaw|executeRaw|createIndex|createIndexes|readFileSync|writeFileSync|execSync)\s*\(/i,
    /\b(?:fetch|axios|http\.request|https\.request)\s*\(/i,
    /\b(?:Promise\.all|Promise\.allSettled|p-limit|pMap|concurrency)\b/i,
    /\b(?:skip|limit|cursor|offset|orderBy|sort)\s*[:=(]/i,
  ])
  if (performancePath || performanceCode) {
    selected.add('runtime_performance.md')
    reasons.runtime_performance = [
      ...(performancePath ? ['变更路径涉及数据库、缓存、队列或分页模块'] : []),
      ...(performanceCode ? ['变更内容涉及循环等待、IO、查询、并发或分页操作'] : []),
    ]
  }

  const devopsPath = pathMatches(paths, /(?:^|\/)(?:\.github\/|\.gitlab\/|dockerfile(?:\.|$)|docker-compose|compose\.ya?ml|helm\/|k8s\/|kubernetes\/|terraform\/|nginx\/|systemd\/|\.env(?:\.|$)|deploy(?:ment)?\/|\.circleci\/|\.buildkite\/|jenkinsfile|makefile|wrangler\.|vercel\.|netlify\.)/i) ||
    pathMatches(paths, /(?:^|\/)(?:package\.json|package-lock\.json|npm-shrinkwrap\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|go\.mod|go\.sum|cargo\.toml|cargo\.lock|pubspec\.yaml|pubspec\.lock|composer\.json|composer\.lock|gemfile|gemfile\.lock|poetry\.lock|pyproject\.toml|requirements(?:[-_.].*)?\.txt|pipfile\.lock|uv\.lock|pom\.xml|build\.gradle(?:\.kts)?|settings\.gradle(?:\.kts)?|gradle\.properties|podfile\.lock|package\.resolved)$/i)
  const devopsCode = matchesAny(haystack, [
    /\b(?:process\.env|import\.meta\.env|dotenv|environment:|healthcheck:|restart:|depends_on:|image:|services:)\b/i,
    /\b(?:npm|pnpm|yarn|bun|pip|uv|poetry|cargo|go\s+mod|gradle|mvn)\s+(?:install|ci|build|test|deploy)\b/i,
  ])
  if (devopsPath || devopsCode) {
    selected.add('devops.md')
    reasons.devops = [
      ...(devopsPath ? ['变更涉及部署、CI/CD、环境或依赖清单'] : []),
      ...(devopsCode ? ['变更涉及运行环境、构建或部署配置'] : []),
    ]
  }

  const productPath = pathMatches(paths, /(?:^|\/)(?:commands?|routes?|apis?|handlers?|controllers?|graphql|openapi|swagger|schemas?|dtos?|pages?|views?|components?|cli|services?|usecases?|use-cases|domain|repositories?|models?|jobs?|consumers?|events?|webhooks?|notifications?|migrations?|exports?|reports?|integrations?)(?:\/|$)/i)
  const productCode = matchesAny(haystack, [
    /\b(?:status|state|lifecycle|create|update|delete|restore|expire|visibility|ownership|role|tenant|amount|currency|timezone|pagination|cursor|sort|filter|webhook|callback|idempot(?:ent|ency)|retry|notification|export|enum|default|errorCode|error_code)\b/i,
    /\b(?:app\.(?:get|post|put|patch|delete)|router\.|res\.status|openapi|swagger|process\.argv|commander|yargs)\b/i,
  ])
  if (productPath || productCode) {
    selected.add('product_contract.md')
    reasons.product_contract = [
      ...(productPath ? ['变更路径涉及业务服务、接口、状态或集成模块'] : []),
      ...(productCode ? ['变更内容涉及生命周期、权限、字段或外部可观察契约'] : []),
    ]
  }

  const testingPath = pathMatches(paths, TEST_PATH)
  const testingCode = paths.some((path) => SOURCE_CODE_PATH.test(path))
  if (testingPath || testingCode) {
    selected.add('testing.md')
    reasons.testing = [
      ...(testingPath ? ['变更涉及测试目录或测试文件'] : []),
      ...(testingCode ? ['变更涉及源代码，需要检查测试与回归覆盖'] : []),
    ]
  }

  const aiReviewRules = AI_REVIEW_RULE_ORDER.filter((name) => selected.has(name))
  return { aiReviewRules, reasons }
}

/** 按路径和 patch 选择 AI 规则，并写成单文件供 sub-agent 一次读取。 */
function writeAiReviewRules(textFiles, layers, tempDirectory) {
  if (textFiles.length === 0) {
    return { aiReviewRules: [], aiReviewRulesPath: null, aiReviewRuleReasons: {} }
  }

  const { aiReviewRules, reasons } = buildRuleRouting(textFiles, layers)
  const bundled = aiReviewRules
    .map((name) => {
      const content = readFileSync(join(aiRulesDirectory, name), 'utf8').trim()
      return `## 规则文件：${name}\n\n${content}\n`
    })
    .join('\n')
  const aiReviewRulesPath = join(tempDirectory, 'ai-review-rules.md')
  writeFileSync(aiReviewRulesPath, bundled, { mode: TEXT_FILE_MODE })
  return { aiReviewRules, aiReviewRulesPath, aiReviewRuleReasons: reasons }
}

function countPatchStats(patchPath) {
  const patchBuffer = readFileSync(patchPath)
  const patch = patchBuffer.toString('utf8')
  return {
    diffFileCount: (patch.match(/^diff --git /gm) ?? []).length,
    hunkCount: (patch.match(/^@@ /gm) ?? []).length,
    patchBytes: patchBuffer.length,
  }
}

function findStandardSources(root, changedFiles) {
  if (changedFiles.length === 0) return []
  const tracked = splitNull(runGit(root, ['ls-files', '-z']))
  const standardNames = new Set([
    'AGENTS.md',
    'CODING_STANDARDS.md',
    'CONTRIBUTING.md',
  ])
  const candidates = tracked.filter((path) => standardNames.has(basename(path)))
  const ignored = ignoredPaths(root, candidates)
  return candidates
    .filter((standardPath) => !ignored.has(standardPath))
    .filter((standardPath) => {
      try {
        return lstatSync(resolve(root, standardPath)).isFile()
      } catch {
        return false
      }
    })
    .filter((standardPath) => {
      const directory =
        dirname(standardPath) === '.' ? '' : `${dirname(standardPath)}/`
      return changedFiles.some(
        (path) => path === standardPath || path.startsWith(directory),
      )
    })
    .sort()
}

async function writeManifest(root, base, baseCommit, tempDirectory) {
  const layers = []
  if (baseCommit) {
    layers.push(collectTrackedLayer(root, 'committed', baseCommit, tempDirectory))
  }
  layers.push(collectTrackedLayer(root, 'staged', baseCommit, tempDirectory))
  layers.push(collectTrackedLayer(root, 'unstaged', baseCommit, tempDirectory))
  layers.push(await collectUntrackedLayer(root, tempDirectory))

  const textFiles = unique(layers.flatMap((layer) => layer.textFiles)).sort()
  const binaryFiles = unique(layers.flatMap((layer) => layer.binaryFiles)).sort()
  const addedLines = layers.reduce((sum, layer) => sum + layer.addedLines, 0)
  const deletedLines = layers.reduce((sum, layer) => sum + layer.deletedLines, 0)
  const changedLines = addedLines + deletedLines
  const commits = baseCommit
    ? runGit(root, ['log', `${baseCommit}..HEAD`, '--oneline'], { encoding: 'utf8' })
        .trim()
        .split('\n')
        .filter(Boolean)
    : []
  const { aiReviewRules, aiReviewRulesPath, aiReviewRuleReasons } = writeAiReviewRules(
    textFiles,
    layers,
    tempDirectory,
  )
  const manifestPath = join(tempDirectory, 'manifest.json')
  const manifest = {
    version: 2,
    repositoryRoot: root,
    tempDirectory,
    mode: baseCommit ? 'fixed-point' : 'working-tree',
    base,
    baseCommit,
    commits,
    textFiles,
    textFileCount: textFiles.length,
    binaryFiles,
    addedLines,
    deletedLines,
    changedLines,
    sizeEligibleForLightReview: textFiles.length <= 2 && changedLines <= 50,
    standardSources: findStandardSources(root, textFiles),
    aiReviewRules,
    aiReviewRulesPath,
    aiReviewRuleReasons,
    layers: layers.map((layer) => ({
      kind: layer.kind,
      patchPath: layer.patchPath,
      paths: layer.paths,
      addedLines: layer.addedLines,
      deletedLines: layer.deletedLines,
      ...countPatchStats(layer.patchPath),
    })),
  }

  writeFileSync(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`, {
    mode: TEXT_FILE_MODE,
  })
  return manifestPath
}

let tempDirectory = null

try {
  const { base, repo } = parseArgs(process.argv.slice(2))
  const repositoryPath = resolve(repo)
  const root = runGit(repositoryPath, ['rev-parse', '--show-toplevel'], {
    encoding: 'utf8',
  }).trim()
  let baseCommit = null
  if (base) {
    baseCommit = runGit(
      root,
      ['rev-parse', '--verify', '--end-of-options', `${base}^{commit}`],
      { encoding: 'utf8' },
    ).trim()
  }

  tempDirectory = mkdtempSync(join(tmpdir(), 'code-review-'))
  chmodSync(tempDirectory, TEMP_DIR_MODE)
  const manifestPath = await writeManifest(root, base, baseCommit, tempDirectory)
  process.stdout.write(`${manifestPath}\n`)
} catch (error) {
  if (tempDirectory) rmSync(tempDirectory, { force: true, recursive: true })
  fail(error instanceof Error ? error.message : String(error))
}
