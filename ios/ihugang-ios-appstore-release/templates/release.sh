#!/usr/bin/env bash
# iOS / macOS 一键发版通用脚本：
#   bump → push tag → 等 CI → 等 ASC build → 建版本/拷元数据 → What's New → validate → 提审
# 项目特有参数全部在 scripts/release.config.sh，复用到其他项目时只改 config 不改本文件。
#
# 用法：
#   ./scripts/release.sh --check                      # 环境自检 + 交互引导（含 APP_ID ↔ bundle id 强校验）
#   ./scripts/release.sh 1.20                         # 完整跑（build 号自动 = max(本地, ASC) + 1）
#   ./scripts/release.sh 1.20 --from stage            # 从某阶段续跑（bump|push|ci|build|stage|notes|submit）
#   ./scripts/release.sh 1.20 --through notes         # 执行到指定阶段为止（不提审）
#   ./scripts/release.sh 1.20 --stop-before-submit    # 等同 --through notes
#   ./scripts/release.sh 1.20 --dry-run               # 只打印计划，不做任何修改
#   ./scripts/release.sh 1.20 --yes                   # 非交互：所有确认按推荐项自动放行（CI/agent 用）
#   ./scripts/release.sh 1.20 --quiet                 # 安静 CI 轮询（单行输出，不刷屏）
#   ./scripts/release.sh 1.20 --strict                # warning 也阻塞提审
#   ./scripts/release.sh 1.20 --allow-dirty-pbxproj   # pbxproj 有预存改动时放行（仅暂存版本号）
#   ./scripts/release.sh 1.20 --allow-stale-release-notes zh-Hans  # 允许某语言沿用旧文案
#   ./scripts/release.sh --doctor-project              # 只读诊断项目配置健康度（不修改任何文件）
#   ./scripts/release.sh --reconcile [VERSION]       # 检查中断的提审状态，确认或重试
#   ./scripts/release.sh --watch-submission [SID]     # 提审后轮询审核状态，终态本地通知 + webhook
#   ./scripts/release.sh --gen-export-plist [method]  # 生成 ExportOptions.plist
#
# What's New 文案（升级版提审前必须存在，占位内容会被拒绝执行）：
#   release-notes/<版本>/<locale>.txt（locale 由 config 的 LOCALES 决定）
#
# 依赖：git、gh（已登录）、asc（已 asc auth login）、python3

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

# ---------- 输出语言 / output language ----------
# RELEASE_LANG=zh|en 显式指定；缺省跟随用户环境（$LC_ALL/$LANG 以 zh 开头 → 中文，其余英文）
case "${RELEASE_LANG:-${LC_ALL:-${LANG:-}}}" in
   zh*) RELEASE_LANG=zh ;;
   *)   RELEASE_LANG=en ;;
esac
export RELEASE_LANG               # 内嵌 python 也按它选语言
# t "中文" "English"：所有用户可见文案的双语出口
t() { if [[ "$RELEASE_LANG" == zh ]]; then printf '%s' "$1"; else printf '%s' "$2"; fi; }

# ---------- 加载项目配置 ----------
CONFIG="${RELEASE_CONFIG:-scripts/release.config.sh}"
[[ -f "$CONFIG" ]] || { echo "$(t "缺少配置文件 ${CONFIG}，请参照模板创建（定义 APP_ID/PBXPROJ/LOCALES 等）" "Missing config file ${CONFIG}; create it from the template (define APP_ID/PBXPROJ/LOCALES etc.)")" >&2; exit 1; }
# shellcheck disable=SC1090
source "$CONFIG"
: "${APP_ID:?$(t "${CONFIG} 缺少 APP_ID" "APP_ID missing in ${CONFIG}")}" "${PBXPROJ:?$(t "${CONFIG} 缺少 PBXPROJ" "PBXPROJ missing in ${CONFIG}")}"
PLATFORM="${PLATFORM:-IOS}"
TAG_PREFIX="${TAG_PREFIX:-ios-v}"
WORKFLOW_FILE="${WORKFLOW_FILE:-ios-release.yml}"
MAIN_BRANCH="${MAIN_BRANCH:-$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's|^origin/||' || echo main)}"
ASC_KEY_HINT="${ASC_KEY_HINT:-}"
BUNDLE_ID="${BUNDLE_ID:-}"                       # 留空则从 pbxproj 推断（取最短的一个，即主 App）
DEVELOPMENT_TEAM="${DEVELOPMENT_TEAM:-}"
EXPORT_METHOD="${EXPORT_METHOD:-app-store-connect}"
NOTIFY_WEBHOOK="${NOTIFY_WEBHOOK:-}"             # Slack/钉钉/飞书 incoming webhook，可留空
WATCH_INTERVAL_MIN="${WATCH_INTERVAL_MIN:-15}"
STATE_DIR="${STATE_DIR:-.release}"               # 本次发版的运行态（run id / 中间 json），自带 .gitignore
[[ -n "${LOCALES+x}" ]] || LOCALES=(en-US)
[[ -f "$PBXPROJ" ]] || { echo "$(t "config 的 PBXPROJ 不存在: ${PBXPROJ}" "PBXPROJ from config does not exist: ${PBXPROJ}")" >&2; exit 1; }

# ---------- 参数解析 ----------
MODE="release"; VERSION=""; WATCH_ID=""
case "${1:-}" in
   --check)             MODE="check"; shift ;;
   --reconcile)         MODE="reconcile"; shift
                        if [[ -n "${1:-}" && "${1:-}" != --* ]]; then VERSION="$1"; shift; fi ;;
   --doctor-project)  MODE="doctor"; shift ;;
   --watch-submission)  MODE="watch"; shift
                        if [[ -n "${1:-}" && "${1:-}" != --* ]]; then WATCH_ID="$1"; shift; fi ;;
   --gen-export-plist)  MODE="export-plist"; shift
                        if [[ -n "${1:-}" && "${1:-}" != --* ]]; then EXPORT_METHOD="$1"; shift; fi ;;
   "")  echo "$(t "用法" "Usage"): release.sh --check | release.sh --doctor-project | release.sh <marketing_version> [--from PHASE] [--through PHASE] [--dry-run] [--yes] [--quiet] [--strict] [--allow-dirty-pbxproj] [--allow-stale-release-notes <locale>] [--stop-before-submit] | release.sh --reconcile [VERSION]" >&2; exit 2 ;;
   -*)  echo "$(t "未知参数" "Unknown option"): $1" >&2; exit 2 ;;
   *)   VERSION="$1"; shift ;;
esac
FROM="bump"; DRY_RUN=0; ASSUME_YES=0; ALLOW_DIRTY_PBXPROJ=0; QUIET=0; STRICT=0
THROUGH=""; ALLOW_STALE_LOCALES=()
while [[ $# -gt 0 ]]; do
   case "$1" in
      --from) FROM="$2"; shift 2 ;;
      --dry-run) DRY_RUN=1; shift ;;
      --yes|-y) ASSUME_YES=1; shift ;;
      --allow-dirty-pbxproj) ALLOW_DIRTY_PBXPROJ=1; shift ;;
      --allow-stale-release-notes) ALLOW_STALE_LOCALES+=("$2"); shift 2 ;;
      --through) THROUGH="$2"; shift 2 ;;
      --stop-before-submit) THROUGH="notes"; shift ;;
      --quiet) QUIET=1; shift ;;
      --strict) STRICT=1; shift ;;
      *) echo "$(t "未知参数" "Unknown option"): $1" >&2; exit 2 ;;
   esac
done

