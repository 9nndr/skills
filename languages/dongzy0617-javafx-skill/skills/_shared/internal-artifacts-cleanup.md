# Internal Artifacts Cleanup — Authoritative Reference

> **单一真相源**：本文件定义 JavaFX 技能集生成的"内部文件"分类、清理时机与清理规则。
> 所有技能（developer / reviewer / architect / designer / requirements / refactorer / ruoyi-aligner）均引用本文件。
> 核心原则：**skill 生成的内部文件在使用完毕后必须清理，不污染用户项目目录**。

---

## 1. 文件分类

### 1.1 Skill 内部文件（必须清理）

这些文件是 skill 工具链的内部状态/临时产物，**不影响项目编译运行**，在 loop 交付后必须删除：

| 文件 | 生成者 | 用途 | 清理时机 |
|------|--------|------|---------|
| `.loop-config.json` | 外部集成层/用户 | loop 配置（技术栈决策、loop 参数） | loop 交付后 |
| `.loop-state.json` | 外部集成层/用户 | loop 状态机（轮次、审查结果、修复记录） | loop 交付后 |
| `.fix-backup/` | developer (Step 5.5) | 修复前文件备份目录（含 manifest.json） | loop 通过质量门禁后 |
| `review-report.md` | code-reviewer | 代码审查报告（Markdown 版） | loop 交付后 |
| `review-report.json` | code-reviewer | 代码审查报告（JSON 版） | loop 交付后 |
| `architecture-report.md` | architect | 架构设计报告（Markdown 版） | loop 交付后 |
| `architecture-report.json` | architect | 架构设计报告（JSON 版） | loop 交付后 |
| `design-report.md` | designer | UI 设计报告（Markdown 版） | loop 交付后 |
| `design-report.json` | designer | UI 设计报告（JSON 版） | loop 交付后 |
| `requirements-report.md` | requirements | 需求工程报告（Markdown 版） | loop 交付后 |
| `requirements-report.json` | requirements | 需求工程报告（JSON 版） | loop 交付后 |
| `refactor-report.md` | refactorer | 重构计划报告（Markdown 版） | loop 交付后 |
| `refactor-report.json` | refactorer | 重构计划报告（JSON 版） | loop 交付后 |
| `alignment-report.md` | ruoyi-aligner | UI 对齐报告（Markdown 版） | loop 交付后 |
| `alignment-report.json` | ruoyi-aligner | UI 对齐报告（JSON 版） | loop 交付后 |
| `build-toolchain.json` | developer (Step 2) | 构建工具链配置（从 tech_stack 映射） | loop 交付后 |

### 1.2 Skill 生成但用户可保留的文件（不清理）

这些文件虽然由 skill 生成，但属于项目文档或配置，**对项目有长期价值**，不清理：

| 文件 | 生成者 | 保留理由 |
|------|--------|---------|
| `requirements.md` | developer (Step 1) | 项目需求文档，含 FR/NFR 和 RTM，便于日后维护 |
| `architecture/` 目录 | architect | 架构设计产物（UML、ADR），属于项目文档 |
| `design/` 目录 | designer | UI 设计产物（FXML 原型、CSS 主题、交互流程），属于项目文档 |

### 1.3 项目配置文件（不清理）

这些文件由 skill 生成，但 **pom.xml 依赖它们**，删除会导致 `mvn compile` 报错，不清理：

| 文件 | 依赖方 |
|------|--------|
| `checkstyle.xml` | pom.xml → `maven-checkstyle-plugin` |
| `pmd-ruleset.xml` | pom.xml → `maven-pmd-plugin` |
| `spotbugs-exclude.xml` | pom.xml → `spotbugs-maven-plugin` |

### 1.4 Maven 构建产物（不归 skill 管理）

`target/` 目录是 Maven 标准构建输出，由 `mvn clean` 管理，skill 不负责清理：

| 路径 | 内容 |
|------|------|
| `target/classes/` | 编译后的 .class 文件 |
| `target/test-classes/` | 测试编译输出 |
| `target/site/jacoco/` | JaCoCo 覆盖率报告 |
| `target/surefire-reports/` | 测试报告 |

---

## 2. 清理规则

### 规则 1：交付时清理

当 loop status 设为 `"delivered"` 或 `"shipped"`（由外部集成层/developer 最终交付时设置）时，必须执行内部文件清理：

1. 删除 §1.1 表中列出的所有 skill 内部文件
2. 保留 §1.2（项目文档）和 §1.3（项目配置文件）
3. 不触碰 §1.4（Maven 构建产物）
4. 清理完成后在最终交付报告中列出已删除的文件清单

### 规则 2：暂停时保留

当 loop status 为 `"paused"`（达到最大轮次、非收敛、用户暂停）时，**不清理**内部文件——保留以便用户检查或恢复 loop：

- `.loop-state.json` 保留（支持跨会话恢复）
- `.fix-backup/` 保留（支持回滚）
- 所有报告文件保留（供用户查看失败原因）

### 规则 3：用户显式控制

用户可随时通过以下方式控制清理行为：

- **手动清理**：删除 §1.1 中列出的文件，不影响项目编译运行
- **`.loop-config.json` 中设置 `"cleanup_internal": false`**：禁止外部集成层自动清理（默认为 `true`）
- **恢复 loop**：若用户希望恢复 paused 的 loop，内部文件必须保留

### 规则 4：清理验证

清理后，外部集成层/developer 必须验证：

1. §1.1 中的文件已全部删除
2. `pom.xml` 引用的配置文件（§1.3）仍然存在
3. 项目文档（§1.2）仍然存在
4. `mvn compile -q` 仍然成功（验证清理未破坏项目）

---

## 3. 清理文件清单模板

外部集成层/developer 在交付报告中输出以下清单：

```markdown
## Internal Artifacts Cleanup

### Deleted (skill internal files)
- [x] .loop-config.json
- [x] .loop-state.json
- [x] .fix-backup/ (directory)
- [x] review-report.md
- [x] review-report.json
- [x] build-toolchain.json

### Preserved (project documents)
- [x] requirements.md
- [x] architecture/ (if exists)
- [x] design/ (if exists)

### Preserved (project config, pom.xml depends on)
- [x] checkstyle.xml
- [x] pmd-ruleset.xml
- [x] spotbugs-exclude.xml

### Not managed by skill
- [ ] target/ (use `mvn clean` to remove)
```

---

## 4. 引用关系

| 引用方 | 引用位置 | 用途 |
|--------|----------|------|
| `javafx-developer` | Step 6 Delivery | 执行清理，输出清理清单 |
| 所有技能 | 报告输出 | 了解自身产出的报告文件是否会被清理 |

---

*本文件为 skill 内部文件清理规则的单一真相源。各技能不应自行定义清理逻辑，统一引用本文件。*
