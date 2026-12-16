# Changelog

## V2

- 修正 Skill 安装目录与目标仓库目录混用的问题，新增 `--repo`。
- 所有 tracked / untracked Git Diff 统一禁用 external diff 和 textconv。
- untracked 文件使用 Git numstat 判断 binary 属性，并扫描完整文件内容中的 NUL byte。
- 增强 Security 路由：覆盖 SQL、命令执行、文件路径、模板渲染、SSRF、权限和反序列化等信号。
- 扩展 Performance、Product Contract、DevOps 路由；增加多语言依赖锁文件识别。
- 新增 `testing.md`，审查回归测试、边界、异常、并发和断言质量。
- Manifest 升级到 v2，增加路由原因及各 patch layer 的文件数、hunk 数和字节数。
- 统一 Finding 证据字段，增加 Confidence、Validation 和 Coverage 完整性要求。
- 增加仓库内容 Prompt Injection 防护与默认不执行仓库脚本的安全边界。
- 自动化测试从 20 项扩展到 32 项，覆盖上述回归场景。