PHASES=(bump push ci build stage notes submit)
phase_index() { local i; for i in "${!PHASES[@]}"; do [[ "${PHASES[$i]}" == "$1" ]] && echo "$i" && return; done; echo "-1"; }
START_IDX=$(phase_index "$FROM")
[[ "$START_IDX" == "-1" ]] && { echo "$(t "未知阶段: ${FROM}（可选: ${PHASES[*]}）" "Unknown phase: ${FROM} (choose from: ${PHASES[*]})")" >&2; exit 2; }
THROUGH_IDX=${#PHASES[@]}
if [[ -n "$THROUGH" ]]; then
   THROUGH_IDX=$(phase_index "$THROUGH")
   [[ "$THROUGH_IDX" == "-1" ]] && { echo "$(t "未知阶段: ${THROUGH}（可选: ${PHASES[*]}）" "Unknown phase: ${THROUGH} (choose from: ${PHASES[*]})")" >&2; exit 2; }
   THROUGH_IDX=$((THROUGH_IDX + 1))
fi
should_run() { local i; i=$(phase_index "$1"); [[ $i -ge $START_IDX && $i -lt $THROUGH_IDX ]]; }

# 颜色只在 tty 上输出：重定向到文件 / agent 管道时不写 ANSI 码（NO_COLOR=1 可强制关闭）
if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
   C_HL=$'\033[1;36m'; C_ERR=$'\033[1;31m'; C_RED=$'\033[31m'; C_YEL=$'\033[33m'; C_GRN=$'\033[32m'; C_OFF=$'\033[0m'
else
   C_HL=""; C_ERR=""; C_RED=""; C_YEL=""; C_GRN=""; C_OFF=""
fi
log()  { printf '\n%s[release] %s%s\n' "$C_HL" "$*" "$C_OFF"; }
die()  { printf '%s[release] %s%s\n' "$C_ERR" "$*" "$C_OFF" >&2; exit 1; }
warn() { printf '  %s⚠️  %s%s\n' "$C_YEL" "$*" "$C_OFF"; }
ok()   { printf '  %s✓%s %s\n' "$C_GRN" "$C_OFF" "$*"; }
json() { python3 -c "import json,sys;d=json.load(sys.stdin);$1"; }

# 询问确认：--yes 直接放行；非交互终端（CI）视为拒绝，由调用方 die 并打印手动命令
ask() {
   [[ $ASSUME_YES == 1 ]] && { printf '  → %s [%s]\n' "$1" "$(t "自动 yes" "auto-yes")"; return 0; }
   [[ -t 0 ]] || return 1
   local a; read -r -p "  ${1} [y/N] " a
   [[ "$a" == "y" || "$a" == "Y" || "$a" == "yes" ]]
}

# F7: --doctor-project 和 --check 是只读模式，不创建状态目录
if [[ "$MODE" != "doctor" && "$MODE" != "check" ]]; then
   mkdir -p "$STATE_DIR"
   [[ -f "${STATE_DIR}/.gitignore" ]] || printf '*\n' > "${STATE_DIR}/.gitignore"
fi
# P2-1: 运行时不修改项目 .gitignore — 只在安装时建议添加
# P2-2: 检查 .asc/release/ 是否已被忽略（只读检查，不修改）
if [[ -f .gitignore ]]; then
   if ! grep -qxF '.asc/release/' .gitignore 2>/dev/null; then
      warn "$(t "建议在 .gitignore 中添加 .asc/release/（运行时不自动修改）" "Consider adding .asc/release/ to .gitignore (not auto-modified at runtime)")"
   fi
fi

# ---------- 项目侧解析（bundle id / 版本号矩阵） ----------
project_bundle_id() {
   [[ -n "$BUNDLE_ID" ]] && { printf '%s\n' "$BUNDLE_ID"; return 0; }
   python3 - "$PBXPROJ" <<'PY'
import re, sys
src = open(sys.argv[1], encoding='utf-8', errors='ignore').read()
ids = set()
for m in re.finditer(r'PRODUCT_BUNDLE_IDENTIFIER\s*=\s*"?([^";\n]+)"?\s*;', src):
    v = m.group(1).strip()
    if v and '$(' not in v:
        ids.add(v)
if not ids:
    sys.exit(1)
# 主 App 的 bundle id 是各 extension（.widget/.intents）的前缀，取最短即主 App
print(sorted(ids, key=lambda s: (len(s), s))[0])
PY
}

# 打印 pbxproj 里每个 build configuration 的版本号，$1/$2 给出期望值时不一致项标 ⚠️ 并返回非零
version_matrix() {
   python3 - "$PBXPROJ" "${1:-}" "${2:-}" <<'PY'
import os, re, sys
path, want_mkt, want_build = sys.argv[1], sys.argv[2], sys.argv[3]
zh = os.environ.get('RELEASE_LANG') == 'zh'
src = open(path, encoding='utf-8', errors='ignore').read()
chunks = src.split('isa = XCBuildConfiguration;')[1:]
rows, bad = [], False
def pick(chunk, key):
    m = re.search(key + r'\s*=\s*"?([^";\n]+)"?\s*;', chunk)
    return m.group(1).strip() if m else ''
for c in chunks:
    mkt = pick(c, 'MARKETING_VERSION')
    bld = pick(c, 'CURRENT_PROJECT_VERSION')
    if not mkt and not bld:
        continue
    target = pick(c, 'PRODUCT_BUNDLE_IDENTIFIER') or '(project level)'
    conf = pick(c, r'\n\s*name')
    flag = ''
    if want_mkt and mkt and mkt != want_mkt:
        flag, bad = ('⚠️ MARKETING 未同步' if zh else '⚠️ MARKETING out of sync'), True
    if want_build and bld and bld != want_build:
        flag, bad = (flag + (' ⚠️ BUILD 未同步' if zh else ' ⚠️ BUILD out of sync')).strip(), True
    rows.append((target, conf, mkt or '-', bld or '-', flag or '✅'))
w = max([len(r[0]) for r in rows] or [10])
for t, conf, mkt, bld, flag in rows:
    print('    %-*s %-9s MARKETING=%-8s BUILD=%-5s %s' % (w, t, conf, mkt, bld, flag))
sys.exit(1 if bad else 0)
PY
}

# 主 App 当前版本号（按 bundle id 命中主 App 的 configuration；取不到则退回首个出现值）
current_versions() {
   python3 - "$PBXPROJ" "$(project_bundle_id || true)" <<'PY'
import re, sys
path, main_bid = sys.argv[1], sys.argv[2]
src = open(path, encoding='utf-8', errors='ignore').read()
def pick(chunk, key):
    m = re.search(key + r'\s*=\s*"?([^";\n]+)"?\s*;', chunk)
    return m.group(1).strip() if m else ''
mkt = bld = ''
builds = []
for c in src.split('isa = XCBuildConfiguration;')[1:]:
    m, b = pick(c, 'MARKETING_VERSION'), pick(c, 'CURRENT_PROJECT_VERSION')
    if b.isdigit():
        builds.append(int(b))
    if main_bid and pick(c, 'PRODUCT_BUNDLE_IDENTIFIER') == main_bid:
        mkt = mkt or m
        bld = bld or b
    if not main_bid:
        mkt = mkt or m
        bld = bld or b
if not mkt:
    m = re.search(r'MARKETING_VERSION\s*=\s*([^;\n]+);', src)
    mkt = m.group(1).strip() if m else ''
# build 号取全项目最大值 +1 的基准，避免某个 target 落后导致回退
print(mkt)
print(max(builds) if builds else (bld or 0))
PY
}

# ---------- ASC 侧解析 ----------
VERSIONS_TSV=""
load_versions() {
   VERSIONS_TSV=$(asc versions list --app "$APP_ID" --platform "$PLATFORM" --limit 50 --output json | python3 -c "
import json,sys
d=json.load(sys.stdin)
for x in d.get('data', d if isinstance(d,list) else []):
    a=x.get('attributes',{})
    print('\t'.join([a.get('versionString') or '',
                     a.get('appVersionState') or a.get('appStoreState') or '',
                     x.get('id') or '',
                     a.get('createdDate') or '']))")
}
v_state() { printf '%s\n' "$VERSIONS_TSV" | awk -F'\t' -v v="$1" '$1==v{print $2; exit}'; }
v_id()    { printf '%s\n' "$VERSIONS_TSV" | awk -F'\t' -v v="$1" '$1==v{print $3; exit}'; }
# 已上架版本（新旧 API 两种状态名都认）
live_version() { printf '%s\n' "$VERSIONS_TSV" | awk -F'\t' '$2=="READY_FOR_SALE"||$2=="READY_FOR_DISTRIBUTION"{print $1; exit}'; }
# 可就地改版本号的草稿（只认 PREPARE_FOR_SUBMISSION，最安全）
draft_row() { printf '%s\n' "$VERSIONS_TSV" | awk -F'\t' -v v="$1" '$2=="PREPARE_FOR_SUBMISSION" && $1!=v {print; exit}'; }

# 元数据拷贝源：期望值精确命中 → 归一化命中（1.00 ≡ 1.0）→ 线上版本 → 最近创建的版本
resolve_copy_source() {
   VERSIONS_TSV="$VERSIONS_TSV" python3 - "${1:-}" "${2:-}" <<'PY'
import os, re, sys
want, exclude = sys.argv[1], sys.argv[2]
rows = [l.split('\t') for l in os.environ.get('VERSIONS_TSV', '').splitlines() if l.strip()]
def norm(v):
    parts = [p for p in re.split(r'[._\-]', v.strip()) if p != '']
    out = [int(p) if p.isdigit() else p for p in parts]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return tuple(out)
cand = [r for r in rows if r[0] != exclude]
if want:
    for r in cand:
        if r[0] == want:
            print(r[0]); raise SystemExit
    for r in cand:
        if norm(r[0]) == norm(want):
            print(r[0]); raise SystemExit
for r in cand:
    if r[1] in ('READY_FOR_SALE', 'READY_FOR_DISTRIBUTION'):
        print(r[0]); raise SystemExit
cand.sort(key=lambda r: r[3] if len(r) > 3 else '', reverse=True)
print(cand[0][0] if cand else '')
PY
}

# ---------- APP_ID ↔ bundle id 强校验（防止把版本写到别的 App 上） ----------
verify_app_identity() {
   local interactive="${1:-0}" bid out expect_id expect_name
   bid="$(project_bundle_id || true)"
   if [[ -z "$bid" ]]; then
      die "$(t "pbxproj 未解析出 PRODUCT_BUNDLE_IDENTIFIER，无法校验 APP_ID 对齐（请在 config 显式设 BUNDLE_ID）" "Could not parse PRODUCT_BUNDLE_IDENTIFIER from pbxproj; cannot verify APP_ID alignment (set BUNDLE_ID in config explicitly)")"
   fi
   out=$(asc apps list --bundle-id "$bid" --output json 2>/dev/null) || {
      die "$(t "asc apps list 查询失败，无法校验 APP_ID 对齐（fail-closed）" "asc apps list query failed; cannot verify APP_ID alignment (fail-closed)")"; }
   expect_id=$(printf '%s' "$out"   | json "a=d.get('data',[]);print(a[0]['id'] if a else '')")
   expect_name=$(printf '%s' "$out" | json "a=d.get('data',[]);print(a[0]['attributes'].get('name','') if a else '')")
   if [[ -z "$expect_id" ]]; then
      die "$(t "bundle id ${bid} 在当前 asc 账号下找不到对应 App。核对：① asc auth 用的 key 是否属于该 App 所在团队 ② 该 bundle id 是否已在 ASC 建好 App 记录" "No app found for bundle id ${bid} under the current asc account. Check: 1) the asc auth key belongs to the app's team 2) an app record exists on ASC for this bundle id")"
   fi
   if [[ "$expect_id" == "$APP_ID" ]]; then
      ok "$(t "APP_ID ${APP_ID} ↔ ${bid}（${expect_name}）已对齐" "APP_ID ${APP_ID} <-> ${bid} (${expect_name}) aligned")"
      return 0
   fi
   printf '  %s✗ %s%s\n' "$C_ERR" "$(t "APP_ID 与项目 bundle id 不一致——继续跑会把版本和 What's New 写到别的 App 上" "APP_ID does not match the project bundle id -- continuing would write the version and What's New to a different app")" "$C_OFF"
   printf '      pbxproj bundle id : %s\n      config APP_ID     : %s  %s\n      %s : %s（%s）\n' \
      "$bid" "$APP_ID" "$(t "← 错" "<- wrong")" "$(t "正确 APP_ID       " "correct APP_ID    ")" "$expect_id" "$expect_name"
   if [[ "$interactive" == 1 || $ASSUME_YES == 1 ]] && ask "$(t "自动把 ${CONFIG} 的 APP_ID 改成 ${expect_id}？" "Update APP_ID in ${CONFIG} to ${expect_id} automatically?")"; then
      python3 - "$CONFIG" "$expect_id" <<'PY'
import re, sys
path, new = sys.argv[1], sys.argv[2]
s = open(path, encoding='utf-8').read()
s2, n = re.subn(r'(?m)^(\s*APP_ID\s*=\s*)("[^"]*"|\S+)', lambda m: m.group(1) + '"%s"' % new, s, count=1)
if n == 0:
    sys.exit(1)
open(path, 'w', encoding='utf-8').write(s2)
PY
      APP_ID="$expect_id"
      ok "$(t "已更新 ${CONFIG}：APP_ID=${APP_ID}" "Updated ${CONFIG}: APP_ID=${APP_ID}")"
      return 0
   fi
   die "$(t "请把 ${CONFIG} 的 APP_ID 改为 ${expect_id} 后重试（或跑 ./scripts/release.sh --check 自动对齐）" "Change APP_ID in ${CONFIG} to ${expect_id} and retry (or run ./scripts/release.sh --check to auto-fix)")"
}

# ---------- preflight：检查并引导建立 GitHub / asc 所需参数 ----------
preflight() {
   local interactive="${1:-0}" missing=0
   _need() { printf '  %s✗%s %s\n    ↳ %s: %s\n' "$C_RED" "$C_OFF" "$1" "$(t "建立方法" "How to fix")" "$2"; missing=1; }

   # 脚本依赖 BSD sed / osascript / Keychain，只支持 macOS（Linux 上 sed -i '' 会改坏 pbxproj）
   [[ "$(uname -s)" == "Darwin" ]] || die "$(t "本脚本仅支持 macOS（依赖 BSD sed / osascript / Keychain）" "This script supports macOS only (relies on BSD sed / osascript / Keychain)")"

   command -v git     >/dev/null && ok "$(t "git 已安装" "git installed")"   || _need "$(t "git 未安装" "git not installed")" "xcode-select --install"
   command -v gh      >/dev/null && ok "$(t "gh 已安装" "gh installed")"    || _need "$(t "gh 未安装" "gh not installed")" "brew install gh"
   command -v asc     >/dev/null && ok "$(t "asc 已安装" "asc installed")"   || _need "$(t "asc 未安装" "asc not installed")" "brew install asc"
   command -v python3 >/dev/null && ok "$(t "python3 可用" "python3 available")" || _need "$(t "python3 缺失" "python3 missing")" "xcode-select --install"
   # gh/asc 缺失且 brew 也没有时，上面的 brew install 提示无法执行，先给 Homebrew 安装入口
   if ! command -v brew >/dev/null && { ! command -v gh >/dev/null || ! command -v asc >/dev/null; }; then
      printf '    %s\n' "$(t "未检测到 Homebrew，先装它：https://brew.sh" "Homebrew not found; install it first: https://brew.sh")"
   fi

   if command -v gh >/dev/null; then
      if gh auth status >/dev/null 2>&1; then
         ok "$(t "gh 已登录" "gh authenticated")"
      elif [[ $interactive == 1 ]]; then
         echo "  → $(t "gh 未登录，启动交互式登录…" "gh not logged in, starting interactive login...")"; gh auth login && ok "$(t "gh 登录成功" "gh login succeeded")" || missing=1
      else
         _need "$(t "gh 未登录" "gh not logged in")" "gh auth login"
      fi

      [[ -f ".github/workflows/${WORKFLOW_FILE}" ]] && ok "$(t "workflow ${WORKFLOW_FILE} 存在" "workflow ${WORKFLOW_FILE} present")" \
         || _need "$(t "缺少 .github/workflows/${WORKFLOW_FILE}" "Missing .github/workflows/${WORKFLOW_FILE}")" "$(t "拷入编译上传 workflow 后按项目改 scheme/签名（config 可改 WORKFLOW_FILE）" "Copy in the build-and-upload workflow and edit scheme/signing for this project (WORKFLOW_FILE is configurable)")"

      # 必需 secret：ASC API 私钥（.p8 的 base64，CI 用它上传 ASC）
      if gh secret list 2>/dev/null | grep -q 'ASC_API_KEY_P8'; then
         ok "$(t "GitHub secret ASC_API_KEY_P8 已配置" "GitHub secret ASC_API_KEY_P8 configured")"
      elif [[ $interactive == 1 ]]; then
         printf '  %s✗%s %s\n' "$C_RED" "$C_OFF" "$(t "缺少 GitHub secret ASC_API_KEY_P8（App Store Connect API 私钥 .p8 的 base64）" "Missing GitHub secret ASC_API_KEY_P8 (base64 of the App Store Connect API private key .p8)")"
         printf '    %s\n' "$(t "私钥在 ASC → 用户和访问 → 集成 → API 密钥生成${ASC_KEY_HINT:+（${ASC_KEY_HINT}）}，仅能下载一次" "Generate the key in ASC -> Users and Access -> Integrations -> API Keys${ASC_KEY_HINT:+ ($ASC_KEY_HINT)}; it can only be downloaded once")"
         read -r -p "    $(t "输入本地 .p8 文件路径自动配置（回车跳过）" "Enter local .p8 file path to configure automatically (Enter to skip)"): " P8
         if [[ -n "${P8:-}" && -f "$P8" ]]; then
            base64 -i "$P8" | tr -d '\n' | gh secret set ASC_API_KEY_P8 && ok "$(t "已写入 secret ASC_API_KEY_P8" "Secret ASC_API_KEY_P8 written")" || missing=1
         else
            _need "$(t "ASC_API_KEY_P8 仍未配置" "ASC_API_KEY_P8 still not configured")" "base64 -i /path/to/AuthKey_XXXX.p8 | tr -d '\\n' | gh secret set ASC_API_KEY_P8"
         fi
      else
         _need "$(t "缺少 GitHub secret ASC_API_KEY_P8" "Missing GitHub secret ASC_API_KEY_P8")" "$(t "base64 -i /path/to/AuthKey_XXXX.p8 | tr -d '\\n' | gh secret set ASC_API_KEY_P8（或 ./scripts/release.sh --check 交互式配置）" "base64 -i /path/to/AuthKey_XXXX.p8 | tr -d '\\n' | gh secret set ASC_API_KEY_P8 (or run ./scripts/release.sh --check for interactive setup)")"
      fi

      if gh variable list 2>/dev/null | grep -q 'XCODE_VERSION'; then
         ok "$(t "GitHub variable XCODE_VERSION 已设置（可选）" "GitHub variable XCODE_VERSION set (optional)")"
      else
         printf '  · %s\n' "$(t "XCODE_VERSION 未设置（可选，缺省用 runner 最新 Xcode；需要时: gh variable set XCODE_VERSION --body \"26.0\"）" "XCODE_VERSION not set (optional; defaults to the newest Xcode on the runner; set with: gh variable set XCODE_VERSION --body \"26.0\")")"
      fi
   fi

   if command -v asc >/dev/null; then
      # 能力探测：旧版 asc 缺 release/localizations/validate/submit 等子命令，不提前查会跑到中途才报错
      ASC_VER=$(asc --version 2>/dev/null | awk 'NR==1{print $1}' || echo "?")
      ASC_MISS=""
      for c in release localizations validate submit; do
         asc "$c" --help >/dev/null 2>&1 || ASC_MISS="${ASC_MISS} $c"
      done
      if [[ -z "$ASC_MISS" ]]; then
         ok "$(t "asc ${ASC_VER} 具备所需子命令" "asc ${ASC_VER} has all required subcommands")"
      else
         _need "$(t "asc ${ASC_VER} 版本过旧，缺子命令:${ASC_MISS}" "asc ${ASC_VER} is too old; missing subcommands:${ASC_MISS}")" "brew upgrade asc"
      fi
      if asc auth status >/dev/null 2>&1; then
         ok "$(t "asc 已认证（本地建版本/提审用）" "asc authenticated (used locally for staging/submitting)")"
      elif [[ $interactive == 1 ]]; then
         echo "  → $(t "asc 未认证，启动登录${ASC_KEY_HINT:+（${ASC_KEY_HINT}）}…" "asc not authenticated, starting login${ASC_KEY_HINT:+ ($ASC_KEY_HINT)}...")"
         asc auth login && ok "$(t "asc 认证成功" "asc authentication succeeded")" || missing=1
      else
         _need "$(t "asc 未认证" "asc not authenticated")" "asc auth login${ASC_KEY_HINT:+（${ASC_KEY_HINT}）}"
      fi

      # P2-3: 用真实只读 API 查询替代纯 auth status，区分凭据/网络/权限问题
      if asc auth status >/dev/null 2>&1; then
         local api_ok=0 api_err=""
         if api_out=$(asc apps list --bundle-id "$(project_bundle_id || true)" --output json 2>&1); then
            api_ok=1
         else
            api_err="$api_out"
         fi
         if [[ $api_ok == 1 ]]; then
            ok "$(t "asc API 查询正常（apps list 可用）" "asc API query OK (apps list works)")"
         else
            case "$api_err" in
               *401*|*403*|*unauthorized*|*forbidden*)
                  _need "$(t "asc API 凭据无效或权限不足" "asc API credentials invalid or insufficient permissions")" "$(t "检查 API Key 是否过期/被撤销，或联系 Account Holder 确认权限" "Check if API Key expired/revoked, or contact Account Holder for permissions")" ;;
               *timeout*|*connection*|*network*|*resolve*)
                  _need "$(t "asc API 网络问题" "asc API network issue")" "$(t "检查网络连接和代理设置" "Check network connection and proxy settings")" ;;
               *)
                  _need "$(t "asc API 查询返回异常（auth status 正常但 apps list 失败）：${api_err:0:100}" "asc API query returned an error (auth status OK but apps list failed): ${api_err:0:100}")" "$(t "确认 asc CLI 版本和 API Key 配置正确" "Verify asc CLI version and API Key configuration")" ;;
            esac
         fi
      fi

      if asc auth status >/dev/null 2>&1; then
         verify_app_identity "$interactive"
         # 分发证书：Automatic signing 首次在 CI 上创建证书容易卡 archive，先给出提示
         local ndist
         ndist=$(asc certificates list --output json 2>/dev/null | json "
import re
ct=[x['attributes'].get('certificateType','') for x in d.get('data',[])]
print(len([c for c in ct if 'DISTRIBUTION' in c]))" 2>/dev/null || echo 0)
         if [[ "${ndist:-0}" -ge 1 ]]; then
            ok "$(t "分发证书 ${ndist} 张（Automatic signing 可复用）" "${ndist} distribution certificate(s) (reusable by Automatic signing)")"
         else
            warn "$(t "账号下没有分发证书：全新项目首次 CI archive 可能因自动创建描述文件失败而浪费 runner 时间。建议先在本机 Xcode 上 Archive 一次让 Xcode 建好证书/描述文件" "No distribution certificate on this account: the first CI archive of a brand-new project may waste runner time failing to auto-create provisioning. Archive once locally in Xcode first so it creates the certificate/profile")"
         fi
      fi
   fi

   return $missing
}

