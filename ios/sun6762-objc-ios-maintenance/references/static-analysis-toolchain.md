# 静态扫描工具链

当任务涉及 Objective-C 静态扫描、clang static analyzer、`xcodebuild analyze`、Infer、OCLint、`-Wall`、warning 分级、CI 质量门禁或老项目几千条警告治理时读取本文件。目标是先建立基线，再阻断新增问题，最后分批清债。

## 快速目录

- 落地原则
- clang static analyzer
- Infer
- OCLint
- Warning 分级治理
- CI 接入
- 本 skill 扫描脚本
- 验证清单

## 落地原则

静态工具链不是一次性把所有警告清零，而是形成可持续治理：

1. 先固定构建环境：Xcode、Ruby/CocoaPods、SPM、scheme、configuration、SDK 和 CI 镜像。
2. 先跑全量扫描拿 baseline，不直接阻断主干。
3. 给 warning 分级：会崩溃/安全/数据损坏优先，风格和低风险最后。
4. 只阻断新增或被修改文件中的高优先级问题。
5. 每类 warning 有 owner、修复策略和误报处理方式。
6. 每次升级 Xcode 或工具版本，都重新评估 baseline drift。

## clang static analyzer

优先用 Xcode 自带 analyzer 建立第一层安全网：

```bash
xcodebuild analyze \
  -workspace App.xcworkspace \
  -scheme App \
  -configuration Debug \
  -destination 'generic/platform=iOS'
```

关注：

- Null dereference。
- Memory leaks / CoreFoundation ownership。
- Dead stores。
- Logic errors。
- API misuse。

建议：

- 先对主 App target 跑，再覆盖 extension、framework 和 test host。
- 保存 analyzer 输出，例如 `.xcresult` 或文本日志，便于 baseline。
- 对 CF/Security/CoreGraphics 命中结合 Create/Copy/Get 规则复核。
- 不要用大面积 suppression 掩盖真实所有权问题。

## Infer

Infer 适合补充 Objective-C/C/C++ 的空指针、资源泄漏、循环引用和并发线索。它依赖构建捕获，老项目可能需要先收敛构建命令。

典型流程：

```bash
infer run -- xcodebuild \
  -workspace App.xcworkspace \
  -scheme App \
  -configuration Debug \
  -sdk iphonesimulator \
  build
```

落地建议：

- 先在 CI nightly 或手动任务跑，不要直接阻断每次 PR。
- 对第三方 Pods、生成代码和历史 vendor 目录设置排除。
- 先关注新增问题和高置信度问题。
- 对 retain cycle、resource leak 和 null dereference 命中，回到代码路径确认生命周期。

常见阻碍：

- 构建脚本依赖本机环境。
- `xcodebuild` scheme 不稳定。
- Pods/SPM 生成代码噪声过多。
- 工具版本和 Xcode 版本不兼容。

## OCLint

OCLint 更偏复杂度、风格、坏味道和部分 bug pattern。适合配合重构治理，但不建议把所有规则直接作为阻断门禁。

适合先启用：

- Long method / large class，用于定位 Massive ViewController。
- High cyclomatic complexity。
- Too many parameters。
- Empty if/else/catch。
- Constant conditional。

谨慎启用：

- 命名、行宽、风格类规则。
- 老项目全量复杂度规则。可以先生成报表，不阻断。

治理方式：

- 对新增或改动文件设置更严格阈值。
- 对历史大文件建立排行榜，按业务风险和变更频率拆。
- 与 `references/refactoring-safety-net.md` 配合：复杂度高不代表可以无测试拆分。

## Warning 分级治理

老项目在 `-Wall` 下可能有几千条 warning。治理顺序建议：

P0 阻断：

- 可能导致崩溃、数据损坏或安全问题的 warning。
- `implicit function declaration`、类型不匹配、nullability 违约、format string 错误、ARC/CF ownership 明确问题。
- Release/Archive 中影响链接、签名或资源的 warning/error。

P1 近期清理：

- deprecated API，尤其是审核风险 API。
- unguarded availability。
- unreachable/dead code 中仍带副作用疑点。
- nullable/generics 缺失导致 Swift 调用风险。

P2 分批清债：

- unused variable/import。
- shadow、conversion、枚举 exhaustive。
- 文档、命名、复杂度和风格问题。

治理策略：

- 生成 baseline 文件，记录当前 warning 的 file、line、type、message hash。
- CI 只阻断新增 warning 或 P0/P1 新增。
- 对每个目录设 owner 和目标，例如每周清理 Top 20。
- 删除无意义 `#pragma clang diagnostic ignored`；确需 suppression 时写明原因和作用范围。
- 不要为了消 warning 改变 ABI、selector、序列化 key 或 Swift 导入结果。

## CI 接入

推荐分层：

- PR 快速检查：编译、单测、`scripts/scan_objc_risks.py --min-level warning`、新增 warning diff。
- Nightly：clang analyze、Infer、OCLint 全量报表。
- Release/Archive：隐私清单、安全线索、符号/dSYM、ATS 和推送配置检查。

输出格式：

- 人类可读摘要。
- JSON 或 SARIF 供 CI 注释。
- baseline diff，突出新增和已修复。

失败策略：

- 初期只在 P0 或新增高风险上 fail。
- 历史噪声用 baseline 容忍，但不能让 baseline 增长。
- 工具自身失败和构建失败分开报；不要把 analyzer 崩溃当作代码无问题。

## 本 skill 扫描脚本

`scripts/scan_objc_risks.py` 是轻量启发式扫描，适合在没有完整 Xcode 构建环境时先找线索：

```bash
python3 scripts/scan_objc_risks.py /path/to/YourProject --category toolchain
python3 scripts/scan_objc_risks.py /path/to/YourProject --category security
python3 scripts/scan_objc_risks.py /path/to/YourProject --category background
python3 scripts/scan_objc_risks.py /path/to/YourProject --min-level warning
python3 scripts/scan_objc_risks.py /path/to/YourProject --format json --max-findings 100
```

它不能替代 clang analyzer、Infer 或 OCLint。脚本命中要结合构建配置、调用路径、target、configuration 和业务语义人工确认。

## 验证清单

- 是否固定 Xcode、CocoaPods/SPM、scheme、configuration 和 CI 环境？
- 是否先建立 baseline，而不是直接要求清空历史几千条 warning？
- 是否只阻断新增 warning 或 P0/P1 高风险问题？
- clang analyzer 是否覆盖主 App、extension 和 framework target？
- Infer 是否排除了第三方/生成代码噪声，并能稳定捕获构建？
- OCLint 是否先用于复杂度排行和重构候选，而不是风格噪声阻断？
- suppression 是否小范围、有原因、可复查？
- warning 修复是否保持 ABI、selector、序列化 key、Swift 导入和业务行为兼容？
- CI 输出是否能区分工具失败、构建失败、扫描命中和新增问题？
