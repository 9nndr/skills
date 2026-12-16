# 非功能需求（Non-Functional Requirements）— {{PROJECT_NAME}}

> 由 `javafx-requirements` 第 3 步生成。本文档包含所有已量化的非功能需求，并附带测量方法与验证映射。

## 性能需求（Performance Requirements, NFR-PERF）

### NFR-PERF-001: {{PERF_REQUIREMENT_NAME}}

- **描述（Description）**: {{DESCRIPTION}}
- **目标（Target）**: {{TARGET}}（例如，≤ 3 秒）
- **测量方法（Measurement）**: {{MEASUREMENT_METHOD}}（例如，从 `Application.launch()` 到 `primaryStage.show()` 的时间）
- **参考机器（Reference Machine）**: {{MACHINE_SPEC}}（例如，Intel i5-1135G7、16GB 内存、SSD）
- **验证方式（Verification）**: {{VERIFICATION_METHOD}}（例如，testing#performanceTesting）
- **优先级（Priority）**: {{PRIORITY}}（Must / Should / Could）
- **理由（Rationale）**: {{RATIONALE}}

---

### NFR-PERF-002: {{PERF_REQUIREMENT_NAME}}

- **描述（Description）**: {{DESCRIPTION}}
- **目标（Target）**: {{TARGET}}
- **测量方法（Measurement）**: {{MEASUREMENT_METHOD}}
- **验证方式（Verification）**: {{VERIFICATION_METHOD}}
- **优先级（Priority）**: {{PRIORITY}}
- **理由（Rationale）**: {{RATIONALE}}

---

## 安全需求（Security Requirements, NFR-SEC）

### NFR-SEC-001: {{SEC_REQUIREMENT_NAME}}

- **描述（Description）**: {{DESCRIPTION}}
- **目标（Target）**: {{TARGET}}（例如，100% 参数化查询）
- **测量方法（Measurement）**: {{MEASUREMENT_METHOD}}（例如，通过 SpotBugs 进行静态分析 + 代码评审）
- **验证方式（Verification）**: {{VERIFICATION_METHOD}}（例如，testing#securityTesting + javafx-code-reviewer 安全清单）
- **优先级（Priority）**: {{PRIORITY}}
- **理由（Rationale）**: {{RATIONALE}}

---

## 兼容性需求（Compatibility Requirements, NFR-COMPAT）

### NFR-COMPAT-001: 跨平台支持（Cross-Platform Support）

- **描述（Description）**: 应用必须能在 Windows、macOS 和 Linux 上运行
- **目标（Target）**:
  - Windows 10/11: 必须支持
  - macOS 12+: 必须支持
  - Ubuntu 22.04+: 应当支持
- **测量方法（Measurement）**: 在每个目标平台上成功启动并运行核心功能
- **验证方式（Verification）**: 跨平台配置检查的运行时验证 + 在目标平台上的测试
- **优先级（Priority）**: Must
- **理由（Rationale）**: 桌面应用必须支持用户的操作系统；仅限制在单一平台上会限制其采用范围

---

### NFR-COMPAT-002: JDK 版本支持（JDK Version Support）

- **描述（Description）**: 应用必须能在 JDK {{MIN_JDK}} 及以上版本运行
- **目标（Target）**: JDK {{MIN_JDK}}+（已测试至 JDK {{MAX_JDK}}）
- **测量方法（Measurement）**: 使用 `--release {{MIN_JDK}}` 编译，并在 JDK {{MIN_JDK}} 和 {{MAX_JDK}} 上运行
- **验证方式（Verification）**: 编译验证的运行时验证 + CI 矩阵
- **优先级（Priority）**: Must

---

## 可用性需求（Usability Requirements, NFR-UI）

### NFR-UI-001: {{UI_REQUIREMENT_NAME}}

- **描述（Description）**: {{DESCRIPTION}}（例如，无障碍的颜色对比度）
- **目标（Target）**: {{TARGET}}（例如，按 WCAG AA 标准对比度 ≥ 4.5:1）
- **测量方法（Measurement）**: {{MEASUREMENT_METHOD}}
- **验证方式（Verification）**: {{VERIFICATION_METHOD}}（例如，testing#accessibilityTesting）
- **优先级（Priority）**: {{PRIORITY}}

---

## 可靠性需求（Reliability Requirements, NFR-REL）

### NFR-REL-001: {{REL_REQUIREMENT_NAME}}

- **描述（Description）**: {{DESCRIPTION}}（例如，崩溃恢复）
- **目标（Target）**: {{TARGET}}
- **测量方法（Measurement）**: {{MEASUREMENT_METHOD}}
- **验证方式（Verification）**: {{VERIFICATION_METHOD}}
- **优先级（Priority）**: {{PRIORITY}}

---

## 可维护性需求（Maintainability Requirements, NFR-MAINT）

### NFR-MAINT-001: 测试覆盖率（Test Coverage）

- **描述（Description）**: 关键路径代码必须具有足够的测试覆盖率
- **目标（Target）**: 关键路径（Controller/ViewModel）行覆盖率 ≥ 80%，整体 ≥ 60%
- **测量方法（Measurement）**: JaCoCo 行覆盖率报告
- **验证方式（Verification）**: JaCoCo 覆盖率门槛的运行时验证
- **优先级（Priority）**: Must

---

### NFR-MAINT-002: 代码复杂度（Code Complexity）

- **描述（Description）**: 方法不应过于复杂
- **目标（Target）**: 每个方法的圈复杂度 ≤ 15
- **测量方法（Measurement）**: PMD/Checkstyle 复杂度报告
- **验证方式（Verification）**: javafx-code-reviewer 结构评审维度
- **优先级（Priority）**: Should

---

## NFR 汇总（NFR Summary）

| 类别（Category） | 数量（Count） | Must | Should | Could |
|----------|-------|------|--------|-------|
| 性能（Performance, NFR-PERF） | {{PERF_COUNT}} | {{PERF_MUST}} | {{PERF_SHOULD}} | {{PERF_COULD}} |
| 安全（Security, NFR-SEC） | {{SEC_COUNT}} | {{SEC_MUST}} | {{SEC_SHOULD}} | {{SEC_COULD}} |
| 兼容性（Compatibility, NFR-COMPAT） | {{COMPAT_COUNT}} | {{COMPAT_MUST}} | {{COMPAT_SHOULD}} | {{COMPAT_COULD}} |
| 可用性（Usability, NFR-UI） | {{UI_COUNT}} | {{UI_MUST}} | {{UI_SHOULD}} | {{UI_COULD}} |
| 可靠性（Reliability, NFR-REL） | {{REL_COUNT}} | {{REL_MUST}} | {{REL_SHOULD}} | {{REL_COULD}} |
| 可维护性（Maintainability, NFR-MAINT） | {{MAINT_COUNT}} | {{MAINT_MUST}} | {{MAINT_SHOULD}} | {{MAINT_COULD}} |
| **总计（Total）** | **{{TOTAL}}** | **{{TOTAL_MUST}}** | **{{TOTAL_SHOULD}}** | **{{TOTAL_COULD}}** |
