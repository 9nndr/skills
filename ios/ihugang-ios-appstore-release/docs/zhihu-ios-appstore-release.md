# 我把 App Store 发版做成了「一条命令」：iOS / macOS 通吃，从改版本号到提审全自动，顺便让 AI 替我干活

## 起因：每次发版都像考一次科目二

做独立开发的都懂，App Store 发版这件事，技术含量不高，但步骤又多又碎：

1. 改 `MARKETING_VERSION` 和 `CURRENT_PROJECT_VERSION`
2. Archive → 签名 → 上传
3. 等 App Store Connect 处理构建（这一步只能干等）
4. 网页上新建版本、挂构建
5. 一个语言一个语言地填 What's New
6. 提交审核，然后隔一会儿刷一次状态

每一步都不难，但每一步都可能出岔子：版本号忘了同步、构建处理完忘了回来挂、What's New 中英文漏了一边、提审按钮点完才发现 metadata 缺项被打回……一套流程走完，一个下午没了。如果你同时维护 iPhone 应用和 Mac 应用，这套罪还得受两遍。

上个月给我的藏书管理 App「书非借」（b00k）发 1.08 的时候，我终于受不了了——这么标准化的流程，凭什么不能一条命令跑完？

于是有了这个开源项目：**ios-appstore-release**（名字里带 iOS，但 **Mac App Store 发版同样支持**，下文会讲）。

> GitHub：https://github.com/ihugang/ios-appstore-release

## 它长什么样

发一个版本，就这一条：

```bash
./scripts/release.sh 1.09
```

然后它会自动完成整条流水线：

```
bump → push → ci → build → stage → notes → validate → submit
```

- **bump**：改 pbxproj 里的版本号和 build 号，提交并打 tag
- **push**：推 tag，触发 GitHub Actions
- **ci**：云端 runner 上 archive + 签名 + 上传 ASC（本机不用装匹配的 Xcode，不占本机 CPU）
- **build**：轮询等 App Store Connect 处理完构建
- **stage**：自动建版本、挂构建
- **notes**：把各语言 What's New 写进去
- **validate**：提审前预检，error / warning / info 分级输出，有 blocking 项直接拦住
- **submit**：提交审核

中途断了怎么办？**每个阶段都可以断点续传**：

```bash
./scripts/release.sh 1.09 --from stage   # 从建版本这步继续
./scripts/release.sh 1.09 --dry-run      # 只看计划，不动手
```

提审之后不想守着刷网页？

```bash
./scripts/release.sh 1.09 --watch-submission
```

它会一直轮询到终态，过审/被拒时弹 macOS 通知，还能推 Slack / 飞书 / 钉钉 webhook。半夜过审，早上起来手机上已经有消息了。

## 不只是 iOS：macOS App 也是一条命令

这条流水线对 **Mac App Store** 同样成立。切换成本低到只有两行配置：

```bash
# release.config.sh
PLATFORM="MAC_OS"        # 缺省是 IOS

# workflow 里的构建目标
DESTINATION="generic/platform=macOS"
```

其余的 bump、CI 构建上传、等处理、建版本、What's New、validate、submit，全部一模一样——因为底层走的都是 App Store Connect API，平台只是一个参数。iPhone 应用和 Mac 应用各放一份 config，两个产品线用同一套脚本发版。

## 几个我觉得值得说的设计

### 1. 首次配置也是自动的：`--check`

装完先跑一次：

```bash
./scripts/release.sh --check
```

它会逐项检查环境并**交互式代建**：gh 没登录？当场拉起登录。GitHub secret 没配？把 .p8 拖进来，自动 base64 写进仓库 secret。asc 版本太旧缺子命令？提示 `brew upgrade asc`。全绿了才让你发版。

之后每次发版前还会自动跑一遍 preflight，缺什么直接打印可复制的修复命令，而不是跑到一半再报错。

### 2. 防串 App：宁可不发，不能发错

脚本里的 `APP_ID` 会和 `project.pbxproj` 里的 bundle id **强校验**，本地一道、CI workflow 里再一道。手里维护多个 App 的人应该能体会这个校验值多少钱——把 A 应用的版本提到 B 应用上，是真的有人干过的事故。

### 3. 零硬编码，任何项目五分钟接入

所有项目参数都在一个 `release.config.sh` 里：

```bash
APP_ID="6741096319"
TAG_PREFIX="ios-v"
PLATFORM="IOS"          # 或 MAC_OS
NOTES_ZH="修复若干问题"
NOTES_EN="Bug fixes"
```

脚本本身跨项目通用，而且**兼容 macOS 自带的 bash 3.2**——不需要你 brew 装新版 bash。

### 4. 双语输出

运行时文案跟随你的环境语言：`$LANG` 以 `zh` 开头就说中文，否则说英文，也可以 `RELEASE_LANG=en` 强制指定。发给国外同事用不需要任何改动。

## 更有意思的部分：它同时是一个 AI Agent Skill

这个项目除了脚本，还带一份 `SKILL.md`——这是给 Claude Code / Qoder 这类 AI 编程助手看的「操作手册」。装上之后，你可以直接对 AI 说：

> 「帮我发个 1.09，What's New 写一下这次的改动」

AI 会自己读 git log 起草各语言的更新说明、跑 dry-run 给你确认、执行流水线、出错了按 `reference.md` 里沉淀的 8 类高频故障自己排查。相当于你雇了一个熟练的发版工程师，而脚本是他的工具箱。

`reference.md` 里那些坑，全是我真实踩出来的：`review submit` 和 `publish appstore` 的语义区别、stage 被已有草稿版本挡住怎么办、构建处理状态的双字段陷阱……这些经验固化成文档后，AI 每次都能绕开。

## 依赖

就三样，全部 brew 可装：

- [asc](https://github.com/rudrankriyam/App-Store-Connect-CLI) —— App Store Connect 命令行
- gh —— GitHub CLI（触发和监控 Actions）
- python3 —— macOS 自带

CI 侧只需要一个 GitHub 仓库 secret（ASC API 的 .p8 密钥，`--check` 会帮你配好）。

## 最后

「书非借」1.08 和之后的版本都是用它发的：敲一条命令，去泡杯茶，回来看通知。整个过程中我打开 App Store Connect 网页的次数是——零。

发版本该如此，iPhone 应用如此，Mac 应用也如此。

项目开源（MIT），欢迎 Star / PR：
**https://github.com/ihugang/ios-appstore-release**
