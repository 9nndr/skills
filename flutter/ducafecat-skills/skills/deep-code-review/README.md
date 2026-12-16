# Deep Code Review V2

证据驱动的代码审查 Skill。保留 V1 的 Manifest + 双 Agent 架构，强化 Git Diff 安全、规则路由、Finding 证据结构和审查覆盖证明。

## 目录

```text
deep-code-review/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── standards.md
│   └── ai_review_rules/
│       ├── reviewer.md
│       ├── security.md
│       ├── architect.md
│       ├── runtime_performance.md
│       ├── devops.md
│       ├── product_contract.md
│       └── testing.md
└── scripts/
    ├── build-review-manifest.mjs
    ├── build-review-manifest.test.mjs
    └── skill-structure.test.mjs
```

## 使用

从目标仓库根目录执行：

```bash
node "/path/to/deep-code-review/scripts/build-review-manifest.mjs" --repo "$PWD"
```

指定比较基线：

```bash
node "/path/to/deep-code-review/scripts/build-review-manifest.mjs" --repo "$PWD" --base main
```

`--base` 收集 `<base>...HEAD`、staged、unstaged 和 untracked 变更。成功时 stdout 只输出临时 `manifest.json` 路径；Manifest 中包含各 patch layer 的路径、文件数、hunk 数和规则路由原因。审查完成后按 `tempDirectory` 清理临时目录。

## 测试

需要 Node.js 20 或更新版本；无需安装 npm 依赖。

```bash
node --test scripts/*.test.mjs
```

## V2 重点

- Git Diff 禁止 external diff 和 textconv，避免读取 diff 时执行仓库配置的外部程序。
- Untracked 文件通过 Git numstat 与全文件 NUL 扫描识别二进制；尊重 `.gitattributes` 的 binary / `-diff` 语义。
- 支持 `--repo`，Skill 安装目录与目标仓库目录解耦。
- 安全规则不再只依赖 auth/token 路径名，增加 SQL、命令、文件、模板、网络请求、权限和反序列化等风险信号。
- 扩展性能、业务契约、DevOps 规则路由；新增 `testing.md`。
- Manifest v2 增加规则路由原因和 patch 文件/hunk/字节统计。
- Finding 统一要求证据链、触发条件、影响、置信度和验证状态；增加 Coverage 完整性核查。
- 增加仓库内容 Prompt Injection 边界，默认不执行被审查仓库代码或脚本。