# ---------- 通知（本地弹窗 + 可选 webhook） ----------
notify() {
   local title="$1" body="$2"
   command -v osascript >/dev/null && osascript -e "display notification \"${body}\" with title \"${title}\"" >/dev/null 2>&1 || true
   if [[ -n "$NOTIFY_WEBHOOK" ]]; then
      curl -fsS -X POST -H 'Content-Type: application/json' \
         -d "$(python3 -c "import json,sys;print(json.dumps({'text':sys.argv[1]+': '+sys.argv[2]}))" "$title" "$body")" \
         "$NOTIFY_WEBHOOK" >/dev/null 2>&1 || warn "$(t "webhook 推送失败（不影响发版）" "webhook push failed (release not affected)")"
   fi
}

# ---------- CI 失败自动归因（P2-4） ----------
_ci_fail_summary() {
   local run_id="$1"
   log "$(t "CI 失败摘要：" "CI failure summary:")"
   gh run view "$run_id" --log-failed 2>/dev/null \
      | grep -E '^.*error:|^.*fatal error:|^.*undefined symbols|^.*unknown file type|^.*linker command|^.*signing|^.*provisioning|^.*version https://git-lfs' \
      | head -15 | while IFS= read -r line; do printf '  %s\n' "$line"; done
   echo "  $(t "完整日志：gh run view ${run_id} --log-failed" "Full log: gh run view ${run_id} --log-failed")"
}

# ---------- 子命令：--watch-submission ----------
if [[ "$MODE" == "watch" ]]; then
   if [[ -z "$WATCH_ID" ]]; then
      load_versions
      WATCH_VID=$(printf '%s\n' "$VERSIONS_TSV" | sort -t$'\t' -k4 -r | awk -F'\t' 'NR==1{print $3}')
      [[ -n "$WATCH_VID" ]] || die "$(t "找不到可查询的版本" "No version found to query")"
      STATUS_ARGS=(--version-id "$WATCH_VID")
   else
      STATUS_ARGS=(--id "$WATCH_ID")
   fi
   log "$(t "轮询审核状态（每 ${WATCH_INTERVAL_MIN} 分钟，Ctrl-C 结束）" "Polling review status (every ${WATCH_INTERVAL_MIN} min, Ctrl-C to stop)")"
   while :; do
      OUT=$(asc submit status "${STATUS_ARGS[@]}" --output json 2>&1 || true)
      STATE=$(printf '%s' "$OUT" | json "print(d.get('state',''))" 2>/dev/null || echo "")
      # --id 查询只返回 id/state/createdDate，没有 versionString；此时用 submissionId 前 8 位当标签
      VSTR=$(printf '%s' "$OUT"  | json "print(d.get('versionString',''))" 2>/dev/null || echo "")
      [[ -n "$VSTR" ]] || VSTR="${WATCH_ID:0:8}"
      printf '  %s  %s %s\n' "$(date '+%H:%M')" "${VSTR:-?}" "${STATE:-$(t "查询失败" "query failed")}"
      case "$STATE" in
         APPROVED|ACCEPTED|PENDING_DEVELOPER_RELEASE|READY_FOR_SALE|READY_FOR_DISTRIBUTION|COMPLETE)
            notify "$(t "审核通过 ${VSTR}" "Review approved ${VSTR}")" "$(t "状态 ${STATE}" "state ${STATE}")"; log "$(t "✅ ${VSTR} 审核结束：${STATE}" "✅ ${VSTR} review finished: ${STATE}")"; exit 0 ;;
         REJECTED|DEVELOPER_REJECTED|METADATA_REJECTED|INVALID_BINARY)
            notify "$(t "审核被拒 ${VSTR}" "Review rejected ${VSTR}")" "$(t "状态 ${STATE}，去 ASC 看 Resolution Center" "state ${STATE}; check Resolution Center on ASC")"
            die "$(t "${VSTR} 状态 ${STATE}：去 ASC → Resolution Center 看具体条款，改完 --from stage 续跑" "${VSTR} state ${STATE}: check ASC -> Resolution Center for details, then resume with --from stage")" ;;
      esac
      sleep $((WATCH_INTERVAL_MIN * 60))
   done
fi

# ---------- 子命令：--gen-export-plist ----------
if [[ "$MODE" == "export-plist" ]]; then
   case "$EXPORT_METHOD" in
      app-store-connect|development|release-testing|enterprise) ;;
      *) die "$(t "method 只能是 app-store-connect|development|release-testing|enterprise" "method must be one of app-store-connect|development|release-testing|enterprise")" ;;
   esac
   TEAM="${DEVELOPMENT_TEAM}"
   [[ -n "$TEAM" ]] || TEAM=$(grep -m1 'DEVELOPMENT_TEAM = ' "$PBXPROJ" | sed -E 's/.*= *"?([^";]+)"?;.*/\1/' || true)
   [[ -n "$TEAM" ]] || die "$(t "解析不到 Team ID，请在 ${CONFIG} 设 DEVELOPMENT_TEAM" "Could not resolve Team ID; set DEVELOPMENT_TEAM in ${CONFIG}")"
   cat > ExportOptions.plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>method</key>
	<string>${EXPORT_METHOD}</string>
	<key>teamID</key>
	<string>${TEAM}</string>
	<key>signingStyle</key>
	<string>automatic</string>
	<key>uploadSymbols</key>
	<true/>
	<key>destination</key>
	<string>export</string>
</dict>
</plist>
PLIST
   log "$(t "已生成 ExportOptions.plist（method=${EXPORT_METHOD}, team=${TEAM}）" "Generated ExportOptions.plist (method=${EXPORT_METHOD}, team=${TEAM})")"
   exit 0
fi

# ---------- --check ----------
if [[ "$MODE" == "check" ]]; then
   log "$(t "环境自检（交互式引导）" "Environment check (interactive setup)")"
   preflight 1 && log "$(t "✅ 全部就绪，可直接 ./scripts/release.sh <版本号> 发版" "✅ All set. Release with ./scripts/release.sh <version>")" \
              || die "$(t "仍有缺项，按上方 ↳ 提示补齐后重试 --check" "Still missing items; fix them per the ↳ hints above and rerun --check")"
   exit 0
fi

# ---------- --reconcile ----------
if [[ "$MODE" == "reconcile" ]]; then
   log "$(t "提审事务恢复（reconcile）" "Submission transaction reconciliation")"
   CHECKPOINT="${STATE_DIR}/checkpoint.json"
   _RECON_CP_VALID=0
   if [[ -f "$CHECKPOINT" ]]; then
      CP_SID=$(json "print(d.get('submissionId',''))" < "$CHECKPOINT" 2>/dev/null || echo "")
      CP_VID=$(json "print(d.get('versionId',''))" < "$CHECKPOINT" 2>/dev/null || echo "")
      CP_VER=$(json "print(d.get('version',''))" < "$CHECKPOINT" 2>/dev/null || echo "")
      CP_BUILD=$(json "print(d.get('build',''))" < "$CHECKPOINT" 2>/dev/null || echo "")
      # R5-3: 如果用户指定了版本且与 checkpoint 版本不一致，忽略旧 checkpoint
      if [[ -n "$VERSION" && -n "$CP_VER" && "$CP_VER" != "$VERSION" ]]; then
         warn "$(t "checkpoint 版本 ${CP_VER} 与指定版本 ${VERSION} 不一致，忽略旧 checkpoint，按指定版本查询 ASC" "Checkpoint version ${CP_VER} does not match specified ${VERSION}; ignoring old checkpoint, querying ASC for the specified version")"
         _RECON_CP_VALID=0
      elif [[ -n "$CP_VER" ]]; then
         log "$(t "找到 checkpoint: ${CHECKPOINT}（版本 ${CP_VER}, build ${CP_BUILD:-未知}）" "Found checkpoint: ${CHECKPOINT} (version ${CP_VER}, build ${CP_BUILD:-unknown})")"
         _RECON_CP_VALID=1
      fi
   fi
   if [[ $_RECON_CP_VALID == 1 ]]; then
      if [[ -n "$CP_SID" ]]; then
         log "$(t "checkpoint 记录的 submissionId: ${CP_SID}" "Checkpoint submissionId: ${CP_SID}")"
         RECON_STATUS=$(asc submit status --id "$CP_SID" --output json 2>&1 || echo "")
         RECON_STATE=$(printf '%s' "$RECON_STATUS" | json "print(d.get('state',''))" 2>/dev/null || echo "")
         if [[ -n "$RECON_STATE" ]]; then
            log "$(t "提审状态: ${RECON_STATE}" "Submission state: ${RECON_STATE}")"
            case "$RECON_STATE" in
               WAITING_FOR_REVIEW|IN_REVIEW)
                  log "$(t "✅ 提审已成功提交，正在审核中。无需重跑。" "✅ Submission was successfully created, under review. No rerun needed.")"
                  log "$(t "跟进审核进度：./scripts/release.sh --watch-submission ${CP_SID}" "Track review progress: ./scripts/release.sh --watch-submission ${CP_SID}")"
                  exit 0 ;;
               APPROVED|ACCEPTED|PENDING_DEVELOPER_RELEASE|PENDING_APPLE_RELEASE|PROCESSING_FOR_APP_STORE|PROCESSING_FOR_DISTRIBUTION|READY_FOR_SALE|READY_FOR_DISTRIBUTION|COMPLETE)
                  log "$(t "✅ 提审已完成，状态: ${RECON_STATE}" "✅ Submission completed, state: ${RECON_STATE}")"
                  exit 0 ;;
               REJECTED|DEVELOPER_REJECTED|METADATA_REJECTED|INVALID_BINARY)
                  die "$(t "提审被拒（${RECON_STATE}），去 ASC → Resolution Center 看具体条款，改完 --from stage 续跑" "Submission rejected (${RECON_STATE}); check ASC -> Resolution Center for details, then resume with --from stage")" ;;
               *)
                  warn "$(t "未知状态: ${RECON_STATE}，请手动确认" "Unknown state: ${RECON_STATE}; verify manually")"
                  exit 1 ;;
            esac
         else
            warn "$(t "无法查询 submission ${CP_SID} 的状态" "Could not query status of submission ${CP_SID}")"
         fi
      fi
      if [[ -n "$CP_VID" ]]; then
         log "$(t "尝试通过 versionId ${CP_VID} 查询提审状态…" "Trying versionId ${CP_VID} for submission status...")"
         RECON_STATUS=$(asc submit status --version-id "$CP_VID" --output json 2>&1 || echo "")
         RECON_STATE=$(printf '%s' "$RECON_STATUS" | json "print(d.get('state',''))" 2>/dev/null || echo "")
         RECON_SID=$(printf '%s' "$RECON_STATUS" | json "print(d.get('id',''))" 2>/dev/null || echo "")
         if [[ -n "$RECON_STATE" ]]; then
            log "$(t "提审状态: ${RECON_STATE}, submissionId: ${RECON_SID:-未知}" "Submission state: ${RECON_STATE}, submissionId: ${RECON_SID:-unknown}")"
            case "$RECON_STATE" in
               WAITING_FOR_REVIEW|IN_REVIEW)
                  log "$(t "✅ 提审已成功提交，正在审核中。无需重跑。" "✅ Submission was successfully created, under review. No rerun needed.")"
                  exit 0 ;;
               APPROVED|ACCEPTED|PENDING_DEVELOPER_RELEASE|PENDING_APPLE_RELEASE|PROCESSING_FOR_APP_STORE|PROCESSING_FOR_DISTRIBUTION|READY_FOR_SALE|READY_FOR_DISTRIBUTION|COMPLETE)
                  log "$(t "✅ 提审已完成，状态: ${RECON_STATE}" "✅ Submission completed, state: ${RECON_STATE}")"
                  exit 0 ;;
               REJECTED|DEVELOPER_REJECTED|METADATA_REJECTED|INVALID_BINARY)
                  die "$(t "提审被拒（${RECON_STATE}），去 ASC → Resolution Center 看具体条款，改完 --from stage 续跑" "Submission rejected (${RECON_STATE}); check ASC -> Resolution Center for details, then resume with --from stage")" ;;
            esac
         fi
      fi
      die "$(t "checkpoint 存在但无法确定提审状态。请手动确认: asc submit status --version-id ${CP_VID:-?}" "Checkpoint exists but submission status unclear. Verify manually: asc submit status --version-id ${CP_VID:-?}")"
   else
      # R6-2: 指定了 VERSION 时跳过无版本信息的 submit.json，直接按版本查询 ASC
      if [[ -z "$VERSION" && -f "${STATE_DIR}/submit.json" ]]; then
         SID=$(json "print(d.get('id',''))" < "${STATE_DIR}/submit.json" 2>/dev/null || echo "")
         if [[ -n "$SID" ]]; then
            log "$(t "找到 submit.json，submissionId: ${SID}" "Found submit.json, submissionId: ${SID}")"
            RECON_STATUS=$(asc submit status --id "$SID" --output json 2>&1 || echo "")
            RECON_STATE=$(printf '%s' "$RECON_STATUS" | json "print(d.get('state',''))" 2>/dev/null || echo "")
            if [[ -n "$RECON_STATE" ]]; then
               log "$(t "提审状态: ${RECON_STATE}" "Submission state: ${RECON_STATE}")"
               exit 0
            fi
         fi
      fi
      if [[ -n "$VERSION" ]]; then
         load_versions
         RECON_VID=$(v_id "$VERSION")
         if [[ -n "$RECON_VID" ]]; then
            log "$(t "尝试查询版本 ${VERSION} 的提审状态…" "Querying submission status for version ${VERSION}...")"
            RECON_STATUS=$(asc submit status --version-id "$RECON_VID" --output json 2>&1 || echo "")
            RECON_STATE=$(printf '%s' "$RECON_STATUS" | json "print(d.get('state',''))" 2>/dev/null || echo "")
            if [[ -n "$RECON_STATE" ]]; then
               log "$(t "提审状态: ${RECON_STATE}" "Submission state: ${RECON_STATE}")"
               case "$RECON_STATE" in
                  WAITING_FOR_REVIEW|IN_REVIEW|APPROVED|ACCEPTED|PENDING_DEVELOPER_RELEASE|PENDING_APPLE_RELEASE|PROCESSING_FOR_APP_STORE|PROCESSING_FOR_DISTRIBUTION|READY_FOR_SALE|READY_FOR_DISTRIBUTION|COMPLETE)
                     log "$(t "✅ 版本 ${VERSION} 已有提审记录，状态: ${RECON_STATE}。无需重跑。" "✅ Version ${VERSION} has a submission record, state: ${RECON_STATE}. No rerun needed.")"
                     exit 0 ;;
               esac
            fi
         fi
         die "$(t "版本 ${VERSION} 无提审记录，可直接发版: ./scripts/release.sh ${VERSION}" "Version ${VERSION} has no submission record; you can release directly: ./scripts/release.sh ${VERSION}")"
      fi
      die "$(t "无 checkpoint 或 submit.json，也未指定版本号。用法: release.sh --reconcile [VERSION]" "No checkpoint or submit.json found, and no version specified. Usage: release.sh --reconcile [VERSION]")"
   fi
