# ios-appstore-release

[English](README.md) | 简体中文

一条命令完成 iOS App Store 发版全流程，打包为 [Agent Skill](https://agentskills.io) + 可直接落地的脚本。

![One command. Bump to review.](image.png)

一条命令完成 iOS 发版全流程：

```
bump 版本号 → push tag 触发 GitHub Actions 编译上传 → 等待 ASC 处理
→ 创建版本并拷贝元数据 → 更新 What's New → 提交审核（Waiting for Review）
```

```bash
./scripts/release.sh 1.20            # 全程无人值守，约 20-40 分钟
./scripts/release.sh 1.20 --from ci  # 任一阶段失败，重跑同一命令自动续跑
./scripts/release.sh --check         # 首次使用：交互式引导建立 gh 登录 / secret / asc 认证
./scripts/release.sh --doctor-project  # 只读诊断项目配置健康度（不修改任何文件）
./scripts/release.sh --reconcile     # 检查中断的提审状态，确认或重试
./scripts/release.sh --watch-submission <submissionId>   # 提审后轮询审核状态，终态弹通知
```

## 适用场景

**适合：**

- **独立开发者 / 小团队的常规迭代发版**——每次发版流程固定（改版本号、编译、传 ASC、填 What's New、提审），纯重复劳动，最值得自动化
- **代码托管在 GitHub、用 GitHub Actions 编译**的 iOS 项目——tag 触发云端出包，本机无需装 Xcode 证书环境，甚至可以在任何一台 Mac 上发版
- **多个 App 复用同一套流程**——脚本零硬编码，每个项目只需一份 `release.config.sh`，接入成本约 10 分钟
- **配合 AI Agent 使用**——对 AI 说「发版 1.20」即可全程托管，中断后随时续跑

**不适合：**

- 非 GitHub CI（Xcode Cloud / Bitrise / Jenkins 等需自行改造 `push → ci` 阶段）
- 需要每次人工调整分阶段发布、定时发布等复杂发布策略的场景（提审后仍可去 ASC 手动配置）

**首版与升级版都支持，但行为不同：**

| | 首版（ASC 上还无已上架版本） | 升级版（已有 live 版本） |
|---|---|---|
| 元数据 / 截图 | 需先在 ASC 网页手工填齐，脚本不代填 | 从上一版自动拷贝 |
| What's New | ASC 不接受该字段（写入会 409），脚本自动跳过并保留文案供下次使用 | `LOCALES` 里每个语言都必需 |

## 特性

- **幂等可重入**：失败后重跑同一命令，按真实状态（pbxproj / git tag / CI / ASC）自动跳过已完成阶段——不会重复 bump 版本号、不会重复提审
- **断点续跑**：`--from bump|push|ci|build|stage|notes|submit` 从任意阶段继续
- **防串 App**：config 里的 `APP_ID` 会和 `project.pbxproj` 的 bundle id 强校验（本地与 workflow 两道门）——不一致在写任何数据前就中止，`--check` 还会问你要不要自动改正 config
- **版本号矩阵**：bump 后打印每个 build configuration 的 `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` 并对比，Widget / Extension 等 target 落后直接中止，不会半改半发
- **run id 绑定**：只监听当前 tag 指向 commit 触发的那个 run，重打 tag 也不会等到旧 run 的结果
- **草稿智能处理**：ASC 上已有别的版本号的 `PREPARE_FOR_SUBMISSION` 草稿时，就地改版本号（保留已填元数据）而不是报 409；版本号归一化对比，`1.00` 与 `1.0` 视为同一个
- **validate 分级输出**：按 error / warning / info 分组打印并附修复建议，有 blocking 项直接中止提审
- **提审后监控**：`--watch-submission` 轮询到终态，弹 macOS 通知，可选推 Slack / 飞书 / 钉钉 webhook
- **防呆门禁**：目标版本已在审/已发布直接终止；What's New 缺失或含 TODO 拒绝提审；重跑前检查已有提审记录，防止重复提审
- **提审事务恢复**：`--reconcile` 检查中断后的 checkpoint 状态，查询 ASC 实际提审状态，建议重试或等待
- **项目诊断**：`--doctor-project` 只读检查配置、Git 状态、依赖锁定文件、ASC/gh 认证、workflow 文件——不修改任何文件
- **Git LFS 验证**：CI checkout 后显式检测 LFS pointer 文件，自动拉取真实内容，拉取失败则 fail-closed
- **可复现构建**：CI 检查 Podfile.lock 和 SPM Package.resolved；Gemfile.lock 通过 `bundle exec` 固定 CocoaPods 版本
- **项目 hooks**：可选 `scripts/release-hooks/pre-archive.sh`、`post-archive.sh`、`post-checkout.sh` 自定义构建步骤
- **Git 工作区安全**：release commit 使用临时 Git index（`GIT_INDEX_FILE`），不会包含用户 staged 文件；dirty pbxproj 在所有阶段前检测
- **CI 轮询韧性**：安静模式跟踪连续查询失败次数，5 次后终止而非无限轮询
- **preflight 自检**：每次发版前检查 macOS、git/gh/asc/python3、gh 与 asc 认证、GitHub secret 及分发证书——含 asc 能力探测，版本过旧缺子命令时提示 `brew upgrade asc`；缺项打印可复制的建立命令，`--check` 模式交互式代建（含 .p8 自动 base64 写入 GitHub secret）
- **零硬编码**：项目参数全部在 `release.config.sh`，脚本本身跨项目通用；兼容 macOS 自带 bash 3.2
- **双语输出**：运行时文案跟随环境语言（`$LC_ALL`/`$LANG` 以 `zh` 开头 → 中文，其余英文），也可用 `RELEASE_LANG=zh` / `RELEASE_LANG=en` 显式指定
- **iOS & macOS App 都支持**：Mac App Store 发版同样可用——配置里设 `PLATFORM="MAC_OS"`，workflow 的 `DESTINATION` 改为 `generic/platform=macOS` 即可
- **ExportOptions 生成器**：`--gen-export-plist [app-store-connect|development|release-testing|enterprise]`，不用手改 XML

## 依赖

仅支持 macOS（发版脚本在本机运行，asc 认证存本机 Keychain；编译在 GitHub Actions 的 macOS runner 上完成，本机无需 Xcode 签名环境）。

[gh](https://cli.github.com)、[asc](https://github.com/rudrankriyam/App-Store-Connect-CLI)、python3、git

```bash
brew install gh asc
```

## 用作 Agent Skill

克隆到你的 agent skills 目录即完成安装：

```bash
# Claude Code
git clone https://github.com/ihugang/ios-appstore-release.git ~/.claude/skills/ios-appstore-release

# 通用 agent（Qoder、Codex 等）
git clone https://github.com/ihugang/ios-appstore-release.git ~/.agents/skills/ios-appstore-release
```

然后对 AI 说「发版 1.20」即可。指令见 [SKILL.md](SKILL.md)，实战排错见 [reference.md](reference.md)。

## 手动接入项目（不用 AI 也能用）

1. 拷贝 `templates/release.sh` → 项目 `scripts/release.sh`（`chmod +x`，不用改）
2. 拷贝 `templates/release.config.sh` → `scripts/release.config.sh`，按注释改 `<EDIT>` 项
3. 拷贝 `templates/ios-release.yml` → `.github/workflows/`，改 `# EDIT` 标记（WORKSPACE **或** PROJECT、PBXPROJ、SCHEME、BUNDLE_ID、ASC_APP_ID、Team、ASC Key）；macOS App 另需把 `DESTINATION` 改为 `generic/platform=macOS`
4. Info.plist 加 `ITSAppUsesNonExemptEncryption` = `NO`（如适用）；项目还没有 `ExportOptions.plist` 则跑 `./scripts/release.sh --gen-export-plist`
5. `./scripts/release.sh --check` 全绿后即可发版

workflow 默认跑在 `macos-26`（Xcode 26 + iOS 26 SDK）。用不到 iOS 26 SDK 的项目可以换到排队更快的 runner：
`gh variable set RUNNER_LABEL --body macos-15`（同时把 `XCODE_VERSION` 改成 `16.x`）。

安全边界：`.p8` 私钥永不进仓库，只经管道写入 GitHub secret；asc 认证存本机 Keychain。

## License

MIT
