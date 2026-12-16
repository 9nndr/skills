# shellcheck shell=bash
# shellcheck disable=SC2034  # 本文件被 release.sh source，变量在使用方可见
# scripts/release.sh 的项目配置 —— 每个项目只改这个文件，不改 release.sh
#
# 新项目接入步骤：
#   1. 拷贝 scripts/release.sh + scripts/release.config.sh + .github/workflows/<workflow>.yml
#   2. 按下面注释改每一项
#   3. ./scripts/release.sh --check 引导建立 gh 登录 / GitHub secret / asc 认证

APP_ID="<EDIT: ASC App ID>"                    # 查询: asc apps list；写错会被 --check 拦下并提议自动对齐
PBXPROJ="<EDIT: YourApp.xcodeproj/project.pbxproj>"   # 含 MARKETING_VERSION 的 pbxproj 路径
LOCALES=(en-US)                                # What's New 必须提供的语言（与 ASC 已启用语言对应）
TAG_PREFIX="ios-v"                             # 触发 CI 的 tag 前缀，如 ios-v1.2
WORKFLOW_FILE="ios-release.yml"                # .github/workflows/ 下负责编译上传的文件名
MAIN_BRANCH="main"                             # 主分支名（master 或 main）
PLATFORM="IOS"                                 # ASC 平台：IOS 或 MAC_OS（macOS App 另需改 workflow 的 archive destination）
ASC_KEY_HINT=""                                # 仅用于提示语，如 "Key ID XXXX"，可留空

# ---- 以下均可留默认（有内置值）----
BUNDLE_ID=""                                   # 留空则从 pbxproj 推断主 App bundle id（取最短的那个）
DEVELOPMENT_TEAM=""                            # 仅 --gen-export-plist 用；留空则从 pbxproj 读
EXPORT_METHOD="app-store-connect"              # --gen-export-plist 的默认 method
NOTIFY_WEBHOOK=""                              # Slack/钉钉/飞书 incoming webhook，提审结果推送用
WATCH_INTERVAL_MIN=15                          # --watch-submission 的轮询间隔（分钟）