fi

# ---------- --doctor-project ----------
if [[ "$MODE" == "doctor" ]]; then
   log "$(t "项目配置只读诊断（doctor-project）" "Read-only project diagnostics (doctor-project)")"
   DOC_ISSUES=0
   _doc_check() { local label="$1"; shift; if "$@"; then ok "$label"; else warn "$label"; DOC_ISSUES=$((DOC_ISSUES + 1)); fi; }

   # 1. 配置文件完整性
   _doc_check "$(t "APP_ID 已设置" "APP_ID is set")" test -n "${APP_ID:-}"
   _doc_check "$(t "PBXPROJ 文件存在" "PBXPROJ file exists")" test -f "$PBXPROJ"
   _doc_check "$(t "BUNDLE_ID 已设置" "BUNDLE_ID is set")" test -n "${BUNDLE_ID:-}"
   _doc_check "$(t "DEVELOPMENT_TEAM 已设置" "DEVELOPMENT_TEAM is set")" test -n "${DEVELOPMENT_TEAM:-}"
   _doc_check "$(t "LOCALES 非空" "LOCALES is non-empty")" test "${#LOCALES[@]}" -gt 0

   # 2. pbxproj bundle id 与 config BUNDLE_ID 一致
   PBX_BID=$(project_bundle_id 2>/dev/null || echo "")
   if [[ -n "$PBX_BID" && -n "${BUNDLE_ID:-}" ]]; then
      _doc_check "$(t "pbxproj bundle id 与 config BUNDLE_ID 一致 (${PBX_BID})" "pbxproj bundle id matches config BUNDLE_ID (${PBX_BID})")" test "$PBX_BID" = "$BUNDLE_ID"
   fi

   # 3. Git 状态
   _doc_check "$(t "Git 工作区干净（无未提交改动）" "Git working tree clean (no uncommitted changes)")" \
      bash -c 'git diff --quiet && git diff --cached --quiet'
   _doc_check "$(t "main 分支已设置 (${MAIN_BRANCH})" "Main branch is set (${MAIN_BRANCH})")" test -n "$MAIN_BRANCH"

   # 4. 依赖锁定文件
   if [[ -f Podfile ]]; then
      _doc_check "$(t "Podfile.lock 已提交" "Podfile.lock is committed")" test -f Podfile.lock
   fi
   if find . -name "Package.resolved" -path "*/xcshareddata/*" 2>/dev/null | grep -q .; then
      ok "$(t "SPM Package.resolved 已存在" "SPM Package.resolved exists")"
   else
      warn "$(t "未找到 SPM Package.resolved（如有 SPM 依赖应提交）" "No SPM Package.resolved found (should commit if using SPM deps)")"
      DOC_ISSUES=$((DOC_ISSUES + 1))
   fi

   # 5. release-notes 目录结构
   if [[ -d release-notes ]]; then
      ok "$(t "release-notes 目录存在" "release-notes directory exists")"
      RN_VERSIONS=$(find release-notes -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
      log "$(t "  已有 ${RN_VERSIONS} 个版本的 release-notes" "  ${RN_VERSIONS} version(s) of release-notes found")"
   else
      warn "$(t "release-notes 目录不存在（首版发版前需创建）" "release-notes directory does not exist (create before first release)")"
      DOC_ISSUES=$((DOC_ISSUES + 1))
   fi

   # 6. ASC CLI 和认证（只读查询，不修改）
   if command -v asc >/dev/null 2>&1; then
      ok "$(t "asc CLI 已安装" "asc CLI is installed")"
      if asc auth status >/dev/null 2>&1; then
         ok "$(t "asc 已认证" "asc is authenticated")"
         # 只读查询 APP_ID 是否匹配
         if [[ -n "${APP_ID:-}" && -n "${BUNDLE_ID:-}" ]]; then
            ASC_APP_CHECK=$(asc apps list --bundle-id "$BUNDLE_ID" --output json 2>/dev/null \
               | json "b=d.get('data',d);print(b[0]['id'] if b else '')" 2>/dev/null || echo "")
            if [[ -n "$ASC_APP_CHECK" ]]; then
               _doc_check "$(t "ASC APP_ID 与 config 一致 (${APP_ID})" "ASC APP_ID matches config (${APP_ID})")" \
                  test "$ASC_APP_CHECK" = "$APP_ID"
            else
               warn "$(t "ASC 上未找到 bundle id ${BUNDLE_ID} 对应的 App" "ASC has no App for bundle id ${BUNDLE_ID}")"
               DOC_ISSUES=$((DOC_ISSUES + 1))
            fi
         fi
      else
         warn "$(t "asc 未认证（运行 asc auth login）" "asc not authenticated (run asc auth login)")"
         DOC_ISSUES=$((DOC_ISSUES + 1))
      fi
   else
      warn "$(t "asc CLI 未安装" "asc CLI is not installed")"
      DOC_ISSUES=$((DOC_ISSUES + 1))
   fi

   # 7. gh CLI
   if command -v gh >/dev/null 2>&1; then
      ok "$(t "gh CLI 已安装" "gh CLI is installed")"
      if gh auth status >/dev/null 2>&1; then
         ok "$(t "gh 已认证" "gh is authenticated")"
      else
         warn "$(t "gh 未认证（运行 gh auth login）" "gh not authenticated (run gh auth login)")"
         DOC_ISSUES=$((DOC_ISSUES + 1))
      fi
   else
      warn "$(t "gh CLI 未安装" "gh CLI is not installed")"
      DOC_ISSUES=$((DOC_ISSUES + 1))
   fi

   # 8. GitHub Actions workflow 文件
   if [[ -f ".github/workflows/${WORKFLOW_FILE}" ]]; then
      ok "$(t "GitHub Actions workflow 文件存在 (${WORKFLOW_FILE})" "GitHub Actions workflow file exists (${WORKFLOW_FILE})")"
   else
      warn "$(t "GitHub Actions workflow 文件不存在: .github/workflows/${WORKFLOW_FILE}" "GitHub Actions workflow file missing: .github/workflows/${WORKFLOW_FILE}")"
      DOC_ISSUES=$((DOC_ISSUES + 1))
   fi

   # 9. .gitignore 包含 STATE_DIR
   if [[ -f .gitignore ]]; then
      if grep -q "^${STATE_DIR}/$\|^${STATE_DIR}$" .gitignore 2>/dev/null; then
         ok "$(t ".gitignore 已包含 ${STATE_DIR}/" ".gitignore includes ${STATE_DIR}/")"
      else
         warn "$(t ".gitignore 未包含 ${STATE_DIR}/（建议添加以避免提交运行态文件）" ".gitignore does not include ${STATE_DIR}/ (recommended to avoid committing runtime files)")"
         DOC_ISSUES=$((DOC_ISSUES + 1))
      fi
   fi

   echo ""
   if [[ $DOC_ISSUES -eq 0 ]]; then
      log "$(t "✅ 项目配置健康，无问题" "✅ Project configuration is healthy, no issues")"
   else
      log "$(t "⚠️ 发现 ${DOC_ISSUES} 项问题（以上均为只读检查，未修改任何文件）" "⚠️ Found ${DOC_ISSUES} issue(s) (all checks are read-only, no files were modified)")"
   fi
   exit 0
fi

# ---------- 发版：计划 ----------
CUR_MKT=$(current_versions | sed -n '1p')
CUR_BUILD=$(current_versions | sed -n '2p')
if [[ "$CUR_MKT" == "$VERSION" ]]; then
   NEW_BUILD=$CUR_BUILD          # 已 bump 过（续跑场景），build 号不再 +1
   PREV_MKT=""
else
   NEW_BUILD=$((CUR_BUILD + 1))
   PREV_MKT="$CUR_MKT"
fi
TAG="${TAG_PREFIX}${VERSION}"
RUN_ID_FILE="${STATE_DIR}/${TAG}.run"

# R4-1: 任何 --from（START_IDX>0）都必须有有效 checkpoint，不限于 CUR_MKT==VERSION
_CP_FILE="${STATE_DIR}/checkpoint.json"
if [[ $START_IDX -gt 0 ]]; then
   if [[ ! -f "$_CP_FILE" ]]; then
      die "$(t "--from ${FROM} 需要有效 checkpoint，但未找到 ${_CP_FILE}。无法证明 build/tag/commit 属于同一次发布。先不带 --from 从头重跑（各阶段按 ASC/CI 实际状态重新校验并重建 checkpoint），或用 --reconcile ${VERSION} 核对 ASC 状态" "--from ${FROM} requires a valid checkpoint, but ${_CP_FILE} not found. Cannot prove build/tag/commit belong to the same release. Rerun without --from (every phase revalidates against ASC/CI and rebuilds the checkpoint), or run --reconcile ${VERSION} to check ASC state")"
   fi
   # R4-1: 强制验证 identity 字段非空且匹配
   _CP_VERSION=$(json "print(d.get('version',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_TAG=$(json "print(d.get('tag',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_BUILD=$(json "print(d.get('build',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_COMMIT=$(json "print(d.get('commit',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_APPID=$(json "print(d.get('appId',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_BUNDLEID=$(json "print(d.get('bundleId',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_PHASE=$(json "print(d.get('lastCompletedPhase',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   # R5-2: 所有 identity 字段必须非空（包括 commit 和 bundleId）
   [[ -n "$_CP_VERSION" ]]   || die "$(t "checkpoint 缺少 version 字段，无法续跑。请不带 --from 从头重跑" "Checkpoint missing version field; cannot resume. Rerun without --from")"
   [[ -n "$_CP_TAG" ]]       || die "$(t "checkpoint 缺少 tag 字段，无法续跑" "Checkpoint missing tag field; cannot resume")"
   [[ -n "$_CP_BUILD" ]]     || die "$(t "checkpoint 缺少 build 字段，无法续跑" "Checkpoint missing build field; cannot resume")"
   [[ -n "$_CP_APPID" ]]     || die "$(t "checkpoint 缺少 appId 字段，无法续跑" "Checkpoint missing appId field; cannot resume")"
   [[ -n "$_CP_PHASE" ]]     || die "$(t "checkpoint 缺少 lastCompletedPhase 字段，无法续跑" "Checkpoint missing lastCompletedPhase field; cannot resume")"
   [[ -n "$_CP_COMMIT" ]]    || die "$(t "checkpoint 缺少 commit 字段，无法续跑。请不带 --from 从头重跑" "Checkpoint missing commit field; cannot resume. Rerun without --from")"
   if [[ -n "${BUNDLE_ID:-}" ]]; then
      [[ -n "$_CP_BUNDLEID" ]] || die "$(t "checkpoint 缺少 bundleId 字段（配置已设置 BUNDLE_ID），无法续跑" "Checkpoint missing bundleId field (BUNDLE_ID is configured); cannot resume")"
   fi
   # identity 字段必须匹配当前发布
   [[ "$_CP_VERSION" == "$VERSION" ]] || die "$(t "checkpoint 版本 ${_CP_VERSION} 与当前 ${VERSION} 不一致。如需发新版，先清理 ${STATE_DIR}/" "Checkpoint version ${_CP_VERSION} does not match current ${VERSION}. Clear ${STATE_DIR}/ if releasing a new version")"
   [[ "$_CP_TAG" == "$TAG" ]]         || die "$(t "checkpoint tag ${_CP_TAG} 与当前 ${TAG} 不一致" "Checkpoint tag ${_CP_TAG} does not match current ${TAG}")"
   [[ "$_CP_BUILD" == "$NEW_BUILD" ]] || die "$(t "checkpoint build ${_CP_BUILD} 与当前 ${NEW_BUILD} 不一致" "Checkpoint build ${_CP_BUILD} does not match current ${NEW_BUILD}")"
   [[ "$_CP_APPID" == "$APP_ID" ]]    || die "$(t "checkpoint appId ${_CP_APPID} 与当前 ${APP_ID} 不一致" "Checkpoint appId ${_CP_APPID} does not match current ${APP_ID}")"
   if [[ -n "${BUNDLE_ID:-}" && "$_CP_BUNDLEID" != "$BUNDLE_ID" ]]; then
      die "$(t "checkpoint bundleId ${_CP_BUNDLEID} 与当前 ${BUNDLE_ID} 不一致" "Checkpoint bundleId ${_CP_BUNDLEID} does not match current ${BUNDLE_ID}")"
   fi
   # R5-2: commit 必须可由 git 验证存在
   git cat-file -e "${_CP_COMMIT}^{commit}" 2>/dev/null || \
      die "$(t "checkpoint commit ${_CP_COMMIT:0:7} 不存在于 git 对象库，可能仓库已损坏或被 rebase。请清理 ${STATE_DIR}/ 后重跑" "Checkpoint commit ${_CP_COMMIT:0:7} does not exist in git object store; repo may be corrupted or rebased. Clear ${STATE_DIR}/ and retry")"
   # R4-1: lastCompletedPhase 必须 >= START_IDX-1（至少完成了前一个阶段）
   _CP_PHASE_IDX=$(phase_index "$_CP_PHASE")
   if [[ "$_CP_PHASE_IDX" -lt 0 ]]; then
      die "$(t "checkpoint lastCompletedPhase '${_CP_PHASE}' 不是有效阶段" "Checkpoint lastCompletedPhase '${_CP_PHASE}' is not a valid phase")"
   fi
   if [[ "$_CP_PHASE_IDX" -lt $((START_IDX - 1)) ]]; then
      die "$(t "checkpoint lastCompletedPhase=${_CP_PHASE}，尚未完成 ${FROM} 的前置阶段，不能 --from ${FROM}" "Checkpoint lastCompletedPhase=${_CP_PHASE}, has not completed the phase before ${FROM}; cannot use --from ${FROM}")"
   fi
   # R5-2: commit 一致性 — checkpoint commit 应在当前 HEAD 历史中（诊断用，HEAD 可以后移）
   _HEAD_SHA=$(git rev-parse HEAD 2>/dev/null || echo "")
   if [[ -n "$_HEAD_SHA" && "$_CP_COMMIT" != "$_HEAD_SHA" ]]; then
      if git merge-base --is-ancestor "$_CP_COMMIT" "$_HEAD_SHA" 2>/dev/null; then
         : # checkpoint commit 是 HEAD 的祖先，正常
      else
         die "$(t "checkpoint commit ${_CP_COMMIT:0:7} 不在当前 HEAD 历史中，可能分支已回退。请清理 ${STATE_DIR}/ 后重跑" "Checkpoint commit ${_CP_COMMIT:0:7} is not in current HEAD history; branch may have been rewound. Clear ${STATE_DIR}/ and retry")"
      fi
   fi
   # R6-1: releaseCommit 是 push 阶段创建并打 tag 的 commit，此后不变
   # tag 必须严格等于 releaseCommit（不接受后代）
   _CP_RELEASE_COMMIT=$(json "print(d.get('releaseCommit',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   _CP_PUSH_IDX=$(phase_index push)
   if [[ "$_CP_PHASE_IDX" -ge "$_CP_PUSH_IDX" ]]; then
      if [[ -z "$_CP_RELEASE_COMMIT" ]]; then
         die "$(t "checkpoint 已完成 push 阶段，但缺少 releaseCommit 字段。请清理 ${STATE_DIR}/ 后重跑" "Checkpoint completed push phase, but missing releaseCommit field. Clear ${STATE_DIR}/ and retry")"
      fi
      # releaseCommit 必须可由 git 验证存在
      git cat-file -e "${_CP_RELEASE_COMMIT}^{commit}" 2>/dev/null || \
         die "$(t "checkpoint releaseCommit ${_CP_RELEASE_COMMIT:0:7} 不存在于 git 对象库。请清理 ${STATE_DIR}/ 后重跑" "Checkpoint releaseCommit ${_CP_RELEASE_COMMIT:0:7} does not exist in git object store. Clear ${STATE_DIR}/ and retry")"
      if ! git rev-parse -q --verify "refs/tags/${TAG}" >/dev/null 2>&1; then
         die "$(t "checkpoint 已完成 push 阶段，但 tag ${TAG} 不存在。可能 tag 被误删，请清理 ${STATE_DIR}/ 后重跑" "Checkpoint completed push phase, but tag ${TAG} does not exist. Tag may have been deleted; clear ${STATE_DIR}/ and retry")"
      fi
      _TAG_SHA=$(git rev-list -n 1 "${TAG}" 2>/dev/null || echo "")
      if [[ -n "$_TAG_SHA" && "$_TAG_SHA" != "$_CP_RELEASE_COMMIT" ]]; then
         die "$(t "tag ${TAG} 指向 ${_TAG_SHA:0:7}，但 releaseCommit 是 ${_CP_RELEASE_COMMIT:0:7}——tag 必须严格等于发布 commit" "Tag ${TAG} points to ${_TAG_SHA:0:7}, but releaseCommit is ${_CP_RELEASE_COMMIT:0:7} -- tag must strictly equal the release commit")"
      fi
   fi
elif [[ "$CUR_MKT" == "$VERSION" && -f "$_CP_FILE" ]]; then
   # 从头重跑但本地已 bump — 校验旧 checkpoint 一致性（如果存在）
   _CP_VERSION=$(json "print(d.get('version',''))" < "$_CP_FILE" 2>/dev/null || echo "")
   if [[ -n "$_CP_VERSION" && "$_CP_VERSION" != "$VERSION" ]]; then
      warn "$(t "checkpoint 记录的版本 ${_CP_VERSION} 与当前 ${VERSION} 不一致，将重建 checkpoint" "Checkpoint version ${_CP_VERSION} does not match current ${VERSION}; checkpoint will be rebuilt")"
   fi
elif [[ "$CUR_MKT" == "$VERSION" && ! -f "$_CP_FILE" ]]; then
   warn "$(t "版本 ${VERSION} 已 bump 但无 checkpoint —— 从头重跑，bump 完成后重建 checkpoint" "Version ${VERSION} bumped but no checkpoint -- rerunning from the start; checkpoint will be rebuilt after bump")"
fi

# R3-1: 阶段 checkpoint — 每个阶段完成后原子更新（temp + mv），合并保留已有字段（如 submissionId）
# R4-2: 仅当旧 checkpoint version 匹配时才继承，防止跨版本污染 submissionId
# R4-3: bump 阶段额外记录 pbxBlob（bump 后 worktree hash），push 续跑时据此识别预期修改
phase_checkpoint() {
   local phase="$1" tmp_cp
   local _pbx_blob="" _rel_blob="" _release_commit=""
   local _sub_id="" _ver_id="" _bld_id=""
   shift
   while [[ $# -gt 0 ]]; do
      case "$1" in
         --submission-id) _sub_id="$2"; shift 2 ;;
         --version-id)    _ver_id="$2"; shift 2 ;;
         --build-id)      _bld_id="$2"; shift 2 ;;
         *) shift ;;
      esac
   done
   [[ "$phase" == "bump" ]] && _pbx_blob=$(git hash-object "$PBXPROJ" 2>/dev/null || echo "")
   [[ "$phase" == "bump" && -f RELEASE.md ]] && _rel_blob=$(git hash-object RELEASE.md 2>/dev/null || echo "")
   # R6-1/R7-2: releaseCommit is set once at push phase from the tag (not HEAD),
   # because HEAD may have advanced past the tag in rerun scenarios
   [[ "$phase" == "push" ]] && _release_commit=$(git rev-parse "refs/tags/${TAG}^{commit}" 2>/dev/null || echo "")
   tmp_cp=$(mktemp "${STATE_DIR}/checkpoint.XXXXXX")
   if CP_PHASE="$phase" CP_VERSION="$VERSION" CP_BUILD="$NEW_BUILD" CP_TAG="$TAG" \
      CP_APPID="$APP_ID" CP_BUNDLEID="${BUNDLE_ID:-}" \
      CP_RUNID="$(cat "${RUN_ID_FILE}" 2>/dev/null || echo "")" \
      CP_COMMIT="$(git rev-parse HEAD 2>/dev/null || echo "")" \
      CP_RELEASE_COMMIT="$_release_commit" \
      CP_NOTES_DIGEST="$(cat release-notes/${VERSION}/*.txt 2>/dev/null | shasum -a 256 | cut -c1-16 || echo "")" \
      CP_PBX_BLOB="$_pbx_blob" \
      CP_REL_BLOB="$_rel_blob" \
      CP_SUB_ID="$_sub_id" \
      CP_VER_ID="$_ver_id" \
      CP_BLD_ID="$_bld_id" \
      python3 - "${STATE_DIR}/checkpoint.json" > "$tmp_cp" <<'PYCP'
import json, os, sys
path = sys.argv[1]
cur_ver = os.environ["CP_VERSION"]
d = {}
try:
    with open(path) as f:
        old = json.load(f)
    # R4-2: only inherit old checkpoint if version matches; otherwise start fresh
    # to prevent carrying over submissionId/versionId/buildId/notesDigest from a previous release
    if old.get("version", "") == cur_ver:
        d = old
except Exception:
    d = {}
d.update({
    "version": cur_ver,
    "build": os.environ["CP_BUILD"],
    "tag": os.environ["CP_TAG"],
    "appId": os.environ["CP_APPID"],
    "bundleId": os.environ["CP_BUNDLEID"],
    "commit": os.environ["CP_COMMIT"],
    "runId": os.environ["CP_RUNID"],
    "notesDigest": os.environ.get("CP_NOTES_DIGEST", ""),
    "lastCompletedPhase": os.environ["CP_PHASE"],
})
# R6-1: releaseCommit set once at push phase; preserved from old checkpoint otherwise
release_commit = os.environ.get("CP_RELEASE_COMMIT", "")
if release_commit:
    d["releaseCommit"] = release_commit
# R4-3: bump phase records pbxBlob for push-phase dirty check; other phases preserve it
pbx_blob = os.environ.get("CP_PBX_BLOB", "")
if pbx_blob:
    d["pbxBlob"] = pbx_blob
# R5-1: bump phase records releaseMdBlob for push-phase dirty check
rel_blob = os.environ.get("CP_REL_BLOB", "")
if rel_blob:
    d["releaseMdBlob"] = rel_blob
# R8-1: optional submission fields — single atomic write with lastCompletedPhase
sub_id = os.environ.get("CP_SUB_ID", "")
if sub_id:
    d["submissionId"] = sub_id
ver_id = os.environ.get("CP_VER_ID", "")
if ver_id:
    d["versionId"] = ver_id
bld_id = os.environ.get("CP_BLD_ID", "")
if bld_id:
    d["buildId"] = bld_id
print(json.dumps(d))
PYCP
   then
      mv "$tmp_cp" "${STATE_DIR}/checkpoint.json"
   else
      rm -f "$tmp_cp"
      die "$(t "checkpoint 写入失败（阶段 ${phase}），无法保证续跑安全。请检查磁盘空间/权限后重试" "Failed to write checkpoint (phase ${phase}); cannot guarantee resume safety. Check disk space/permissions and retry")"
   fi
}

log "$(t "计划：${CUR_MKT}(${CUR_BUILD}) → ${VERSION}(${NEW_BUILD})，tag ${TAG}，平台 ${PLATFORM}，起始阶段 ${FROM}" "Plan: ${CUR_MKT}(${CUR_BUILD}) -> ${VERSION}(${NEW_BUILD}), tag ${TAG}, platform ${PLATFORM}, starting phase ${FROM}")"
[[ $DRY_RUN == 1 ]] && { echo "$(t "(dry-run：build 号将在实际执行时参考 ASC 最大值)" "(dry-run: build number will consider ASC max at runtime)")"; echo "$(t "(dry-run 结束)" "(dry-run done)")"; exit 0; }

log "$(t "发版前自检" "Pre-release check")"
preflight 0 || die "$(t "环境缺项：按上方 ↳ 提示建立，或跑 ./scripts/release.sh --check 交互式配置" "Environment incomplete: fix per the ↳ hints above, or run ./scripts/release.sh --check for interactive setup")"

load_versions

# P0-2: build 号取 max(local, ASC) + 1 — 分页查询，fail-closed
if [[ "$CUR_MKT" != "$VERSION" ]]; then
   ASC_MAX_BUILD=0
   if command -v asc >/dev/null 2>&1; then
      ASC_BUILD_RAW=$(asc builds list --app "$APP_ID" --platform "$PLATFORM" --paginate --output json 2>&1) || {
         die "$(t "ASC builds list 查询失败（fail-closed）：${ASC_BUILD_RAW:0:200}" "ASC builds list query failed (fail-closed): ${ASC_BUILD_RAW:0:200}")"
      }
      ASC_MAX_BUILD=$(printf '%s' "$ASC_BUILD_RAW" | python3 -c '
import json,sys
try:
    d=json.load(sys.stdin)
except Exception:
    print("PARSE_ERROR"); sys.exit(0)
builds=d.get("data",d if isinstance(d,list) else [])
versions=[int(x.get("attributes",{}).get("version","0")) for x in builds if str(x.get("attributes",{}).get("version","")).isdigit()]
print(max(versions) if versions else 0)
' 2>/dev/null || echo "PARSE_ERROR"
      )
      if [[ "$ASC_MAX_BUILD" == "PARSE_ERROR" ]]; then
         die "$(t "ASC builds list 返回的 JSON 无法解析（fail-closed）" "ASC builds list returned unparseable JSON (fail-closed)")"
      fi
   fi
   # 验证 build 号为纯数字
   [[ "${NEW_BUILD}" =~ ^[0-9]+$ ]] || die "$(t "build 号 ${NEW_BUILD} 非纯数字，无法继续" "Build number ${NEW_BUILD} is not purely numeric, cannot continue")"
   if [[ $ASC_MAX_BUILD -gt $CUR_BUILD ]]; then
      log "$(t "build 号来源：本地最大 ${CUR_BUILD}，ASC 最大 ${ASC_MAX_BUILD}，选用 ${ASC_MAX_BUILD} + 1 = $((ASC_MAX_BUILD + 1))" "Build number source: local max ${CUR_BUILD}, ASC max ${ASC_MAX_BUILD}, using ${ASC_MAX_BUILD} + 1 = $((ASC_MAX_BUILD + 1))")"
      NEW_BUILD=$((ASC_MAX_BUILD + 1))
   else
      log "$(t "build 号来源：本地最大 ${CUR_BUILD}，ASC 最大 ${ASC_MAX_BUILD}，选用 ${CUR_BUILD} + 1 = ${NEW_BUILD}" "Build number source: local max ${CUR_BUILD}, ASC max ${ASC_MAX_BUILD}, using ${CUR_BUILD} + 1 = ${NEW_BUILD}")"
   fi
fi

# P0-1: 脏 pbxproj + RELEASE.md + staged 文件检测（在任何会执行 push/commit 的路径上检查，包括 --from push）
PBX_DIRTY=0
RELEASE_MD_DIRTY=0
if should_run push; then
   # --- pbxproj 脏检测 ---
   PBX_HEAD_BLOB=$(git rev-parse --quiet "HEAD:${PBXPROJ}" 2>/dev/null || echo "")
   PBX_WORKTREE_HASH=$(git hash-object "$PBXPROJ" 2>/dev/null || echo "")
   if [[ -n "$PBX_HEAD_BLOB" && -n "$PBX_WORKTREE_HASH" && "$PBX_HEAD_BLOB" != "$PBX_WORKTREE_HASH" ]]; then
      # R4-3: 续跑场景 — bump 已修改 pbxproj 但尚未 commit，worktree hash 应匹配 checkpoint 记录的 bump 结果
      _CP_PBX_BLOB=""
      if [[ -f "$_CP_FILE" ]]; then
         _CP_PBX_BLOB=$(json "print(d.get('pbxBlob',''))" < "$_CP_FILE" 2>/dev/null || echo "")
      fi
      if [[ -n "$_CP_PBX_BLOB" && "$_CP_PBX_BLOB" == "$PBX_WORKTREE_HASH" ]]; then
         : # worktree 恰好等于 bump 预期结果，不是脏文件
      else
         PBX_DIRTY=1
         if [[ $ALLOW_DIRTY_PBXPROJ == 0 ]]; then
            echo "$(t "pbxproj 存在与本次发版无关的未提交改动：" "pbxproj has uncommitted changes unrelated to this release:")" >&2
            git diff -- "$PBXPROJ" | head -30 >&2
            die "$(t "请先提交或 stash 这些改动，或使用 --allow-dirty-pbxproj 显式放行（仅暂存版本号变更）" "Commit or stash these changes first, or use --allow-dirty-pbxproj to proceed (only version fields will be staged)")"
         fi
         warn "$(t "pbxproj 有预存改动（--allow-dirty-pbxproj）：仅暂存版本号变更，保留你的未提交改动" "pbxproj has pre-existing changes (--allow-dirty-pbxproj): only version fields will be staged, your uncommitted changes are preserved")"
      fi
   fi
   # R5-1: RELEASE.md 脏检测 — 与 pbxproj 同策略
   if [[ -f RELEASE.md ]]; then
      if ! git rev-parse -q --verify "HEAD:RELEASE.md" >/dev/null 2>&1; then
         # RELEASE.md 不在 HEAD 中但 worktree 有 — 无法区分用户内容和 bump 修改，视为脏
         RELEASE_MD_DIRTY=1
         if [[ $ALLOW_DIRTY_PBXPROJ == 0 ]]; then
            echo "$(t "RELEASE.md 未被 git 跟踪（不在 HEAD 中），无法区分版本号修改和用户内容：" "RELEASE.md is not tracked in git (not in HEAD); cannot distinguish version changes from user content:")" >&2
            die "$(t "请先提交 RELEASE.md 或使用 --allow-dirty-pbxproj 显式放行" "Commit RELEASE.md first, or use --allow-dirty-pbxproj to proceed")"
         fi
         warn "$(t "RELEASE.md 未被跟踪（--allow-dirty-pbxproj）：仅暂存版本号变更" "RELEASE.md is untracked (--allow-dirty-pbxproj): only version fields will be staged")"
      else
         REL_HEAD_BLOB=$(git rev-parse --quiet "HEAD:RELEASE.md" 2>/dev/null || echo "")
         REL_WORKTREE_HASH=$(git hash-object RELEASE.md 2>/dev/null || echo "")
         if [[ -n "$REL_HEAD_BLOB" && -n "$REL_WORKTREE_HASH" && "$REL_HEAD_BLOB" != "$REL_WORKTREE_HASH" ]]; then
            # R5-1: 续跑场景 — bump 已修改 RELEASE.md 但尚未 commit，worktree hash 应匹配 checkpoint 记录的 bump 结果
            _CP_REL_BLOB=""
            if [[ -f "$_CP_FILE" ]]; then
               _CP_REL_BLOB=$(json "print(d.get('releaseMdBlob',''))" < "$_CP_FILE" 2>/dev/null || echo "")
            fi
            if [[ -n "$_CP_REL_BLOB" && "$_CP_REL_BLOB" == "$REL_WORKTREE_HASH" ]]; then
               : # worktree 恰好等于 bump 预期结果，不是脏文件
            else
               RELEASE_MD_DIRTY=1
               if [[ $ALLOW_DIRTY_PBXPROJ == 0 ]]; then
                  echo "$(t "RELEASE.md 存在与本次发版无关的未提交改动：" "RELEASE.md has uncommitted changes unrelated to this release:")" >&2
                  git diff -- RELEASE.md | head -30 >&2
                  die "$(t "请先提交或 stash 这些改动，或使用 --allow-dirty-pbxproj 显式放行（仅暂存版本号变更）" "Commit or stash these changes first, or use --allow-dirty-pbxproj to proceed (only version fields will be staged)")"
               fi
               warn "$(t "RELEASE.md 有预存改动（--allow-dirty-pbxproj）：仅暂存版本号变更，保留你的未提交改动" "RELEASE.md has pre-existing changes (--allow-dirty-pbxproj): only version fields will be staged, your uncommitted changes are preserved")"
            fi
         fi
      fi
   fi
   # 检测 index 中是否有非发布文件的 staged changes
   NON_RELEASE_STAGED=$(git diff --cached --name-only 2>/dev/null | grep -v -E "^${PBXPROJ}$|^RELEASE.md$" || true)
   if [[ -n "$NON_RELEASE_STAGED" ]]; then
      echo "$(t "index 中存在与本次发版无关的 staged 文件：" "index has staged files unrelated to this release:")" >&2
      echo "$NON_RELEASE_STAGED" | sed 's/^/  /' >&2
      die "$(t "请先提交或 unstage 这些文件。发布 commit 只包含 pbxproj 和 RELEASE.md 的版本号变更，不会包含其他 staged 文件" "Commit or unstage these files first. The release commit only includes pbxproj and RELEASE.md version changes, not other staged files")"
   fi
   # R3-2: 发布文件自身也不允许有 staged 改动（即使 --allow-dirty-pbxproj）—
   # 发布 commit 后无法保证把用户 staged patch 语义不变地携带到新 HEAD 上，保守拒绝
   RELEASE_FILES_STAGED=$(git diff --cached --name-only 2>/dev/null | grep -E "^${PBXPROJ}$|^RELEASE.md$" || true)
   if [[ -n "$RELEASE_FILES_STAGED" ]]; then
      echo "$(t "以下发布文件存在 staged 改动：" "The following release files have staged changes:")" >&2
      echo "$RELEASE_FILES_STAGED" | sed 's/^/  /' >&2
      die "$(t "pbxproj / RELEASE.md 有 staged 改动，发布 commit 后无法安全恢复。请先 commit 或 unstage（git restore --staged <file>）后重试" "pbxproj / RELEASE.md have staged changes that cannot be safely restored after the release commit. Commit or unstage them first (git restore --staged <file>), then retry")"
   fi
fi

# build 号在 ASC 上是否已存在（任意处理状态），用于判断是否需要重新触发 CI
find_build_any() {
   asc builds list --app "$APP_ID" --platform "$PLATFORM" --build-number "$NEW_BUILD" --output json \
      | json "b=d.get('data',d);print(b[0]['id'] if b else '')"
}

# 防重复提审：目标版本已在审/已发布则直接终止
case "$(v_state "$VERSION")" in
   WAITING_FOR_REVIEW|IN_REVIEW|PENDING_DEVELOPER_RELEASE|PENDING_APPLE_RELEASE|PROCESSING_FOR_APP_STORE|PROCESSING_FOR_DISTRIBUTION|READY_FOR_SALE|READY_FOR_DISTRIBUTION)
      die "$(t "版本 ${VERSION} 在 ASC 状态为 $(v_state "$VERSION")，禁止重复发版/提审" "Version ${VERSION} is in state $(v_state "$VERSION") on ASC; refusing to re-release/re-submit")" ;;
esac

# ---------- bump（幂等：已 bump 过则跳过，Action 失败重跑不会重复 +1） ----------
if should_run bump; then
   if [[ "$CUR_MKT" == "$VERSION" ]]; then
      log "$(t "阶段 bump：MARKETING_VERSION 已是 ${VERSION}（build ${NEW_BUILD}），跳过重复 bump" "Phase bump: MARKETING_VERSION already ${VERSION} (build ${NEW_BUILD}), skipping duplicate bump")"
   else
      log "$(t "阶段 bump：修改 pbxproj + RELEASE.md" "Phase bump: updating pbxproj + RELEASE.md")"
      sed -i '' -E "s/CURRENT_PROJECT_VERSION = [^;]+;/CURRENT_PROJECT_VERSION = ${NEW_BUILD};/g; s/MARKETING_VERSION = [^;]+;/MARKETING_VERSION = ${VERSION};/g" "$PBXPROJ"
      [[ -f RELEASE.md ]] && sed -i '' "s/| Marketing (\`MARKETING_VERSION\`) | \*\*${CUR_MKT}\*\* |/| Marketing (\`MARKETING_VERSION\`) | **${VERSION}** |/; s/| Build (\`CURRENT_PROJECT_VERSION\`) | \*\*${CUR_BUILD}\*\* |/| Build (\`CURRENT_PROJECT_VERSION\`) | **${NEW_BUILD}** |/" RELEASE.md
   fi
   echo "  $(t "各 target 版本号分布：" "Version numbers per target:")"
   version_matrix "$VERSION" "$NEW_BUILD" || die "$(t "有 target 版本号未同步（见上方 ⚠️）——多为该 target 用了 xcconfig/变量，请手动对齐后 --from bump 重跑" "Some targets are out of sync (see ⚠️ above) -- usually the target uses xcconfig/variables; align manually then rerun with --from bump")"
   phase_checkpoint bump
fi

# ---------- push（幂等：按 tag/CI/ASC 实际状态决定是否重新触发） ----------
if should_run push; then
   log "$(t "阶段 push：commit + push ${MAIN_BRANCH}" "Phase push: commit + push ${MAIN_BRANCH}")"
   # P0-1: 使用临时 index 隔离 commit，不提交用户已 staged 的文件
   RELEASE_INDEX=$(mktemp)
   GIT_INDEX_FILE="$RELEASE_INDEX" git read-tree HEAD
   if [[ $PBX_DIRTY == 1 ]]; then
      # 脏 pbxproj — 从 HEAD 取干净副本，只改版本号，写入临时 index
      TMP_PBX=$(mktemp)
      git show "HEAD:${PBXPROJ}" > "$TMP_PBX"
      sed -i '' -E "s/CURRENT_PROJECT_VERSION = [^;]+;/CURRENT_PROJECT_VERSION = ${NEW_BUILD};/g; s/MARKETING_VERSION = [^;]+;/MARKETING_VERSION = ${VERSION};/g" "$TMP_PBX"
      PBX_BLOB=$(git hash-object -w "$TMP_PBX")
      GIT_INDEX_FILE="$RELEASE_INDEX" git update-index --add --cacheinfo 100644 "$PBX_BLOB" "$PBXPROJ"
      rm -f "$TMP_PBX"
   else
      # 干净 pbxproj — worktree 已被 bump 修改，直接写入临时 index
      PBX_BLOB=$(git hash-object -w "$PBXPROJ")
      GIT_INDEX_FILE="$RELEASE_INDEX" git update-index --add --cacheinfo 100644 "$PBX_BLOB" "$PBXPROJ"
   fi
   if [[ -f RELEASE.md ]]; then
      if [[ $RELEASE_MD_DIRTY == 1 ]]; then
         # R5-1: 脏 RELEASE.md — 从 HEAD 取干净副本，只改版本号，写入临时 index
         TMP_REL=$(mktemp)
         if git rev-parse -q --verify "HEAD:RELEASE.md" >/dev/null 2>&1; then
            git show "HEAD:RELEASE.md" > "$TMP_REL"
            sed -i '' "s/| Marketing (\`MARKETING_VERSION\`) | \*\*[^*]*\*\* |/| Marketing (\`MARKETING_VERSION\`) | **${VERSION}** |/; s/| Build (\`CURRENT_PROJECT_VERSION\`) | \*\*[^*]*\*\* |/| Build (\`CURRENT_PROJECT_VERSION\`) | **${NEW_BUILD}** |/" "$TMP_REL"
         else
            # RELEASE.md 不在 HEAD 中 — 创建只含版本号的最小文件
            printf '| Marketing (`MARKETING_VERSION`) | **%s** |\n| Build (`CURRENT_PROJECT_VERSION`) | **%s** |\n' "$VERSION" "$NEW_BUILD" > "$TMP_REL"
         fi
         RELEASE_BLOB=$(git hash-object -w "$TMP_REL")
         GIT_INDEX_FILE="$RELEASE_INDEX" git update-index --add --cacheinfo 100644 "$RELEASE_BLOB" "RELEASE.md"
         rm -f "$TMP_REL"
      else
         RELEASE_BLOB=$(git hash-object -w RELEASE.md)
         GIT_INDEX_FILE="$RELEASE_INDEX" git update-index --add --cacheinfo 100644 "$RELEASE_BLOB" "RELEASE.md"
      fi
   fi
   # 用临时 index 创建 commit，用户原有 index 不受影响
   GIT_INDEX_FILE="$RELEASE_INDEX" git diff --cached --quiet || \
      GIT_INDEX_FILE="$RELEASE_INDEX" git commit -m "$(t "chore: 发布 ${VERSION} (build ${NEW_BUILD})" "chore: release ${VERSION} (build ${NEW_BUILD})")"
   rm -f "$RELEASE_INDEX"
   # R3-2: 发布文件的 index 对齐新 HEAD（push 前置检查已确保这两个文件无用户 staged 改动，
   # 因此对齐不会丢失任何用户状态；其他文件的 index 不碰）
   git update-index --cacheinfo 100644 "$(git rev-parse "HEAD:${PBXPROJ}")" "$PBXPROJ" 2>/dev/null || true
   if [[ -f RELEASE.md ]] && git rev-parse -q --verify "HEAD:RELEASE.md" >/dev/null 2>&1; then
      git update-index --cacheinfo 100644 "$(git rev-parse "HEAD:RELEASE.md")" "RELEASE.md" 2>/dev/null || true
   fi
   git push origin "$MAIN_BRANCH"
   if git rev-parse -q --verify "refs/tags/${TAG}" >/dev/null; then
      if [[ -n "$(find_build_any)" ]]; then
         log "$(t "tag ${TAG} 已存在且 build ${NEW_BUILD} 已上传 ASC，不重新触发 CI（源码若有新改动需重新打包，请先手动 +1 build 再跑）" "tag ${TAG} exists and build ${NEW_BUILD} already uploaded to ASC; not re-triggering CI (if source changed since, bump build +1 manually and rerun)")"
      else
         RUN_STATUS=$(gh run list --workflow "$WORKFLOW_FILE" --branch "$TAG" --limit 1 --json status --jq '.[0].status' 2>/dev/null || echo "")
         if [[ "$RUN_STATUS" == "in_progress" || "$RUN_STATUS" == "queued" ]]; then
            log "$(t "tag ${TAG} 的 CI 正在进行，直接进入等待" "CI for tag ${TAG} is in progress, moving to wait")"
         else
            log "$(t "上次 CI 未产出 build（状态: ${RUN_STATUS:-无}），重打 tag 重新触发（build 号不变，因未上传过）" "Previous CI produced no build (status: ${RUN_STATUS:-none}); re-tagging to retrigger (build number unchanged since nothing was uploaded)")"
            git tag -f "$TAG"
            git push -f origin "$TAG"
            rm -f "$RUN_ID_FILE"      # tag 指向变了，旧 run 作废
         fi
      fi
   else
      git tag "$TAG"
      git push origin "$TAG"
      rm -f "$RUN_ID_FILE"
   fi
   phase_checkpoint push
fi

# ---------- ci：只认「headSha == 当前 tag 指向 commit」的那个 run ----------
TAG_SHA=$(git rev-parse -q --verify "refs/tags/${TAG}^{commit}" 2>/dev/null || echo "")
run_sha() { gh run view "$1" --json headSha --jq '.headSha' 2>/dev/null || echo ""; }
resolve_run_id() {
   gh run list --workflow "$WORKFLOW_FILE" --branch "$TAG" --limit 20 \
      --json databaseId,headSha,createdAt \
      --jq "[.[] | select(.headSha==\"${TAG_SHA}\")] | sort_by(.createdAt) | last | .databaseId // empty" 2>/dev/null || echo ""
}
if should_run ci; then
   if [[ -n "$(find_build_any)" ]]; then
      log "$(t "阶段 ci：build ${NEW_BUILD} 已在 ASC，跳过 CI 等待" "Phase ci: build ${NEW_BUILD} already on ASC, skipping CI wait")"
   else
      log "$(t "阶段 ci：等待 GitHub Action 编译上传" "Phase ci: waiting for GitHub Action to build and upload")"
      [[ -n "$TAG_SHA" ]] || die "$(t "本地找不到 tag ${TAG}，先 --from push 重跑" "tag ${TAG} not found locally; rerun with --from push first")"
      RUN_ID=$(cat "$RUN_ID_FILE" 2>/dev/null || echo "")
      # 续跑时校验记录的 run 是否还对得上当前 tag，对不上就重新解析
      if [[ -n "$RUN_ID" && "$(run_sha "$RUN_ID")" != "$TAG_SHA" ]]; then
         warn "$(t "记录的 run ${RUN_ID} 与当前 tag 指向的 commit 不一致，重新解析" "Recorded run ${RUN_ID} does not match the commit the tag points to; re-resolving")"
         RUN_ID=""
      fi
      if [[ -z "$RUN_ID" ]]; then
         for i in $(seq 1 12); do
            RUN_ID=$(resolve_run_id)
            [[ -n "$RUN_ID" ]] && break
            echo "  $(t "…等待 workflow run 出现 ($i/12)" "...waiting for workflow run to appear ($i/12)")"; sleep 15
         done
      fi
      [[ -n "$RUN_ID" ]] || die "$(t "未找到 ${TAG}（${TAG_SHA:0:7}）触发的 workflow run：gh run list --workflow ${WORKFLOW_FILE}" "No workflow run found for ${TAG} (${TAG_SHA:0:7}): gh run list --workflow ${WORKFLOW_FILE}")"
      printf '%s' "$RUN_ID" > "$RUN_ID_FILE"
      log "$(t "监听 run ${RUN_ID}（commit ${TAG_SHA:0:7}）" "Watching run ${RUN_ID} (commit ${TAG_SHA:0:7})"): $(gh run view "$RUN_ID" --json url --jq .url 2>/dev/null || echo '')"
      if [[ -t 1 && $QUIET == 0 ]]; then
         gh run watch "$RUN_ID" --exit-status \
            || { _ci_fail_summary "$RUN_ID"; die "$(t "CI 失败：gh run view ${RUN_ID} --log-failed；修复后重跑同一命令即可（不会重复 bump）" "CI failed: gh run view ${RUN_ID} --log-failed; fix and rerun the same command (bump will not repeat)")"; }
      else
         # 非 tty（agent / 日志重定向）下 gh run watch 每 3 秒全量重绘刷屏，改为 30 秒一行的安静轮询
         # P1-5: 连续查询失败达到阈值后退出，不无限轮询
         _ci_fail_count=0
         while :; do
            CI_ST=$(gh run view "$RUN_ID" --json status,conclusion --jq '.status + "/" + (.conclusion // "-")' 2>/dev/null || echo "")
            if [[ -z "$CI_ST" ]]; then
               _ci_fail_count=$((_ci_fail_count + 1))
               if [[ $_ci_fail_count -ge 5 ]]; then
                  die "$(t "CI 状态连续 5 次查询失败，终止轮询。手动确认: gh run view ${RUN_ID}" "CI status query failed 5 consecutive times, aborting poll. Verify manually: gh run view ${RUN_ID}")"
               fi
               printf '  %s  CI %s (查询失败 %d/5)\n' "$(date '+%H:%M:%S')" "$(t "查询失败" "query failed")" "$_ci_fail_count"
            else
               _ci_fail_count=0
               printf '  %s  CI %s\n' "$(date '+%H:%M:%S')" "$CI_ST"
            fi
            case "$CI_ST" in
               completed/success) break ;;
               completed/*) _ci_fail_summary "$RUN_ID"; die "$(t "CI 失败（${CI_ST#completed/}）：gh run view ${RUN_ID} --log-failed；修复后重跑同一命令即可（不会重复 bump）" "CI failed (${CI_ST#completed/}): gh run view ${RUN_ID} --log-failed; fix and rerun the same command (bump will not repeat)")" ;;
            esac
            sleep 30
         done
      fi
   fi
   phase_checkpoint ci
fi

# ---------- build：等 ASC 处理 ----------
BUILD_ID=""
resolve_build() {
   BUILD_ID=$(asc builds list --app "$APP_ID" --platform "$PLATFORM" --build-number "$NEW_BUILD" \
      --processing-state VALID --output json | json "b=d.get('data',d);print(b[0]['id'] if b else '')")
}
if should_run build; then
   log "$(t "阶段 build：等待 ASC 处理 build ${NEW_BUILD}（最多 30 分钟）" "Phase build: waiting for ASC to process build ${NEW_BUILD} (up to 30 min)")"
   for i in $(seq 1 30); do
      resolve_build
      [[ -n "$BUILD_ID" ]] && break
      echo "  $(t "…等待中 ($i/30)" "...waiting ($i/30)")"; sleep 60
   done
   [[ -n "$BUILD_ID" ]] || die "$(t "build ${NEW_BUILD} 30 分钟内未变为 VALID" "build ${NEW_BUILD} did not become VALID within 30 min")"
   log "build ${NEW_BUILD} = ${BUILD_ID}"
   asc builds update --build-id "$BUILD_ID" --uses-non-exempt-encryption=false >/dev/null || true
   phase_checkpoint build
else
   # Resolve build if any later phase needs it (stage/notes/submit)
   if should_run stage || should_run notes || should_run submit; then
      resolve_build
      [[ -n "$BUILD_ID" ]] || die "$(t "未找到已处理完成的 build ${NEW_BUILD}" "No processed build ${NEW_BUILD} found")"
   fi
fi

# ---------- stage：建版本（或复用/改名已有草稿）+ 拷元数据 + 挂 build ----------
if should_run stage; then
   load_versions
   VERSION_ID=$(v_id "$VERSION")
   if [[ -n "$VERSION_ID" ]]; then
      log "$(t "阶段 stage：ASC 上已有 ${VERSION}（$(v_state "$VERSION")），跳过创建，只挂 build ${NEW_BUILD}" "Phase stage: ${VERSION} already on ASC ($(v_state "$VERSION")), skipping create, only attaching build ${NEW_BUILD}")"
      asc versions attach-build --version-id "$VERSION_ID" --build "$BUILD_ID" >/dev/null \
         || warn "$(t "attach-build 返回非零（多为已挂同一 build），继续" "attach-build returned non-zero (usually the same build is already attached), continuing")"
   else
      # 场景：ASC 上已有一个别的版本号的 PREPARE_FOR_SUBMISSION 草稿（常见于手工建过版本）
      DRAFT_ROW="$(draft_row "$VERSION")"
      if [[ -n "$DRAFT_ROW" ]]; then
         DRAFT_VER=$(printf '%s' "$DRAFT_ROW" | awk -F'\t' '{print $1}')
         DRAFT_ID=$(printf '%s' "$DRAFT_ROW"  | awk -F'\t' '{print $3}')
         printf '  %s%s%s\n' "$C_YEL" "$(t "发现未提交的草稿版本 ${DRAFT_VER}（PREPARE_FOR_SUBMISSION），与目标 ${VERSION} 不一致" "Found an unsubmitted draft version ${DRAFT_VER} (PREPARE_FOR_SUBMISSION) that differs from target ${VERSION}")" "$C_OFF"
         echo "    $(t "1) 就地把草稿改名为 ${VERSION}（推荐：保留已填的元数据/截图，避免 create 409）" "1) Rename the draft to ${VERSION} in place (recommended: keeps filled metadata/screenshots, avoids create 409)")"
         echo "    $(t "2) 删除草稿后新建 ${VERSION}（会丢弃草稿里手填的内容）" "2) Delete the draft and create ${VERSION} fresh (discards manually entered draft content)")"
         echo "    $(t "3) 中止，我自己去 ASC 处理" "3) Abort; I'll handle it on ASC myself")"
         CHOICE=1
         if [[ $ASSUME_YES == 1 ]]; then
            echo "    $(t "→ --yes：按 1 处理" "-> --yes: proceeding with option 1")"
         elif [[ -t 0 ]]; then
            read -r -p "    $(t "选择 [1/2/3]（回车=1）" "Choose [1/2/3] (Enter=1)"): " CHOICE; CHOICE="${CHOICE:-1}"
         else
            die "$(t "非交互环境下发现版本号不一致的草稿 ${DRAFT_VER}：加 --yes 自动改名，或先手动处理（asc versions update --version-id ${DRAFT_ID} --version ${VERSION}）" "Found a mismatched draft ${DRAFT_VER} in a non-interactive environment: add --yes to auto-rename, or handle manually first (asc versions update --version-id ${DRAFT_ID} --version ${VERSION})")"
         fi
         case "$CHOICE" in
            1) asc versions update --version-id "$DRAFT_ID" --version "$VERSION" --release-type AFTER_APPROVAL >/dev/null \
                  || die "$(t "草稿改名失败：asc versions update --version-id ${DRAFT_ID} --version ${VERSION}" "Draft rename failed: asc versions update --version-id ${DRAFT_ID} --version ${VERSION}")"
               ok "$(t "草稿 ${DRAFT_VER} 已就地改名为 ${VERSION}" "Draft ${DRAFT_VER} renamed in place to ${VERSION}")"
               VERSION_ID="$DRAFT_ID"
               asc versions attach-build --version-id "$VERSION_ID" --build "$BUILD_ID" >/dev/null \
                  || warn "$(t "attach-build 返回非零，继续由 validate 把关" "attach-build returned non-zero; validate will catch real issues")" ;;
            2) asc versions delete --version-id "$DRAFT_ID" --confirm >/dev/null || die "$(t "删除草稿失败（只有 PREPARE_FOR_SUBMISSION 可删）" "Failed to delete draft (only PREPARE_FOR_SUBMISSION versions can be deleted)")"
               ok "$(t "草稿 ${DRAFT_VER} 已删除" "Draft ${DRAFT_VER} deleted")" ;;
            *) die "$(t "已中止（ASC 草稿 ${DRAFT_VER} 未改动）" "Aborted (ASC draft ${DRAFT_VER} untouched)")" ;;
         esac
      fi
      if [[ -z "${VERSION_ID:-}" ]]; then
         # 元数据拷贝源：pbxproj 上一版 → 归一化匹配（1.00 ≡ 1.0）→ 线上版本 → 最近创建的版本
         COPY_FROM=$(resolve_copy_source "$PREV_MKT" "$VERSION")
         [[ -n "$COPY_FROM" ]] || die "$(t "ASC 上没有任何可拷元数据的历史版本；首版请先在 ASC 手工填好元数据/截图，再用本脚本发下一版" "No historical version on ASC to copy metadata from; for the first release fill metadata/screenshots manually on ASC, then use this script for the next one")"
         [[ -n "$PREV_MKT" && "$COPY_FROM" != "$PREV_MKT" ]] && warn "$(t "元数据拷贝源按 ASC 实际版本号取 ${COPY_FROM}（pbxproj 里是 ${PREV_MKT}）" "Metadata copy source resolved to ASC's actual version ${COPY_FROM} (pbxproj says ${PREV_MKT})")"
         log "$(t "阶段 stage：创建 ${VERSION} 并从 ${COPY_FROM} 拷贝元数据" "Phase stage: creating ${VERSION} and copying metadata from ${COPY_FROM}")"
         asc release stage --app "$APP_ID" --version "$VERSION" --platform "$PLATFORM" --build "$BUILD_ID" \
            --copy-metadata-from "$COPY_FROM" --confirm --output json > "${STATE_DIR}/stage.json" 2>&1 \
            || echo "  $(t "（stage 返回非零，多为就绪校验警告，继续由 submit 前的 validate 把关；详情 ${STATE_DIR}/stage.json）" "(stage returned non-zero, usually readiness warnings; the pre-submit validate will catch real issues -- details in ${STATE_DIR}/stage.json)")"
      fi
   fi
   phase_checkpoint stage
fi

# P1-4: 只有后续需要 VERSION_ID 的阶段才执行 ASC 查询
if should_run stage || should_run notes || should_run submit; then
   load_versions
   VERSION_ID=$(v_id "$VERSION")
   [[ -n "$VERSION_ID" ]] || die "$(t "ASC 上找不到版本 ${VERSION}（stage 阶段可能失败，看 ${STATE_DIR}/stage.json）" "Version ${VERSION} not found on ASC (stage may have failed; see ${STATE_DIR}/stage.json)")"
fi

# ---------- notes：What's New（首版没有该字段，自动跳过） ----------
# P0-3: locale gate 提取为独立函数 — 在 submit 前无条件调用，--from submit 不可绕过
locale_gate() {
   local version_id="$1" live_ver="$2"
   # 首版无 live version，跳过 locale gate
   [[ -z "$live_ver" ]] && return 0
   # 如果 notes 阶段已执行过 locale gate，无需重复
   [[ "${LOCALE_GATE_PASSED:-0}" == 1 ]] && return 0
   # ASC 已启用但 config LOCALES 没覆盖的语言 — 默认阻止提审
   # locale discovery 多级回退（ASC (-50) workaround）
   local asc_locales live_vid
   asc_locales=$(asc localizations list --version "$version_id" --output json 2>/dev/null \
      | json "print(' '.join(x['attributes'].get('locale','') for x in d.get('data',[])))" 2>/dev/null || echo "")
   if [[ -z "$asc_locales" ]]; then
      # 回退 1：查线上版本的 localizations
      live_vid=$(v_id "$live_ver")
      if [[ -n "$live_vid" ]]; then
         asc_locales=$(asc localizations list --version "$live_vid" --output json 2>/dev/null \
            | json "print(' '.join(x['attributes'].get('locale','') for x in d.get('data',[])))" 2>/dev/null || echo "")
      fi
   fi
   if [[ -z "$asc_locales" ]]; then
      die "$(t "无法获取 ASC 已启用语言列表（locale discovery 失败）。请手动确认 ASC 已启用语言，确保 config LOCALES 覆盖所有语言后重试" "Could not retrieve ASC enabled locales (locale discovery failed). Manually verify ASC enabled locales, ensure config LOCALES covers all of them, then retry")"
   fi
   # R3-5: ALLOW_STALE_LOCALES 拼写校验 — 放行的 locale 必须真实存在于 ASC 已启用列表
   local sl_hit sl_check
   for sl_check in "${ALLOW_STALE_LOCALES[@]}"; do
      [[ -z "$sl_check" ]] && continue
      sl_hit=0
      for al in $asc_locales; do [[ "$al" == "$sl_check" ]] && sl_hit=1; done
      if [[ $sl_hit == 0 ]]; then
         warn "$(t "--allow-stale-release-notes ${sl_check} 在 ASC 已启用语言中不存在（可能拼写错误，ASC 实际: ${asc_locales}），该放行不会生效" "--allow-stale-release-notes ${sl_check} does not exist among ASC enabled locales (possible typo; ASC has: ${asc_locales}); this exemption has no effect")"
      fi
   done
   local missing_locales="" al hit allowed sl
   for al in $asc_locales; do
      hit=0
      for loc in "${LOCALES[@]}"; do [[ "$al" == "$loc" ]] && hit=1; done
      if [[ $hit == 0 ]]; then
         allowed=0
         for sl in "${ALLOW_STALE_LOCALES[@]}"; do [[ "$al" == "$sl" ]] && allowed=1; done
         if [[ $allowed == 1 ]]; then
            warn "$(t "ASC 已启用 ${al}，--allow-stale-release-notes 放行：该语言的 What's New 沿用旧文案" "Locale ${al} enabled on ASC, --allow-stale-release-notes granted: What's New for this locale keeps the old copy")"
         else
            missing_locales="${missing_locales} ${al}"
         fi
      fi
   done
   if [[ -n "$missing_locales" ]]; then
      for ml in $missing_locales; do
         echo "  $(t "缺少 ${ml} 的 What's New 文案: release-notes/${VERSION}/${ml}.txt" "Missing What's New for ${ml}: release-notes/${VERSION}/${ml}.txt")"
      done
      die "$(t "ASC 已启用语言缺少 What's New 文案。补齐上述文件并把对应 locale 加入 config LOCALES，或使用 --allow-stale-release-notes <locale> 显式放行" "ASC enabled locales missing What's New copy. Create the files above, add the locales to config LOCALES, or use --allow-stale-release-notes <locale> to explicitly allow")"
   fi
   # P0-rem-1: 验证每个 LOCALES 的文案文件存在、非空、不含 TODO
   local rn_file rn_content
   for loc in "${LOCALES[@]}"; do
      rn_file="release-notes/${VERSION}/${loc}.txt"
      if [[ ! -f "$rn_file" ]]; then
         echo "  $(t "缺少 ${loc} 的 What's New 文案: ${rn_file}" "Missing What's New for ${loc}: ${rn_file}")"
         missing_locales="${missing_locales} ${loc}"
      else
         rn_content=$(cat "$rn_file")
         if [[ -z "$(echo "$rn_content" | tr -d '[:space:]')" ]]; then
            echo "  $(t "${loc} 的 What's New 文案为空: ${rn_file}" "What's New for ${loc} is empty: ${rn_file}")"
            missing_locales="${missing_locales} ${loc}"
         elif echo "$rn_content" | grep -qi 'TODO\|FIXME\|PLACEHOLDER'; then
            echo "  $(t "${loc} 的 What's New 文案含 TODO/FIXME/PLACEHOLDER: ${rn_file}" "What's New for ${loc} contains TODO/FIXME/PLACEHOLDER: ${rn_file}")"
            missing_locales="${missing_locales} ${loc}"
         fi
      fi
   done
   if [[ -n "$missing_locales" ]]; then
      die "$(t "What's New 文案存在问题（缺失/空/占位符）。修复上述文件后重试" "What's New copy has issues (missing/empty/placeholder). Fix the files above and retry")"
   fi
   LOCALE_GATE_PASSED=1
}

if should_run notes; then
   LIVE_VER="$(live_version)"
   if [[ -z "$LIVE_VER" ]]; then
      log "$(t "阶段 notes：跳过" "Phase notes: skipped")"
      warn "$(t "这是该 App 的首个版本（ASC 上无已上架版本）——首版不接受 What's New 字段，ASC 会以 409 拒绝写入。release-notes 文件已保留，下次发版自动生效" "This is the app's first version (no live version on ASC) -- first versions don't accept the What's New field and ASC rejects writes with 409. The release-notes files are kept and will apply on the next release")"
   else
      log "$(t "阶段 notes：更新 What's New（${LOCALES[*]}）" "Phase notes: updating What's New (${LOCALES[*]})")"
      # P0-rem-2: 先只读验证全部文案，再统一写入
      _notes_fail=0
      for loc in "${LOCALES[@]}"; do
         f="release-notes/${VERSION}/${loc}.txt"
         if [[ ! -s "$f" ]]; then
            echo "  $(t "缺少 What's New 文案: $f" "Missing What's New file: $f")"
            _notes_fail=1
         elif grep -qi "TODO\|FIXME\|PLACEHOLDER" "$f"; then
            echo "  $(t "$f 仍含 TODO/FIXME/PLACEHOLDER 占位，请先完成文案" "$f still contains a TODO/FIXME/PLACEHOLDER; finish the copy first")"
            _notes_fail=1
         fi
      done
      [[ $_notes_fail == 0 ]] || die "$(t "What's New 文案验证未通过，修复后重试（未写入 ASC）" "What's New copy validation failed; fix and retry (nothing written to ASC)")"
      # F4: locale gate 在写入前执行 — 检查 ASC 已启用语言是否全部覆盖
      locale_gate "$VERSION_ID" "$LIVE_VER"
      # 全部验证通过，统一写入 ASC
      for loc in "${LOCALES[@]}"; do
         f="release-notes/${VERSION}/${loc}.txt"
         asc localizations update --version "$VERSION_ID" --locale "$loc" --whats-new "$(cat "$f")" >/dev/null
         echo "  ✓ $loc"
      done
   fi
   phase_checkpoint notes
fi

# P0-3: locale gate — 在 submit 前无条件调用，--from submit 不可绕过
if should_run submit; then
   LIVE_VER_FOR_GATE="$(live_version)"
   locale_gate "$VERSION_ID" "$LIVE_VER_FOR_GATE"
fi

# ---------- submit：validate 分级打印 → 提审 ----------
if should_run submit; then
   log "$(t "阶段 submit：validate + 提交审核" "Phase submit: validate + submit for review")"
   asc validate --app "$APP_ID" --version-id "$VERSION_ID" --platform "$PLATFORM" --output json > "${STATE_DIR}/validate.json" 2>&1 || true
   python3 - "${STATE_DIR}/validate.json" <<'PY' || die "$(t "validate 有阻塞项（见上方 ✗），修完 --from submit 续跑" "validate has blocking items (see ✗ above); fix and resume with --from submit")"
import json, os, sys
zh = os.environ.get('RELEASE_LANG') == 'zh'
try:
    d = json.load(open(sys.argv[1], encoding='utf-8'))
except Exception:
    print(('  validate 输出无法解析，原文见 %s' if zh else '  validate output could not be parsed; raw file at %s') % sys.argv[1]); raise SystemExit(1)
s = d.get('summary', {})
print('  summary: errors=%s blocking=%s warnings=%s infos=%s'
      % (s.get('errors', 0), s.get('blocking', 0), s.get('warnings', 0), s.get('infos', 0)))
groups = {}
for c in d.get('checks', []):
    groups.setdefault((c.get('severity') or 'info').lower(), []).append(c)
if sys.stdout.isatty():
    mark = {'error': '\033[31m✗\033[0m', 'warning': '\033[33m⚠\033[0m', 'info': '·'}
else:
    mark = {'error': '✗', 'warning': '⚠', 'info': '·'}
for sev in ('error', 'warning', 'info'):
    items = groups.get(sev, [])
    if not items:
        continue
    print('  %s %s (%d)' % (mark.get(sev, '·'), sev.upper(), len(items)))
    for c in items:
        line = '      %s: %s' % (c.get('id', '?'), c.get('message', ''))
        if sev != 'info' and c.get('remediation'):
            line += '\n        ↳ %s' % c['remediation']
        print(line)
raise SystemExit(1 if (s.get('errors', 0) or s.get('blocking', 0)) else 0)
PY
   # 非阻塞的 warning（最常见是某些 locale 缺截图/文案）不阻断流程，但提审前给一次反悔机会
   NWARN=$(json "print(d.get('summary',{}).get('warnings',0))" < "${STATE_DIR}/validate.json" 2>/dev/null || echo 0)
   if [[ "${NWARN:-0}" -gt 0 ]]; then
      if [[ $STRICT == 1 ]]; then
         die "$(t "validate 有 ${NWARN} 项 warning（--strict 模式下阻塞提审），修完 --from submit 续跑" "validate reported ${NWARN} warning(s) (--strict mode blocks); fix and resume with --from submit")"
      fi
      if [[ $ASSUME_YES == 0 && -t 0 ]]; then
         ask "$(t "validate 有 ${NWARN} 项 warning（不阻塞提审），继续提交？" "validate reported ${NWARN} warning(s) (non-blocking); submit anyway?")" || die "$(t "已中止（未提审）；修完 warning 后 --from submit 续跑" "Aborted (not submitted); fix the warnings and resume with --from submit")"
      fi
   fi
   # P0-4/R8-1: 提审事务记录 — 单次原子写入（phase_checkpoint + submission 字段）
   _write_checkpoint() {
      local sid="$1" vid="$2" bid="$3"
      phase_checkpoint submit --submission-id "$sid" --version-id "$vid" --build-id "$bid"
   }

   # P0-4: 重跑先查现有 submission — 如果已有提审记录，直接终止
   # F2: 区分查询成功(无submission)和查询失败 — 失败必须停止，不能继续
   EXISTING_SUB_RAW=$(asc submit status --version-id "$VERSION_ID" --output json 2>&1) || {
      die "$(t "ASC submit status 查询失败（fail-closed），无法确认是否已有提审记录。请手动确认后重试: asc submit status --version-id ${VERSION_ID}" "ASC submit status query failed (fail-closed); cannot confirm if submission exists. Verify manually: asc submit status --version-id ${VERSION_ID}")"
   }
   EXISTING_SUB_STATE=$(printf '%s' "$EXISTING_SUB_RAW" | json "print(d.get('state',''))" 2>/dev/null || echo "")
   # 查询成功但无法解析 → 也可能是 fail
   if [[ -z "$EXISTING_SUB_STATE" ]]; then
      # 检查是否返回了有效 JSON（可能是空对象或无 state 字段 = 无提审记录）
      if ! printf '%s' "$EXISTING_SUB_RAW" | json "print('ok')" >/dev/null 2>&1; then
         die "$(t "ASC submit status 返回不可解析的响应（fail-closed）。请手动确认: asc submit status --version-id ${VERSION_ID}" "ASC submit status returned unparseable response (fail-closed). Verify manually: asc submit status --version-id ${VERSION_ID}")"
      fi
   fi
   if [[ -n "$EXISTING_SUB_STATE" ]]; then
      case "$EXISTING_SUB_STATE" in
         WAITING_FOR_REVIEW|IN_REVIEW)
            EXISTING_SID=$(asc submit status --version-id "$VERSION_ID" --output json 2>/dev/null \
               | json "print(d.get('id',''))" 2>/dev/null || echo "")
            die "$(t "版本 ${VERSION} 已有提审记录（状态: ${EXISTING_SUB_STATE}, ID: ${EXISTING_SID:-未知}），不会重复提审。用 --reconcile 确认状态" "Version ${VERSION} already has a submission (state: ${EXISTING_SUB_STATE}, ID: ${EXISTING_SID:-unknown}); refusing to re-submit. Use --reconcile to check status")" ;;
         APPROVED|ACCEPTED|PENDING_DEVELOPER_RELEASE|PENDING_APPLE_RELEASE|PROCESSING_FOR_APP_STORE|PROCESSING_FOR_DISTRIBUTION|READY_FOR_SALE|READY_FOR_DISTRIBUTION|COMPLETE)
            die "$(t "版本 ${VERSION} 的提审已完成（状态: ${EXISTING_SUB_STATE}），无需重跑" "Version ${VERSION} submission already completed (state: ${EXISTING_SUB_STATE}); no rerun needed")" ;;
      esac
   fi

   # P0-4: 提审事务记录 — SIGINT 时执行 reconciliation
   # P0-rem-5: SIGINT handler — 执行只读 ASC reconciliation，不依赖 submit.json 完整性
   _submit_reconcile() {
      echo ""
      log "$(t "收到中断信号，正在检查提审状态…" "Interrupt received, checking submission status...")"
      # 先检查 submit.json 是否有 submission ID
      if [[ -f "${STATE_DIR}/submit.json" ]]; then
         local sid
         sid=$(json "print(d.get('id',''))" < "${STATE_DIR}/submit.json" 2>/dev/null || echo "")
         if [[ -n "$sid" ]]; then
            _write_checkpoint "$sid" "$VERSION_ID" "$BUILD_ID"
            log "$(t "提审请求已创建: ${sid}。用以下命令确认: asc submit status --id ${sid}" "Submission request created: ${sid}. Confirm with: asc submit status --id ${sid}")"
            exit 0
         fi
      fi
      # submit.json 不完整或不存在 — 只读查询 ASC 确认实际状态
      local _recon_state _recon_sid
      _recon_state=$(asc submit status --version-id "$VERSION_ID" --output json 2>/dev/null \
         | json "print(d.get('state',''))" 2>/dev/null || echo "")
      _recon_sid=$(asc submit status --version-id "$VERSION_ID" --output json 2>/dev/null \
         | json "print(d.get('id',''))" 2>/dev/null || echo "")
      if [[ -n "$_recon_sid" ]]; then
         _write_checkpoint "$_recon_sid" "$VERSION_ID" "$BUILD_ID"
         log "$(t "ASC 查询到提审已创建: ${_recon_sid}（状态: ${_recon_state:-未知}）" "ASC query found submission created: ${_recon_sid} (state: ${_recon_state:-unknown})")"
         exit 0
      fi
      die "$(t "提审可能未完成，请手动确认: asc submit status --version-id ${VERSION_ID}" "Submission may be incomplete; verify manually: asc submit status --version-id ${VERSION_ID}")"
   }
   trap _submit_reconcile INT TERM

   asc review submit --app "$APP_ID" --version-id "$VERSION_ID" --platform "$PLATFORM" --build "$BUILD_ID" \
      --confirm --output json > "${STATE_DIR}/submit.json" 2>&1 || die "$(t "提审失败，详情 ${STATE_DIR}/submit.json" "Submission failed; details in ${STATE_DIR}/submit.json")"

   # P0-4: 立即解析并持久化 submission ID（原子写入）
   SID=$(json "print(d.get('id',''))" < "${STATE_DIR}/submit.json" 2>/dev/null || echo "")
   if [[ -n "$SID" ]]; then
      _write_checkpoint "$SID" "$VERSION_ID" "$BUILD_ID"
      log "$(t "提审请求已创建: ${SID}" "Submission request accepted: ${SID}")"
   else
      warn "$(t "提审命令已返回，但响应中未找到 submission ID，尝试查询…" "Submit command returned but no submission ID in response, querying...")"
   fi

   # Status 查询 — 失败不否定已成功的提审
   STATUS_OUT=$(asc submit status --version-id "$VERSION_ID" --output json 2>&1 || true)
   SID_FROM_STATUS=$(printf '%s' "$STATUS_OUT" | json "print(d.get('id',''))" 2>/dev/null || echo "")
   [[ -n "$SID" ]] || SID="$SID_FROM_STATUS"
   if [[ -n "$SID" ]]; then
      # P0-rem-4: fallback submission ID 也写入 checkpoint
      _write_checkpoint "$SID" "$VERSION_ID" "$BUILD_ID"
      printf '%s' "$STATUS_OUT" | json "import os;zh=os.environ.get('RELEASE_LANG')=='zh';print(('  提审状态:' if zh else '  Submission state:'), d.get('state'), '| submissionId:', d.get('id'))" 2>/dev/null \
         || warn "$(t "状态查询失败，但提审已提交。用 asc submit status --id ${SID} 确认" "Status query failed, but submission was sent. Confirm with asc submit status --id ${SID}")"
   else
      warn "$(t "状态查询失败，请手动确认: asc submit status --version-id ${VERSION_ID}" "Status query failed; verify manually: asc submit status --version-id ${VERSION_ID}")"
   fi

   trap - INT TERM
   notify "$(t "已提审 ${VERSION}" "Submitted ${VERSION}")" "$(t "build ${NEW_BUILD} 已提交审核" "build ${NEW_BUILD} submitted for review")"
   log "$(t "跟进审核进度：./scripts/release.sh --watch-submission ${SID}" "Track review progress: ./scripts/release.sh --watch-submission ${SID}")"
fi

if should_run submit; then
   log "$(t "✅ 完成：${VERSION} (build ${NEW_BUILD}) 已提交审核（Waiting for Review）" "✅ Done: ${VERSION} (build ${NEW_BUILD}) submitted for review (Waiting for Review)")"
else
   LAST_PHASE="${PHASES[$((THROUGH_IDX - 1))]}"
   log "$(t "⏹ 完成至 ${LAST_PHASE} 阶段（--through）：${VERSION} (build ${NEW_BUILD}) 未提审，准备好后 ./scripts/release.sh ${VERSION} --from submit" "⏹ Stopped at ${LAST_PHASE} (--through): ${VERSION} (build ${NEW_BUILD}) not submitted; run ./scripts/release.sh ${VERSION} --from submit when ready")"
fi
